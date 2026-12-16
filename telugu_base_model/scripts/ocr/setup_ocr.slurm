#!/bin/bash
#SBATCH --job-name=te_ocr_setup
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=08:00:00
#SBATCH --output=/scratch/pgopalan/telugu_base_model/logs/ocr_setup_%j.out
# One-time setup for training our own Telugu-only OCR models. Everything stays inside
# /scratch/pgopalan/telugu_base_model.
#   tools/ocr-env        Python environment (PyTorch, Pillow, pyarrow)
#   data/ocr/hf/<name>   line images with their text, from Hugging Face (public, no login):
#       telugu-wikisource-text-images   659,924 line crops of Telugu Wikisource scans, CC BY-SA 4.0
#       telugu-line-ocr-bench           1,044 line crops checked by a human, CC BY-SA 4.0 (test only)
#       telugu-synthetic-line-images    2.5 million rendered lines, MIT (only rows marked Telugu are used)
# Safe to run again: finished parts are skipped.
set -e
R=/scratch/pgopalan/telugu_base_model
module load gnu12/12.3.0 python/3.11.7-cx
E=$R/tools/ocr-env
if [ ! -x $E/bin/python ]; then python -m venv $E; fi
export PIP_CACHE_DIR=$R/tools/pip-cache HF_HOME=$R/tools/hf-cache HF_HUB_DISABLE_TELEMETRY=1
$E/bin/pip install --quiet --upgrade pip
$E/bin/pip install --quiet torch torchvision pillow pyarrow regex numpy huggingface_hub
$E/bin/python -c "import torch, torchvision, PIL, pyarrow, regex; print('torch', torch.__version__, 'pillow', PIL.__version__, 'pyarrow', pyarrow.__version__)"
for d in telugu-line-ocr-bench telugu-wikisource-text-images telugu-synthetic-line-images; do
  date; echo "--- $d"
  $E/bin/python - <<PY
from huggingface_hub import snapshot_download
snapshot_download("harsha-desaraju/$d", repo_type="dataset", local_dir="$R/data/ocr/hf/$d", max_workers=4)
PY
  du -sh $R/data/ocr/hf/$d
done
rm -rf $R/tools/pip-cache
date
