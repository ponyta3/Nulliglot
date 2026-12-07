#!/bin/bash
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=12G
#SBATCH --time=06:00:00
#SBATCH --output=/scratch/pgopalan/Praveen_new_Bulgarian_Model/logs/clean_%x_%j.out
# One cleaning step per job, chosen by WHAT: marcell, plenary, committee or chitanka.
#   sbatch --job-name=bgn_c_marcell --export=ALL,WHAT=marcell scripts/clean.slurm
R=/scratch/pgopalan/Praveen_new_Bulgarian_Model
export PATH=/scratch/pgopalan/tamil_base_model/tools/ocr-env/bin:$PATH
cd $R/scripts
case "$WHAT" in
  marcell) python -u clean_marcell.py $R/data/raw/marcell/IfGPT_MARCELL.tar.gz $R/data/clean/marcell ;;
  plenary|committee) python -u clean_parliament.py $R/data/raw/parliament/$WHAT.jsonl $R/data/clean/$WHAT $WHAT ;;
  chitanka) python -u clean_chitanka.py $R/data/raw/chitanka_pd $R/data/clean/chitanka_pd ;;
  *) echo "unknown WHAT=$WHAT"; exit 2 ;;
esac
