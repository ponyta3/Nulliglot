"""Count documents, paragraphs and Belarusian words in every source folder of the final corpus.
    python corpus_summary.py <final_dir>      (prints SUMMARY.tsv)
belarusian_words              runs of Cyrillic letters (textutil.CYRW)
other_script_words_pct   words not in Cyrillic, of all words (Roman numerals and raised digits
                         count as numbers)
function_word_pct        Belarusian words that are common function words (textutil.function_share)
bad_shape_words_pct      Belarusian words with a letter sequence that Belarusian spelling does not allow
                         (textutil.BADSHAPE: a sign of broken font conversion or bad OCR)
longest_paragraph_words  condition 12: text must not run on without paragraph breaks"""
import os, sys
import textutil as T

def main():
    root = sys.argv[1]
    print("source\tdocuments\tparagraphs\tbelarusian_words\tother_script_words_pct\tfunction_word_pct\tbad_shape_words_pct\t"
          "words_per_paragraph\tlongest_paragraph_words\tmegabytes")
    tot = [0] * 8; rows = []
    for s in sorted(d for d in os.listdir(root) if os.path.isdir(f"{root}/{d}")):
        c = [0] * 8                               # docs, paragraphs, words, other, function, bad shape, bytes, longest paragraph
        for f in sorted(os.listdir(f"{root}/{s}")):
            if not f.endswith(".txt"): continue
            t = open(f"{root}/{s}/{f}", encoding="utf-8").read()
            if not t.strip(): continue
            ps = [x for x in t.split("\n\n") if x.strip()]
            dv, other = T._counts(t); w = T.CYRW.findall(t)
            c[0] += 1; c[1] += len(ps); c[2] += len(w); c[3] += other
            c[4] += sum(1 for x in w if x.lower() in T.FUNCTION_WORDS); c[5] += sum(1 for x in w if T.BADSHAPE.search(x))
            c[6] += len(t.encode("utf-8")); c[7] = max(c[7], max(T.nwords(p) for p in ps))
        rows.append((s, c))
        for i in range(7): tot[i] += c[i]
        tot[7] = max(tot[7], c[7])
    for s, c in sorted(rows, key=lambda r: -r[1][2]) + [("TOTAL", tot)]:
        n = max(1, c[2])
        print(f"{s}\t{c[0]}\t{c[1]}\t{c[2]}\t{100 * c[3] / max(1, c[2] + c[3]):.2f}\t{100 * c[4] / n:.1f}\t{100 * c[5] / n:.3f}\t"
              f"{c[2] / max(1, c[1]):.0f}\t{c[7]}\t{c[6] / 1e6:.1f}")

if __name__ == "__main__":
    main()
