"""Generates the Neon theme backgrounds (1920x1080): night gradient + blurred neon glows + vignette + grain."""
import random, sys
from PIL import Image, ImageDraw, ImageFilter, ImageChops

W, H = 1920, 1080
OUT = sys.argv[1]

def gradient(top, bottom):
    img = Image.new("RGB", (1, H))
    for y in range(H):
        t = y / (H - 1)
        img.putpixel((0, y), tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))
    return img.resize((W, H))

def blob(base, cx, cy, r, color, alpha):
    layer = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=tuple(int(c * alpha) for c in color))
    layer = layer.filter(ImageFilter.GaussianBlur(r * 0.55))
    return ImageChops.add(base, layer)

def vignette(img, strength):
    mask = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(mask)
    d.ellipse((-W * 0.25, -H * 0.35, W * 1.25, H * 1.35), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(260))
    dark = Image.new("RGB", (W, H), (4, 3, 10))
    return Image.composite(img, Image.blend(img, dark, strength), mask)

def grain(img, amount):
    random.seed(7)
    noise = Image.effect_noise((W, H), 40).convert("RGB")
    return Image.blend(img, ImageChops.overlay(img, noise), amount)

VIOLET, MAGENTA, CYAN = (124, 58, 237), (236, 72, 153), (34, 211, 238)

def main_bg():
    img = gradient((14, 10, 32), (6, 5, 16))
    img = blob(img, int(W * 0.12), int(H * 0.15), 520, VIOLET, 0.55)
    img = blob(img, int(W * 0.92), int(H * 0.88), 600, MAGENTA, 0.38)
    img = blob(img, int(W * 0.80), int(H * 0.05), 300, CYAN, 0.22)
    img = blob(img, int(W * 0.30), int(H * 1.05), 380, CYAN, 0.12)
    return grain(vignette(img, 0.55), 0.05)

def load_bg():
    img = gradient((10, 8, 24), (4, 3, 10))
    img = blob(img, W // 2, int(H * 0.55), 560, VIOLET, 0.45)
    img = blob(img, int(W * 0.5), int(H * 0.62), 260, MAGENTA, 0.25)
    return grain(vignette(img, 0.6), 0.05)

main_bg().save(f"{OUT}/[bg-main]neon.jpg", quality=92)
load_bg().save(f"{OUT}/[bg-load]neon.jpg", quality=92)
print("ok")
