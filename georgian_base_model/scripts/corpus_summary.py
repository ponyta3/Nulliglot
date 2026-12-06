"""Count documents, paragraphs and Georgian words in every source folder of the final corpus.
    python corpus_summary.py <final_dir>      (prints SUMMARY.tsv)
other_script_words_pct   words not in Georgian script, of all words (textutil.other_share;
                         Roman numerals and raised digits count as numbers)
old_spelling_words_pct   Georgian words with a letter of the spelling before about 1879 (ჱ ჲ ჳ ჴ ჵ)
sister_letter_words_pct  Georgian words with a letter used only for Mingrelian, Svan, Laz, Abkhaz, Ossetian
old_alphabet_words_pct   Georgian words with a letter of Asomtavruli or Nuskhuri"""
import os, sys
import textutil as T

def main():
    root = sys.argv[1]
    print("source\tdocuments\tparagraphs\tgeorgian_words\tother_script_words_pct\told_spelling_words_pct\t"
          "sister_letter_words_pct\told_alphabet_words_pct\tmegabytes")
    tot = [0] * 9; rows = []
    for s in sorted(d for d in os.listdir(root) if os.path.isdir(f"{root}/{d}")):
        c = [0] * 9                               # docs, paragraphs, ka, other, old, sister, old alphabet, bytes
        for f in sorted(os.listdir(f"{root}/{s}")):
            if not f.endswith(".txt"): continue
            t = open(f"{root}/{s}/{f}", encoding="utf-8").read()
            if not t.strip(): continue
            ka, other = T._counts(t); w = T.KAW.findall(t)
            c[0] += 1; c[1] += len([x for x in t.split("\n\n") if x.strip()]); c[2] += len(w); c[3] += other; c[8] += ka
            c[4] += sum(1 for x in w if T.OLD_LETTERS.search(x)); c[5] += sum(1 for x in w if T.SISTER_LETTERS.search(x))
            c[6] += sum(1 for x in w if T.OLD_ALPHABET.search(x)); c[7] += len(t.encode("utf-8"))
        rows.append((s, c))
        for i in range(9): tot[i] += c[i]
    for s, c in sorted(rows, key=lambda r: -r[1][2]) + [("TOTAL", tot)]:
        n = max(1, c[2])
        print(f"{s}\t{c[0]}\t{c[1]}\t{c[2]}\t{100 * c[3] / max(1, c[8] + c[3]):.2f}\t{100 * c[4] / n:.3f}\t{100 * c[5] / n:.3f}\t"
              f"{100 * c[6] / n:.3f}\t{c[7] / 1e6:.1f}")

if __name__ == "__main__":
    main()
