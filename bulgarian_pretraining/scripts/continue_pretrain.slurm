#!/bin/bash
#SBATCH --job-name=bg_pretrain
#SBATCH --partition=gpuq
#SBATCH --qos=gpu
#SBATCH --gres=gpu:A100.80gb:1
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=1-00:00:00
#SBATCH --output=/scratch/pgopalan/bulgarian_pretraining/logs/pretrain_%x_%j.out
# Continue the pre-training of bul_100m on one GPU.
#     sbatch --job-name=<run> continue_pretrain.slurm <run> [options of continue_pretrain.py]
# The model goes to models/<run>/. Submitting the same line again continues an interrupted run.
# Python and the base model come from the Bulgarian project folder; they are only read.
set -e
module load gnu12/12.3.0 python/3.11.7-cx
R=/scratch/pgopalan/bulgarian_pretraining
PY=/scratch/pgopalan/project_Praveen/venv/bin/python
M=/scratch/pgopalan/project_Praveen/models/bul_100m
export PYTHONUNBUFFERED=1 HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false
RUN=$1; shift
[ -n "$RUN" ] || { echo "no run name given"; exit 1; }
cd $R/scripts
echo "node: $(hostname)  job: $SLURM_JOB_ID  run: $RUN  options: $@  started: $(date)"
nvidia-smi --query-gpu=name,memory.total,memory.used --format=csv
$PY continue_pretrain.py ${TOKENS:-$R/data/tokens/v1} $M $R/models/$RUN "$@"
echo "finished: $(date)"
