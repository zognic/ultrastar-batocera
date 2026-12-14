"""Textures du thème Neon : boutons arrondis et barres sombres translucides."""
import sys
from PIL import Image, ImageDraw, ImageFilter

OUT = sys.argv[1]

def rounded_button(w, h, radius, top_a=245, bottom_a=225):
    # blanc (teinté par le thème), léger dégradé vertical d'opacité, coins arrondis
    S = 4  # suréchantillonnage pour des bords lisses
    big = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    mask = Image.new("L", (w * S, h * S), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w * S - 1, h * S - 1), radius * S, fill=255)
    grad = Image.new("L", (1, h * S))
    for y in range(h * S):
        grad.putpixel((0, y), int(top_a + (bottom_a - top_a) * y / (h * S - 1)))
    grad = grad.resize((w * S, h * S))
    from PIL import ImageChops
    alpha = ImageChops.multiply(mask, grad)
    big = Image.new("RGBA", (w * S, h * S), (255, 255, 255, 255))
    big.putalpha(alpha)
    # liseré intérieur clair en haut (effet verre)
    hl = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    ImageDraw.Draw(hl).rounded_rectangle((S * 2, S * 2, w * S - S * 2, h * S // 2), radius * S, outline=(255, 255, 255, 60), width=S * 2)
    big.alpha_composite(hl)
    return big.resize((w, h), Image.LANCZOS)

def bar(w, h, line_rgb, body=(12, 9, 26, 205)):
    img = Image.new("RGBA", (w, h), body)
    d = ImageDraw.Draw(img)
    d.line((0, 0, w, 0), fill=line_rgb + (255,), width=2)
    # léger dégradé vers le bas
    for y in range(2, h):
        a = int(body[3] + (235 - body[3]) * y / h)
        d.line((0, y, w, y), fill=body[:3] + (a,))
    return img

rounded_button(300, 100, 18).save(f"{OUT}/[main]button.png")
rounded_button(300, 300, 18, 245, 215).save(f"{OUT}/[helper]buttonFade.png")
bar(502, 60, (217, 70, 239)).save(f"{OUT}/[special]bar1.png")
bar(1100, 60, (139, 92, 246)).save(f"{OUT}/[special]bar2.png")
print("ok")
