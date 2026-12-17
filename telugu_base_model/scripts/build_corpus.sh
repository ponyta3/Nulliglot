#!/bin/bash
# Build the final Telugu corpus from the cleaned sources. Data only: no tokenizer, no split.
#   data/clean/<source>  +  scripts/corpus_sources.tsv  ->  data/final/
#   1. selection, duplicate removal, post-filters -> data/final/<source>/<doc>.txt, dedup_stats.tsv,
#      dedup_docs.tsv, dedup_removed.tsv, selection.tsv, postfilter_stats.tsv
#   2. word count by source (count_words.py, Telugu-letter rule) -> data/final/SUMMARY.tsv
#   3. validation                    -> survey/corpus_validation.md, survey/corpus_validation/
#   4. one checksum over every file of data/final (two runs must print the same line)
# Nothing is downloaded. A changed or new source needs only its row in corpus_sources.tsv.
#   bash build_corpus.sh [python]
set -euo pipefail
cd "$(dirname "$0")"
PY=${1:-../../.venv/bin/python}
R=..
C=$R/data/clean; F=$R/data/final
export PYTHONHASHSEED=0

echo "=== 1. selection and duplicate removal  $(date '+%F %T')"
rm -rf "$F"; mkdir -p "$F" "$R/survey/exclusions"
$PY -u corpus_dedup.py "$C" "$F" corpus_sources.tsv "$R/survey/exclusions"

echo "=== 2. word count  $(date '+%F %T')"
$PY count_words.py "$F" "$F/SUMMARY.tsv"

echo "=== 3. validation  $(date '+%F %T')"
rm -rf "$R/survey/corpus_validation"
$PY corpus_validate.py "$F" "$R/survey/corpus_validation.md" --detail-dir "$R/survey/corpus_validation" \
    --notes "$R/survey/corpus_validation_notes.md" --jobs 12

echo "=== 4. checksum  $(date '+%F %T')"
if command -v sha256sum >/dev/null; then SHA="sha256sum"; else SHA="shasum -a 256"; fi
echo "data/final: $(cd "$F" && find . -type f | LC_ALL=C sort | xargs $SHA | $SHA | cut -d' ' -f1)"
