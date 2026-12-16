#!/bin/bash
#SBATCH --job-name=te_font
#SBATCH --partition=normal
#SBATCH --cpus-per-task=8
#SBATCH --mem=24G
#SBATCH --time=06:00:00
#SBATCH --output=/scratch/pgopalan/telugu_base_model/logs/font_%x_%j.out
# Convert the old-font PDFs of one source to Unicode text.
#   sbatch --export=ALL,SRC=ammanudi convert_all.slurm
set -euo pipefail
B=/scratch/pgopalan/telugu_base_model
module load gnu12/12.3.0 python/3.11.7-cx
ENV=$B/tools/pdf-env
if [ ! -x $ENV/bin/python ]; then
  python -m venv $ENV
  $ENV/bin/pip install --quiet --upgrade pip
  $ENV/bin/pip install --quiet pymupdf fonttools
fi
$ENV/bin/python -c "import pymupdf, fontTools; print('pymupdf', pymupdf.__version__, 'fonttools', fontTools.version)"
cd $B/scripts/font_conversion
$ENV/bin/python -I convert_all.py $B/data/raw/$SRC $B/data/interim/$SRC --workers 8
