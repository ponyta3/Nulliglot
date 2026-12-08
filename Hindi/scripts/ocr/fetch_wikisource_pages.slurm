#!/bin/bash
#SBATCH --job-name=hi_ws_pages
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=4G
#SBATCH --time=3-00:00:00
#SBATCH --output=/scratch/pgopalan/Hindi/logs/fetch_wikisource_pages_%j.out
# Proofread Hindi Wikisource pages (picture and text) for training a Hindi-only OCR reader.
# Can be submitted again: pages already saved are skipped.
set -e
R=/scratch/pgopalan/Hindi
/scratch/pgopalan/telugu_base_model/tools/ocr-env/bin/python -u $R/scripts/ocr/fetch_wikisource_pages.py $R/survey/ocr/wikisource_books.tsv $R/data/ocr/wikisource_pages 40
