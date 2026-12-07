#!/bin/bash
#SBATCH --job-name=bg_explore
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=5
#SBATCH --mem=8G
#SBATCH --time=03:00:00
#SBATCH --output=/scratch/pgopalan/bulgarian_pretraining/logs/explore_wiki_%j.out
# Count templates, headings and translation credits in the five Bulgarian Wikimedia dumps.
R=/scratch/pgopalan/bulgarian_pretraining
export PATH=/scratch/pgopalan/tamil_base_model/tools/ocr-env/bin:$PATH
cd $R
for w in bgwiki bgwikisource bgwikibooks bgwikiquote bgwikinews; do
  python -u scripts/explore_wiki.py data/raw/wikimedia/$w-latest-pages-articles.xml.bz2 data/explore/$w > logs/explore_$w.txt 2>&1 &
done
wait
cat logs/explore_bg*.txt
