#!/bin/bash
#SBATCH --job-name=te_ocr_cutvar
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=12
#SBATCH --mem=64G
#SBATCH --time=06:00:00
#SBATCH --output=/scratch/pgopalan/telugu_base_model/logs/ocr_cutvar_%j.out
# The cutter's free choices (margins, painting out, whitening) compared on all test pages.
set -e
R=/scratch/pgopalan/telugu_base_model
cd $R/scripts/ocr
export OMP_NUM_THREADS=12
run() { name=$1; shift; echo "=== $name: $*"; $R/tools/ocr-env/bin/python -u cut_test.py --pages $R/data/ocr/bench_pages --hf $R/data/ocr/hf \
  --a $R/models/ocr/a1 --b $R/models/ocr/b1 --out $R/data/ocr/cut_test/var_$name --workers 12 --sheets 0 "$@" | grep -E "^(TOTAL|=== )"; }
run base
run nomask --mask 0
run nowhiten --whiten 0
run m55_95 --top 0.55 --bottom 0.95
run m80_100 --top 0.80 --bottom 1.00
run m50_70 --top 0.50 --bottom 0.70
