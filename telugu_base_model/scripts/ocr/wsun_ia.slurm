#!/bin/bash
#SBATCH --job-name=te_wsun_ia
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=16G
#SBATCH --time=24:00:00
#SBATCH --output=/scratch/pgopalan/telugu_base_model/logs/wsun_ia_%j.out
# Get the Wikisource scans from the Internet Archive where the same scan is kept there (all sets).
#   sbatch wsun_ia.slurm          The job can be run again: saved books are skipped.
set -e
R=/scratch/pgopalan/telugu_base_model
S=$R/survey/wikisource_unproofread
$R/tools/ocr-env/bin/python -u $R/scripts/ocr/wsun_ia.py $S/files.tsv $S/pages_wanted.tsv $R/data/ocr/books $S/ia_match.tsv
