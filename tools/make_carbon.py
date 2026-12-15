"""Builds the Carbon theme from the Neon theme (Pillow only; run from the repository root):

    python3 tools/make_carbon.py

Carbon is a dark carbon-fibre look with a deep red accent and light grey text, in the spirit of
EmulationStation's Carbon theme. Nothing is taken from that theme (CC BY-NC-SA): the fibre pattern,
backgrounds and logo are drawn here.

theme/themes/Neon is the reference: Carbon is generated from it, so rerun this script after any
change to Neon.
- themes/Carbon.ini      : Neon.ini with the Carbon colours (same layout)
- themes/Carbon/Fibre.ini: skin (Nuit.ini with Theme=Carbon, Name=Fibre, Color=Red)
- textures: copies of Neon's; the purple ones are recoloured (dark purple -> neutral grey,
  bright purple -> red); backgrounds, logo and default cover are redrawn.
"""
import os
import re
import shutil
import sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THEMES = os.path.join(ROOT, "theme/themes")
SRC, DST = os.path.join(THEMES, "Neon"), os.path.join(THEMES, "Carbon")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import make_icons  # noqa: E402

COLORS = {                       # same names as Neon.ini, Carbon values
    "NeonAccent": (168, 18, 18),     # selected button, highlights
    "NeonDim": (46, 46, 48),         # buttons not selected
    "NeonText": (236, 236, 236),
    "NeonRow": (139, 0, 0),
    "NeonDim2": (34, 34, 36),
    "NeonAccent2": (112, 8, 8),
    "NeonPanel": (40, 40, 42),
}
ACCENT = {                       # Neon.ini line -> Carbon.ini line (only used by the accent sections)
    "Int = 0.85": "Int = 0.62",
    "DColor = ColorDark": "DColor = Gray",
    "DInt = 0.25": "DInt = 0.36",
    "DInt = 0.18": "DInt = 0.27",
    "SBGInt = 0.55": "SBGInt = 0.45",
    "SBGDColor = ColorDark": "SBGDColor = Gray",
    "SBGDInt = 0.18": "SBGDInt = 0.27",
}
LOGO_NEON = "Tex = NeonLogo\nColor = White\nType = Transparent"
LOGO_CARBON = "Tex = NeonLogo\nColor = ColorDark\nType = Colorized"
KEEP = re.compile(r"^\[(score\]rating_[1-7]|color\]|editsub\])")   # colours that carry a meaning
REDRAWN = {"[bg-main]neon.jpg", "[bg-load]neon.jpg", "[neon]logo.png", "[main]songCover.png"}


# ---------------------------------------------------------------- theme and skin files
def theme_ini():
    t = open(os.path.join(THEMES, "Neon.ini"), encoding="utf-8").read()
    t = t.replace("Name = Neon", "Name = Carbon", 1).replace("DefaultSkin = Nuit", "DefaultSkin = Fibre", 1)
    t = re.sub(r"^Creator = .*$", "Creator = Modhack (d'après Modern, Ultrastar Deluxe Team)", t, count=1, flags=re.M)
    # accent buttons follow the colour chosen in UltraStar (ColorDark): deep in Carbon, and the
    # buttons not selected are neutral grey (exact grey: no tint) instead of a dark tint
    for line, carbon in ACCENT.items():
        assert re.search(rf"^{re.escape(line)}$", t, re.M), line
        t = re.sub(rf"^{re.escape(line)}$", carbon, t, flags=re.M)
    # logo: silver stays silver, KARAOKÉ takes the theme colour
    t = t.replace(LOGO_NEON, LOGO_CARBON, 1)
    for name, rgb in COLORS.items():
        t, n = re.subn(rf"^{name} = .*$", f"{name} = {rgb[0]} {rgb[1]} {rgb[2]}", t, count=1, flags=re.M)
        assert n == 1, name
    open(os.path.join(THEMES, "Carbon.ini"), "w", encoding="utf-8").write(t)


def skin_ini():
    t = open(os.path.join(SRC, "Nuit.ini"), encoding="utf-8").read()
    for a, b in (("Theme=Neon", "Theme=Carbon"), ("Name=Nuit", "Name=Fibre"), ("Color=Violet", "Color=Red")):
        assert t.count(a) == 1, a
        t = t.replace(a, b)
    open(os.path.join(DST, "Fibre.ini"), "w", encoding="utf-8").write(t)


# ---------------------------------------------------------------- recolouring
def lut(fn):
    return [max(0, min(255, round(fn(i)))) for i in range(256)]


