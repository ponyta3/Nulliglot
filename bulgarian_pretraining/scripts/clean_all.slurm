#!/bin/bash
#SBATCH --job-name=bg_clean
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=12
#SBATCH --mem=24G
#SBATCH --time=04:00:00
#SBATCH --output=/scratch/pgopalan/bulgarian_pretraining/logs/clean_all_%j.out
# Clean every Bulgarian source into data/clean/<source>/pages.jsonl.
R=/scratch/pgopalan/bulgarian_pretraining
export PATH=/scratch/pgopalan/tamil_base_model/tools/ocr-env/bin:$PATH
cd $R/scripts
W=$R/data/raw/wikimedia; T=$R/data/clean
echo "== wikisource"; python -u clean_wiki.py $W/bgwikisource-latest-pages-articles.xml.bz2 $T/wikisource wikisource --workers 4
echo "== wikinews"; python -u clean_wiki.py $W/bgwikinews-latest-pages-articles.xml.bz2 $T/wikinews wikinews --workers 4
echo "== parlamint"; python -u clean_parlamint.py $R/data/raw/parlamint/ParlaMint-BG.tgz $T/parlamint
echo "== wikipedia"; python -u clean_wiki.py $W/bgwiki-latest-pages-articles.xml.bz2 $T/wikipedia wikipedia --workers 11
