#!/bin/bash
# Rebuild the final Georgian corpus from the cleaned sources. Data only: no tokenizer, no split.
#   data/clean/<source>  +  scripts/corpus_sources.tsv  +  survey/exclusions/*  ->  data/final/
#   1. Wikiquote copyright filter   -> survey/exclusions/wikiquote_copyright_drops.tsv (and two reports)
#   2. selection, drop lists, duplicate removal, post-filters -> data/final/<source>/<doc>.txt,
#      dedup_stats.tsv, dedup_docs.tsv, dedup_removed.tsv, selection.tsv, postfilter_stats.tsv
#   3. counts                        -> data/final/SUMMARY.tsv
#   4. validation                    -> survey/corpus_validation.md, survey/corpus_validation/
#   5. one checksum over every file of data/final (two runs must print the same line)
# Nothing is downloaded, except that step 1 asks ka.wikipedia / Wikidata for the year of death
# of a Wikiquote author it has not seen before (answers are kept in
# survey/exclusions/wikiquote_author_lookup.tsv; with OFFLINE=1 nothing is asked and such an
# author counts as unknown = out). A source that changed (Voice of America fetched again, a
# new source) needs only its row in corpus_sources.tsv; then run this script again.
# About 3 minutes on the laptop.
#   bash build_corpus.sh [python]
set -euo pipefail
cd "$(dirname "$0")"
PY=${1:-../../.venv/bin/python}
R=..
C=$R/data/clean; F=$R/data/final; X=$R/survey/exclusions; W=$R/data/raw/wikimedia; D=20261201
export PYTHONHASHSEED=0

echo "=== 1. Wikiquote copyright filter"
$PY wikiquote_copyright.py "$W/kawikiquote-$D-pages-articles.xml.bz2" "$C/wikiquote" "$C/wikipedia_origin.tsv" "$X" \
    --wikisource "$C/wikisource/metadata.tsv" ${OFFLINE:+--offline}

echo "=== 1b. Legislative Herald documents with personal numbers"
$PY matsne_personal.py "$C/matsne" "$X/matsne_personal_drops.tsv"

echo "=== 2. selection and duplicate removal"
rm -rf "$F"; mkdir -p "$F"
$PY -u corpus_dedup.py "$C" "$F" corpus_sources.tsv "$X"

echo "=== 3. summary"
$PY corpus_summary.py "$F" > "$F/SUMMARY.tsv"; cat "$F/SUMMARY.tsv"

echo "=== 4. validation"
rm -rf "$R/survey/corpus_validation"
$PY corpus_validate.py "$F" "$R/survey/corpus_validation.md" --detail-dir "$R/survey/corpus_validation" \
    --notes "$R/survey/corpus_validation_notes.md"

echo "=== 5. checksum"
echo "data/final: $(cd "$F" && find . -type f | LC_ALL=C sort | xargs shasum -a 256 | shasum -a 256 | cut -d' ' -f1)"
echo "validation: $(cd "$R/survey" && find corpus_validation.md corpus_validation -type f | LC_ALL=C sort | xargs shasum -a 256 | shasum -a 256 | cut -d' ' -f1)"
echo "exclusions: $(cd "$X" && shasum -a 256 wikiquote_copyright_drops.tsv wikiquote_copyright.tsv wikiquote_authors.tsv corpus_manual_exclusions.tsv | shasum -a 256 | cut -d' ' -f1)"
