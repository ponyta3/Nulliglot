#!/bin/bash
#SBATCH --job-name=ta_gen
#SBATCH --partition=gpuq
#SBATCH --qos=gpu
#SBATCH --gres=gpu:A100.40gb:1
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=00:45:00
#SBATCH --output=/scratch/pgopalan/tamil_base_model/logs/gen_%x_%j.out
# Compare generation settings of the Tamil instruction model on one GPU (validation rows only).
#     sbatch gen_settings.slurm <run> <out_name> [options of gen_settings.py]
# Reads models_instruct/<run>/best and data/instruct/$SET/ (default set); writes models_instruct/<run>/<out_name>/.
# Python comes from the virtual environment of the Bulgarian project; it is only read.
set -e
module load gnu12/12.3.0 python/3.11.7-cx
R=/scratch/pgopalan/tamil_base_model
PY=/scratch/pgopalan/project_Praveen/venv/bin/python
export PYTHONUNBUFFERED=1 HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false
RUN=$1; OUT=$2; shift 2
[ -n "$RUN" ] && [ -n "$OUT" ] || { echo "usage: gen_settings.slurm <run> <out_name>"; exit 1; }
cd $R/scripts
echo "node: $(hostname)  job: $SLURM_JOB_ID  run: $RUN  out: $OUT  options: $@  started: $(date)"
$PY gen_settings.py $R/data/instruct/${SET:-set} $R/models_instruct/$RUN/best $R/models_instruct/$RUN/$OUT "$@"
echo "finished: $(date)"