def recolor(path):
    im = Image.open(path)
    rgba = im.convert("RGBA")
    h, s, v = rgba.convert("RGB").convert("HSV").split()
    # purple-pink hues (about 235-345 degrees), soft edges
    mask = h.point(lut(lambda x: 255 if 168 <= x <= 242 else (255 * (x - 158) / 10 if 158 < x < 168
                                                            else (255 * (252 - x) / 10 if 242 < x < 252 else 0))))
    keep = v.point(lut(lambda x: (x - 90) / 110 * 255))      # dark -> grey, bright -> red
    vivid = s.point(lut(lambda x: (x - 70) / 80 * 255))      # pale lavender -> grey, vivid purple -> red
    s2 = ImageChops.multiply(ImageChops.multiply(s, keep), vivid)
    red = Image.merge("HSV", (Image.new("L", h.size, 0), s2, v)).convert("RGB")
    out = Image.composite(red, rgba.convert("RGB"), mask)
    if path.lower().endswith(".jpg"):
        out.save(path, quality=92)
    else:
        out.putalpha(rgba.split()[3])
        out.save(path, optimize=True)


# ---------------------------------------------------------------- carbon fibre backgrounds
def fibre_tile(cell=7):
    """2x2 twill: tows alternate horizontal / vertical along diagonals; each tow is shaded like a cylinder."""
    n = 4
    tile = Image.new("L", (cell * n, cell * n))
    px = tile.load()
    for j in range(n):
        for i in range(n):
            horizontal = (i - j) % 4 < 2
            for y in range(cell):
                for x in range(cell):
                    u = (y if horizontal else x) / (cell - 1)              # across the tow
                    w = (x if horizontal else y) / (cell - 1)              # along the tow
                    shade = 1 - (2 * u - 1) ** 2                          # round tow
                    edge = 0.75 + 0.25 * (1 - abs(2 * w - 1) ** 6)        # darker where tows cross
                    px[i * cell + x, j * cell + y] = round((12 + 16 * shade) * edge)
    return tile


def background(name, center=(0.5, 0.42), red_glow=0.10):
    W, H = 1920, 1080
    tile = fibre_tile()
    fib = Image.new("L", (W, H))
    for y in range(0, H, tile.height):
        for x in range(0, W, tile.width):
            fib.paste(tile, (x, y))
    fib = fib.filter(ImageFilter.GaussianBlur(0.4))
    # soft light from the top centre, dark edges
    light = Image.new("L", (W, H), 0)
    ImageDraw.Draw(light).ellipse((W * (center[0] - 0.55), H * (center[1] - 0.75),
                                   W * (center[0] + 0.55), H * (center[1] + 0.75)), fill=255)
    light = light.filter(ImageFilter.GaussianBlur(260))
    lit = Image.merge("RGB", [fib] * 3)
    bright = lit.point(lambda x: min(255, int(x * 1.35)))
    img = Image.composite(bright, lit.point(lambda x: int(x * 0.5)), light)
    # deep red glow along the bottom, as the accent
    glow = Image.new("RGB", (W, H), (0, 0, 0))
    g = round(110 * red_glow * 2)          # neutral: the accent colour is chosen in UltraStar
    ImageDraw.Draw(glow).ellipse((-W * 0.2, H * 0.78, W * 1.2, H * 1.5), fill=(g, g, g))
    img = ImageChops.add(img, glow.filter(ImageFilter.GaussianBlur(180)))
    img.save(os.path.join(DST, name), quality=86, optimize=True)


# ---------------------------------------------------------------- logo
def logo():
    src = Image.open(os.path.join(SRC, "[neon]logo.png")).convert("RGBA")
    a = src.split()[3]
    W, H = src.size
    split = 147                                  # "UltraStar" above, "KARAOKÉ" below (see the alpha rows)
    silver = make_icons.gradient((W, split), (250, 250, 250, 255), (150, 150, 154, 255))
    red = Image.new("RGBA", (W, H - split), (200, 26, 26, 255))
    fill = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fill.paste(silver, (0, 0))
    fill.paste(red, (0, split))
    fill.putalpha(a)
    fill.save(os.path.join(DST, "[neon]logo.png"), optimize=True)


def cover():
    tile = Image.new("RGBA", (400, 400))
    t = fibre_tile(6)
    for y in range(0, 400, t.height):
        for x in range(0, 400, t.width):
            tile.paste(Image.merge("RGBA", [t, t, t, Image.new("L", t.size, 255)]), (x, y))
    make_icons.OUT = DST
    make_icons.cover(glow_rgba=(190, 20, 20, 150), base=tile)


if __name__ == "__main__":
    shutil.rmtree(DST, ignore_errors=True)
    shutil.copytree(SRC, DST, ignore=shutil.ignore_patterns("Nuit.ini"))
    theme_ini()
    skin_ini()
    n = 0
    for f in sorted(os.listdir(DST)):
        if f.lower().endswith((".png", ".jpg")) and f not in REDRAWN and not KEEP.match(f):
            recolor(os.path.join(DST, f))
            n += 1
    background("[bg-main]neon.jpg")
    background("[bg-load]neon.jpg", center=(0.5, 0.5), red_glow=0.14)
    logo()
    cover()
    print(f"Carbon: {n} textures recoloured, backgrounds / logo / cover redrawn -> {DST}")
