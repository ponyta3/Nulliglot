#!/bin/bash
#SBATCH --job-name=hi_ocr_agree
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=48G
#SBATCH --time=02:00:00
#SBATCH --output=/scratch/pgopalan/Hindi/logs/ocr_agree_%j.out
# Agreement of readers A and B on the test and validation lines (CPU is enough for a few thousand lines).
set -e
R=/scratch/pgopalan/Hindi
cd $R/scripts/ocr
/scratch/pgopalan/telugu_base_model/tools/ocr-env/bin/python -u agree_test.py --a $R/models/ocr/a1 --b $R/models/ocr/b1 \
  --hf $R/data/ocr/lines --index $R/data/ocr/index --out $R/models/ocr/agree_a1_b1
