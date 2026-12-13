"""Copies the collectible pictures (moths, records, shy ones, palace pieces, Sulky cards, gadgets, parts, keepsakes, star seed,
badges) from a game checkout at wiki size. Usage: python3 tools/collect_art.py <game checkout>"""
import json, os, sys
from PIL import Image
root = sys.argv[1]; here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(root, "assets"); out = os.path.join(here, "assets/img/collect")
T = json.load(open(os.path.join(here, "data/game.json")))["tables"]
SULKY_SAMPLES = ["aster", "amaryllis", "sunflower", "tulip", "pumpkin", "rose", "lavender", "strawberry", "ghostorchid", "lotus", "venus", "dahlia"]
os.makedirs(out, exist_ok=True); n = 0
def put(src, size, dst=None):
    global n
    p = os.path.join(A, src + ".webp")
    if not os.path.exists(p): return
    im = Image.open(p).convert("RGBA"); im.thumbnail((size, size), Image.LANCZOS)
    im.save(os.path.join(out, (dst or src) + ".webp"), "WEBP", quality=85, method=6); n += 1
for k in T["MOTHS"]: put(f"moth-{k}", 220)
for k in T["RECORDS"]: put(f"record-sleeve-{k}", 200)
for k in T["EDITIONS"]: put(f"record-disc-{k}", 96)
for k in T["SHY"]: put(f"shy-{k}", 200)
for p in T["PALACE"]: put(f"find-{p['id']}", 128)
for k in T["GADGETS"]: put(f"gadget-{k}", 160)
for k in T["PARTS"]: put(f"part-{k}", 96)
for c in T["COLLECTIONS"]: put(c["keep"]["art"], 96)
for b in T["BADGES"]: put(f"badge-{b['id']}", 96)
for k in SULKY_SAMPLES:
    put(f"sulky-rare-{k}", 180); put(f"sulky-ultra-{k}", 180)
put("starseed", 128)
print("collectible pictures:", n)
