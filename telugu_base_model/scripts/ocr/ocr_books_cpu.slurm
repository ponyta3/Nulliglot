#!/bin/bash
#SBATCH --job-name=te_ocr_books_cpu
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=12
#SBATCH --mem=64G
#SBATCH --time=03:00:00
#SBATCH --output=/scratch/pgopalan/telugu_base_model/logs/ocr_books_%x_%j.out
# The same on a CPU node, for a test on a few books.   sbatch --export=ALL,SET=smoke ocr_books_cpu.slurm
# The job can be run again: books already read are skipped.
set -e
R=/scratch/pgopalan/telugu_base_model
cd $R/scripts/ocr
$R/tools/ocr-env/bin/python -c 'import pymupdf' 2>/dev/null || $R/tools/ocr-env/bin/pip install --quiet pymupdf
$R/tools/ocr-env/bin/python -u ocr_books.py --pdf $R/data/ocr/books/$SET/pdf --a $R/models/ocr/${A:-a1} --b $R/models/ocr/${B:-b1} \
  --out $R/data/ocr/books/$SET/lines --workers 11 ${EXTRA:-}
