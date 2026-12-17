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

W, H, FPS, SECONDS = 1920, 1080, 30, 40 / 3
N = round(FPS * SECONDS)                # period of the snow and the smoke
LOOPS = 3                               # the video is 40 s: 5 s, the climber, 3 s, Santa, and again
SANTA_AT, SANTA_FOR = 23, 16            # seconds: 3 s after the climber is gone; the video ends as he leaves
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
    # MainBG is shared with other screens (player names, statistics, about...): the main menu gets
    # its own entry, for the video with the scenery and the climber
    assert "[MainBackground]" not in t
    t = t.rstrip() + "\n\n[MainBackground]\nTex = NoelMenuBG\n"
    # the title with a dotless last i: the strawberry of the video is its dot
    assert "[MainText1]" not in t
    t += "\n[MainText1]\nX = 95\nY = 186\nColor = White\nFont = 0\nStyle = 0\nSize = 54\nAlign = 0\nText = Menu princ\u0131pal\n"
    open(os.path.join(THEMES, "Noel.ini"), "w", encoding="utf-8").write(t)
    s = open(os.path.join(SRC, "Nuit.ini"), encoding="utf-8").read()
    for a, b in (("Theme=Neon", "Theme=Noel"), ("Name=Nuit", "Name=Sapin"), ("Color=Violet", "Color=Red")):
        assert s.count(a) == 1, a
        s = s.replace(a, b)
    s, n = re.subn(r"^(MainBG\s*=\s*).*$", r"\g<1>[bg-main]noel.mp4\nNoelMenuBG     = [bg-main]noel-menu.mp4", s, flags=re.M)
    assert n == 1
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
SNOW_PX = 2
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


