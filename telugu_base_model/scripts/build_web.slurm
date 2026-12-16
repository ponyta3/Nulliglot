#!/bin/bash
#SBATCH --job-name=te_web
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=8G
#SBATCH --time=01:00:00
#SBATCH --output=/scratch/pgopalan/telugu_base_model/logs/build_web_%j.out
# Clean the four web sources. Nothing is downloaded.
#   data/raw/{factly,auchithyam,sahithivani,blogs}  ->  data/clean/{factly,auchithyam,sahithivani,blogs}
# Uses only the Python standard library; the interpreter is the one installed for the Tamil
# project (read only).
set -e
R=/scratch/pgopalan/telugu_base_model
PY=/scratch/pgopalan/tamil_base_model/tools/ocr-env/bin/python
RAW=$R/data/raw; C=$R/data/clean
cd $R/scripts
rm -rf $C/factly $C/auchithyam $C/sahithivani $C/blogs; mkdir -p $C
date
echo "--- Factly posts with an English twin"; $PY factly_twins.py $RAW $C/factly_posts.tsv
echo "--- factly"; $PY clean_web.py $RAW $C/factly factly --twins $C/factly_posts.tsv
echo "--- auchithyam"; $PY clean_web.py $RAW $C/auchithyam auchithyam
echo "--- sahithivani"; $PY clean_web.py $RAW $C/sahithivani sahithivani
echo "--- blogs"; $PY clean_web.py $RAW $C/blogs blogs
for s in factly auchithyam sahithivani blogs; do echo "$s files: $(find $C/$s -name '*.txt' | wc -l)"; done
date
