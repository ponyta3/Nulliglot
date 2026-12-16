#!/bin/zsh
# quick.sh <name> <port> <prompt> [run_vlm args] : run the 14-page triage set and score it next to the old best
cd ${0:A:h}/..; P=../tel_ocr_pilot/data; n=$1; port=$2; pr=$3; shift 3
./venv/bin/python -I scripts/run_vlm.py $P/bench data/ocr_test/$n $port $pr --pages data/quick14.txt "$@" | tail -1
./venv/bin/python -I scripts/score2.py $P/bench data/ocr_test/$n.scores.json $n=data/ocr_test/$n
grep -h -o '"finish": "[a-z]*"' data/ocr_test/$n/*/*.meta.json | sort | uniq -c
