#!/usr/bin/env python3
# installed by the ultrastar service (github.com/zognic/ultrastar-batocera)
# SPDX-License-Identifier: GPL-2.0-or-later
"""Lyrics of the song being sung, on the DMD (dot-matrix display) of Batocera.

Started by launch.sh next to UltraStar when the option DMD LYRICS is on:  dmd-lyrics.py --pid PID
It follows UltraStar (and everything it starts) and quits with it.

UltraStar does not tell anyone what it plays, so this program watches the files it
has open: when the audio file of a song is opened from its start, the song is being
sung (a preview in the song list starts further in and is ignored). The lyrics come
from the song's .TXT; the time comes from the sound itself: what UltraStar plays is
listened to and matched against the song's audio file (AudioSync), to ~10 ms. Without
sound to match (silence, pause), how far UltraStar has read the file keeps it close.

Frames go to the DMD server (dmdserver, or the DMD simulator) on its overlay layer:
when the song ends the connection is closed and the previous picture comes back.

Test without UltraStar:
    dmd-lyrics.py --txt "song.txt" [--start SECONDS] [--png DIR]   (PNG frames instead of the DMD)
"""

import argparse
import os
import re
import socket
import subprocess
import sys
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 128, 32
FPS = 25
AUDIO_EXT = {".mp3", ".m4a", ".aac", ".ogg", ".opus", ".flac", ".wav", ".webm", ".mp4", ".mkv"}
FONTS = (
    "/userdata/system/configs/ultrastar/fonts/Inter/Inter-SemiBold.ttf",
    "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
)
WHITE, GREY, DARK = (235, 235, 235), (120, 120, 120), (70, 70, 70)
SUNG = {1: (255, 170, 0), 2: (0, 190, 255)}          # player 1 amber, player 2 (duets) cyan
SUNG_DUET1 = (255, 70, 160)                            # player 1 in duets: pink, cyan for player 2


# ---------------------------------------------------------------- .TXT

class Syl:
    __slots__ = ("t0", "t1", "text")

    def __init__(self, t0, t1, text):
        self.t0, self.t1, self.text = t0, t1, text


class Line:
    def __init__(self):
        self.syls: list[Syl] = []

    @property
    def t0(self):
        return self.syls[0].t0

    @property
    def t1(self):
        return self.syls[-1].t1

    @property
    def text(self):
        return "".join(s.text for s in self.syls).strip()


class Song:
    def __init__(self, path: Path):
        raw = path.read_bytes()
        try:
            text = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = raw.decode("cp1252", errors="replace")
        self.tags: dict[str, str] = {}
        self.tracks: dict[int, list[Line]] = {}
        bpm = gap = None
        relative = False
        track, base = 1, 0
        cur: dict[int, Line] = {}
        for rawline in text.splitlines():
            line = rawline.rstrip("\r\n")
            if line.startswith("#"):
                key, _, val = line[1:].partition(":")
                key, val = key.strip().upper(), val.strip()
                self.tags[key] = val
                if key == "BPM":
                    bpm = float(val.replace(",", "."))
                elif key == "GAP":
                    gap = float(val.replace(",", "."))
                elif key == "RELATIVE":
                    relative = val.lower() == "yes"
                continue
            if bpm is None or not line.strip():
                continue
            kind = line[0]
            if kind == "E":
                break
            if kind == "P":
                m = re.match(r"P\s*(\d+)", line)
                track = int(m.group(1)) if m else 1
                if track > 2:                        # P3 = both players: show it as player 1
                    track = 1
                base = 0
                continue
            beat = lambda b: (gap or 0) / 1000 + (b + base) * 15 / bpm   # noqa: E731
            if kind == "-":
                parts = line[1:].split()
                if track in cur and cur[track].syls:
                    self.tracks.setdefault(track, []).append(cur.pop(track))
                if relative and parts:
                    base += int(parts[1] if len(parts) > 1 else parts[0])
                continue
            if kind in ":*FRG":
                m = re.match(r".\s*(-?\d+)\s+(\d+)\s+(-?\d+)\s?(.*)$", line)
                if not m:
                    continue
                start, length = int(m.group(1)), int(m.group(2))
                word = m.group(4).replace("~", "")
                cur.setdefault(track, Line()).syls.append(Syl(beat(start), beat(start + length), word))
        for t, ln in cur.items():
            if ln.syls:
                self.tracks.setdefault(t, []).append(ln)
        for lines in self.tracks.values():
            lines.sort(key=lambda ln: ln.t0)
        self.start = float(self.tags.get("START", "0").replace(",", ".") or 0)
        self.duet = len(self.tracks) > 1
        self.audio = self.tags.get("AUDIO") or self.tags.get("MP3") or ""


