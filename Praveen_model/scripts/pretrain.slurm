#!/bin/bash
#SBATCH --job-name=pm_pretrain
#SBATCH --partition=gpuq
#SBATCH --qos=gpu
#SBATCH --gres=gpu:A100.80gb:1
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=03:00:00
#SBATCH --output=/scratch/pgopalan/Praveen_model/logs/pretrain_%x_%j.out
# Pre-train one base model of Praveen_model on one GPU. Hopper now wants the GPU type named
# (a plain gpu:1 is refused); the run needs about 20 GB, so --gres=gpu:A100.40gb:1 also works.
#     sbatch --job-name=<run> scripts/pretrain.slurm <language folder> <run> [options of pretrain.py]
# The model goes to <language folder>/models/<run>/. Submitting the same line again continues
# an interrupted run. Python (with PyTorch) comes from the virtual environment of an earlier
# project; it is only read.
set -e
module load gnu12/12.3.0 python/3.11.7-cx
R=/scratch/pgopalan/Praveen_model
PY=/scratch/pgopalan/project_Praveen/venv/bin/python
export PYTHONUNBUFFERED=1 HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false
L=$1; RUN=$2; shift 2
[ -n "$L" ] && [ -n "$RUN" ] || { echo "usage: pretrain.slurm <language folder> <run> [options]"; exit 1; }
echo "node: $(hostname)  job: $SLURM_JOB_ID  language: $L  run: $RUN  options: $@  started: $(date)"
nvidia-smi --query-gpu=name,memory.total,memory.used --format=csv
$PY $R/scripts/pretrain.py $R/$L/data/tokens/gemma-3-1b-pt $R/tokenizer/gemma-3-1b-pt $R/$L/models/$RUN "$@"
echo "finished: $(date)"
