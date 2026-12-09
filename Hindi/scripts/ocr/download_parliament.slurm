#!/bin/bash
#SBATCH --job-name=hi_parl_dl
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=4G
#SBATCH --time=4-00:00:00
#SBATCH --output=/scratch/pgopalan/Hindi/logs/download_parliament_%j.out
# Lok Sabha debate scans, 1952 to 1965 (about 12,457 records, about 42 GB).
# Can be submitted again: files already saved are skipped.
#   sbatch --export=ALL,FIRST=1954 download_parliament.slurm   starts the listing at a later year.
set -e
R=/scratch/pgopalan/Hindi
/scratch/pgopalan/telugu_base_model/tools/ocr-env/bin/python -u $R/scripts/ocr/download_parliament.py $R/data/raw/parliament ${FIRST:-1952} ${LAST:-1965}
