#!/bin/bash
# Rebuild the Belarusian corpus from the Wikimedia dumps of 1 December 2026. Data only: no
# tokenizer, no split, no model.
#   data/raw/wikimedia, data/raw/knihi -> data/clean/{wikisource,knihi,wikipedia,wikipedia_tarask,wikibooks,wikiquote}/
#                         data/clean/*_origin.tsv, survey/exclusions/*_excluded.tsv
#                      -> data/final/<source>/<doc>.txt, dedup_*.tsv, selection.tsv, SUMMARY.tsv
# Nothing is downloaded unless a dump file is missing (download_sources.py skips files that
# are present). Python standard library plus numpy.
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
$PY clean_wikisource.py "$W/bewikisource-$D-pages-articles.xml.bz2" "$C/wikisource" "$X/bewikisource_flags.tsv" > "$C/wikisource.log" 2>&1
grep -E "^kept |^words kept" "$C/wikisource.log"

echo "=== 2b. knihi.com (public-domain authors; pages fetched by: download_sources.py data/raw knihi)"
$PY clean_knihi.py "$R/data/raw/knihi" "$C/knihi" "$R/survey/knihi_authors.tsv" > "$C/knihi.log" 2>&1
grep -E "^kept |^words kept" "$C/knihi.log"

echo "=== 3. the two Wikipedias (official spelling: bewiki; classical spelling: be_x_oldwiki)"
for pair in bewiki:wikipedia be_x_oldwiki:wikipedia_tarask; do
    w=${pair%%:*}; s=${pair##*:}
    $PY wikipedia_origin.py "$W" "$C/${s}_origin.tsv" $w > "$C/${s}_origin.log" 2>&1
    $PY clean_wikipedia.py "$W/$w-$D-pages-articles.xml.bz2" "$C/$s" "$C/${s}_origin.tsv" \
        "$X/${w}_excluded.tsv" --project wikipedia --min-words 30 --jobs "$J" > "$C/$s.log" 2>&1
    head -3 "$C/$s.log"
done

echo "=== 4. Wikibooks, Wikiquote (cleaned and counted, not part of the corpus: corpus_sources.tsv)"
for s in wikibooks wikiquote; do
    $PY clean_wikipedia.py "$W/be$s-$D-pages-articles.xml.bz2" "$C/$s" none "$X/be${s}_excluded.tsv" \
        --project $s --min-words 30 --jobs "$J" > "$C/$s.log" 2>&1
done

echo "=== 5. selection and duplicate removal"
rm -rf "$F"; mkdir -p "$F"
$PY -u corpus_dedup.py "$C" "$F" corpus_sources.tsv "$X"

echo "=== 6. summary"
$PY corpus_summary.py "$F" > "$F/SUMMARY.tsv"; cat "$F/SUMMARY.tsv"

echo "=== 7. checksum (two runs must print the same line)"
SUM="shasum -a 256"; command -v shasum > /dev/null || SUM=sha256sum        # same digests on macOS and Linux
echo "data/final: $(cd "$F" && find . -type f | LC_ALL=C sort | xargs $SUM | $SUM | cut -d' ' -f1)"
