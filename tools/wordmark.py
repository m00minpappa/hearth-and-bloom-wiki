"""Draws the Garden World wordmark, icon and favicon from the game's logo globe (tools/brand/globe.png, cut from the
Garden World loading-screen logo) and Fredoka 700 (tools/brand, OFL). Usage: python3 tools/wordmark.py"""
import os
from PIL import Image, ImageDraw, ImageFont
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); out = os.path.join(here, "assets/img")
g = Image.open(os.path.join(here, "tools/brand/globe.png")).convert("RGBA")
S = 4; Ht = 200 * S
f = ImageFont.truetype(os.path.join(here, "tools/brand/fredoka-700.ttf"), 150 * S)
ink = (59, 42, 34, 255); cream = (255, 248, 230, 255)
def word(t, fill):
    l, tp, r, b = f.getbbox(t); pad = 30 * S
    im = Image.new("RGBA", (r - l + 2 * pad, Ht), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    y = (Ht - (b - tp)) // 2 - tp
    d.text((pad - l, y), t, font=f, fill=cream, stroke_width=26 * S, stroke_fill=cream)
    d.text((pad - l, y), t, font=f, fill=fill, stroke_width=13 * S, stroke_fill=ink)
    return im
a = word("Garden", (62, 140, 58, 255)); b = word("World", (236, 128, 150, 255))
gs = int(Ht * 0.92); g2 = g.resize((int(g.width * gs / g.height), gs), Image.LANCZOS); gap = -12 * S
im = Image.new("RGBA", (a.width + g2.width + b.width + 2 * gap, Ht), (0, 0, 0, 0))
im.alpha_composite(a, (0, 0)); im.alpha_composite(g2, (a.width + gap, (Ht - gs) // 2 - 6 * S)); im.alpha_composite(b, (a.width + g2.width + 2 * gap, 0))
im = im.crop(im.getbbox()); im.thumbnail((900, 200), Image.LANCZOS); im.save(os.path.join(out, "wordmark.webp"), "WEBP", quality=90)
ic = Image.new("RGBA", (512, 512), (251, 244, 228, 255)); gg = g.copy(); gg.thumbnail((440, 440), Image.LANCZOS)
ic.alpha_composite(gg, ((512 - gg.width) // 2, (512 - gg.height) // 2))
ic.resize((192, 192), Image.LANCZOS).save(os.path.join(out, "icon-192.png")); ic.resize((48, 48), Image.LANCZOS).save(os.path.join(out, "favicon.png"))
