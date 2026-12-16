#!/bin/bash
#SBATCH --job-name=te_ocr_prep
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=48G
#SBATCH --time=04:00:00
#SBATCH --output=/scratch/pgopalan/telugu_base_model/logs/ocr_prep_%j.out
# Marks the training and validation lines and writes the alphabets. See prep_lines.py.
set -e
R=/scratch/pgopalan/telugu_base_model
cd $R/scripts/ocr
rm -rf $R/data/ocr/index
$R/tools/ocr-env/bin/python prep_lines.py $R/data/ocr/hf $R/data/raw/wikimedia/tewikisource-latest-pages-articles.xml.bz2 \
    $R/survey/ocr_benchmark/bench.json $R/data/ocr/index
