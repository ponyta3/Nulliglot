#!/bin/bash
#SBATCH --job-name=ta_instruct
#SBATCH --partition=gpuq
#SBATCH --qos=gpu
#SBATCH --gres=gpu:A100.40gb:1
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=02:00:00
#SBATCH --output=/scratch/pgopalan/tamil_base_model/logs/instruct_%x_%j.out
# Fine-tune the Tamil base model into the instruction model on one GPU.
#     sbatch --job-name=<run> finetune_instruct.slurm <run> [options of finetune_instruct.py]
# Reads data/instruct/$SET/ (default set; SET=set_qa sbatch ... for the set with IndicQA) and the base model models/$BASE/best; the model goes to
# models_instruct/<run>/.
# Python comes from the virtual environment of the Bulgarian project; it is only read.
set -e
module load gnu12/12.3.0 python/3.11.7-cx
R=/scratch/pgopalan/tamil_base_model
PY=/scratch/pgopalan/project_Praveen/venv/bin/python
BASE=${BASE:-h_24L_wd08_lr1e3_ep24}
SET=${SET:-set}
export PYTHONUNBUFFERED=1 HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false
RUN=$1; shift
[ -n "$RUN" ] || { echo "no run name given"; exit 1; }
cd $R/scripts
echo "node: $(hostname)  job: $SLURM_JOB_ID  run: $RUN  base: $BASE  set: $SET  options: $@  started: $(date)"
nvidia-smi --query-gpu=name,memory.total,memory.used --format=csv
$PY finetune_instruct.py $R/data/instruct/$SET $R/models/$BASE/best $R/models_instruct/$RUN "$@"
echo "finished: $(date)"
