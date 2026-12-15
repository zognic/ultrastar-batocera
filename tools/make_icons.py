"""Neon theme icons, redrawn in one flat line style (white strokes, rounded ends, Inter Bold).

    python3 tools/make_icons.py theme/themes/Neon      (Pillow; run from the repository root)

UltraStar draws in 800x600 and stretches it to 16:9, so every icon is drawn on a canvas with the
aspect it has ON SCREEN (W x 2.4 by H x 1.8 for a W x H box of the theme), then resized to the
texture size. Boxes come from Neon.ini / Modern.ini (see tools/NOTES-theme.md).

Colour rules of the theme engine:
- Type=Transparent and Plain: drawn as they are (white icons).
- Type=Colorized: only the hue is replaced, saturation and value are kept, so white stays white
  and a saturated red takes the colour of the theme or of the team.
- NoAvatar: multiplied by the player's colour, so it stays grey.
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = sys.argv[1] if len(sys.argv) > 1 else "theme/themes/Neon"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = os.path.join(ROOT, "theme/fonts/Inter/Inter-Bold.ttf")
S = 8                      # supersampling
WHITE = (255, 255, 255, 255)


class Canvas:
    """Logical canvas of w x h units (with the on-screen aspect), drawn S times bigger."""

    def __init__(self, w, h, scale=10, bg=(0, 0, 0, 0)):
        self.k = scale * S
        self.w, self.h = w, h
        self.img = Image.new("RGBA", (round(w * self.k), round(h * self.k)), bg)
        self.d = ImageDraw.Draw(self.img)

    def p(self, *xy):
        return [v * self.k for v in xy]

    def line(self, pts, width, fill=WHITE):
        flat = [c for pt in pts for c in pt]
        self.d.line(self.p(*flat), fill=fill, width=round(width * self.k), joint="curve")
        r = width / 2
        for x, y in (pts[0], pts[-1]):          # round caps
            self.d.ellipse(self.p(x - r, y - r, x + r, y + r), fill=fill)

    def rrect(self, box, radius, width=None, fill=None, outline=WHITE):
        if width is None:
            self.d.rounded_rectangle(self.p(*box), round(radius * self.k), fill=fill or outline)
        else:
            self.d.rounded_rectangle(self.p(*box), round(radius * self.k), outline=outline,
                                     width=round(width * self.k), fill=fill)

    def ellipse(self, box, width=None, fill=WHITE):
        if width is None:
            self.d.ellipse(self.p(*box), fill=fill)
        else:
            self.d.ellipse(self.p(*box), outline=fill, width=round(width * self.k))

    def arc(self, box, start, end, width, fill=WHITE):
        self.d.arc(self.p(*box), start, end, fill=fill, width=round(width * self.k))

    def poly(self, pts, fill=WHITE):
        self.d.polygon(self.p(*[c for pt in pts for c in pt]), fill=fill)

    def text(self, cx, cy, s, size, fill=WHITE, spacing=0.0):
        font = ImageFont.truetype(FONT, round(size * self.k))
        if not spacing:
            self.d.text((cx * self.k, cy * self.k), s, font=font, fill=fill, anchor="mm")
            return
        widths = [font.getlength(ch) for ch in s]
        total = sum(widths) + spacing * self.k * (len(s) - 1)
        x = cx * self.k - total / 2
        for ch, w in zip(s, widths):
            self.d.text((x, cy * self.k), ch, font=font, fill=fill, anchor="lm")
            x += w + spacing * self.k

    def overlay(self, draw):
        """draw(canvas) on a transparent layer, then blend it (ImageDraw writes alpha as is)."""
        layer = Canvas.__new__(Canvas)
        layer.k, layer.w, layer.h = self.k, self.w, self.h
        layer.img = Image.new("RGBA", self.img.size, (0, 0, 0, 0))
        layer.d = ImageDraw.Draw(layer.img)
        draw(layer)
        self.img.alpha_composite(layer.img)
        self.d = ImageDraw.Draw(self.img)

    def save(self, name, size, mode="RGBA"):
        out = self.img.resize(size, Image.LANCZOS)
        if mode != "RGBA":
            out = out.convert(mode)
        out.save(os.path.join(OUT, name), optimize=True)
        print(f"{name:34} {size[0]}x{size[1]}")


def screen(w, h):
    """On-screen aspect of a W x H box of the theme (800x600 stretched to 16:9)."""
    return w * 2.4 / (h * 1.8)


# ---------------------------------------------------------------- help bar: keyboard keys
# Gamepad buttons are pills ([button]alt.png = L1, p.png = SELECT, [neon]r1.png): keyboard keys
# are rounded squares, same height (62 % of the box) and same stroke.
def key(name, label, size_ratio):
    a = screen(32, 30)                       # 1.42
    c = Canvas(100 * a, 100)
    h = 60
    w = h if len(label) == 1 else min(100 * a - 4, h * size_ratio)
    x0, y0 = (100 * a - w) / 2, (100 - h) / 2
    c.rrect((x0, y0, x0 + w, y0 + h), 15, width=6.5)
    c.text(100 * a / 2, 50, label, 38 if len(label) == 1 else 28)
    c.save(f"[button]{name}.png", (128, 120))


# ---------------------------------------------------------------- help bar: d-pad
def dpad():
    a = screen(32, 30)
    c = Canvas(100 * a, 100)
    cx, cy, arm, half = 100 * a / 2, 50, 44, 14
    pts = [(cx - half, cy - arm), (cx + half, cy - arm), (cx + half, cy - half), (cx + arm, cy - half),
           (cx + arm, cy + half), (cx + half, cy + half), (cx + half, cy + arm), (cx - half, cy + arm),
           (cx - half, cy + half), (cx - arm, cy + half), (cx - arm, cy - half), (cx - half, cy - half)]
    c.line(pts + [pts[0], pts[1]], 6.5)
    t = 7
    for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
        tx, ty = cx + dx * 30, cy + dy * 30
        if dx == 0:
            c.poly([(tx - t, ty - dy * t * 0.6), (tx + t, ty - dy * t * 0.6), (tx, ty + dy * t)])
        else:
            c.poly([(tx - dx * t * 0.6, ty - t), (tx - dx * t * 0.6, ty + t), (tx + dx * t, ty)])
    c.save("[button]navi.png", (256, 240))


# ---------------------------------------------------------------- song list badges
# [SongList*Icon] 16x16, [SongRoulette*/SongChessboard*Icon] 24x24: on screen 1.33
BADGE = (72, 72)


def badge():
    return Canvas(100 * screen(16, 16), 100)


def video():
    c = badge()
    w = c.w
    c.rrect((w / 2 - 52, 18, w / 2 + 52, 82), 14, width=9)
    cx = w / 2 + 3
    c.poly([(cx - 13, 35), (cx - 13, 65), (cx + 16, 50)])
    c.save("[icon]song_video.png", BADGE)


def layers(c, cx):
    c.rrect((cx - 22, 30, cx + 38, 84), 11, width=9)
    c.line([(cx - 38, 66), (cx - 38, 27), (cx - 33, 16), (cx + 22, 16)], 9)


def medley():
    c = badge()
    layers(c, c.w / 2)
    c.text(c.w / 2 + 8, 58, "M", 30)
    c.save("[icon]song_medley.png", BADGE)


def calcmedley():
    c = badge()
    layers(c, c.w / 2)
    c.text(c.w / 2 + 8, 58, "A", 30)
    c.save("[icon]song_calcmedley.png", BADGE)


def duet():
    c = badge()
    w = c.w
    for cx, back in ((w / 2 - 22, False), (w / 2 + 22, True)):
        c.ellipse((cx - 14, 14, cx + 14, 42), width=9)
        c.arc((cx - 30, 52, cx + 30, 112), 180, 360, 9)
    c.save("[icon]song_duet.png", BADGE)


def mic(c, cx, top=12, scale=1.0):
    s = scale
    c.rrect((cx - 13 * s, top, cx + 13 * s, top + 44 * s), 13 * s, width=8)
    c.arc((cx - 24 * s, top + 14 * s, cx + 24 * s, top + 62 * s), 0, 180, 8)
    c.line([(cx, top + 62 * s), (cx, top + 78 * s)], 8)
    c.line([(cx - 14 * s, top + 80 * s), (cx + 14 * s, top + 80 * s)], 8)


def rap():
    c = badge()
    mic(c, c.w / 2 - 22, 10)
    c.text(c.w / 2 + 30, 52, "R", 46)
    c.save("[icon]song_rap.png", BADGE)


def rap_freestyle():
    c = badge()
    mic(c, c.w / 2 - 34, 10)
    c.text(c.w / 2 + 6, 50, "R", 36)
    c.line([(c.w / 2 + 22, 50), (c.w / 2 + 38, 50)], 6)
    c.poly([(c.w / 2 + 36, 41), (c.w / 2 + 46, 50), (c.w / 2 + 36, 59)])
    c.text(c.w / 2 + 58, 50, "F", 36)
    c.save("[icon]song_rap_to_freestyle.png", BADGE)


def song_menu():
    c = Canvas(100 * screen(24, 24), 100)
    cx = c.w / 2
    c.ellipse((cx - 44, 6, cx + 44, 94))
    clear = (0, 0, 0, 0)
    for y in (32, 50, 68):
        c.line([(cx - 20, y), (cx + 20, y)], 9, fill=clear)
    c.save("[icon]song_menu.png", (48, 48))


def song_search():
    c = Canvas(100 * screen(24, 24), 100)
    cx = c.w / 2 - 8
    c.ellipse((cx - 30, 10, cx + 30, 70), width=11)
    c.line([(cx + 22, 62), (cx + 42, 86)], 13)
    c.save("[icon]song_search.png", (48, 48))


# ---------------------------------------------------------------- default cover and avatar
def gradient(size, top, bottom):
    w, h = size
    g = Image.new("RGBA", (1, h))
    for y in range(h):
        t = y / (h - 1)
        g.putpixel((0, y), tuple(round(a + (b - a) * t) for a, b in zip(top, bottom)))
    return g.resize((w, h))


def note(c, cx, cy, s, width):
    # two eighth notes joined by a beam
    c.ellipse((cx - 34 * s, cy + 14 * s, cx - 8 * s, cy + 36 * s))
    c.ellipse((cx + 14 * s, cy + 6 * s, cx + 40 * s, cy + 28 * s))
    c.line([(cx - 10 * s, cy + 24 * s), (cx - 10 * s, cy - 30 * s)], width)
    c.line([(cx + 38 * s, cy + 16 * s), (cx + 38 * s, cy - 38 * s)], width)
    c.poly([(cx - 10 * s - width / 2, cy - 30 * s - width / 2), (cx + 38 * s + width / 2, cy - 38 * s - width / 2),
            (cx + 38 * s + width / 2, cy - 22 * s), (cx - 10 * s - width / 2, cy - 14 * s)])


def cover(top=(88, 40, 160, 255), bottom=(176, 38, 120, 255), glow_rgba=(255, 120, 230, 120), base=None):
    # songs without a cover: covers are shown square on screen
    size = 400
    c = Canvas(100, 100, scale=size / 100)
    if base is None:
        base = gradient(c.img.size, top, bottom)
    else:
        base = base.convert("RGBA").resize(c.img.size)
    glow = Image.new("RGBA", c.img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    k = c.k
    gd.ellipse((20 * k, 14 * k, 84 * k, 78 * k), fill=glow_rgba)
    base.alpha_composite(glow.filter(ImageFilter.GaussianBlur(14 * k)))
    c.img = base
    c.d = ImageDraw.Draw(c.img)
    c.overlay(lambda o: [o.ellipse((50 - r, 50 - r, 50 + r, 50 + r), width=1.2, fill=(255, 255, 255, a))
                         for r, a in ((46, 40), (36, 30))])
    note(c, 50, 50, 0.62, 5)
    c.save("[main]songCover.png", (size, size))


def avatar():
    # multiplied by the player's colour: grey levels only
    size = 256
    c = Canvas(100, 100, scale=size / 100)
    c.img = Image.new("RGBA", c.img.size, (0, 0, 0, 0))
    bg = gradient(c.img.size, (120, 120, 120, 255), (70, 70, 70, 255))
    mask = Image.new("L", c.img.size, 0)
    ImageDraw.Draw(mask).ellipse((0, 0, c.img.size[0] - 1, c.img.size[1] - 1), fill=255)
    c.img.paste(bg, (0, 0), mask)
    c.d = ImageDraw.Draw(c.img)
    light = (235, 235, 235, 255)
    c.ellipse((34, 18, 66, 50), fill=light)
    body = Image.new("L", c.img.size, 0)
    ImageDraw.Draw(body).ellipse([v * c.k for v in (16, 56, 84, 124)], fill=255)
    body = Image.composite(body, Image.new("L", c.img.size, 0), mask)
    c.img.paste(Image.new("RGBA", c.img.size, light), (0, 0), body)
    c.save("[name]noavatar.png", (size, size))


# ---------------------------------------------------------------- party: joker, trophy, winner
def joker():
    # Type=Colorized with the team colour: saturated red takes the team hue, white stays white
    c = Canvas(100, 100)
    c.rrect((14, 6, 86, 94), 14, fill=(230, 30, 60, 255))
    cx, cy, r1, r2 = 50, 50, 30, 12
    import math
    pts = []
    for i in range(10):
        r = r1 if i % 2 == 0 else r2
        a = -math.pi / 2 + i * math.pi / 5
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    c.poly(pts)
    c.save("[party]Joker.png", (120, 120))


GOLD_TOP, GOLD_BOTTOM = (255, 214, 92, 255), (236, 140, 20, 255)


def trophy():
    c = Canvas(100 * screen(270, 270), 100)
    cx = c.w / 2
    shape = Image.new("L", c.img.size, 0)
    sd = ImageDraw.Draw(shape)
    k = c.k
    P = lambda *v: [x * k for x in v]
    sd.rounded_rectangle(P(cx - 26, 8, cx + 26, 14), round(2 * k), fill=255)
    sd.chord(P(cx - 26, -30, cx + 26, 58), 0, 180, fill=255)               # cup
    sd.rectangle(P(cx - 26, 12, cx + 26, 14), fill=255)
    sd.polygon(P(cx - 6, 56, cx + 6, 56, cx + 4, 72, cx - 4, 72), fill=255)   # stem
    sd.rounded_rectangle(P(cx - 20, 72, cx + 20, 80), round(2 * k), fill=255)
    sd.rounded_rectangle(P(cx - 28, 80, cx + 28, 92), round(3 * k), fill=255)
    sd.arc(P(cx + 10, 14, cx + 42, 46), -90, 90, fill=255, width=round(6 * k))   # handles
    sd.arc(P(cx - 42, 14, cx - 10, 46), 90, 270, fill=255, width=round(6 * k))
    gold = gradient(c.img.size, GOLD_TOP, GOLD_BOTTOM)
    c.img.paste(gold, (0, 0), shape)
    c.d = ImageDraw.Draw(c.img)
    c.overlay(lambda o: o.line([(cx - 16, 20), (cx - 14, 36)], 4, fill=(255, 255, 255, 110)))   # shine
    c.rrect((cx - 28, 84, cx + 28, 86), 1, fill=(190, 100, 10, 255))
    import math
    pts = []
    for i in range(10):
        r = 9 if i % 2 == 0 else 3.8
        a = -math.pi / 2 + i * math.pi / 5
        pts.append((cx + r * math.cos(a), 30 + r * math.sin(a)))
    c.poly(pts, fill=(255, 255, 255, 230))
    c.save("[tournament]trophy.png", (256, 256))


def winner():
    a = screen(200, 80)                                                    # 3.33
    c = Canvas(100 * a, 100)
    # UltraStar writes the winner's name on it in bronze: dark plate, gold border
    shape = Image.new("L", c.img.size, 0)
    ImageDraw.Draw(shape).rounded_rectangle([v * c.k for v in (3, 6, 100 * a - 3, 94)], round(24 * c.k), fill=255)
    c.img.paste(gradient(c.img.size, GOLD_TOP, GOLD_BOTTOM), (0, 0), shape)
    inner = Image.new("L", c.img.size, 0)
    ImageDraw.Draw(inner).rounded_rectangle([v * c.k for v in (8, 12, 100 * a - 8, 88)], round(19 * c.k), fill=255)
    c.img.paste(gradient(c.img.size, (34, 22, 62, 245), (18, 10, 36, 245)), (0, 0), inner)
    c.d = ImageDraw.Draw(c.img)
    c.save("[tournament]winner.png", (300, 121))


# ---------------------------------------------------------------- pause (full screen)
def pause():
    # Type=Colorized (White): grey levels only
    c = Canvas(177.78, 100, scale=2560 / 177.78 / S)       # 2x, resized to 1280x720
    c.img = Image.new("RGBA", c.img.size, (6, 4, 14, 175))
    c.d = ImageDraw.Draw(c.img)
    cx = c.w / 2
    c.rrect((cx - 9.5, 34, cx - 3, 58), 2.4)
    c.rrect((cx + 3, 34, cx + 9.5, 58), 2.4)
    c.text(cx, 68, "PAUSE", 6.2, spacing=1.6)
    c.save("[sing]pause.png", (1280, 720))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    key("c", "C", 1)
    key("j", "J", 1)
    key("13", "1-3", 1.9)
    key("az", "A-Z", 1.9)
    key("ins", "INS", 1.9)
    key("del", "DEL", 1.9)
    dpad()
    video(); medley(); calcmedley(); duet(); rap(); rap_freestyle(); song_menu(); song_search()
    cover(); avatar()
    joker(); trophy(); winner()
    pause()
