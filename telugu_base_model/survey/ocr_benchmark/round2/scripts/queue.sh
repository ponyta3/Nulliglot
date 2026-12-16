#!/bin/zsh
# GPU jobs one after another (running them side by side on one Apple GPU was several times slower in total).
cd ${0:A:h}/..; P=../tel_ocr_pilot/data
while pgrep -f "run_vlm.py.*chandra2_q8_w1920" > /dev/null; do sleep 5; done
pkill -f "port 8103"
echo "hf joint start $(date +%T)"
./venv/bin/python -W ignore scripts/run_hf2.py $P/bench data/boxes/surya data/ocr/hf_joint_surya_pad12x50 $P/hf_model --decode joint --padx 0.5 | tail -1
echo "hf joint end $(date +%T)"
M=data/models/olmocr2; llama-server -m $M/model.gguf --mmproj $M/mmproj.gguf --host 127.0.0.1 --port 8104 --temp 0 -c 32768 -np 3 -ngl 99 --image-max-tokens 4096 > data/logs/srv_olmocr.log 2>&1 &
until curl -s http://127.0.0.1:8104/health | grep -q ok; do sleep 3; done
rm -rf data/ocr_test/olmocr2_1288
scripts/quick.sh olmocr2_1288 8104 olmocr --long 1288 --workers 3 --max_tokens 6000
pkill -f "port 8104"
echo "olmocr end $(date +%T)"
M=data/models/dotsocr; llama-server -m $M/model.gguf --mmproj $M/mmproj.gguf --host 127.0.0.1 --port 8105 --temp 0 -c 32768 -np 3 -ngl 99 > data/logs/srv_dots.log 2>&1 &
until curl -s http://127.0.0.1:8105/health | grep -q ok; do sleep 3; done
scripts/quick.sh dotsocr_1920 8105 dots_ocr --width 1920 --workers 3 --max_tokens 6000
echo "dots end $(date +%T)"
