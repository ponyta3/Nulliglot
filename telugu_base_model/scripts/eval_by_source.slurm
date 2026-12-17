#!/bin/bash
#SBATCH --job-name=te_eval_src
#SBATCH --partition=gpuq
#SBATCH --qos=gpu
#SBATCH --gres=gpu:1
#SBATCH --exclude=gpu[013-014,020-021]   # A100 80 GB or 40 GB; these four nodes only have small GPU slices
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=02:00:00
#SBATCH --output=/scratch/pgopalan/telugu_base_model/logs/eval_by_source_%j.out
# Score a trained run on the validation split per source (eval_by_source.py).
#     sbatch eval_by_source.slurm <run>          -> models/<run>/val_by_source.tsv (best checkpoint)
# The test split is not scored here.
set -e
module load gnu12/12.3.0 python/3.11.7-cx
R=/scratch/pgopalan/telugu_base_model
PY=/scratch/pgopalan/project_Praveen/venv/bin/python
export PYTHONUNBUFFERED=1 HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false
RUN=$1; [ -n "$RUN" ] || { echo "no run name given"; exit 1; }
cd $R/scripts
echo "node: $(hostname)  job: $SLURM_JOB_ID  run: $RUN  started: $(date)"
$PY eval_by_source.py $R/models/$RUN/best $R/data/tokens/bpe_32000 $R/data/splits $R/data/final $R/models/$RUN/val_by_source.tsv --split val
echo "finished: $(date)"
