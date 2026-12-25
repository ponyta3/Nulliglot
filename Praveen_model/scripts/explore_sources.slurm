#!/bin/bash
#SBATCH --job-name=pm_explore
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=16
#SBATCH --mem=48G
#SBATCH --time=04:00:00
#SBATCH --output=/scratch/pgopalan/Praveen_model/logs/explore_sources_%x_%j.out
# Count documents per site and search for machine-translation phrases in one language.
#     sbatch --job-name=<language folder> scripts/explore_sources.slurm <language folder>
set -e
module load gnu12/12.3.0 python/3.11.7-cx
R=/scratch/pgopalan/Praveen_model
export PYTHONUNBUFFERED=1
echo "node: $(hostname)  job: $SLURM_JOB_ID  language: $1  started: $(date)"
$R/venv/bin/python $R/scripts/explore_sources.py "$1"
echo "finished: $(date)"
