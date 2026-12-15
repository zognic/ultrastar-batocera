#!/usr/bin/env python3
"""Draws screenshots/dmd-lyrics.gif: the lyrics of a demo song on a 128x32 DMD, dot by dot.

Uses the drawing of batocera/dmd-lyrics.py itself, so the picture is what the DMD shows.
The demo song and its lyrics are made up for this picture.
"""

import importlib.util
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "screenshots" / "dmd-lyrics.gif"
INTER = ROOT / "theme" / "fonts" / "Inter" / "Inter-SemiBold.ttf"
DOT, GAP, BEZEL = 5, 1, 14             # dot size, space between dots, frame around the display
FPS, START, END = 12, 2.6, 13.4        # seconds of the song shown

# beats of 0.05 s (BPM 300), GAP 3 s; ~ marks a note held on the same syllable
DEMO = """#TITLE:Pixel Night
#ARTIST:UltraStar Karaoke
#BPM:300
#GAP:3000
: 0 6 0 Sing
: 8 6 0  it
: 16 10 0  loud
: 28 16 0  to
: 46 18 0 night
- 70
: 76 6 0 Ev
: 84 6 0 ery
: 92 8 0  word
: 102 6 0  lights
: 110 8 0  up
: 120 6 0  the
: 128 10 0  dots
: 140 6 0  on
: 148 6 0  the
: 156 18 0  screen
- 182
: 188 8 0 Ka
: 198 6 0 ra
: 206 8 0 o
: 216 14 0 ke
: 232 8 0  all
: 242 26 0  night!
E
"""


def load_engine():
    spec = importlib.util.spec_from_file_location("dmd_lyrics", ROOT / "batocera" / "dmd-lyrics.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.FONT = ImageFont.truetype(str(INTER), 13)
    m.SMALL = ImageFont.truetype(str(INTER), 11)
    m.draw_line.__defaults__ = (False, m.FONT)      # default font of a row
    return m


def dots(img: Image.Image) -> Image.Image:
    """A 128x32 picture as a DMD: round dots, unlit ones faintly visible, a soft glow."""
    w, h = img.size
    pitch = DOT + GAP
    lit = Image.new("RGB", (w * pitch, h * pitch), (0, 0, 0))
    d = ImageDraw.Draw(lit)
    px = img.convert("RGB").load()
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            box = (x * pitch, y * pitch, x * pitch + DOT - 1, y * pitch + DOT - 1)
            if r + g + b < 40:
                d.ellipse(box, fill=(26, 24, 24))
            else:
                d.ellipse(box, fill=(r, g, b))
    glow = lit.filter(ImageFilter.GaussianBlur(3))
    lit = Image.blend(lit, glow, 0.25)
    out = Image.new("RGB", (lit.width + 2 * BEZEL, lit.height + 2 * BEZEL), (10, 10, 10))
    ImageDraw.Draw(out).rounded_rectangle((2, 2, out.width - 3, out.height - 3), radius=10,
                                          outline=(48, 48, 48), width=2)
    out.paste(lit, (BEZEL, BEZEL))
    return out


def main():
    m = load_engine()
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as f:
        f.write(DEMO)
    song = m.Song(Path(f.name))
    Path(f.name).unlink()
    frames = []
    n = round((END - START) * FPS)
    for i in range(n):
        frames.append(dots(m.frame(song, START + i / FPS)))
    # one palette for all frames: no flicker between them
    pal = frames[len(frames) // 2].quantize(colors=128, method=Image.Quantize.MEDIANCUT)
    gif = [fr.quantize(palette=pal, dither=Image.Dither.NONE) for fr in frames]
    OUT.parent.mkdir(exist_ok=True)
    gif[0].save(OUT, save_all=True, append_images=gif[1:], duration=round(1000 / FPS), loop=0,
                optimize=True, disposal=1)
    print(f"{OUT.relative_to(ROOT)}: {len(gif)} frames, {gif[0].width}x{gif[0].height}, "
          f"{OUT.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
