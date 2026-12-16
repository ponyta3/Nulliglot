"""Choose which newly assembled scan texts go to the cleaned text, and copy them there.

    python ocr_select_new.py <assembled_dir> <clean_dir> <min_yield> [<allowed.tsv>]

<assembled_dir> holds the *.txt of ocr_assemble.py, its assemble_stats.tsv, and overlap.tsv
written by overlap_with_corpus.py. A file is left out, first reason that applies:
  0. <allowed.tsv> is given and the file is not in its column "identifier";
  1. no text kept;
  2. yield below <min_yield>: words kept / words read on body lines (0 switches the rule off;
     0.05 is used for Assembly sittings, where most of a sitting may be English or Urdu);
  3. 20% or more of its five-word sequences already stand in the cleaned text (same text);
  4. it shares 20% or more of the smaller file's sequences with another new file that is
     still in: the file with fewer words is left out.
Nothing is deleted or overwritten in <assembled_dir>. Writes <clean_dir>/<file>.txt for the
files kept and <clean_dir>/files_in_corpus.tsv: file, decision, reason, words kept, yield,
share already in the cleaned text.
"""
import collections, csv, os, shutil, sys

def main():
    src, dst, min_yield = sys.argv[1], sys.argv[2], float(sys.argv[3])
    allowed = {r["identifier"] for r in csv.DictReader(open(sys.argv[4], encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE)} if len(sys.argv) > 4 else None
    st = {}
    for r in csv.DictReader(open(f"{src}/assemble_stats.tsv", encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE):
        if r["book"] != "total": st[r["book"]] = (int(r["words_kept"] or 0), int(r["words_read_body_lines_reader_A"] or 0))
    share, pairs = {}, []
    for line in open(f"{src}/overlap.tsv", encoding="utf-8"):
        p = line.rstrip("\n").split("\t")
        if len(p) >= 4 and p[0] != "file": share[p[0]] = float(p[3])
        elif len(p) == 2 and " | " in p[0]: pairs.append((*p[0].split(" | "), float(p[1])))
    out = {}
    for b, (kept, read) in st.items():
        y = kept / read if read else 0.0
        if allowed is not None and b not in allowed: out[b] = "not in the allowed list"
        elif kept == 0 or not os.path.exists(f"{src}/{b}.txt"): out[b] = "no text kept"
        elif y < min_yield: out[b] = f"yield {100 * y:.1f}% below {100 * min_yield:.0f}%"
        elif b not in share: out[b] = "not in the overlap table"
        elif share[b] >= 20: out[b] = f"{share[b]:.1f}% already in the cleaned text"
    for x, y, s in sorted(pairs, key=lambda t: -t[2]):
        if s < 20 or x in out or y in out or x not in st or y not in st: continue
        small, big = sorted((x, y), key=lambda b: (st[b][0], b))
        out[small] = f"{s:.1f}% shared with {big}"
    os.makedirs(dst, exist_ok=True); c = collections.Counter(); w = collections.Counter()
    with open(f"{dst}/files_in_corpus.tsv", "w", encoding="utf-8") as o:
        o.write("file\tdecision\treason\twords_kept\tyield_%\talready_in_cleaned_text_%\n")
        for b in sorted(st):
            kept, read = st[b]; dec = "out" if b in out else "in"
            if dec == "in": shutil.copyfile(f"{src}/{b}.txt", f"{dst}/{b}.txt")
            reason = out.get(b, ""); key = dec + (": " + reason.split("%")[-1].strip().split(" with ")[0] if reason else "")
            c[key] += 1; w[key] += kept
            o.write(f"{b}\t{dec}\t{reason}\t{kept}\t{100 * kept / read if read else 0:.1f}\t{share.get(b, '')}\n")
    for k in sorted(c): print(f"{k}\t{c[k]} files\t{w[k]} words")

if __name__ == "__main__":
    main()
