## Judgments (written by hand, 16 December 2026)

The first run of this report (on the corpus before the repairs below) found five things; each was
fixed in `corpus_dedup.py` as a post-filter (counts in `data/final/postfilter_stats.tsv`):

1. **Condition 11 was applied at 80%, not 90%.** The cleaners were run with `--min-telugu 0.8`.
   The 90% rule (`textutil.is_telugu(p, 0.9)`) is now applied to every paragraph of the final
   corpus: 19,234 paragraphs, 497,325 Telugu words dropped (mostly Wikipedia and Wikisource
   paragraphs with English names or terms in brackets, and Factly). The 27 paragraphs this report
   still lists count words a little differently from `is_telugu` (Roman numerals, mixed words).
2. **౯ for the final n.** Old Telugu type prints the final n (nakara pollu) with a sign that looks
   like the digit nine, and the OCR readers and Wikisource typists entered it as ౯
   (సౌతాంప్ట౯ = సౌతాంప్టన్). Replaced by న్ when it follows a letter and no digit follows:
   23,840 times.
3. **0 or ౦ for the anusvara ం** (స౦ఘ౦ = సంఘం): 2,827 times; money written రు0-6-0 is left alone.
4. **Old-font letter sequences** that Telugu does not allow and whose meant letter is certain
   (విూద = మీద, మిూరు = మీరు, యెుక్క = యొక్క, హెూటలు = హోటలు): 2,984 times. The other such words (4,439 left,
   0.01% of the words) are OCR or typing errors under the bar of condition 5 and stay.
5. **Unicode NFC**: 1,372 paragraphs in 111 documents had their marks in another order.

Read and accepted as they are:

- **Words in Latin letters** are 0.22% of all words (Roman numerals apart), almost all names,
  terms and abbreviations in Wikipedia, Factly and the blog; the OCR sources have none (our readers
  write only Telugu). Words of other scripts: 0.35% of affected words, quotations in Wikipedia.
- **Few common Telugu words.** Classical verse, lists, tables of contents and variant readings in
  Wikisource and the OCR books use few of the common modern words; they are Telugu, not another
  language, and stay.
- **Glued-word test** does not suit Telugu: the language joins words by sandhi and adds its
  postpositions to the word, so half of all words are flagged. It is kept only for comparison
  between sources.
- **Rare word forms** are frequent in every source for the same reason; the shares compare sources,
  they do not mark bad documents.
- **Replacement character U+FFFD**: 9 in 4 documents (Wikipedia, Wikisource); left.
- Samples read (`samples_<source>.txt`): Telugu prose and verse throughout. One small page-picture
  document (`sets_1_2_wsun_0091756_Venkateswara_Satakamu_Tallapaka_Chinnann`, 93 words) has verse
  lines read across two columns; left, as OCR noise of the kind accepted under condition 5.
