"""Parallel ranged download of one file (anonymous, generic User-Agent). Usage: pdl.py <url> <dest> [connections]"""
import os, sys, subprocess, concurrent.futures as cf
url, dst = sys.argv[1:3]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 16
UA = "corpus-survey/1.0"
h = subprocess.run(["curl", "-sIL", "-A", UA, url], capture_output=True, text=True).stdout
size = [int(l.split(":")[1]) for l in h.splitlines() if l.lower().startswith("content-length")][-1]
if os.path.exists(dst) and os.path.getsize(dst) == size: print("have", dst); sys.exit()
chunk = 64 << 20; parts = [(i, min(i + chunk, size) - 1) for i in range(0, size, chunk)]
os.makedirs(os.path.dirname(dst), exist_ok=True)
def get(k):
    s, e = parts[k]; f = f"{dst}.part{k:04d}"
    for _ in range(8):
        if os.path.exists(f) and os.path.getsize(f) == e - s + 1: return f
        subprocess.run(["curl", "-sL", "-A", UA, "--retry", "3", "-r", f"{s}-{e}", "-o", f, url])
    raise SystemExit("failed part %d" % k)
with cf.ThreadPoolExecutor(n) as ex: fs = list(ex.map(get, range(len(parts))))
with open(dst, "wb") as o:
    for f in fs:
        o.write(open(f, "rb").read()); os.remove(f)
assert os.path.getsize(dst) == size; print("ok", dst, size)
