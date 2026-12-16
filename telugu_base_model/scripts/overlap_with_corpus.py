"""How much of each new text file already stands in the cleaned corpus.

    python overlap_with_corpus.py <new_dir> <report.tsv> <corpus_dir> [<corpus_dir> ...]

For every <new_dir>/*.txt the five-word sequences of Telugu words are taken. The corpus
folders are then read file by file (*.txt, at any depth) and the sequences they share with
each new file are counted. Report, one row per new file: its words, its different five-word
sequences, the share found anywhere in the corpus, and the three corpus files that hold the
most of them with the share each holds. Also one row per pair of new files that share 5% or
more of the smaller file's sequences.
"""
import collections, glob, os, sys
from textutil import TEW

def seqs(text):
    w = TEW.findall(text)
    return {hash(tuple(w[i:i + 5])) for i in range(len(w) - 4)}

def main():
    new, report, dirs = sys.argv[1], sys.argv[2], sys.argv[3:]
    own = {}; index = collections.defaultdict(list); words = {}
    for f in sorted(glob.glob(f"{new}/*.txt")):
        t = open(f, encoding="utf-8").read(); n = os.path.basename(f)[:-4]
        own[n] = seqs(t); words[n] = len(TEW.findall(t))
        for s in own[n]: index[s].append(n)
    found = {n: set() for n in own}; best = {n: collections.Counter() for n in own}
    for d in dirs:
        for f in sorted(glob.glob(f"{d}/**/*.txt", recursive=True)):
            if os.path.abspath(f).startswith(os.path.abspath(new) + os.sep): continue
            hit = collections.defaultdict(set)
            for s in seqs(open(f, encoding="utf-8").read()):
                for n in index.get(s, ()): hit[n].add(s)
            for n, h in hit.items():
                found[n] |= h; best[n][os.path.relpath(f, os.path.dirname(d.rstrip("/")))] = len(h)
    with open(report, "w", encoding="utf-8") as o:
        o.write("file\twords\tsequences\tin_corpus_%\ttop_corpus_files(share_%)\n")
        for n in sorted(own):
            k = max(1, len(own[n]))
            top = "; ".join(f"{f} ({100 * c / k:.1f})" for f, c in best[n].most_common(3))
            o.write(f"{n}\t{words[n]}\t{len(own[n])}\t{100 * len(found[n]) / k:.1f}\t{top}\n")
        o.write("\npair of new files\tshared_%_of_smaller\n")
        names = sorted(own)
        for i, x in enumerate(names):
            for y in names[i + 1:]:
                k = min(len(own[x]), len(own[y]))
                if k and len(own[x] & own[y]) >= 0.05 * k: o.write(f"{x} | {y}\t{100 * len(own[x] & own[y]) / k:.1f}\n")
    print(open(report, encoding="utf-8").read())

if __name__ == "__main__":
    main()
