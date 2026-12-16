#!/bin/bash
#SBATCH --job-name=te_dl
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=4G
#SBATCH --time=06:00:00
#SBATCH --output=/scratch/pgopalan/telugu_base_model/logs/download_sources_%j.out
# Download raw source files into data/raw/. Uses only the Python standard library; the
# interpreter is the one already installed for the Tamil project (read only).
R=/scratch/pgopalan/telugu_base_model
PY=/scratch/pgopalan/tamil_base_model/tools/ocr-env/bin/python
cd $R
$PY -u scripts/download_sources.py data/raw $SOURCES
du -sh data/raw/*
ls -la data/raw/wikimedia
