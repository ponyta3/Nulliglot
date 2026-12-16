#!/bin/bash
#SBATCH --job-name=te_ocr_books
#SBATCH --partition=gpuq
#SBATCH --qos=gpu
#SBATCH --gres=gpu:A100.40gb:1
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=12
#SBATCH --mem=64G
#SBATCH --time=12:00:00
#SBATCH --output=/scratch/pgopalan/telugu_base_model/logs/ocr_books_%x_%j.out
# Cut and read every page of a set of books.   sbatch --export=ALL,SET=sample ocr_books.slurm
# The job can be run again: books already read are skipped.
set -e
R=/scratch/pgopalan/telugu_base_model
cd $R/scripts/ocr
$R/tools/ocr-env/bin/python -c 'import pymupdf' 2>/dev/null || $R/tools/ocr-env/bin/pip install --quiet pymupdf
$R/tools/ocr-env/bin/python -u ocr_books.py --pdf $R/data/ocr/books/$SET/pdf --a $R/models/ocr/${A:-a1} --b $R/models/ocr/${B:-b1} \
  --out $R/data/ocr/books/$SET/lines --workers 11 ${EXTRA:-}
