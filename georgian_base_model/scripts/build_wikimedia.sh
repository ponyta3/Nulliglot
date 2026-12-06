#!/bin/bash
# Rebuild the cleaned Georgian Wikipedia, Wikibooks and Wikiquote from the raw dumps.
#   data/raw/wikimedia  ->  data/clean/wikipedia_origin.tsv
#                           data/clean/{wikipedia,wikibooks,wikiquote}/
#                           survey/exclusions/{kawiki,kawikibooks,kawikiquote}_excluded.tsv
# Nothing is downloaded unless a dump file is missing (download_sources.py skips files that
# are present). Uses only the Python standard library. About 4 minutes on the laptop.
# (Wikisource is cleaned by clean_wikisource.py, which has its own steps.)
#   bash build_wikimedia.sh [python]
set -euo pipefail
cd "$(dirname "$0")"
PY=${1:-../../.venv/bin/python}
R=..
W=$R/data/raw/wikimedia; C=$R/data/clean; X=$R/survey/exclusions; D=20261201
mkdir -p "$C" "$X"
$PY download_sources.py $R/data/raw wikimedia
rm -rf "$C/wikipedia" "$C/wikibooks" "$C/wikiquote"
$PY wikipedia_origin.py "$W" "$C/wikipedia_origin.tsv" > "$C/wikipedia_origin.log" 2>&1
$PY clean_wikipedia.py "$W/kawiki-$D-pages-articles.xml.bz2" "$C/wikipedia" "$C/wikipedia_origin.tsv" \
    "$X/kawiki_excluded.tsv" --project wikipedia --min-words 30 > "$C/wikipedia.log" 2>&1
$PY clean_wikipedia.py "$W/kawikibooks-$D-pages-articles.xml.bz2" "$C/wikibooks" none \
    "$X/kawikibooks_excluded.tsv" --project wikibooks --min-words 30 > "$C/wikibooks.log" 2>&1
$PY clean_wikipedia.py "$W/kawikiquote-$D-pages-articles.xml.bz2" "$C/wikiquote" none \
    "$X/kawikiquote_excluded.tsv" --project wikiquote --min-words 30 > "$C/wikiquote.log" 2>&1
for s in wikipedia wikibooks wikiquote; do
  echo "--- $s: $(find "$C/$s" -name '*.txt' | wc -l | tr -d ' ') files"; cat "$C/$s/SUMMARY.tsv"
done
