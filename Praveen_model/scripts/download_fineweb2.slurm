#!/bin/bash
#SBATCH --job-name=fw2_dl
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=8G
#SBATCH --time=12:00:00
#SBATCH --output=/scratch/pgopalan/Praveen_model/logs/download_fineweb2_%j.out
# Download the FineWeb-2 files (train and test splits) of the four languages in
# scripts/languages.tsv into <language folder>/data/raw/fineweb2/. Nothing else is fetched.
# Run again to continue an interrupted download (finished files are skipped).
# The hf program comes from the virtual environment of the Bulgarian project; it is only read.
set -e
module load gnu12/12.3.0 python/3.11.7-cx
R=/scratch/pgopalan/Praveen_model
HF=/scratch/pgopalan/project_Praveen/venv/bin/hf
export HF_HOME=/scratch/pgopalan/cache/hf_cache HF_HUB_DISABLE_TELEMETRY=1
echo "node: $(hostname)  job: $SLURM_JOB_ID  started: $(date)"
grep -v '^#' $R/scripts/languages.tsv | while IFS=$'\t' read -r folder cfg script lid flores; do
  out=$R/$folder/data/raw/fineweb2
  mkdir -p "$out"
  echo "== $folder ($cfg) -> $out  $(date)"
  $HF download HuggingFaceFW/fineweb-2 --repo-type dataset --include "data/$cfg/*" --local-dir "$out" < /dev/null
  ( cd "$out" && find data -name '*.parquet' | sort | xargs sha256sum > $R/$folder/data/raw/fineweb2_sha256.txt )
  du -sh "$out"
done
echo "finished: $(date)"
