#!/bin/bash
#SBATCH --job-name=te_ocr_pages
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=16G
#SBATCH --time=02:00:00
#SBATCH --output=/scratch/pgopalan/telugu_base_model/logs/ocr_pages_%j.out
# Adds OpenCV to the OCR environment (needed by cut_lines.py) and fetches the page scans of the test lines.
set -e
R=/scratch/pgopalan/telugu_base_model
cd $R/scripts/ocr
$R/tools/ocr-env/bin/python -c "import cv2" 2>/dev/null || $R/tools/ocr-env/bin/pip install --quiet --no-deps opencv-python-headless
$R/tools/ocr-env/bin/python -c "import cv2, numpy; print('opencv', cv2.__version__, 'numpy', numpy.__version__)"
$R/tools/ocr-env/bin/python bench_pages.py list $R/data/ocr/hf $R/data/ocr/bench_pages
$R/tools/pdf-env/bin/python bench_pages.py fetch $R/data/ocr/bench_pages
ls $R/data/ocr/bench_pages/png | wc -l; du -sh $R/data/ocr/bench_pages
