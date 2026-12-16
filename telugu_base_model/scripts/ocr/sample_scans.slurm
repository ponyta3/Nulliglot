#!/bin/bash
#SBATCH --job-name=te_ocr_scans
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=02:00:00
#SBATCH --output=/scratch/pgopalan/telugu_base_model/logs/ocr_scans_%j.out
# A few pages of Digital Library of India scans: fetch, cut into lines, read with both readers.
set -e
R=/scratch/pgopalan/telugu_base_model
cd $R/scripts/ocr
$R/tools/pdf-env/bin/python -u sample_scans.py $R/data/ocr/sample_scans
$R/tools/ocr-env/bin/python -u scan_test.py --pages $R/data/ocr/sample_scans/png --a $R/models/ocr/a1 --b $R/models/ocr/b1 --out $R/data/ocr/sample_scans/test_${RUN:-v1}
