#!/bin/zsh
# Download GGUF builds into data/models/<name>/ (anonymous, generic client)
cd ${0:A:h}/..; export HF_HOME=$PWD/data/hf_cache
dl() { d=data/models/$1; shift; r=$1; shift; mkdir -p $d; ./venv/bin/hf download $r "$@" --local-dir $d > $d/dl.log 2>&1 && echo ok $d || echo FAIL $d; }
dl chandra2 prithivMLmods/chandra-ocr-2-GGUF chandra-ocr-2.Q8_0.gguf chandra-ocr-2.mmproj-f16.gguf &
dl olmocr2 bartowski/allenai_olmOCR-2-7B-1025-GGUF allenai_olmOCR-2-7B-1025-Q8_0.gguf mmproj-allenai_olmOCR-2-7B-1025-f16.gguf &
dl paddlevl16 PaddlePaddle/PaddleOCR-VL-1.6-GGUF PaddleOCR-VL-1.6-GGUF.gguf PaddleOCR-VL-1.6-GGUF-mmproj.gguf &
dl dotsocr ggml-org/dots.ocr-GGUF dots.ocr-f16.gguf mmproj-dots.ocr-f16.gguf &
wait
dl deepseek2 sabafallah/DeepSeek-OCR-2-GGUF deepseek-ocr-2-q8_0.gguf mmproj-deepseek-ocr-2-bf16.gguf &
dl lighton3 prithivMLmods/LightOnOCR-3-4B-GGUF LightOnOCR-3-4B.Q8_0.gguf LightOnOCR-3-4B.mmproj-bf16.gguf &
dl glmocr ggml-org/GLM-OCR-GGUF GLM-OCR-f16.gguf mmproj-GLM-OCR-Q8_0.gguf &
dl hunyuan ggml-org/HunyuanOCR-GGUF HunyuanOCR-bf16.gguf mmproj-HunyuanOCR-bf16.gguf &
wait