def find_txt(audio: Path) -> Path | None:
    """The .TXT of the song folder whose #AUDIO (or #MP3) is this file (not its video)."""
    try:
        txts = sorted(p for p in audio.parent.iterdir() if p.suffix.lower() == ".txt")
    except OSError:
        return None
    for p in txts:
        try:
            head = p.read_bytes()[:4096].decode("utf-8", errors="replace")
        except OSError:
            continue
        m = re.search(r"^#(?:AUDIO|MP3):\s*(.+?)\s*$", head, re.M | re.I)
        if m and m.group(1).lower() == audio.name.lower():
            return p
    return None


# ---------------------------------------------------------------- drawing

def load_font(size):
    for f in FONTS:
        if os.path.isfile(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


FONT = load_font(13)
SMALL = load_font(11)


def text_w(font, s):
    return font.getlength(s)


def draw_line(img, y, line: Line | None, t, sung_rgb, upcoming=False, font=FONT):
    """One row: sung part in colour, the rest white; scrolls to keep up with the singing."""
    if line is None:
        return
    d = ImageDraw.Draw(img)
    text = "".join(s.text for s in line.syls)
    lead = len(text) - len(text.lstrip())
    text = text.strip()
    total = text_w(font, text)
    # x position (in the text) of what is being sung now
    x_now, pos = 0.0, 0
    for s in line.syls:
        w = text_w(font, s.text)
        if t >= s.t1:
            x_now = pos + w
        elif t > s.t0:
            x_now = pos + w * (t - s.t0) / max(s.t1 - s.t0, 0.05)
        pos += w
    x_now = max(0.0, x_now - text_w(font, " " * lead) if lead else x_now)
    if total <= W:
        x0 = (W - total) / 2
    else:                                        # long line: follow the singing
        x0 = min(0.0, max(W - total, W * 0.4 - x_now))
    colour = GREY if upcoming else WHITE
    d.text((x0, y), text, font=font, fill=colour)
    cut = round(x0 + x_now)
    if not upcoming and cut > 0:
        sung = Image.new("RGB", img.size, (0, 0, 0))
        ImageDraw.Draw(sung).text((x0, y), text, font=font, fill=sung_rgb)
        box = (0, max(0, y - 1), min(W, cut), min(H, y + 16))
        img.paste(sung.crop(box), box[:2])


def current_and_next(lines: list[Line], t):
    """The line to sing now (or the next one if none) and the one after."""
    for i, ln in enumerate(lines):
        nxt = lines[i + 1] if i + 1 < len(lines) else None
        # a line stays until its last syllable is sung, then until the next one is about to start
        end = max(ln.t1, min(ln.t1 + 1.5, nxt.t0 - 0.3)) if nxt else ln.t1 + 2.0
        if t < end:
            return ln, nxt, t < ln.t0 - 0.05
    return None, None, False


def frame(song: Song, t) -> Image.Image:
    img = Image.new("RGB", (W, H), (0, 0, 0))
    if song.duet:
        for row, track in ((0, 1), (1, 2)):
            cur, _, waiting = current_and_next(song.tracks.get(track, []), t)
            draw_line(img, 1 + row * 16, cur, t, SUNG_DUET1 if track == 1 else SUNG[2], upcoming=waiting)
        return img
    lines = next(iter(song.tracks.values()), [])
    cur, nxt, waiting = current_and_next(lines, t)
    if cur is None:
        return img
    if waiting and cur.t0 - t > 4:              # long wait (intro, solo): title and artist
        d = ImageDraw.Draw(img)
        for y, s, f, c in ((1, song.tags.get("TITLE", ""), FONT, WHITE), (18, song.tags.get("ARTIST", ""), SMALL, GREY)):
            x = max(0, (W - text_w(f, s)) / 2)
            d.text((x, y), s, font=f, fill=c)
        # dots counting down the last 3 seconds before the singing starts
        return img
    draw_line(img, 1, cur, t, SUNG[1], upcoming=waiting)
    draw_line(img, 18, nxt, t, SUNG[1], upcoming=True, font=SMALL)
    if waiting and cur.t0 - t <= 3:             # countdown dots before the line
        d = ImageDraw.Draw(img)
        for k in range(int(cur.t0 - t) + 1):
            d.rectangle((2 + k * 4, 0, 3 + k * 4, 1), fill=SUNG[1])
    return img


# ---------------------------------------------------------------- DMD

TAP = "/tmp/dmd-lyrics.rgb"   # last picture shown, for a viewer (B.M.S's Now Playing): 4-byte counter + W*H RGB24


class Dmd:
    """Overlay client of the DMD server: closing it brings back the previous picture."""

    def __init__(self, host="127.0.0.1", port=6789):
        self.addr = (host, port)
        self.sock = None
        self.last = None
        self.tap_last, self.tap_n = None, 0
        hdr = bytearray(b"DMDStream\x00") + bytes([1]) + (3).to_bytes(4, "big")   # version 1, RGB565
        hdr += W.to_bytes(2, "big") + H.to_bytes(2, "big") + bytes([0, 0])       # overlay: not buffered
        self.header = bytes(hdr + (W * H * 2).to_bytes(4, "big"))

    def tap(self, img: Image.Image):
        """The picture also goes to a file (replaced whole), the DMD server being there or not."""
        raw = img.convert("RGB").tobytes()
        if raw == self.tap_last:
            return
        self.tap_last, self.tap_n = raw, (self.tap_n + 1) & 0xFFFFFFFF
        try:
            with open(TAP + ".tmp", "wb") as f:
                f.write(self.tap_n.to_bytes(4, "little") + raw)
            os.replace(TAP + ".tmp", TAP)
        except OSError:
            pass

    def send(self, img: Image.Image) -> bool:
        self.tap(img)
        data = rgb565(img)
        if data == self.last:
            return True
        try:
            if self.sock is None:
                self.sock = socket.create_connection(self.addr, timeout=2)
            self.sock.sendall(self.header + data)
            self.last = data
            return True
        except OSError:
            self.close()
            return False

    def close(self):
        self.tap_last = None
        try:
            os.unlink(TAP)
        except OSError:
            pass
        if self.sock is not None:
            try:
                self.sock.close()
            except OSError:
                pass
        self.sock, self.last = None, None


def rgb565(img):
    import numpy as np
    a = np.asarray(img.convert("RGB"), dtype=np.uint16)
    v = ((a[..., 0] >> 3) << 11) | ((a[..., 1] >> 2) << 5) | (a[..., 2] >> 3)
    return v.astype(">u2").tobytes()


def dmd_available(host="127.0.0.1", port=6789) -> bool:
    try:
        socket.create_connection((host, port), timeout=1).close()
        return True
    except OSError:
        return False


# ---------------------------------------------------------------- following UltraStar

def descendants(root: int) -> set[int]:
    kids: dict[int, list[int]] = {}
    for p in os.listdir("/proc"):
        if not p.isdigit():
            continue
        try:
            stat = open(f"/proc/{p}/stat", "rb").read().decode(errors="replace")
            ppid = int(stat.rsplit(")", 1)[1].split()[1])
        except (OSError, ValueError, IndexError):
            continue
        kids.setdefault(ppid, []).append(int(p))
    out, todo = set(), [root]
    while todo:
        p = todo.pop()
        if p in out:
            continue
        out.add(p)
        todo.extend(kids.get(p, []))
    return out


def open_files(pids):
    """(pid, fd, path) of the media files UltraStar has open, except its own sounds."""
    out = []
    for pid in pids:
        try:
            fds = os.listdir(f"/proc/{pid}/fd")
        except OSError:
            continue
        for fd in fds:
            try:
                target = os.readlink(f"/proc/{pid}/fd/{fd}")
            except OSError:
                continue
            if not target.startswith("/userdata/") or Path(target).suffix.lower() not in AUDIO_EXT:
                continue                       # menu sounds live in the AppImage (/tmp/.mount_*)
            if target.startswith("/userdata/system/configs/ultrastar/themes/"):
                continue
            out.append((pid, fd, Path(target)))
    return out


_txt_cache: dict[Path, Path | None] = {}


def song_audio(pids):
    """(pid, fd, path, txt) of the song audio file UltraStar has open, if any."""
    for pid, fd, path in open_files(pids):
        if path not in _txt_cache:
            _txt_cache[path] = find_txt(path)
        if _txt_cache[path]:
            return pid, fd, path, _txt_cache[path]
    return None


def read_pos(pid, fd) -> int | None:
    try:
        for ln in open(f"/proc/{pid}/fdinfo/{fd}"):
            if ln.startswith("pos:"):
                return int(ln.split()[1])
    except (OSError, ValueError):
        pass
    return None


def duration(path: Path) -> float | None:
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                             capture_output=True, text=True, timeout=10).stdout.strip()
        return float(out)
    except (OSError, ValueError, subprocess.SubprocessError):
        return None


