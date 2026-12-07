#!/bin/bash
#SBATCH --job-name=bg_dl
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=4G
#SBATCH --time=06:00:00
#SBATCH --output=/scratch/pgopalan/bulgarian_pretraining/logs/download_sources_%j.out
# Download the raw files of the Bulgarian sources (survey/sources.md) into data/raw/.
R=/scratch/pgopalan/bulgarian_pretraining
export PATH=/scratch/pgopalan/tamil_base_model/tools/ocr-env/bin:$PATH
cd $R
python -u scripts/download_sources.py data/raw $SOURCES
du -sh data/raw/*
