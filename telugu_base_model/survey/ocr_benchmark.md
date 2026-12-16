# OCR benchmark on scanned Telugu books

28 November 2026, run on the laptop. It answers one question: can any existing OCR system
read scanned Telugu books well enough to use the text? The bar is the one accepted for Tamil,
about 1 wrong word in 30.

## Result

No system reaches the bar as measured. The best one, the Hugging Face line model
`harsha-desaraju/telugu-ocr-model` (MIT licence), has 1 wrong word in 8.7 against the
Wikisource text. Stock Tesseract has about 1 in 2 and is not usable for Telugu.

A hand check of 48 counted errors found that about 59% of them are not OCR errors: the
Wikisource text itself differs from the print, or the difference is a typing convention. With
that taken out, the best system's true rate is estimated at about 1 wrong word in 21 (range 16
to 32). This estimate rests on 48 cases judged by a reader who is not a native Telugu
proofreader.

## Benchmark

47 books, 235 validated pages, 30,639 words, taken from Telugu Wikisource; five body pages per
book. 20 of the 47 books are not in the Hugging Face model's training data. Page images are
the 3,840-pixel page images from Wikimedia, not the original scan files, which could not be
downloaded.

## Scores against the Wikisource text

"Words wrong" ignores words split or joined at line ends.

| System | Words wrong | 1 wrong word in | Characters wrong |
|---|---|---|---|
| Hugging Face line model (lines cut with Tesseract) | 11.4% | 8.7 | 4.1% |
| Surya 2.5 | 26.8% | 3.7 | 5.8% |
| Tesseract `tel`, best model and setting | 53.7% | 1.9 | 13.2% |
| EasyOCR | 65.3% | 1.5 | 15.2% |
| PaddleOCR | 70.5% | 1.4 | 20.7% |

Best system by print era:

| Print era | Books | Words wrong (measured) | 1 wrong word in (measured) | 1 wrong word in (estimated true rate) |
|---|---|---|---|---|
| Before 1930 | 8 | 15.5% | 6.5 | about 16 |
| 1930s | 8 | 13.3% | 7.5 | about 18 |
| 1940s | 7 | 16.6% | 6.0 | about 15 |
| 1950s | 7 | 9.5% | 10.5 | about 26 |
| 1960s | 7 | 14.3% | 7.0 | about 17 |
| 1970 to 1989 | 5 | 8.3% | 12 | about 29 |
| 1990 onward | 5 | 2.4% | 42 | not estimated |
| All | 47 | 11.4% | 8.7 | about 21 |

The estimated column applies the same factor (41% of counted errors are real) to every era;
that step is an inference. Prose reads better than verse: 8.7% of words wrong against 18.6%.
Books the model had seen in training score 10.8%, unseen books 12.2%.

## Hand check of 48 counted errors

| Judgement | Count |
|---|---|
| Wikisource text differs from the scan (typos, dropped arasunna, changed vowel length, corrected printer slips) | 22 |
| Typing convention or cleaning effect (Telugu digits typed as Arabic digits, verse numbers) | 5 |
| Real OCR error | 19 |
| Other | 2 |

The real OCR errors are look-alike letters (స/న, వ/న, వ/ప, అ/ఆ) and vowel length. Both readings
are valid Telugu letters, so fixed correction rules would not repair them.

## What this means for the corpus

- Books whose authors died in or before 1965 are mostly printed before 1950 (1,085 of the
  1,497 matched). That print is estimated at about 1 wrong word in 15 to 18, the level
  rejected for Tamil.
- Print from the 1950s is near the bar by estimate. About 300 matched public-domain books
  are from 1950 to 1965.
- Wikisource cannot measure error rates below about 5%, because its own text differs from the
  print. A decision to use OCR text needs a small hand-verified test set first (about 100
  lines per era).
- Proofread Wikisource text is not an exact copy of the print: roughly 5% of words differ
  (inferred from the hand check), mostly modernised spelling and dropped arasunna.

## Limits

- 5 to 8 books per era.
- The best setting was chosen on the benchmark itself, which flatters it slightly.
- Surya's weights are not under a fully open licence.
- Line cutting used Tesseract; a better line detector may help the Hugging Face model.

