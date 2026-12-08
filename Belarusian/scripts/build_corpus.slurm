#!/bin/bash
#SBATCH --job-name=be_corpus
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=24G
#SBATCH --time=02:00:00
#SBATCH --output=/scratch/pgopalan/Belarusian/logs/build_corpus_%j.out
# Rebuild the Belarusian corpus on Hopper and write the validation report. Data only: no
# tokenizer, no split, no model. Nothing is downloaded: data/raw is copied from the laptop
# first (download_sources.py skips files that are present).
#   data/raw/{wikimedia,knihi}  ->  data/clean, data/final, survey/validation.md
# The interpreter is the one installed for the Tamil project (read only; standard library
# and numpy). The last lines of the log give the checksum of data/final; it must be the
# same as on the laptop.
set -euo pipefail
R=/scratch/pgopalan/Belarusian
PY=/scratch/pgopalan/tamil_base_model/tools/ocr-env/bin/python
cd $R/scripts
date
bash build_corpus.sh $PY 8
$PY corpus_validate.py $R/data/final $R/survey/validation.md
date
