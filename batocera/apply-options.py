#!/usr/bin/env python3
# installed by the ultrastar service
# Reads the karaoke.usdx_* options from batocera.conf (set in EmulationStation),
# writes them to config.ini, then prints the shell lines to evaluate: environment variables
# and USDX_ARGS, the extra command-line parameters of UltraStar.
import os, re, sys, glob, shlex, shutil, subprocess

CFG = "/userdata/system/configs/ultrastar"
INI = os.path.join(CFG, "config.ini")
CONF = "/userdata/system/batocera.conf"
rom = sys.argv[1] if len(sys.argv) > 1 else ""

opts = {}
try:
    with open(CONF, encoding="utf-8", errors="replace") as f:
        lines = f.read().splitlines()
except OSError:
    lines = []
# karaoke.* first, then the system the game was launched from (set by the batocera-launch emulator)
systems = list(dict.fromkeys(["karaoke", os.environ.get("USDX_SYSTEM") or "karaoke"]))
for system in systems:               # system options
    sysre = re.compile(re.escape(system) + r'\.(usdx_[a-z0-9_]+)=(.*)$')
    for l in lines:
        m = sysre.match(l.strip())
        if m: opts[m.group(1)] = m.group(2).strip()
for system in systems:               # per-game options: take precedence
    gamere = re.compile(re.escape(system) + r'\["(.+)"\]\.(usdx_[a-z0-9_]+)=(.*)$')
    for l in lines:
        m = gamere.match(l.strip())
        if m and m.group(1) == rom: opts[m.group(2)] = m.group(3).strip()

ALLOWED_AUTO = {"", "auto", "default"}
simple = {
    "usdx_language": ("Game", "Language"),
    "usdx_players": ("Game", "Players"),
    "usdx_difficulty": ("Game", "Difficulty"),
    "usdx_sorting": ("Game", "Sorting"),
    "usdx_songmenu": ("Game", "SongMenu"),
    "usdx_tabs": ("Game", "Tabs"),
    "usdx_micdelay": ("Game", "MicDelay"),
    "usdx_threshold": ("Record", "Threshold"),
    "usdx_micboost": ("Record", "MicBoost"),
    "usdx_lyrics_effect": ("Lyrics", "LyricsEffect"),
    "usdx_notelines": ("Lyrics", "NoteLines"),
    "usdx_linebonus": ("Advanced", "LineBonus"),
    "usdx_singscores": ("Advanced", "SingScores"),
    "usdx_timebar": ("Advanced", "SingTimebarMode"),
    "usdx_screenfade": ("Advanced", "ScreenFade"),
    "usdx_fullscreen": ("Graphics", "FullScreen"),
    "usdx_maxfps": ("Graphics", "MaxFramerate"),
    "usdx_videos": ("Graphics", "VideoEnabled"),
    "usdx_videopreview": ("Graphics", "VideoPreview"),
    "usdx_visualization": ("Graphics", "Visualization"),
    "usdx_bgmusic": ("Sound", "BackgroundMusic"),
    "usdx_bgmusic_volume": ("Sound", "BackgroundMusicVolume"),
    "usdx_preview_volume": ("Sound", "PreviewVolume"),
    "usdx_replaygain": ("Sound", "ReplayGain"),
    "usdx_joypad": ("Controller", "Joypad"),
    "usdx_mouse": ("Controller", "Mouse"),
}
mapped = {
    "usdx_showscores": {"On": "On", "WhenExists": "When exists", "Off": "Off"},
    "usdx_onsongclick": {"Sing": "Sing", "SelectPlayers": "Select Players", "OpenMenu": "Open Menu"},
    "usdx_moviesize": {"full_bg": "Full [BG+Vid]", "full_vid": "Full [Vid]", "half": "Half"},
    "usdx_quit_confirm": {"ask": "On", "quit": "Off"},
}
mapped_keys = {"usdx_showscores": ("Game", "ShowScores"), "usdx_onsongclick": ("Advanced", "OnSongClick"),
               "usdx_moviesize": ("Graphics", "MovieSize"),
               # UltraStar's AskbeforeDel: confirmation before quitting (and before stopping a song with Q)
               "usdx_quit_confirm": ("Advanced", "AskbeforeDel")}
