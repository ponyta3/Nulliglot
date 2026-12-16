#!/bin/zsh
# CTC-decode exploration of line detector / padding / binarisation on all 235 pages (fast); the winner is re-run with joint decoding.
cd ${0:A:h}/..; P=../tel_ocr_pilot/data; O=data/ocr_ctc; R() { ./venv/bin/python -W ignore scripts/run_hf2.py $P/bench "$@" | tail -1 }
R $P/ocr_960/tess_best_tel_psm6 $O/tess6_pad12 $P/hf_model --decode ctc --boxscale 4 --group none
R data/boxes/surya $O/surya_pad12 $P/hf_model --decode ctc
R data/boxes/surya $O/surya_pad05 $P/hf_model --decode ctc --pad 0.05
R data/boxes/surya $O/surya_pad20 $P/hf_model --decode ctc --pad 0.20
R data/boxes/surya $O/surya_pad30 $P/hf_model --decode ctc --pad 0.30
R data/boxes/surya $O/surya_pad12_padx50 $P/hf_model --decode ctc --padx 0.5
R data/boxes/surya $O/surya_pad12_sauvola $P/hf_model --decode ctc --bin sauvola
R data/boxes/surya $O/surya_pad12_otsu $P/hf_model --decode ctc --bin otsu
R data/boxes/surya $O/surya_pad12_nogroup $P/hf_model --decode ctc --group none
R data/boxes/paddle_v5server $O/paddle_pad12 $P/hf_model --decode ctc
R data/boxes/doctr_db50 $O/doctr_pad12 $P/hf_model --decode ctc
