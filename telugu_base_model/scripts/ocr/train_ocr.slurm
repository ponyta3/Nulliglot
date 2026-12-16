#!/bin/bash
#SBATCH --job-name=te_ocr
#SBATCH --partition=gpuq
#SBATCH --qos=gpu
#SBATCH --gres=gpu:A100.40gb:1
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=10
#SBATCH --mem=64G
#SBATCH --time=24:00:00
#SBATCH --output=/scratch/pgopalan/telugu_base_model/logs/ocr_%x_%j.out
# Train one Telugu-only line reader from scratch. See train_ocr.py.
#   sbatch --job-name=te_ocr_A --export=ALL,READER=A,RUN=a1 train_ocr.slurm
#   sbatch --job-name=te_ocr_B --export=ALL,READER=B,RUN=b1 train_ocr.slurm
# EXTRA carries further options, e.g. EXTRA="--steps 3000 --eval-every 500".
# Submitting the same command again continues a stopped run.
set -e
R=/scratch/pgopalan/telugu_base_model
cd $R/scripts/ocr
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
$R/tools/ocr-env/bin/python -u train_ocr.py --reader $READER --hf $R/data/ocr/hf --index $R/data/ocr/index \
    --out $R/models/ocr/$RUN --workers 8 $EXTRA