# theme, skin, colour scheme (None: leave the colour as it is)
themes = {"neon": ("Neon", "Nuit", "Violet"), "carbon": ("Carbon", "Fibre", "Red"),
          "noel": ("Noel", "Sapin", "Red"),
          "modern": ("Modern", "Blue", None), "deluxe": ("Deluxe", "Blue", None)}

def current_theme():
    try:
        with open(INI, encoding="utf-8", errors="replace") as f:
            sec = None
            for l in f:
                l = l.strip()
                if l.startswith("["):
                    sec = l
                elif sec == "[Themes]" and l.split("=", 1)[0] == "Theme":
                    return l.split("=", 1)[1].strip()
    except OSError:
        pass
    return ""

COLORS = {"Blue", "Green", "Pink", "Red", "Violet", "Orange", "Yellow", "Brown", "Black"}

changes = []
for k, v in opts.items():
    if v in ALLOWED_AUTO and k != "usdx_resolution":
        continue
    if k in simple:
        changes.append((*simple[k], v))
    elif k in mapped and v in mapped[k]:
        changes.append((*mapped_keys[k], mapped[k][v]))
    elif k == "usdx_theme" and v in themes:
        theme, skin, color = themes[v]
        if v in ("neon", "carbon", "noel") and not os.path.exists(os.path.join(CFG, "themes", theme + ".ini")):
            continue
        changes += [("Themes", "Theme", theme), ("Themes", "Skin", skin)]
        # the theme's colour only when the theme changes: a colour chosen afterwards in UltraStar is kept
        if color and current_theme() != theme and opts.get("usdx_color", "") not in COLORS:
            changes.append(("Themes", "Color", color))
    elif k == "usdx_color" and v in COLORS:
        changes.append(("Themes", "Color", v))
    elif k == "usdx_resolution" and v:
        res = v
        if v in ALLOWED_AUTO:
            try:
                res = subprocess.run(["batocera-resolution", "currentResolution"], capture_output=True,
                                     text=True, timeout=5).stdout.strip()
            except Exception:
                res = ""
        if re.fullmatch(r"\d+x\d+", res or ""):
            changes += [("Graphics", "Resolution", res), ("Graphics", "ResolutionFullscreen", res)]

# --- write config.ini (backup to config.ini.bak before any change)
if changes and os.path.exists(INI):
    with open(INI, encoding="utf-8", errors="replace") as f:
        ini = f.read().splitlines()
    new = list(ini)
    for sec, key, val in changes:
        start = next((i for i, l in enumerate(new) if l.strip() == f"[{sec}]"), None)
        if start is None:
            new += ["", f"[{sec}]", f"{key}={val}"]
            continue
        end = next((i for i in range(start + 1, len(new)) if new[i].startswith("[")), len(new))
        idx = next((i for i in range(start + 1, end) if new[i].split("=", 1)[0] == key), None)
        if idx is not None:
            new[idx] = f"{key}={val}"
        else:
            ins = end
            while ins > start + 1 and new[ins - 1].strip() == "":
                ins -= 1
            new.insert(ins, f"{key}={val}")
    if new != ini:
        shutil.copy2(INI, INI + ".bak")
        with open(INI, "w", encoding="utf-8") as f:
            f.write("\n".join(new) + "\n")

# --- microphones: given to the players at every launch (UltraStar entry or song), and the connected ones
# are written into the ES options (they show after EmulationStation restarts)
if os.path.exists(INI):
    import json
    mics = os.path.join(CFG, "mics.py")
    songs_mode = bool(os.environ.get("USDX_SYSTEM"))     # set by the ultrastar emulator (songs in the list)
    feats = "/userdata/system/configs/emulationstation/es_features_%s.cfg" % ("ultrastar_songs" if songs_mode else "ultrastar")
    for cmd in (["assign", INI, json.dumps(opts)], ["features", feats]):
        if cmd[0] == "features" and not os.path.exists(feats):
            continue
        try:                              # never keeps UltraStar from starting; stdout is evaluated by launch.sh
            subprocess.run([sys.executable, "-I", mics, *cmd], stdout=sys.stderr, timeout=15)
        except Exception as e:
            print(f"microphones: {e}", file=sys.stderr)

