#!/bin/bash
#SBATCH --job-name=bg_cleantest
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=16G
#SBATCH --time=02:00:00
#SBATCH --output=/scratch/pgopalan/bulgarian_pretraining/logs/clean_test_%j.out
# Test of the cleaners: 20,000 Wikipedia pages, all of Wikisource, Wikinews and the transcripts.
R=/scratch/pgopalan/bulgarian_pretraining
export PATH=/scratch/pgopalan/tamil_base_model/tools/ocr-env/bin:$PATH
cd $R/scripts
W=$R/data/raw/wikimedia; T=$R/data/clean_test
echo "== wikipedia (first 20,000 pages)"; python -u clean_wiki.py $W/bgwiki-latest-pages-articles.xml.bz2 $T/wikipedia wikipedia --workers 7 --limit 20000
echo "== wikisource"; python -u clean_wiki.py $W/bgwikisource-latest-pages-articles.xml.bz2 $T/wikisource wikisource --workers 4
echo "== wikinews"; python -u clean_wiki.py $W/bgwikinews-latest-pages-articles.xml.bz2 $T/wikinews wikinews --workers 4
echo "== parlamint"; python -u clean_parlamint.py $R/data/raw/parlamint/ParlaMint-BG.tgz $T/parlamint
