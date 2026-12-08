#!/bin/bash
# Rebuild the Hindi corpus from the Wikimedia dumps of 1 December 2026. Data only: no
# tokenizer, no split, no model.
#   data/raw/wikimedia -> data/clean/{wikisource,wikipedia,wikibooks,wikiversity}/
#                         data/clean/wikipedia_origin.tsv, survey/exclusions/*_excluded.tsv
#                      -> data/final/<source>/<doc>.txt, dedup_*.tsv, selection.tsv, SUMMARY.tsv
# Nothing is downloaded unless a dump file is missing (download_sources.py skips files that
# are present). Python standard library plus numpy. The web sources (4b, 4d) change over time, so a later
# run will not give the same text as the run of 7 December 2026.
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

# 4c. Allahabad High Court orders in Hindi: not part of the corpus (the orders name accused
# persons, victims and witnesses; user's decision of 7 Dec 2026). The three scripts are kept
# for the record; corpus_sources.tsv counts the cleaned folder when it is on disk.
#   $PY download_allahabad.py $R/data/raw --years 2019-2026 --jobs "$J"
#   $PY ocr_allahabad.py $R/data/raw --jobs "$J"
#   $PY clean_allahabad.py $R/data/raw/allahabad "$C/allahabad"

echo "=== 4d. Hindi Samay, public-domain Hindi writers (about 1 hour for the first download: one request per second)"
$PY download_hindisamay.py $R/data/raw writers > "$C/hindisamay_writers.log" 2>&1
$PY download_hindisamay.py $R/data/raw works > "$C/hindisamay_works.log" 2>&1
$PY clean_hindisamay.py $R/data/raw/hindisamay "$C/hindisamay" "$X/hindisamay_flags.tsv" | tee "$C/hindisamay.log"

# Alt News Hindi: not part of the corpus (94% of its posts are versions of English posts).
# For the record:  $PY download_altnews.py $R/data/raw
#                  $PY altnews_twins.py $R/data/raw/altnews "$X/altnews_twins.tsv"

echo "=== 5. selection and duplicate removal"
rm -rf "$F"; mkdir -p "$F"
$PY -u corpus_dedup.py "$C" "$F" corpus_sources.tsv "$X"

echo "=== 6. summary"
$PY corpus_summary.py "$F" > "$F/SUMMARY.tsv"; cat "$F/SUMMARY.tsv"

echo "=== 7. checksum (two runs must print the same line)"
echo "data/final: $(cd "$F" && find . -type f | LC_ALL=C sort | xargs shasum -a 256 | shasum -a 256 | cut -d' ' -f1)"