# --- command-line parameters
args = []
# separate score databases: scores/<name>.db (the main one stays Ultrastar.db)
SCORE_DBS = {"family", "party", "friends", "practice"}
db = opts.get("usdx_scorefile", "")
if db in SCORE_DBS:
    path = os.path.join(CFG, "scores", db + ".db")
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if not os.path.exists(path):
            open(path, "wb").close()      # empty file = empty SQLite database, UltraStar creates the tables
        args += ["-ScoreFile", path]
    except OSError:
        pass
if opts.get("usdx_check_songs") == "1":
    args.append("-check-songs")
print("USDX_ARGS=(" + " ".join(shlex.quote(a) for a in args) + ")")

# --- songs of the list: show UltraStar's player screen before singing (option ASK WHO SINGS; on by default)
print("USDX_ASK=" + ("off" if opts.get("usdx_ask_players") == "never" else "on"))

# --- lyrics on the DMD (dmd-lyrics.py, started by launch.sh when the option is on; off by default)
print("USDX_DMD=" + ("on" if opts.get("usdx_dmd") == "on" else "off"))
try:
    offset = max(-5.0, min(5.0, float(opts.get("usdx_dmd_offset", "0"))))
except ValueError:
    offset = 0.0
print(f"USDX_DMD_OFFSET={offset:g}")
print("USDX_DMD_SYNC=" + ("timing" if opts.get("usdx_dmd_sync") == "timing" else "sound"))

# --- gamepad layout
layout = opts.get("usdx_pad_layout", "xbox")
theme_dirs = [os.path.join(CFG, "themes", t) for t in ("Neon", "Carbon", "Noel")]
# help icons: confirm (A), back (B) and song menu (Y, which UltraStar maps to the M key)
def set_icons(confirm, back, menu):
    for theme_dir in theme_dirs:
        set_theme_icons(theme_dir, confirm, back, menu)

def set_theme_icons(theme_dir, confirm, back, menu):
    for name, side in (("enter", confirm), ("esc", back), ("m", menu)):
        src = os.path.join(theme_dir, f"[button]dot.{side}.png")
        dst = os.path.join(theme_dir, f"[button]{name}.png")
        if os.path.exists(src):
            with open(src, "rb") as a:
                data = a.read()
            try:
                with open(dst, "rb") as b:
                    if b.read() == data:
                        continue
            except OSError:
                pass
            with open(dst, "wb") as b:
                b.write(data)

def swap(line):
    parts = line.split(",")
    sw = {"a": "b", "b": "a", "x": "y", "y": "x"}
    out = []
    for p in parts:
        k, sep, v = p.partition(":")
        out.append(sw.get(k, k) + sep + v if sep else p)
    return ",".join(out)

if layout == "nintendo":
    set_icons("east", "south", "west")
    env = os.environ.get("SDL_GAMECONTROLLERCONFIG", "")
    lines = [swap(l) for l in env.splitlines() if l.strip()]
    known = {l.split(",", 1)[0] for l in lines}
    # Xbox-mode gamepads (xpad driver) missing from the ES configuration
    for js in glob.glob("/sys/class/input/js*/device"):
        try:
            drv = os.path.basename(os.path.realpath(os.path.join(js, "device", "driver")))
            ids = {n: open(os.path.join(js, "id", n)).read().strip() for n in ("bustype", "vendor", "product", "version")}
        except OSError:
            continue
        if drv != "xpad":
            continue
        le = lambda h: h[2:4] + h[0:2]
        guid = le(ids["bustype"]) + "0000" + le(ids["vendor"]) + "0000" + le(ids["product"]) + "0000" + le(ids["version"]) + "0000"
        if guid in known:
            continue
        known.add(guid)
        lines.append(guid + ",Xbox (Nintendo),a:b1,b:b0,x:b3,y:b2,back:b6,guide:b8,start:b7,leftstick:b9,"
                     "rightstick:b10,leftshoulder:b4,rightshoulder:b5,dpup:h0.1,dpdown:h0.4,dpleft:h0.8,"
                     "dpright:h0.2,leftx:a0,lefty:a1,rightx:a3,righty:a4,lefttrigger:a2,righttrigger:a5,platform:Linux,")
    val = "\n".join(lines).replace("'", "")
    print(f"export SDL_GAMECONTROLLERCONFIG='{val}'")
else:
    set_icons("south", "east", "north")
