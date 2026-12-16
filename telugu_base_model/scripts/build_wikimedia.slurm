#!/bin/bash
#SBATCH --job-name=te_wiki
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=24G
#SBATCH --time=03:00:00
#SBATCH --output=/scratch/pgopalan/telugu_base_model/logs/build_wikimedia_%j.out
# Clean the four Telugu Wikimedia dumps. Nothing is downloaded.
#   data/raw/wikimedia  ->  data/clean/{wikisource,wikipedia,wikibooks,wikiquote}
# Uses only the Python standard library; the interpreter is the one installed for the Tamil
# project (read only).
set -e
R=/scratch/pgopalan/telugu_base_model
PY=/scratch/pgopalan/tamil_base_model/tools/ocr-env/bin/python
W=$R/data/raw/wikimedia; C=$R/data/clean; X=$R/survey/exclusions
cd $R/scripts
rm -rf $C/wikisource $C/wikipedia $C/wikibooks $C/wikiquote; mkdir -p $C
date
$PY clean_wikisource.py $W/tewikisource-latest-pages-articles.xml.bz2 $C/wikisource $X/tewikisource_flags.tsv > $C/wikisource.log 2>&1 &
$PY clean_wikipedia.py $W/tewikibooks-latest-pages-articles.xml.bz2 $C/wikibooks none --min-words 30 --no-title > $C/wikibooks.log 2>&1 &
$PY clean_wikipedia.py $W/tewikiquote-latest-pages-articles.xml.bz2 $C/wikiquote none --min-words 30 > $C/wikiquote.log 2>&1 &
$PY wikipedia_origin.py $W $C/wikipedia_origin.tsv > $C/wikipedia_origin.log 2>&1
$PY clean_wikipedia.py $W/tewiki-latest-pages-articles.xml.bz2 $C/wikipedia $C/wikipedia_origin.tsv > $C/wikipedia.log 2>&1
wait
for f in wikisource wikipedia_origin wikipedia wikibooks wikiquote; do echo "--- $f"; cut -c1-1500 $C/$f.log; done
for s in wikisource wikipedia wikibooks wikiquote; do echo "$s files: $(find $C/$s -name '*.txt' | wc -l)"; done
date
