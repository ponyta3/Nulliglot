#!/bin/bash
#SBATCH --job-name=hi_ocr_prep
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=16G
#SBATCH --time=01:00:00
#SBATCH --output=/scratch/pgopalan/Hindi/logs/ocr_prep_%j.out
# Marks the training and validation lines and writes the alphabets. See prep_lines.py.
#   sbatch [--export=ALL,INDEX=index_pilot] prep_lines.slurm
set -e
R=/scratch/pgopalan/Hindi
cd $R/scripts/ocr
/scratch/pgopalan/telugu_base_model/tools/ocr-env/bin/python prep_lines.py $R/data/ocr/lines $R/data/ocr/${INDEX:-index}
