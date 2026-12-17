"""Builds the Noel theme from the Neon theme (Pillow + ffmpeg; run from the repository root):

    python3 tools/make_noel.py [--still out.png]

Christmas look: pine-green night, small fir trees and a chalet, soft falling snow, red accent. The
menu background is a seamless looping video (UltraStar plays a .mp4 background by itself). Same
layout as Neon: rerun after any change to Neon.
"""
import math
import os
import random
import re
import shutil
import subprocess
import sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THEMES = os.path.join(ROOT, "theme/themes")
SRC, DST = os.path.join(THEMES, "Neon"), os.path.join(THEMES, "Noel")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import make_icons  # noqa: E402

W, H, FPS, SECONDS = 1920, 1080, 30, 12
N = FPS * SECONDS                       # period of the snow and the lights
LOOPS = 8                               # the video is 8 periods long (96 s): Santa crosses once
SANTA_AT, SANTA_FOR = 35, 17            # seconds: when the sleigh enters the sky, how long it takes
COLORS = {
    "NeonAccent": (190, 32, 38), "NeonDim": (26, 58, 40), "NeonText": (246, 243, 234),
    "NeonRow": (148, 22, 28), "NeonDim2": (18, 42, 29), "NeonAccent2": (122, 18, 24), "NeonPanel": (22, 48, 34),
}
LINES = {
    "Int = 0.85": "Int = 0.72", "DColor = ColorDark": "DColor = DarkGreen", "DInt = 0.25": "DInt = 0.40",
    "DInt = 0.18": "DInt = 0.30", "SBGInt = 0.55": "SBGInt = 0.50",
    "SBGDColor = ColorDark": "SBGDColor = DarkGreen", "SBGDInt = 0.18": "SBGDInt = 0.30",
}
KEEP = re.compile(r"^\[(score\]rating_[1-7]|color\]|editsub\])")
REDRAWN = {"[bg-main]neon.jpg", "[bg-load]neon.jpg", "[neon]logo.png", "[main]songCover.png"}


def ini():
    t = open(os.path.join(THEMES, "Neon.ini"), encoding="utf-8").read()
    t = t.replace("Name = Neon", "Name = Noel", 1).replace("DefaultSkin = Nuit", "DefaultSkin = Sapin", 1)
    for a, b in LINES.items():
        t, n = re.subn(rf"^{re.escape(a)}$", b, t, flags=re.M)
        assert n, a
    for name, rgb in COLORS.items():
        t, n = re.subn(rf"^{name} = .*$", f"{name} = {rgb[0]} {rgb[1]} {rgb[2]}", t, count=1, flags=re.M)
        assert n == 1, name
    open(os.path.join(THEMES, "Noel.ini"), "w", encoding="utf-8").write(t)
    s = open(os.path.join(SRC, "Nuit.ini"), encoding="utf-8").read()
    for a, b in (("Theme=Neon", "Theme=Noel"), ("Name=Nuit", "Name=Sapin"), ("Color=Violet", "Color=Red")):
        assert s.count(a) == 1, a
        s = s.replace(a, b)
    s = s.replace("[bg-main]neon.jpg", "[bg-main]noel.mp4")
    open(os.path.join(DST, "Sapin.ini"), "w", encoding="utf-8").write(s)


def lut(fn):
    return [max(0, min(255, round(fn(i)))) for i in range(256)]


def recolor(path):
    """Neon's purples: dark -> pine green, bright and vivid -> Christmas red."""
    im = Image.open(path)
    rgba = im.convert("RGBA")
    h, s, v = rgba.convert("RGB").convert("HSV").split()
    mask = h.point(lut(lambda x: 255 if 168 <= x <= 242 else (255 * (x - 158) / 10 if 158 < x < 168
                                                            else (255 * (252 - x) / 10 if 242 < x < 252 else 0))))
    red = Image.merge("HSV", (Image.new("L", h.size, 253), s, v)).convert("RGB")
    green = Image.merge("HSV", (Image.new("L", h.size, 100), s.point(lut(lambda x: x * 0.8)), v)).convert("RGB")
    bright = v.point(lut(lambda x: (x - 110) / 90 * 255))
    out = Image.composite(Image.composite(red, green, bright), rgba.convert("RGB"), mask)
    if path.lower().endswith(".jpg"):
        out.save(path, quality=92)
    else:
        out.putalpha(rgba.split()[3])
        out.save(path, optimize=True)


