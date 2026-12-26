#!/bin/bash
#SBATCH --job-name=pm_eval
#SBATCH --partition=contrib-gpuq
#SBATCH --qos=cs_dept
#SBATCH --gres=gpu:3g.40gb:1
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=01:00:00
#SBATCH --output=/scratch/pgopalan/Praveen_model/logs/eval_%x_%j.out
# Measure a finished base model on its held-out slice and on the whole filtered FineWeb-2 test
# split. Nothing is trained. A 40 GB slice of a GPU is enough.
#     sbatch --job-name=<name> scripts/eval_test.slurm <language folder> <run> [options of eval_test.py]
# The result goes to <language folder>/models/<run>/test_eval.json.
set -e
module load gnu12/12.3.0 python/3.11.7-cx
R=/scratch/pgopalan/Praveen_model
PY=/scratch/pgopalan/project_Praveen/venv/bin/python
export PYTHONUNBUFFERED=1 HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false
L=$1; RUN=$2; shift 2
[ -n "$L" ] && [ -n "$RUN" ] || { echo "usage: eval_test.slurm <language folder> <run> [options]"; exit 1; }
echo "node: $(hostname)  job: $SLURM_JOB_ID  language: $L  run: $RUN  options: $@  started: $(date)"
nvidia-smi --query-gpu=name,memory.total,memory.used --format=csv
$PY $R/scripts/eval_test.py $R/$L/data/tokens/gemma-3-1b-pt $R/$L/models/$RUN/final $R/$L/models/$RUN/test_eval.json "$@"
echo "finished: $(date)"