TRACE = Path("/tmp/dmd-lyrics.trace")      # if this file exists: log what is shown, twice a second


def trace_text(song: Song, t):
    lines = song.tracks.get(1) or next(iter(song.tracks.values()), [])
    cur, _, waiting = current_and_next(lines, t)
    if cur is None:
        return "-"
    syl = next((s.text for s in cur.syls if s.t0 <= t < s.t1), "")
    return f"{'next' if waiting else 'line'}: {cur.text!r} syl: {syl!r}"


def log(msg):
    print(time.strftime("%H:%M:%S"), msg, flush=True)


class TxtWatch:
    """Tells when UltraStar reads a .TXT again: it does so when the singing starts (inotify)."""
    IN_OPEN = 0x20

    def __init__(self):
        import ctypes
        self.libc = ctypes.CDLL(None, use_errno=True)
        self.fd = self.libc.inotify_init1(os.O_NONBLOCK | os.O_CLOEXEC)
        self.wd = -1

    def watch(self, path: Path | None):
        if self.fd < 0:
            return
        if self.wd >= 0:
            self.libc.inotify_rm_watch(self.fd, self.wd)
            self.wd = -1
        self.opened()                                   # forget older events
        if path is not None:
            self.wd = self.libc.inotify_add_watch(self.fd, os.fsencode(path), self.IN_OPEN)

    def opened(self) -> bool:
        if self.fd < 0:
            return False
        try:
            return bool(os.read(self.fd, 65536))
        except BlockingIOError:
            return False
        except OSError:
            return False


