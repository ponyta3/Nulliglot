#!/bin/bash
#SBATCH --job-name=te_ocr_fetch
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=8G
#SBATCH --time=12:00:00
#SBATCH --output=/scratch/pgopalan/telugu_base_model/logs/ocr_fetch_%j.out
# Download the scan PDFs of a list of books.   sbatch --export=ALL,SET=sample ocr_fetch.slurm
set -e
R=/scratch/pgopalan/telugu_base_model
module load gnu12/12.3.0 python/3.11.7-cx
python -u $R/scripts/ocr/ocr_fetch.py $R/data/ocr/books/$SET/books.tsv $R/data/ocr/books/$SET/pdf