S = 3                                   # the scenery is drawn 3x larger, then reduced to pixels of PX
PX = 3
HOUSE_X = 1762


def drift(x, first=0):
    """Top of the snow on the ground: low in the middle, banked up in the corners."""
    x += first
    edge = (2 * x / W - 1) ** 4
    return 976 - 42 * edge - 9 * math.sin(x / 137) - 6 * math.sin(x / 53 + 1.3)


def mix(rgb, fade, back=(9, 26, 19)):
    return tuple(round(a * fade + b * (1 - fade)) for a, b in zip(rgb, back))


def fir(d, cx, base, h, fade):
    """A small dense fir: six overlapping tiers, a little snow on each."""
    def poly(pts, rgb):
        d.polygon([((cx + x) * S, (base + y) * S) for x, y in pts], fill=mix(rgb, fade) + (255,))
    w = h * 0.72
    poly([(-h * .04, -h * .12), (h * .04, -h * .12), (h * .04, 4), (-h * .04, 4)], (78, 52, 34))
    for k in range(6):
        top = -h + k * h * .125
        bot = top + h * (.30 + k * .014)
        half = w * (.20 + k * .062)
        poly([(0, top), (-half, bot), (0, bot - h * .02)], (32, 92, 56))
        poly([(0, top), (half, bot), (0, bot - h * .02)], (20, 64, 40))
        poly([(0, top), (-half * .5, top + (bot - top) * .5), (-half * .22, top + (bot - top) * .38),
              (0, top + (bot - top) * .44), (half * .26, top + (bot - top) * .35)], (216, 228, 228))


def chalet(d, cx, base):
    """A small wooden mountain chalet, roof under snow, warm window."""
    def poly(pts, rgb):
        d.polygon([((cx + x) * S, (base + y) * S) for x, y in pts], fill=rgb + (255,))
    def box(x0, y0, x1, y1, rgb):
        poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], rgb)
    box(20, -84, 31, -48, (58, 50, 48))                                   # chimney
    box(18, -88, 33, -82, (196, 208, 210))
    poly([(-44, 6), (-44, -38), (0, -70), (44, -38), (44, 6)], (74, 47, 29))
    for y in range(-58, 6, 7):                                            # logs
        x = 44 if y > -38 else (y + 70) * 44 / 32
        box(-x, y, x, y + 1.3, (48, 30, 19))
    poly([(-60, -25), (0, -76), (60, -25), (60, -31), (0, -84), (-60, -31)], (42, 29, 22))
    poly([(-62, -30), (0, -90), (62, -30), (58, -28), (0, -77), (-58, -28)], (206, 219, 221))
    box(10, -18, 27, 6, (38, 24, 16))                                     # door
    box(-29, -24, -5, -4, (38, 24, 16))                                   # window frame
    box(-27, -22, -7, -6, (246, 190, 104))
    box(-17.7, -22, -16.3, -6, (70, 44, 24))
    box(-27, -14.7, -7, -13.3, (70, 44, 24))
    box(-31, -5, -3, -2, (206, 219, 221))
    box(-5, -52, 5, -42, (232, 170, 88))                                  # attic window


def bank(layer, first, lift, top, body):
    d = ImageDraw.Draw(layer)
    pts = [(x * S, (drift(x, first) + lift) * S) for x in range(-10, W + 14, 4)]
    d.polygon(pts + [((W + 14) * S, H * S), (-10 * S, H * S)], fill=body + (255,))
    d.line(pts, fill=top + (255,), width=3 * S, joint="curve")


