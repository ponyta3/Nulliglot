#!/bin/bash
#SBATCH --job-name=ta_test
#SBATCH --partition=gpuq
#SBATCH --qos=gpu
#SBATCH --gres=gpu:A100.40gb:1
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=00:30:00
#SBATCH --output=/scratch/pgopalan/tamil_base_model/logs/test_%x_%j.out
# Final test of a pre-trained model on the held-out test split (run once, on the chosen model).
#     sbatch test_model.slurm <run>
# Reads models/<run>/best and writes test.json and test_samples.txt to models/<run>/.
# Python comes from the virtual environment of the Bulgarian project; it is only read.
set -e
module load gnu12/12.3.0 python/3.11.7-cx
R=/scratch/pgopalan/tamil_base_model
PY=/scratch/pgopalan/project_Praveen/venv/bin/python
export PYTHONUNBUFFERED=1 HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false
RUN=$1
[ -n "$RUN" ] || { echo "no run name given"; exit 1; }
cd $R/scripts
echo "node: $(hostname)  job: $SLURM_JOB_ID  run: $RUN  started: $(date)"
$PY test_model.py $R/data/tokens/bpe_32000 $R/models/$RUN/best $R/models/$RUN
echo "finished: $(date)"
