#!/bin/zsh
# Run every OCR system over the benchmark (resumable: finished pages are skipped). Usage: run_all.sh <workdir>
W=$1; cd $W; B=data/bench; H=data/bench_1920; O=data/ocr; O2=data/ocr_1920
PY=./venv/bin/python
$PY -I scripts/make_half.py $B $H
python3.12 -I scripts/run_tess.py $B $O/tess_best_tel_psm3 data/tessdata_best tel 3
python3.12 -I scripts/run_tess.py $B $O/tess_best_tel_psm4 data/tessdata_best tel 4
python3.12 -I scripts/run_tess.py $B $O/tess_best_tel_psm6 data/tessdata_best tel 6
python3.12 -I scripts/run_tess.py $B $O/tess_best_tel_psm3_sauvola data/tessdata_best tel 3 sauvola
python3.12 -I scripts/run_tess.py $B $O/tess_fast_tel_psm3 data/tessdata_fast tel 3
python3.12 -I scripts/run_tess.py $B $O/tess_best_Telugu_psm3 data/tessdata_best Telugu 3
python3.12 -I scripts/run_tess.py $B $O/tess_fast_tel+Telugu_psm3 data/tessdata_fast tel+Telugu 3
python3.12 -I scripts/run_tess.py $H $O2/tess_best_tel_psm3 data/tessdata_best tel 3
python3.12 -I scripts/run_tess.py $H $O2/tess_fast_tel_psm3 data/tessdata_fast tel 3
$PY -W ignore scripts/run_hf_lines.py $B $O/tess_best_tel_psm3 $O/hf_joint data/hf_model joint mps
$PY -W ignore scripts/run_hf_lines.py $B $O/tess_best_tel_psm3 $O/hf_ctc data/hf_model ctc mps
$PY -W ignore scripts/run_hf_lines.py $H $O2/tess_best_tel_psm3 $O2/hf_joint data/hf_model joint mps
./venv_easy/bin/python -W ignore scripts/run_easyocr.py $H $O2/tess_best_tel_psm3 $O2/easyocr_page data/easyocr_models page | tail -1
./venv_easy/bin/python -W ignore scripts/run_easyocr.py $B $O/tess_best_tel_psm3 $O/easyocr_lines data/easyocr_models lines | tail -1
PADDLE_PDX_CACHE_HOME=$W/data/paddle_home PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK=True ./venv_paddle/bin/python -W ignore scripts/run_paddle.py $B $O/tess_best_tel_psm3 $O/paddle_te_v5_lines te_PP-OCRv5_mobile_rec 2>&1 | tail -1
HOME=$W/data/surya_home HF_HOME=$W/data/surya_home/hf $PY -I scripts/run_surya.py $B $O/surya25_page $W/venv_surya/bin/surya_ocr data/surya_tmp | tail -2
HOME=$W/data/surya_home HF_HOME=$W/data/surya_home/hf $PY -I scripts/run_surya.py $H $O2/surya25_page $W/venv_surya/bin/surya_ocr data/surya_tmp_1920 | tail -2
pkill -f "llama-server.*surya" || true
$PY -I scripts/score.py $B $O data/scores.json
$PY -I scripts/score.py $H $O2 data/scores_1920.json
