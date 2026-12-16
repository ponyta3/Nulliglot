#!/bin/bash
#SBATCH --job-name=te_ocr_cut
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=12
#SBATCH --mem=64G
#SBATCH --time=04:00:00
#SBATCH --output=/scratch/pgopalan/telugu_base_model/logs/ocr_cut_%j.out
# Test of the line cutter on the pages behind the human-checked test lines.
#   sbatch --export=ALL,RUN=v1,EXTRA="--top 0.42 --bottom 0.5" cut_test.slurm
set -e
R=/scratch/pgopalan/telugu_base_model
cd $R/scripts/ocr
export OMP_NUM_THREADS=12
$R/tools/ocr-env/bin/python -u cut_test.py --pages $R/data/ocr/bench_pages --hf $R/data/ocr/hf \
  --a $R/models/ocr/a1 --b $R/models/ocr/b1 --out $R/data/ocr/cut_test/${RUN:-v1} --workers 12 ${EXTRA:-}