## Files

`ocr_benchmark/results/` holds the full tables (`report_main.txt`, `report_all_systems.txt`,
`best_by_era.txt`), the per-page counts (`scores.json`), the hand check
(`hand_inspection_48.tsv`), the error patterns and the count of proofread pages per era
(`training_pages_by_era.txt`). `ocr_benchmark/scripts/` holds the code and
`ocr_benchmark/bench.json` the list of books and pages. Page images and OCR output (about
360 MB) are in the session's temporary folder only and are not kept.

## Second round: newer models, better line cutting, agreement between two systems

29 November 2026, same 47 books and 235 pages, same scoring. Full tables are in
`ocr_benchmark/round2/results/`.

### Result

No single system reaches 1 wrong word in 30 on print before 1990. Text on which two
independent systems agree probably does (estimated 1 to 2% of words wrong), but this
benchmark cannot prove it: the Wikisource text differs from the print on 6 to 8% of words in
old books, which is more than the error being measured.

### Systems

"Adjusted" treats Telugu and Arabic digits as equal, ignores the arasunna, and treats the two
spellings of the doubled ళ as equal, for every system alike.

| System | Pages | Words wrong | Words wrong, adjusted | Characters wrong |
|---|---|---|---|---|
| First-round best: Hugging Face line model, lines cut by Tesseract | 235 | 11.4% | 9.9% | 4.1% |
| Hugging Face line model, lines cut by Surya's detector | 235 | 10.1% | 8.9% | 3.2% |
| IndicOCR (Bodhan AI, 22 Indian languages) | 235 | 12.4% | 10.4% | 3.3% |
| Vote of three systems | 235 | 10.5% | 8.8% | 3.2% |
| Chandra 2 | 94 | 27.2% | 25.1% | 6.5% |
| PaddleOCR-VL 1.6 | 94 | 45.6% | 43.5% | 12.1% |
| dots.ocr | 14 | 25.6% | 22.0% | |
| olmOCR 2 | 14 | 171% | 171% | |

olmOCR 2 writes fluent invented Telugu and then repeats itself; it must not be used. Not run:
Arjuna-OCR (`Wenvia/Hyderabad_OCR`, Telugu and English), for lack of time.

### Best single system by print era (adjusted)

| Era | Words wrong, measured | Estimated true rate |
|---|---|---|
| Before 1930 | 11.7% | about 4 to 5% |
| 1930s | 9.2% | about 3.5 to 4.5% |
| 1940s | 11.4% | about 4 to 5% |
| 1950s | 7.0% | about 3% |
| 1960s | 13.4% | about 5% |
| 1970 to 1989 | 7.1% | about 3% |
| 1990 onward | 2.4% | about 1% |

Prose 6.8%, verse 14.3%, drama 26.2% (measured, adjusted).

### Agreement between the Hugging Face model and IndicOCR

The kept text is the Hugging Face model's; IndicOCR only votes.

| | Share of words | Words wrong, measured (adjusted) | Real OCR errors in the hand check |
|---|---|---|---|
| Words where the two agree | 92.7% | 6.6% | 5 of 28 (0 of 12 before 1950) |
| Words where they disagree | 7.3% | 48.8% | 24 of 28 (11 of 12 before 1950) |

Lines in which every word is agreed hold 66 to 71% of the words in print before 1950. Their
estimated true error is 1 to 2%; with only 28 cases checked, the upper limit is about 3.2 to
3.7%, right at the bar. One error the agreement does not catch was seen: the print has a
misprint and both systems wrote the correct common word.

### Cost

About 8.3 seconds per page on the laptop for both systems. For 2,000 to 4,000 books of 200
pages: 38 to 77 days on the laptop, or an estimated 110 to 330 GPU-hours on an A100 (not
measured).

### What would be needed to use OCR text

1. A test set of 300 to 500 lines of old print typed exactly as printed by a Telugu reader.
   Without it no error rate under 5% can be shown.
2. A decision on IndicOCR: it is a multilingual model, used here only as a voter; its original
   weights are behind an access form on Hugging Face (a public converted copy was used).
3. Optionally, further training of the Telugu-only Hugging Face line model on old-print lines
   from Wikisource.
