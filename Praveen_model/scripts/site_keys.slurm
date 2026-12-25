#!/bin/bash
#SBATCH --job-name=pm_sites
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=16
#SBATCH --mem=32G
#SBATCH --time=02:00:00
#SBATCH --output=/scratch/pgopalan/Praveen_model/logs/site_keys_%j.out
# Count documents per site in the four languages (scripts/site_keys.py).
set -e
module load gnu12/12.3.0 python/3.11.7-cx
R=/scratch/pgopalan/Praveen_model
export PYTHONUNBUFFERED=1
echo "node: $(hostname)  job: $SLURM_JOB_ID  started: $(date)"
$R/venv/bin/python $R/scripts/site_keys.py
echo "finished: $(date)"