def scene():
    col = Image.new("RGB", (1, H))
    for y in range(H):
        k = y / H
        col.putpixel((0, y), (round(6 + 8 * k), round(14 + 26 * k), round(14 + 14 * k)))
    img = col.resize((W, H))
    for box, rgb, blur in (((1150, -500, 2350, 520), (62, 10, 14), 230), ((-500, -300, 800, 700), (6, 38, 24), 240)):
        g = Image.new("RGB", (W, H))
        ImageDraw.Draw(g).ellipse(box, fill=rgb)
        img = ImageChops.add(img, g.filter(ImageFilter.GaussianBlur(blur)))
    d = ImageDraw.Draw(img)
    rng = random.Random(25)
    for _ in range(70):
        x, y, a = rng.randrange(0, W, 3), rng.randrange(0, 560, 3), rng.randint(50, 120)
        d.ellipse((x, y, x + 2, y + 2), fill=(a, a, round(a * 0.9)))
    layer = Image.new("RGBA", (W * S, H * S))
    bank(layer, 310, -14, (104, 126, 126), (54, 74, 74))
    ld = ImageDraw.Draw(layer)
    for cx, h, fade in ((168, 50, .28), (132, 66, .40), (1606, 46, .26), (1646, 64, .38), (58, 88, .54),
                        (1876, 96, .54), (12, 108, .68), (98, 76, .78), (34, 62, .88), (1686, 86, .62),
                        (1656, 52, .80), (1842, 114, .74), (1912, 90, .84), (1872, 60, .90),
                        (1306, 40, .24), (1332, 30, .20), (654, 36, .22), (628, 28, .18)):
        fir(ld, cx, drift(cx) + 8, h, fade)
    chalet(ld, HOUSE_X, drift(HOUSE_X))
    near = Image.new("RGBA", layer.size)
    bank(near, 0, 0, (196, 210, 213), (118, 141, 146))
    layer.alpha_composite(near)
    layer = layer.resize((W // PX, H // PX), Image.BOX)
    alpha = layer.getchannel("A").point(lambda v: 255 if v >= 110 else 0)   # crisp pixel edges
    layer.putalpha(alpha)
    layer = layer.resize((W, H), Image.NEAREST)
    img.paste(layer, (0, 0), layer)
    # warm light of the windows, on the air and on the snow
    glow = Image.new("RGB", (W, H))
    gd = ImageDraw.Draw(glow)
    b = drift(HOUSE_X)
    gd.ellipse((HOUSE_X - 75, b - 70, HOUSE_X + 40, b + 30), fill=(46, 28, 6))
    img = ImageChops.add(img, glow.filter(ImageFilter.GaussianBlur(28)))
    return img


def smoke(f, t):
    """Very light smoke from the chimney: puffs that rise, drift and fade, seamless over a period."""
    b = drift(HOUSE_X)
    x0, y0 = HOUSE_X + 25, b - 92
    box = (x0 - 50, int(y0) - 170, x0 + 110, int(y0) + 20)
    m = Image.new("L", (box[2] - box[0], box[3] - box[1]))
    d = ImageDraw.Draw(m)
    n = 9
    for k in range(n):
        u = (3 * t + k / n) % 1
        x = x0 - box[0] + 46 * u * u + 7 * math.sin(5 * u + k)
        y = y0 - box[1] - 145 * u
        r = 4 + 17 * u
        a = round(42 * math.sin(math.pi * min(1, u * 1.15)) * (1 - u))
        if a > 0:
            d.ellipse((x - r, y - r, x + r, y + r), fill=a)
    m = m.filter(ImageFilter.GaussianBlur(7))
    f.paste(Image.new("RGB", m.size, (205, 212, 214)), box[:2], m)


REINDEER = (
    "......a.a.",
    "......aaa.",
    ".......bbn",
    ".bbbbbbbb.",
    "bbbbbbbbb.",
    ".bbbbbbb..",
    ".b.b..b.b.",
    "b..b..b..b",
)
SLEIGH = (
    "......ww......",
    ".....rrrw.....",
    "..ss.sss......",
    ".ssss.ww......",
    "rssssrrrr...r.",
    "rrsssrrrrr.rr.",
    "rrrrrrrrrrrrr.",
    ".rrrrrrrrrrr..",
    "..g......g....",
    ".gggggggggggg.",
)
INK = {"a": (196, 164, 116), "b": (150, 104, 66), "n": (255, 60, 50), "w": (240, 238, 228),
       "r": (200, 40, 42), "s": (112, 82, 50), "g": (240, 196, 96)}


def santa_sprite(px=4):
    im = Image.new("RGBA", (112 * px, 26 * px))
    d = ImageDraw.Draw(im)
    def put(art, ox, oy, nose):
        for j, row in enumerate(art):
            for i, ch in enumerate(row):
                if ch == "." :
                    continue
                rgb = INK["b" if ch == "n" and not nose else ch]
                d.rectangle(((ox + i) * px, (oy + j) * px, (ox + i + 1) * px - 1, (oy + j + 1) * px - 1), fill=rgb + (215,))
    d.line((24 * px, 17 * px, 104 * px, 7 * px), fill=(240, 196, 96, 120), width=2)   # reins
    put(SLEIGH, 14, 13, False)
    for k in range(4):
        put(REINDEER, 42 + k * 17, 10 - k * 3 + (k % 2), k == 3)
    return im


def santa(f, sprite, sec):
    u = (sec - SANTA_AT) / SANTA_FOR
    if not 0 <= u <= 1.25:
        return
    def at(v):
        return (-sprite.width + (W + 2 * sprite.width) * v, 250 - 190 * v + 26 * math.sin(v * 9))
    trail = ImageDraw.Draw(f, "RGBA")
    for k in range(70):                                    # golden dust, fading behind the sleigh
        v = u - k * 0.0034
        if not 0 <= v <= 1:
            continue
        x, y = at(v)
        x += 60; y += 80 + k * 0.5 + 16 * math.sin(k * 2.3)
        a = int(170 * (1 - k / 70) * (0.6 + 0.4 * math.sin(k + sec * 7)))
        trail.rectangle((x, y, x + 3, y + 3), fill=(250, 214, 130, a))
    if u <= 1:
        x, y = at(u)
        f.paste(sprite, (int(x), int(y)), sprite)


def flake(r, alpha):
    s = int(r * 6) + 2
    m = Image.new("L", (s, s))
    ImageDraw.Draw(m).ellipse((s / 2 - r, s / 2 - r, s / 2 + r, s / 2 + r), fill=alpha)
    return m.filter(ImageFilter.GaussianBlur(r * 0.55))


def frames(img, start=0, count=N * LOOPS):
    sprite = santa_sprite()
    rng = random.Random(12)
    span = H + 60
    flakes = []
    for amount, radius, alpha, turns in ((150, 1.6, 85, 1), (80, 2.6, 120, 1), (28, 4.2, 135, 2)):
        for _ in range(amount):
            flakes.append((flake(radius * rng.uniform(.8, 1.2), alpha), rng.uniform(0, W), rng.uniform(0, span),
                           turns, rng.uniform(8, 30), rng.randint(1, 2), rng.uniform(0, 6.283)))
    white = {}
    for n in range(start, start + count):
        t = (n % N) / N
        f = img.copy()
        santa(f, sprite, n / FPS)
        smoke(f, t)
        for m, x0, y0, turns, sway, sf, ph in flakes:
            y = (y0 + turns * span * t) % span - 30
            x = (x0 + sway * math.sin(6.283 * sf * t + ph)) % W
            w = white.setdefault(m.size, Image.new("RGB", m.size, (236, 242, 246)))
            f.paste(w, (int(x), int(y)), m)
        yield f


def logo():
    src = Image.open(os.path.join(SRC, "[neon]logo.png")).convert("RGBA")
    w, h = src.size
    split = 147
    fill = Image.new("RGBA", (w, h))
    fill.paste(make_icons.gradient((w, split), (255, 253, 246, 255), (226, 190, 120, 255)), (0, 0))
    fill.paste(Image.new("RGBA", (w, h - split), (226, 52, 56, 255)), (0, split))
    fill.putalpha(src.split()[3])
    fill.save(os.path.join(DST, "[neon]logo.png"), optimize=True)


if __name__ == "__main__":
    img = scene()
    if "--still" in sys.argv:
        next(frames(img, start=(SANTA_AT + 8) * FPS)).save(sys.argv[sys.argv.index("--still") + 1])
        sys.exit()
    shutil.rmtree(DST, ignore_errors=True)
    shutil.copytree(SRC, DST, ignore=shutil.ignore_patterns("Nuit.ini", "[[]bg-main]neon.jpg"))
    ini()
    for f in sorted(os.listdir(DST)):
        if f.lower().endswith((".png", ".jpg")) and f not in REDRAWN and not KEEP.match(f):
            recolor(os.path.join(DST, f))
    img.save(os.path.join(DST, "[bg-load]neon.jpg"), quality=88)
    logo()
    base = img.crop((1520, 640, 1920, 1040)).convert("RGBA")
    make_icons.OUT = DST
    make_icons.cover(glow_rgba=(200, 40, 44, 150), base=base)
    enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "24",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", os.path.join(DST, "[bg-main]noel.mp4")], stdin=subprocess.PIPE)
    for f in frames(img):
        enc.stdin.write(f.tobytes())
    enc.stdin.close()
    assert enc.wait() == 0
    print(f"Noel -> {DST}")