class AudioSync:
    """Finds where UltraStar is in the song by listening to what it plays.

    The song's audio file is decoded once (8 kHz mono); the sound sent to the speakers is
    listened to (monitor of the default output, never saved); every ~1.5 s the last 3 s
    heard are matched against the file on their note onsets. A match gives the song
    position of the moment heard, to about 10 ms.
    """
    RATE, HOP, WIN = 8000, 40, 256          # 5 ms frames
    LISTEN = 3.0                            # seconds matched

    def __init__(self, audio: Path):
        import threading
        self.audio = audio
        self.ref = None                     # onset envelope of the song
        self.result = None                  # (monotonic time, song position, score)
        self.expected = None                # callable: song position now (for a narrow search)
        self.buf, self.buf_end = [], 0.0    # last samples heard, time of the last one
        self.proc = None
        self.stop_flag = False
        self.lock = threading.Lock()
        threading.Thread(target=self._run, daemon=True).start()

    # ---- signal
    @classmethod
    def envelope(cls, x):
        import numpy as np
        n = (len(x) - cls.WIN) // cls.HOP
        if n <= 2:
            return None
        idx = np.arange(cls.WIN)[None, :] + cls.HOP * np.arange(n)[:, None]
        spec = np.abs(np.fft.rfft(x[idx] * np.hanning(cls.WIN), axis=1)) ** 2
        edges = [1, 4, 8, 16, 32, 64, 129]                       # 6 bands, ~30 Hz to 4 kHz
        bands = np.stack([spec[:, a:b].sum(axis=1) for a, b in zip(edges, edges[1:])], axis=1)
        env = np.log1p(bands * 1e4)
        onset = np.maximum(0.0, np.diff(env, axis=0))           # note attacks
        onset -= onset.mean(axis=0)
        onset /= onset.std(axis=0) + 1e-9
        return onset.astype(np.float32)

    @staticmethod
    def match(cap, ref, lo, hi):
        """Best start frame of cap inside ref[lo:hi+len(cap)]: (frame, score 0..1)."""
        import numpy as np
        lo, hi = max(0, lo), min(len(ref) - len(cap), hi)
        if hi <= lo:
            return None, 0.0
        seg = ref[lo:hi + len(cap)]
        score = sum(np.correlate(seg[:, b], cap[:, b], mode="valid") for b in range(cap.shape[1]))
        # normalise by the energy of each window of the reference
        e = sum(np.convolve(seg[:, b] ** 2, np.ones(len(cap)), mode="valid") for b in range(cap.shape[1]))
        score = score / (np.sqrt(e * float((cap ** 2).sum())) + 1e-9)
        k = int(np.argmax(score))
        best = float(score[k])
        far = np.concatenate([score[:max(0, k - 60)], score[k + 60:]])  # away from the peak (300 ms)
        second = float(far.max()) if len(far) else 0.0
        return lo + k, (best if best > 1.3 * second else 0.0)

    # ---- threads
    def _decode(self):
        import numpy as np
        out = subprocess.run(["ffmpeg", "-v", "error", "-i", str(self.audio), "-ac", "1", "-ar", str(self.RATE),
                              "-f", "f32le", "pipe:1"], capture_output=True, timeout=120).stdout
        self.ref = self.envelope(np.frombuffer(out, dtype=np.float32))

    def _listen(self):
        import numpy as np
        try:
            sink = subprocess.run(["pactl", "get-default-sink"], capture_output=True, text=True, timeout=5).stdout.strip()
        except (OSError, subprocess.SubprocessError):
            return
        if not sink:
            return
        self.proc = subprocess.Popen(["parecord", "--raw", f"--device={sink}.monitor", f"--rate={self.RATE}",
                                      "--channels=1", "--format=float32le", "--latency-msec=20"],
                                     stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        keep = int(self.RATE * (self.LISTEN + 1))
        while not self.stop_flag:
            data = self.proc.stdout.read(800)                    # 25 ms
            if not data:
                break
            now = time.monotonic()
            with self.lock:
                self.buf.append(np.frombuffer(data, dtype=np.float32))
                total = sum(len(b) for b in self.buf)
                while total - len(self.buf[0]) > keep:
                    total -= len(self.buf.pop(0))
                self.buf_end = now

    def _run(self):
        import threading
        import numpy as np
        threading.Thread(target=self._listen, daemon=True).start()
        try:
            self._decode()
        except (OSError, subprocess.SubprocessError, ValueError):
            return
        misses = 0
        while not self.stop_flag and self.ref is not None:
            time.sleep(1.5)
            with self.lock:
                if not self.buf:
                    continue
                x, t_end = np.concatenate(self.buf), self.buf_end
            need = int(self.RATE * self.LISTEN)
            if len(x) < need or float(np.abs(x[-need:]).max()) < 1e-3:      # silence: nothing to match
                continue
            cap = self.envelope(x[-need:])
            if cap is None:
                continue
            fps = self.RATE / self.HOP
            exp = self.expected() if self.expected else None
            if exp is not None and misses % 4 != 3:             # near where we think we are
                c = int((exp - self.LISTEN) * fps)
                k, s = self.match(cap, self.ref, c - int(8 * fps), c + int(8 * fps))
            else:                                               # anywhere in the song
                k, s = self.match(cap, self.ref, 0, len(self.ref))
            if k is None or s < 0.35:
                misses += 1
                continue
            misses = 0
            pos_end = (k * self.HOP + need) / self.RATE
            self.result = (t_end, pos_end, s)

    def close(self):
        self.stop_flag = True
        if self.proc:
            try:
                self.proc.terminate()
            except OSError:
                pass


def follow(root: int, offset: float, listen: bool = True):
    """Watch UltraStar until it quits; show the lyrics while a song is sung.

    The song: the audio file UltraStar has open (a preview in the song list, or the song).
    The start: UltraStar reads the .TXT again when the singing starts (and opens the
    audio file only then if no preview played it).
    """
    dmd, txtwatch = Dmd(), TxtWatch()
    cand = None         # song whose audio file is open: dict(key, song, txt, size, dur, opened)
    session = None      # the song being sung: dict(key, song, start, size, dur, lead)
    pids, pids_at, last_trace = set(), 0.0, 0.0
    while os.path.exists(f"/proc/{root}"):
        now = time.monotonic()
        if now - pids_at > 1:
            pids, pids_at = descendants(root), now
        found = song_audio(pids)
        key = found[:3] if found else None
        if cand and key != cand["key"]:                 # audio file closed or another song
            if session:
                log(f"end: {session['key'][2].parent.name}")
                if session.get("sync"):
                    session["sync"].close()
                dmd.close()
                session = None
            txtwatch.watch(None)
            cand = None
        if found and not cand:
            pid, fd, path, txt = found
            try:
                song = Song(txt)
                size, dur = path.stat().st_size, duration(path)
            except (OSError, ValueError) as e:
                log(f"cannot read {txt.name}: {e}")
                song, size, dur = None, 0, None
            cand = dict(key=key, song=song, txt=txt, size=size, dur=dur, opened=now, probed=False)
            if song and song.tracks and size and dur:
                txtwatch.watch(txt)                     # after our own reading of it
                log(f"song open: {path.parent.name}")
            else:
                cand["song"] = None
        start = None
        if cand and cand["song"] and txtwatch.opened():
            start = now                                 # .TXT read again: the singing starts
        if cand and cand["song"] and not cand["probed"] and not session and now - cand["opened"] >= 1.0:
            cand["probed"] = True                       # opened without preview, from its start?
            pos = read_pos(cand["key"][0], cand["key"][1])
            if pos is not None and pos / cand["size"] * cand["dur"] < cand["song"].start + 8:
                start = cand["opened"]
        if start is not None:
            song = cand["song"]
            if session and session.get("sync"):
                session["sync"].close()
            session = dict(key=cand["key"], song=song, start=start - song.start + offset,
                           size=cand["size"], dur=cand["dur"], lead=None, hist=[], begun=start,
                           end=max(ln.t1 for lines in song.tracks.values() for ln in lines) + 3)
            log(f"singing: {cand['key'][2].parent.name}{' (duet)' if song.duet else ''}")
            if listen:
                s = session
                s["sync"] = AudioSync(cand["key"][2])
                s["sync"].expected = lambda s=s: time.monotonic() - s["start"] + offset
                s["synced_at"], s["sync_seen"] = 0.0, None
        if session and session.get("sync") and session["sync"].result is not session["sync_seen"]:
            res = session["sync_seen"] = session["sync"].result
            t_heard, pos_heard, score = res
            new_start = t_heard - pos_heard + offset          # the song position heard at t_heard
            delta = session["start"] - new_start
            if abs(delta) > 0.03:
                session["start"] = new_start
                if abs(delta) > 0.15:
                    log(f"sound: {delta:+.2f} s (score {score:.2f})")
            session["synced_at"] = now
            session["lead"], session["begun"] = None, now     # measure the file reading again from here
            session["hist"].clear()
        if session:
            pid, fd, _ = session["key"]
            pos = read_pos(pid, fd)
            if pos is not None:
                # how far ahead of the singing UltraStar reads the file: it reads in blocks, so take
                # the largest value of the last 3 s (just after a block), which is steady
                hist = session["hist"]
                hist.append((now, pos / session["size"] * session["dur"]))
                while hist and now - hist[0][0] > 3:
                    hist.pop(0)
                lead = max(rt - (tn - session["start"]) for tn, rt in hist)
                if session["lead"] is None:
                    if now - session["begun"] > 4:
                        session["lead"] = lead
                elif lead - session["lead"] > 12:                  # far ahead: the song was left and
                    log(f"left: {session['key'][2].parent.name}")   # the song list plays its preview
                    if session.get("sync"):
                        session["sync"].close()
                    dmd.close()
                    session = None
                elif abs(lead - session["lead"]) > 1.5 and now - session.get("synced_at", 0) > 4:
                    session["start"] -= lead - session["lead"]       # 5 s with L2 / R2
                    log(f"resync {lead - session['lead']:+.1f} s")
                    hist.clear()
        if session and now - session["start"] > session["end"]:
            log(f"done: {session['key'][2].parent.name}")    # after the last line: the logo comes back
            if session.get("sync"):
                session["sync"].close()
            dmd.close()
            session = None
        if session:
            t = now - session["start"]
            dmd.send(frame(session["song"], t))
            if TRACE.exists() and now - last_trace >= 0.5:
                last_trace = now
                log(f"trace {time.time():.2f} t={t:.2f} {trace_text(session['song'], t)}")
        time.sleep(1 / FPS)
    dmd.close()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pid", type=int, help="follow this UltraStar process")
    ap.add_argument("--offset", type=float, default=0.0, help="seconds to add to the lyrics time (+ = later)")
    ap.add_argument("--no-listen", action="store_true", help="do not listen to the sound: timing only")
    ap.add_argument("--txt", help="test: play this .TXT on the DMD from --start")
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--png", help="test: write frames to this folder instead of the DMD")
    ap.add_argument("--fps", type=float, default=FPS)
    a = ap.parse_args()
    if a.txt:
        song = Song(Path(a.txt))
        end = max(ln.t1 for lines in song.tracks.values() for ln in lines) + 2
        if a.png:
            os.makedirs(a.png, exist_ok=True)
            t, n = a.start, 0
            while t < min(end, a.start + 30):
                frame(song, t).save(f"{a.png}/{n:04d}.png")
                t += 1 / a.fps
                n += 1
            return
        dmd, t0 = Dmd(), time.monotonic() - a.start
        while (t := time.monotonic() - t0) < end:
            dmd.send(frame(song, t))
            time.sleep(1 / FPS)
        dmd.close()
        return
    if not a.pid:
        ap.error("--pid or --txt")
    if not dmd_available():
        log("no DMD server on port 6789: nothing to do")
        return
    try:
        follow(a.pid, a.offset, listen=not a.no_listen)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    sys.exit(main())
