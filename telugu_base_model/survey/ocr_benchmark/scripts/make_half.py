"""Derived benchmark at half size (1920 px wide, Lanczos) for the resolution check. Usage: make_half.py <benchdir> <outdir>"""
import json, os, shutil, sys
from PIL import Image
src, dst = sys.argv[1:3]; b = json.load(open(f"{src}/bench.json")); os.makedirs(dst, exist_ok=True)
for k, v in b.items():
    os.makedirs(f"{dst}/{k}", exist_ok=True)
    for p, pg in v["pages"].items():
        if not os.path.exists(f"{dst}/{k}/{p}.png"):
            im = Image.open(f"{src}/{k}/{p}.jpg"); im.resize((im.width // 2, im.height // 2), Image.LANCZOS).save(f"{dst}/{k}/{p}.png")
            shutil.copy(f"{src}/{k}/{p}.gt.txt", f"{dst}/{k}/")
        pg["w"] //= 2; pg["h"] //= 2
json.dump(b, open(f"{dst}/bench.json", "w"), ensure_ascii=False, indent=1)
