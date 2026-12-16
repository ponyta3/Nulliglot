#!/bin/bash
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=12G
#SBATCH --time=03:00:00
#SBATCH --output=/scratch/pgopalan/Praveen_new_Bulgarian_Model/logs/split_%x_%j.out
# Train, validation and test split of data/final by whole document (see make_split.py).
#   sbatch --job-name=bgn_split scripts/split.slurm
R=/scratch/pgopalan/Praveen_new_Bulgarian_Model
export PATH=/scratch/pgopalan/tamil_base_model/tools/ocr-env/bin:$PATH
cd $R/scripts
python -u make_split.py $R/data/final $R/data/split
du -sh $R/data/split
