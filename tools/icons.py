"""Copies the small game pictures the wiki shows (plant blooms, dishes, bakes, neighbors, stones...) at wiki size.
Usage: python3 tools/icons.py <game checkout>"""
import json, os, sys
from PIL import Image
root = sys.argv[1]; here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(root, "assets"); out = os.path.join(here, "assets/img")
g = json.load(open(os.path.join(here, "data/game.json")))
def put(src, dst, size):
    p = os.path.join(A, src + ".webp")
    if not os.path.exists(p): return False
    im = Image.open(p).convert("RGBA"); im.thumbnail((size, size), Image.LANCZOS)
    os.makedirs(os.path.dirname(os.path.join(out, dst)), exist_ok=True)
    im.save(os.path.join(out, dst + ".webp"), "WEBP", quality=85, method=6); return True
n = 0
for sid in g["tables"]["SPECIES"]: n += put(f"plant-{sid}-bloom", f"icons/plant-{sid}", 128)
for k in list(g["tables"]["DISHES"]) + ["pashasupper"]: n += put(f"dish-{k}", f"icons/dish-{k}", 128)
for k in g["tables"]["BAKES"]: n += put(f"bake-{k}", f"icons/bake-{k}", 128)
for k in g["tables"]["HONEY"]: n += put(f"honey-{k}", f"icons/honey-{k}", 128)
for k in g["tables"]["STONES"]: n += put(f"stone-{k}", f"icons/stone-{k}", 128)
for k in g["tables"]["VISITORS"]: n += put(f"visitor-{k}", f"icons/visitor-{k}", 128)
for f in os.listdir(A):
    b = f[:-5]
    if f.startswith(("critter-", "fae-tansy", "fae-iris", "fae-hesper")) and f.endswith(".webp"): n += put(b, "folk/" + b.replace("critter-", ""), 256)
    elif f.startswith(("wine-", "item-", "upgrade-", "pet-", "keep-")) and f.endswith(".webp"): n += put(b, "icons/" + b, 128)
# the Garden World wordmark (2026-12-13): the flat one-line render from the loading-screen animation, if the checkout has it
WM = os.path.join(A, "..", "art-in", "anim", "gardenworld-v3", "wordmark", "wm-flat.png")
if os.path.exists(WM):
    im = Image.open(WM).convert("RGBA"); im = im.crop(im.getbbox()); im.thumbnail((900, 200), Image.LANCZOS); im.save(os.path.join(out, "wordmark.webp"), "WEBP", quality=90)
im = Image.open(os.path.join(A, "launch-6.webp")).convert("RGBA")
im.resize((192, 192), Image.LANCZOS).save(os.path.join(out, "icon-192.png")); im.resize((48, 48), Image.LANCZOS).save(os.path.join(out, "favicon.png"))
print("pictures:", n)
