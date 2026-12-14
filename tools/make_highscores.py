"""High scores row texture for the Neon theme: rounded dark bar with a violet rank cap on the left.

UltraStar stretches its 800x600 virtual space to 16:9, so the texture is drawn at screen aspect for the
virtual size it is shown at (W x H below), at 1920x1080.
Usage: python3 tools/make_highscores.py theme/themes/Neon
"""
import sys
from PIL import Image, ImageDraw

W, H = 690, 36            # virtual size used in Neon.ini ([HighScoresRowNumberStatic])
CAP = 56                  # width of the rank cap, virtual units
SX, SY = 1920 / 800, 1080 / 600
S = 4                     # supersampling
w, h = round(W * SX), round(H * SY)
cap = round(CAP * SX)
r = round(h * 0.30)

im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), r * S, fill=(36, 25, 66, 200))          # NeonDim2
d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), r * S, outline=(150, 50, 225, 110), width=2 * S)
capim = Image.new("RGBA", im.size, (0, 0, 0, 0))
cd = ImageDraw.Draw(capim)
cd.rounded_rectangle((0, 0, w * S - 1, h * S - 1), r * S, fill=(150, 50, 225, 255))       # NeonRow
mask = Image.new("L", im.size, 0)
ImageDraw.Draw(mask).rectangle((0, 0, cap * S, h * S), fill=255)
im.paste(capim, (0, 0), Image.composite(capim, Image.new("RGBA", im.size), mask).getchannel("A"))
im = im.resize((w, h), Image.LANCZOS)
out = (sys.argv[1] if len(sys.argv) > 1 else ".") + "/[neon]highScoresRow.png"
im.save(out, optimize=True)
print(out, im.size)
