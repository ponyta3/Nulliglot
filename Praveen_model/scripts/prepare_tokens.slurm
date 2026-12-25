#!/bin/bash
#SBATCH --job-name=pm_tokens
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=16
#SBATCH --mem=48G
#SBATCH --time=04:00:00
#SBATCH --output=/scratch/pgopalan/Praveen_model/logs/prepare_tokens_%x_%j.out
# Tokenize the filtered text of one language with the Gemma 3 tokenizer and cut the token budget.
#     sbatch --job-name=<language folder> scripts/prepare_tokens.slurm <language folder>
set -e
module load gnu12/12.3.0 python/3.11.7-cx
R=/scratch/pgopalan/Praveen_model
export PYTHONUNBUFFERED=1 TOKENIZERS_PARALLELISM=true RAYON_NUM_THREADS=$SLURM_CPUS_PER_TASK
echo "node: $(hostname)  job: $SLURM_JOB_ID  options: $@  started: $(date)"
$R/venv/bin/python $R/scripts/prepare_tokens.py "$@"
echo "finished: $(date)"
