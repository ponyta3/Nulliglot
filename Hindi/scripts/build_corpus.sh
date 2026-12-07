#!/bin/bash
# Rebuild the Hindi corpus from the Wikimedia dumps of 1 December 2026. Data only: no
# tokenizer, no split, no model.
#   data/raw/wikimedia -> data/clean/{wikisource,wikipedia,wikibooks,wikiversity}/
#                         data/clean/wikipedia_origin.tsv, survey/exclusions/*_excluded.tsv
#                      -> data/final/<source>/<doc>.txt, dedup_*.tsv, selection.tsv, SUMMARY.tsv
# Nothing is downloaded unless a dump file is missing (download_sources.py skips files that
# are present). Python standard library plus numpy; the Allahabad steps also need pandas,
# pyarrow, pymupdf and the tesseract program. The web sources (4b, 4c) change over time, so
# a later run will not give the same text as the run of 7 December 2026.
#   bash build_corpus.sh [python] [jobs]
set -euo pipefail
cd "$(dirname "$0")"
PY=${1:-../../.venv/bin/python}; J=${2:-8}
R=..
W=$R/data/raw/wikimedia; C=$R/data/clean; F=$R/data/final; X=$R/survey/exclusions; D=20261201
export PYTHONHASHSEED=0
mkdir -p "$C" "$X"

echo "=== 1. download (skipped for files already present)"
$PY download_sources.py $R/data/raw wikimedia

echo "=== 2. Wikisource"
$PY clean_wikisource.py "$W/hiwikisource-$D-pages-articles.xml.bz2" "$C/wikisource" "$X/hiwikisource_flags.tsv" > "$C/wikisource.log" 2>&1
grep -E "^kept |^words kept" "$C/wikisource.log"

echo "=== 3. Wikipedia"
$PY wikipedia_origin.py "$W" "$C/wikipedia_origin.tsv" > "$C/wikipedia_origin.log" 2>&1
$PY clean_wikipedia.py "$W/hiwiki-$D-pages-articles.xml.bz2" "$C/wikipedia" "$C/wikipedia_origin.tsv" \
    "$X/hiwiki_excluded.tsv" --project wikipedia --min-words 30 --jobs "$J" > "$C/wikipedia.log" 2>&1
head -3 "$C/wikipedia.log"

echo "=== 4. Wikibooks, Wikiversity (cleaned and counted, not part of the corpus: corpus_sources.tsv)"
for s in wikibooks wikiversity; do
    $PY clean_wikipedia.py "$W/hi$s-$D-pages-articles.xml.bz2" "$C/$s" none "$X/hi${s}_excluded.tsv" \
        --project $s --min-words 30 --jobs "$J" > "$C/$s.log" 2>&1
done

echo "=== 4b. pmindia.gov.in speeches (about 2.5 hours for the first download: one request per second)"
$PY download_pmindia.py $R/data/raw > "$C/pmindia_download.log" 2>&1
$PY clean_pmindia.py $R/data/raw/pmindia "$C/pmindia" | tee "$C/pmindia.log"

echo "=== 4c. Allahabad High Court orders in Hindi (download 2 GB of metadata and 1.8 GB of PDFs, then OCR: about 1 hour)"
$PY download_allahabad.py $R/data/raw --years 2019-2026 --jobs "$J" > "$C/allahabad_download.log" 2>&1
$PY ocr_allahabad.py $R/data/raw --jobs "$J" > "$C/allahabad_ocr.log" 2>&1
$PY clean_allahabad.py $R/data/raw/allahabad "$C/allahabad" | tee "$C/allahabad.log"

echo "=== 5. selection and duplicate removal"
rm -rf "$F"; mkdir -p "$F"
$PY -u corpus_dedup.py "$C" "$F" corpus_sources.tsv "$X"

echo "=== 6. summary"
$PY corpus_summary.py "$F" > "$F/SUMMARY.tsv"; cat "$F/SUMMARY.tsv"

echo "=== 7. checksum (two runs must print the same line)"
echo "data/final: $(cd "$F" && find . -type f | LC_ALL=C sort | xargs shasum -a 256 | shasum -a 256 | cut -d' ' -f1)"
