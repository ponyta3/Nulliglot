#!/bin/bash
#SBATCH --job-name=hi_ocr
#SBATCH --partition=gpuq
#SBATCH --qos=gpu
#SBATCH --gres=gpu:A100.40gb:1
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=10
#SBATCH --mem=64G
#SBATCH --time=24:00:00
#SBATCH --output=/scratch/pgopalan/Hindi/logs/ocr_%x_%j.out
# Train one Hindi-only line reader from scratch. See train_ocr.py.
#   sbatch --job-name=hi_ocr_A --export=ALL,READER=A,RUN=a1 train_ocr.slurm
#   sbatch --job-name=hi_ocr_B --export=ALL,READER=B,RUN=b1 train_ocr.slurm
# INDEX names the folder written by prep_lines.py (default index).
# EXTRA carries further options, e.g. EXTRA="--steps 3000 --eval-every 500".
# Submitting the same command again continues a stopped run.
set -e
R=/scratch/pgopalan/Hindi
cd $R/scripts/ocr
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
/scratch/pgopalan/telugu_base_model/tools/ocr-env/bin/python -u train_ocr.py --reader $READER --hf $R/data/ocr/lines \
    --index $R/data/ocr/${INDEX:-index} --out $R/models/ocr/$RUN --workers 8 $EXTRA
