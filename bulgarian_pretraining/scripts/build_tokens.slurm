#!/bin/bash
#SBATCH --job-name=bg_tokens
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=16
#SBATCH --mem=48G
#SBATCH --time=04:00:00
#SBATCH --output=/scratch/pgopalan/bulgarian_pretraining/logs/build_tokens_%j.out
# Duplicates, split and token files for the whole corpus; then a small copy and a two-step
# run of the training script on the CPU, as a test of the code before a GPU is asked for.
set -e
module load gnu12/12.3.0 python/3.11.7-cx
R=/scratch/pgopalan/bulgarian_pretraining
PY=/scratch/pgopalan/project_Praveen/venv/bin/python
M=/scratch/pgopalan/project_Praveen/models/bul_100m
export PYTHONUNBUFFERED=1 HF_HUB_OFFLINE=1 RAYON_NUM_THREADS=16
cd $R/scripts
echo "== full corpus"; $PY build_tokens.py $R/data/clean $M $R/data/tokens/v1
echo "== test copy (300 documents per source)"; $PY build_tokens.py $R/data/clean $M $R/data/tokens/test300 --limit-docs 300
echo "== two training steps on the CPU"
$PY continue_pretrain.py $R/data/tokens/test300 $M $R/models/cpu_smoke_$SLURM_JOB_ID --device cpu --max-steps 2 \
    --batch-size 2 --grad-accum 1 --eval-batch 8 --eval-every 2 --log-every 1 --epochs 1
