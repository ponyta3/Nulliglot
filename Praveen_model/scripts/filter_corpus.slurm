#!/bin/bash
#SBATCH --job-name=pm_filter
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=24
#SBATCH --mem=64G
#SBATCH --time=12:00:00
#SBATCH --output=/scratch/pgopalan/Praveen_model/logs/filter_%x_%j.out
# Filter the FineWeb-2 documents of one language (scripts/filter_corpus.py).
#     sbatch --job-name=<name> scripts/filter_corpus.slurm <language folder> [options of filter_corpus.py]
# Submitting the same line again continues an interrupted run.
set -e
module load gnu12/12.3.0 python/3.11.7-cx
R=/scratch/pgopalan/Praveen_model
export PYTHONUNBUFFERED=1 OMP_NUM_THREADS=1
echo "node: $(hostname)  job: $SLURM_JOB_ID  options: $@  started: $(date)"
$R/venv/bin/python $R/scripts/filter_corpus.py "$@"
echo "finished: $(date)"