def scene(landscape=True):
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
    if not landscape:
        return img
    def pixels(draw, px):
        layer = Image.new("RGBA", (W * S, H * S))
        draw(layer)
        layer = layer.resize((W // px, H // px), Image.BOX)
        layer.putalpha(layer.getchannel("A").point(lambda v: 255 if v >= 110 else 0))   # crisp pixel edges
        layer = layer.resize((W, H), Image.NEAREST)
        img.paste(layer, (0, 0), layer)
    def woods(layer):
        ld = ImageDraw.Draw(layer)
        for cx, h, fade in ((168, 50, .28), (132, 66, .40), (1606, 46, .26), (1646, 64, .38), (58, 88, .54),
                            (1876, 96, .54), (12, 108, .68), (98, 76, .78), (34, 62, .88), (1686, 86, .62),
                            (1656, 52, .80), (1842, 114, .74), (1912, 90, .84), (1872, 60, .90),
                            (1306, 40, .24), (1332, 30, .20), (654, 36, .22), (628, 28, .18)):
            fir(ld, cx, drift(cx) + 8, h, fade)
        chalet(ld, HOUSE_X, drift(HOUSE_X))
    pixels(lambda l: bank(l, 310, -14, (104, 126, 126), (54, 74, 74)), SNOW_PX)
    pixels(woods, PX)
    pixels(lambda l: bank(l, 0, 0, (196, 210, 213), (118, 141, 146)), SNOW_PX)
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
# legs of the gallop: stretched, passing, gathered, passing
GALLOP = ((".b.b..b.b.", "b..b..b..b"), (".b.b..b.b.", ".b.b..b.b."),
          ("..bb..bb..", "...bb.bb.."), (".b.b..b.b.", ".b.b..b.b."))
INK = {"a": (196, 164, 116), "b": (150, 104, 66), "n": (255, 60, 50), "w": (240, 238, 228),
       "r": (200, 40, 42), "s": (112, 82, 50), "g": (240, 196, 96)}


def santa_sprite(step=0, px=4):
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
        ph = (step + k) % 4
        put(REINDEER[:6] + GALLOP[ph], 42 + k * 17, 10 - k * 3 + (1 if ph == 2 else 0), k == 3)
    return im


def santa(f, sprites, sec):
    sprite = sprites[int(sec * 7) % 4]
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


# ---------------------------------------------------------------- the climber (main menu only)
# A little mountaineer leaves the chalet, wall-jumps up the right edge of the screen, lands on the
# "Outils" button, hops to "Jukebox", then onto "Menu principal", jumps and dashes to the top of the U of the logo, and cheers. Positions are
# those of the main menu at 1920x1080 (feet of the sprite).
CLIMB_AT = (5.0,)                       # seconds into the video: one pass per loop
BODY = {
  "run1": ("....ww....", "...GGGG...", "..GGGGGG..", "..wwwwww..", "...ffef...", "...ffff...", "..SSSSS...",
           ".pBBBBB...", ".pBBBBBf..", ".pBBBBB...", "..BBBBB...", "..nn.nn...", ".nn...nn..", ".kk....kk."),
  "run2": ("....ww....", "...GGGG...", "..GGGGGG..", "..wwwwww..", "...ffef...", "...ffff...", "..SSSSS...",
           ".pBBBBB...", ".pBBBBf...", ".pBBBBB...", "..BBBBB...", "...nnn....", "...nnn....", "...kkk...."),
  "jump": ("....ww....", "...GGGG...", "..GGGGGG..", "..wwwwww..", "...ffef.f.", "...ffff.B.", "..SSSSSB..",
           ".pBBBBB...", ".pBBBBB...", ".pBBBBB...", "..BBBBB...", "..nn.nnk..", ".nn.......", ".kk......."),
  "cling": ("....ww....", "...GGGG.f.", "..GGGGGGB.", "..wwwwwwB.", "...ffef.B.", "...ffffB..", "..SSSSSB..",
           ".pBBBBB...", ".pBBBBB...", ".pBBBBB...", "..BBBBBnk.", "..nnnnn...", "..nn......", "..kk......"),
  "crouch": ("..........", "..........", "....ww....", "...GGGG...", "..GGGGGG..", "..wwwwww..", "...ffef...",
           "...ffff...", "..SSSSS...", ".pBBBBB...", ".pBBBBBf..", "..BBBBB...", ".nnn.nnn..", ".kk...kk.."),
  "cheer1": ("...f...ww...f...", "...B..GGGG..B...", "...BGGGGGGGGB...", "....BwwwwwwB....", "....BfeffefB....",
           ".....ffffff.....", ".....SSSSSS.....", ".....BBBBBB.....", ".....BBBBBB.....", ".....BBBBBB.....",
           ".....BBBBBB.....", "....nn....nn....", "..nn........nn..", "kk............kk"),
  "cheer2": (".......ww.......", "...f..GGGG..f...", "...B.GGGGGG.B...", "...BBwwwwwwBB...", "....BfeffefB....",
           ".....ffffff.....", ".....SSSSSS.....", ".....BBBBBB.....", ".....BBBBBB.....", ".....BBBBBB.....",
           ".....BBBBBB.....", "....nn....nn....", "..nn........nn..", "kk............kk"),
}
CLOTH = {"w": (244, 242, 236), "G": (52, 150, 84), "f": (240, 196, 164), "e": (40, 30, 30),
         "B": (58, 76, 148), "p": (140, 96, 52), "n": (42, 46, 66), "k": (96, 62, 38)}
SCARF, SCARF_DASHED = (250, 190, 50), (110, 214, 240)
CELL = 4


def climber_sprite(name, scarf, left, ghost=None, scale=1):
    art = BODY[name]
    im = Image.new("RGBA", (len(art[0]) * CELL, 14 * CELL))
    d = ImageDraw.Draw(im)
    for j, row in enumerate(art):
        for i, ch in enumerate(row):
            if ch == ".":
                continue
            rgb = ghost or (scarf if ch == "S" else CLOTH[ch])
            d.rectangle((i * CELL, j * CELL, (i + 1) * CELL - 1, (j + 1) * CELL - 1), fill=rgb + (255,))
    if scale != 1:
        im = im.resize((round(im.width * scale), round(im.height * scale)), Image.NEAREST)
    return im.transpose(Image.FLIP_LEFT_RIGHT) if left else im


def _track():
    door = (1780, drift(HOUSE_X) + 4)
    wall = 1900
    k = []                                   # (duration, pose, from, to, arc height, facing left)
    foot = (1842, drift(1842) - 2)
    face = 1722                              # against the right side of the "Outils" button
    k.append((0.75, "run", door, foot, 0, False))                        # grows while he runs
    k.append((0.18, "crouch", foot, foot, 0, False))
    k.append((0.45, "jump", foot, (wall, 800), 70, False))               # onto the edge of the screen
    k.append((0.35, "cling", (wall, 800), (wall, 818), 0, False))
    k.append((0.60, "jump", (wall, 818), (face, 560), 120, True))        # off the wall, onto the side of Outils
    k.append((0.35, "cling", (face, 560), (face, 576), 0, True))
    k.append((0.55, "jump", (face, 576), (wall, 390), 70, False))        # back to the edge, higher
    k.append((0.35, "cling", (wall, 390), (wall, 406), 0, False))
    k.append((0.30, "dash", (wall, 406), (1690, 430), 0, True))          # dash left, above Outils
    k.append((0.25, "jump", (1690, 430), (1650, 486), 22, True))
    k.append((0.30, "crouch", (1650, 486), (1650, 486), 0, True))
    k.append((0.55, "run", (1650, 486), (1400, 486), 0, True))
    k.append((0.55, "jump", (1400, 486), (1225, 486), 105, True))       # Outils -> Jukebox
    k.append((0.25, "crouch", (1225, 486), (1225, 486), 0, True))
    k.append((0.40, "run", (1225, 486), (1040, 486), 0, True))
    k.append((0.75, "jump", (1040, 486), (776, 354), 175, True))        # Jukebox -> "Menu principal"
    k.append((0.30, "crouch", (776, 354), (776, 354), 0, True))
    k.append((0.65, "run", (776, 354), (540, 356), 0, True))
    k.append((0.30, "crouch", (540, 356), (540, 356), 0, False))
    k.append((0.50, "jump", (540, 356), (585, 205), 45, False))
    k.append((0.16, "jump", (585, 205), (589, 199), 0, False))          # the beat before the dash
    k.append((0.32, "dash", (589, 199), (860, 45), 0, False))
    k.append((0.50, "jump", (860, 45), (746, 100), 45, True))
    k.append((0.30, "crouch", (746, 100), (746, 100), 0, True))
    k.append((4.20, "cheer", (746, 100), (746, 100), 0, False))
    k.append((0.30, "crouch", (746, 100), (746, 100), 0, True))
    k.append((0.60, "dash", (746, 100), (520, -140), 0, True))
    return k


def _where(sec):
    past = [at for at in CLIMB_AT if at <= sec]
    if not past:
        return None
    t = sec - past[-1]
    dashed = False
    for dur, pose, a, b, arc, left in _track():
        if t < dur:
            u = t / dur
            e = 1 - (1 - u) ** 3 if pose == "dash" else u
            x = a[0] + (b[0] - a[0]) * e
            y = a[1] + (b[1] - a[1]) * e - 4 * arc * u * (1 - u)
            if arc == 0 and pose == "jump" and a[0] == b[0]:           # kick off the wall and come back
                x -= 150 * math.sin(math.pi * u)
                left = u < .5
            return pose, x, y, left, dashed or pose == "dash", u
        t -= dur
        dashed = dashed or pose == "dash"
    return None


# a strawberry waits on the last "i" of "principal": he picks it up, it follows him to the logo
BERRY_AT = (672, 352)
DOT_AT = (672, 357)                      # the dot of the i, drawn here once the strawberry is gone
BERRY = ("...l.l...", "..lllll..", ".rrrlrrr.", "rryrrryrr", "rrrrrrrrr", "ryrrryrrd",
         ".rrrrrrd.", ".rryrrdd.", "..rrrdd..", "...rdd...", "....d....")
BERRY_INK = {"l": (70, 168, 84), "r": (226, 48, 60), "d": (160, 28, 48), "y": (255, 226, 140)}


def _berry_times():
    """For each pass: when he touches the strawberry, and when he starts cheering."""
    out = []
    for at in CLIMB_AT:
        touch = cheer = None
        for k in range(int(25 * 60)):
            p = _where(at + k / 60)
            if not p:
                break
            if touch is None and p[0] == "run" and p[2] < 400 and p[1] <= BERRY_AT[0] + 26:
                touch = at + k / 60
            if touch and p[0] == "cheer":
                cheer = at + k / 60
                break
        assert touch and cheer, at
        out.append((touch, cheer))
    return out


BERRY_TIMES = _berry_times()


def berry(f, sec):
    def draw(cx, cy, alpha=1.0):
        im = Image.new("RGBA", (9 * 2, 11 * 2))
        bd = ImageDraw.Draw(im)
        for j, row in enumerate(BERRY):
            for i, ch in enumerate(row):
                if ch != ".":
                    bd.rectangle((i * 2, j * 2, i * 2 + 1, j * 2 + 1), fill=BERRY_INK[ch] + (int(255 * alpha),))
        f.paste(im, (int(cx) - 9, int(cy) - 11), im)
    def dot(alpha):
        m = Image.new("L", (52, 52))
        ImageDraw.Draw(m).ellipse((6, 6, 46, 46), fill=int(255 * alpha))
        m = m.resize((13, 13), Image.LANCZOS)
        f.paste(Image.new("RGB", m.size, (255, 255, 255)), (DOT_AT[0] - 6, DOT_AT[1] - 6), m)
    d = ImageDraw.Draw(f, "RGBA")
    period = N * LOOPS / FPS
    alpha = 1.0
    for touch, cheer in BERRY_TIMES:
        if touch <= sec < cheer:                                  # following him, a little behind
            dot(1)
            p = _where(sec - 0.22) or _where(sec)
            draw(p[1] + (30 if p[3] else -30), p[2] - 66 + 4 * math.sin(sec * 7))
            return
        gone = (sec - cheer) % period                             # it grows back 8 s later
        if 0 < gone < 1.1:                                        # collected: a ring of sparkles
            u = gone / 1.1
            for k in range(10):
                r = 14 + 95 * (1 - (1 - u) ** 2)
                a = k * math.pi / 5 + u
                px_, py_ = 746 + math.cos(a) * r, 60 + math.sin(a) * r * 0.75
                col = (255, 120, 130) if k % 2 else (255, 230, 140)
                d.rectangle((px_, py_, px_ + 6, py_ + 6), fill=col + (int(240 * (1 - u)),))
        if 0 < gone < 8:
            dot(1)
            return
        if 8 <= gone < 9:
            alpha = gone - 8
            dot(1 - alpha)
    draw(BERRY_AT[0], BERRY_AT[1] + 2 * math.sin(sec * math.pi), alpha)


def climber(f, sec):
    now = _where(sec)
    door_t = min((sec - at for at in CLIMB_AT), key=abs)
    if -0.35 < door_t < 0.9:                                           # the door opens on the warm light
        b = drift(HOUSE_X)
        g = Image.new("RGB", (12, 17), (255, 205, 120))
        a = int(230 * min(1, (door_t + .35) / .3, (0.9 - door_t) / .3))
        f.paste(g, (HOUSE_X + 13, int(b) - 17), Image.new("L", g.size, a))
    if not now:
        return
    pose, x, y, left, dashed, u = now
    name = {"run": "run1" if int(sec * 9) % 2 else "run2", "cheer": "cheer1" if int(sec * 3) % 2 else "cheer2",
            "dash": "jump"}.get(pose, pose)
    scarf = SCARF_DASHED if dashed else SCARF
    grow = min(1, (sec - max(at for at in CLIMB_AT if at <= sec)) / 0.75)
    sc = 0.34 + 0.66 * grow * grow * (3 - 2 * grow)
    d = ImageDraw.Draw(f, "RGBA")
    if pose == "dash":
        for k, al in ((3, 55), (2, 95), (1, 150)):
            p = _where(sec - k * 0.045)
            if p and p[0] == "dash":
                gh = climber_sprite(name, scarf, left, ghost=SCARF_DASHED)
                gh.putalpha(gh.getchannel("A").point(lambda v, al=al: v * al // 255))
                f.paste(gh, (int(p[1]) - 20, int(p[2]) - 56), gh)
    # scarf tail, trailing behind the movement
    past = [_where(sec - k * 0.045) for k in range(1, 7)]
    back = 1 if left else -1
    for k, p in enumerate(past):
        if not p:
            break
        sx = x + (p[1] - x) * 0.55 - back * -1 * (6 + k * 6) * sc
        sy = y - 28 * sc + (p[2] - y) * 0.55 + 4 * sc * math.sin(sec * 9 - k)
        sx, sy = sx // CELL * CELL, sy // CELL * CELL
        d.rectangle((sx, sy, sx + max(2, 2 * CELL * sc) - 1, sy + max(1, CELL * sc) - 1), fill=scarf + (240 - k * 34,))
    if pose == "crouch" and u < .6:                                    # a puff of snow
        for s_ in (-1, 1):
            r = 6 + 34 * u
            d.ellipse((x + s_ * r - 7, y - 8, x + s_ * r + 7, y + 2), fill=(230, 238, 240, int(120 * (1 - u / .6))))
    if pose == "cheer":
        for k in range(7):
            ph = (sec * .9 + k / 7) % 1
            ang = k * 0.9 - 3.6
            px_ = x + math.cos(ang) * (40 + 55 * ph)
            py_ = y - 42 + math.sin(ang) * (30 + 40 * ph)
            d.rectangle((px_, py_, px_ + CELL, py_ + CELL), fill=(250, 220, 130, int(230 * (1 - ph))))
    spr = climber_sprite(name, scarf, left, scale=sc)
    f.paste(spr, (int(x) - spr.width // 2, int(y) - spr.height), spr)


def flake(r, alpha):
    s = int(r * 6) + 2
    m = Image.new("L", (s, s))
    ImageDraw.Draw(m).ellipse((s / 2 - r, s / 2 - r, s / 2 + r, s / 2 + r), fill=alpha)
    return m.filter(ImageFilter.GaussianBlur(r * 0.55))


def frames(img, start=0, count=N * LOOPS, menu=True, period=N):
    sprites = [santa_sprite(i) for i in range(4)]
    rng = random.Random(12)
    span = H + 60
    flakes = []
    for amount, radius, alpha, turns in ((150, 1.6, 85, 1), (80, 2.6, 120, 1), (28, 4.2, 135, 2)):
        for _ in range(amount):
            flakes.append((flake(radius * rng.uniform(.8, 1.2), alpha), rng.uniform(0, W), rng.uniform(0, span),
                           turns, rng.uniform(8, 30), rng.randint(1, 2), rng.uniform(0, 6.283)))
    white = {}
    for n in range(start, start + count):
        t = (n % period) / period
        f = img.copy()
        if menu:
            santa(f, sprites, n / FPS)
            berry(f, n / FPS)
            climber(f, n / FPS)
        if menu:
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
    for name, menu in (("[bg-main]noel.mp4", False), ("[bg-main]noel-menu.mp4", True)):
        enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "24",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart", os.path.join(DST, name)], stdin=subprocess.PIPE)
        # the other screens: only the night and the snowflakes, on a short loop
        short = 12 * FPS
        video = frames(img) if menu else frames(scene(landscape=False), count=short, menu=False, period=short)
        for f in video:
            enc.stdin.write(f.tobytes())
        enc.stdin.close()
        assert enc.wait() == 0
    print(f"Noel -> {DST}")
