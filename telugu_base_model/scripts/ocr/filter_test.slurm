#!/bin/bash
#SBATCH --job-name=te_ocr_filter
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=12
#SBATCH --mem=64G
#SBATCH --time=04:00:00
#SBATCH --output=/scratch/pgopalan/telugu_base_model/logs/ocr_filter_%j.out
# Agreement plus confidence limits for readers A and B on the test and validation lines.
set -e
R=/scratch/pgopalan/telugu_base_model
cd $R/scripts/ocr
$R/tools/ocr-env/bin/python -u filter_test.py --a $R/models/ocr/${A:-a1} --b $R/models/ocr/${B:-b1} \
  --hf $R/data/ocr/hf --index $R/data/ocr/index --out $R/models/ocr/filter_${A:-a1}_${B:-b1}
