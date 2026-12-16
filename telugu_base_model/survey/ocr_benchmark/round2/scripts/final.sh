#!/bin/zsh
# Re-score everything (old and new systems, identical code) and write the result tables into results/.
cd ${0:A:h}/..; P=../tel_ocr_pilot/data; PY="./venv/bin/python"; R=results; mkdir -p $R
A=data/ocr/hf_joint_surya_pad12x50; B=data/ocr/indicocr_q8; OLD=$P/final_ocr/hf_joint_lines_psm6_w960
$PY -I scripts/vote.py $A $B $P/final_ocr/surya25_page_w3840 data/ocr_vote/hfsurya_indic_surya25 $P/bench > $R/vote_log.txt
$PY -I scripts/vote.py $B $A $P/final_ocr/surya25_page_w3840 data/ocr_vote/indic_hfsurya_surya25 $P/bench >> $R/vote_log.txt
$PY -I scripts/vote.py $A $B data/ocr/chandra2_q8_w1920 data/ocr_vote/hfsurya_indic_chandra $P/bench >> $R/vote_log.txt
SYS=(old_hf_tess6lines_w960=$OLD old_hf_tess6lines_w3840=$P/final_ocr/hf_joint_lines_psm6_w3840 old_surya25_page=$P/final_ocr/surya25_page_w3840 old_tesseract_best_psm6=$P/final_ocr/tess_best_tel_psm6_w960
     old_easyocr_page=$P/final_ocr/easyocr_page_w1920 old_paddle_te_v5_lines=$P/final_ocr/paddle_te_v5_lines_psm3_w3840
     new_hf_suryalines_joint=$A new_indicocr_q8=$B new_chandra2_q8=data/ocr/chandra2_q8_w1920 new_paddleocr_vl16_pipeline=data/ocr/paddlevl16_pipeline
     vote_hfsurya+indic+surya25=data/ocr_vote/hfsurya_indic_surya25 vote_indic+hfsurya+surya25=data/ocr_vote/indic_hfsurya_surya25 vote_hfsurya+indic+chandra2=data/ocr_vote/hfsurya_indic_chandra)
$PY -I scripts/score2.py $P/bench $R/scores_all.json $SYS > $R/scores_overall.txt
$PY -I scripts/report2.py $P/bench/bench.json $R/scores_all.json --overrides $P/overrides.json > $R/report_all_pages.txt
$PY -I scripts/report2.py $P/bench/bench.json $R/scores_all.json --overrides $P/overrides.json --pages data/subset94.txt > $R/report_subset94.txt
T=data/ocr_test
$PY -I scripts/score2.py $P/bench $R/scores_triage14.json olmocr2_7b_q8=$T/olmocr2_1288 dots_ocr_q8=$T/dotsocr_1920 paddleocr_vl16_bare_page=$T/paddle_bare_1920 chandra2_q8=$T/chandra2_fix_1920 > /dev/null
$PY -I scripts/report2.py $P/bench/bench.json $R/scores_triage14.json $R/scores_all.json --pages data/quick14.txt --overrides $P/overrides.json > $R/report_triage14.txt
$PY -I scripts/score2.py $P/bench $R/scores_detectors_ctc.json hfctc_tess6lines=data/ocr_ctc/tess6_pad12 hfctc_surya_pad05=data/ocr_ctc/surya_pad05 hfctc_surya_pad12=data/ocr_ctc/surya_pad12 hfctc_surya_pad20=data/ocr_ctc/surya_pad20 hfctc_surya_pad30=data/ocr_ctc/surya_pad30 hfctc_surya_pad12_padx50=data/ocr_ctc/surya_pad12_padx50 hfctc_surya_pad12_sauvola=data/ocr_ctc/surya_pad12_sauvola hfctc_surya_pad12_otsu=data/ocr_ctc/surya_pad12_otsu hfctc_surya_pad12_rowsany=data/ocr_ctc/surya_pad12_rowsany hfctc_doctr_db50_rowsany=data/ocr_ctc/doctr_pad12_rowsany hfctc_paddle_v5server_rowsany_142pages=data/ocr_ctc/paddle_pad12_rowsany > $R/detectors_ctc.txt
HALLUC_OUT=$R/halluc.json $PY -I scripts/halluc.py $P/bench $P/hf_train_lines.jsonl.gz new_indicocr_q8=$B new_hf_suryalines_joint=$A old_hf_tess6lines_w960=$OLD old_surya25_page=$P/final_ocr/surya25_page_w3840 new_paddleocr_vl16_pipeline=data/ocr/paddlevl16_pipeline > $R/hallucination_all_pages.txt
$PY -I scripts/halluc.py $P/bench $P/hf_train_lines.jsonl.gz --pages=data/subset94.txt new_chandra2_q8=data/ocr/chandra2_q8_w1920 new_indicocr_q8=$B new_hf_suryalines_joint=$A old_surya25_page=$P/final_ocr/surya25_page_w3840 > $R/hallucination_subset94.txt
$PY -I scripts/halluc.py $P/bench $P/hf_train_lines.jsonl.gz --pages=data/quick14.txt olmocr2_7b_q8=$T/olmocr2_1288 dots_ocr_q8=$T/dotsocr_1920 paddleocr_vl16_bare_page=$T/paddle_bare_1920 new_indicocr_q8=$B new_hf_suryalines_joint=$A > $R/hallucination_triage14.txt
$PY -I scripts/agree.py $P/bench $A $B $R/agree_hfsurya_vs_indic.json > $R/precision_coverage_hfsurya_kept_indic_votes.txt
$PY -I scripts/agree.py $P/bench $A data/ocr/chandra2_q8_w1920 $R/agree_hfsurya_vs_chandra.json --pages=data/subset94.txt > $R/precision_coverage_hfsurya_kept_chandra_votes_subset94.txt
$PY -I scripts/agree.py $P/bench $A $P/final_ocr/surya25_page_w3840 $R/agree_hfsurya_vs_surya25.json > $R/precision_coverage_hfsurya_kept_surya25_votes.txt
cat $R/scores_overall.txt
