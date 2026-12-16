#!/bin/bash
#SBATCH --job-name=te_ocr_djvu
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=4G
#SBATCH --time=02:00:00
#SBATCH --output=/scratch/pgopalan/telugu_base_model/logs/ocr_djvu_%j.out
# Page pictures of the one test book that is a DjVu file on Telugu Wikisource.
set -e
R=/scratch/pgopalan/telugu_base_model
cd $R/scripts/ocr
$R/tools/pdf-env/bin/python -u bench_pages.py djvu $R/data/ocr/bench_pages
