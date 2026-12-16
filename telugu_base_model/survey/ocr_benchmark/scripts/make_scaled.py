"""Derived benchmark at a given width (Lanczos) for the resolution check. Usage: make_scaled.py <benchdir> <outdir> <width>"""
import json, os, shutil, sys
from PIL import Image
src, dst, W = sys.argv[1], sys.argv[2], int(sys.argv[3]); b = json.load(open(f"{src}/bench.json")); os.makedirs(dst, exist_ok=True)
for k, v in b.items():
    os.makedirs(f"{dst}/{k}", exist_ok=True)
    for p, pg in v["pages"].items():
        h = round(pg["h"] * W / pg["w"])
        if not os.path.exists(f"{dst}/{k}/{p}.png"):
            Image.open(f"{src}/{k}/{p}.jpg").resize((W, h), Image.LANCZOS).save(f"{dst}/{k}/{p}.png"); shutil.copy(f"{src}/{k}/{p}.gt.txt", f"{dst}/{k}/")
        pg["w"], pg["h"] = W, h
json.dump(b, open(f"{dst}/bench.json", "w"), ensure_ascii=False, indent=1)
