#!/bin/bash
#SBATCH --job-name=te_ocr_smoke
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=6
#SBATCH --mem=48G
#SBATCH --time=01:30:00
#SBATCH --output=/scratch/pgopalan/telugu_base_model/logs/ocr_smoke_%j.out
# Thirty steps of each reader on a CPU, to test the code before a GPU is asked for.
set -e
R=/scratch/pgopalan/telugu_base_model
cd $R/scripts/ocr
rm -rf $R/models/ocr/smoke_A $R/models/ocr/smoke_B
for r in A B; do
  $R/tools/ocr-env/bin/python -u train_ocr.py --reader $r --hf $R/data/ocr/hf --index $R/data/ocr/index --out $R/models/ocr/smoke_$r --smoke
done
rm -rf $R/models/ocr/smoke_A $R/models/ocr/smoke_B
