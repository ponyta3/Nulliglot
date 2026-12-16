#!/bin/bash
#SBATCH --job-name=te_wsun_fetch
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=16G
#SBATCH --time=24:00:00
#SBATCH --output=/scratch/pgopalan/telugu_base_model/logs/wsun_fetch_%x_%j.out
# Download the Wikisource scans of one set, cut down to the pages to read.
#   sbatch --export=ALL,SET=wsun1 wsun_fetch.slurm          (KIND=pdf or djvu for one kind of file,
#   ONLY=<identifier> for one book, OUT=<dir> for another folder)
#   KIND=pictures fetches every book as page pictures; FILES=<table> gives another list of books.
# The job can be run again: books already saved are skipped.
set -e
R=/scratch/pgopalan/telugu_base_model
S=$R/survey/wikisource_unproofread
$R/tools/ocr-env/bin/python -c 'import pymupdf' 2>/dev/null || $R/tools/ocr-env/bin/pip install --quiet pymupdf
$R/tools/ocr-env/bin/python -u $R/scripts/ocr/wsun_fetch.py ${FILES:-$S/files.tsv} $S/pages_wanted.tsv $SET ${OUT:-$R/data/ocr/books/$SET/pdf} ${KIND:-all} ${ONLY:-}
