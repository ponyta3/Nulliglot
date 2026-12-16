#!/bin/bash
#SBATCH --job-name=te_rxr_xm
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=8G
#SBATCH --time=01:00:00
#SBATCH --output=/scratch/pgopalan/telugu_base_model/logs/rxr_xm3600_%j.out
# Telugu directions of Room-Across-Room (one per path) and Telugu captions of Crossmodal-3600.
#   sbatch clean_rxr_xm3600.slurm
#   -> data/raw/rxr, data/raw/xm3600 -> data/clean/rxr, data/clean/xm3600
set -e
R=/scratch/pgopalan/telugu_base_model
module load gnu12/12.3.0 python/3.11.7-cx
cd $R/scripts
date
$R/tools/pdf-env/bin/python -u clean_rxr_xm3600.py $R/data/raw $R/data/clean
wc -w $R/data/clean/rxr/*.txt $R/data/clean/xm3600/*.txt
date
