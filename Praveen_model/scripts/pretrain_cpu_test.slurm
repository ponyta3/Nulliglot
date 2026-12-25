#!/bin/bash
#SBATCH --job-name=pm_cputest
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=16
#SBATCH --mem=48G
#SBATCH --time=01:00:00
#SBATCH --output=/scratch/pgopalan/Praveen_model/logs/pretrain_cpu_test_%j.out
# Check pretrain.py end to end on a CPU node before the GPU runs: a tiny copy of the Tamil token
# files (first 300,000 training tokens, first 20,000 held-out tokens), 30 steps, stop, continue.
# Nothing here is a real model; the folder tmp/cpu_test is deleted at the end.
set -e
module load gnu12/12.3.0 python/3.11.7-cx
R=/scratch/pgopalan/Praveen_model
PY=/scratch/pgopalan/project_Praveen/venv/bin/python
export PYTHONUNBUFFERED=1 HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false OMP_NUM_THREADS=$SLURM_CPUS_PER_TASK
T=$R/tmp/cpu_test; rm -rf $T; mkdir -p $T/tokens
$PY - <<PY
import json, numpy as np
src="$R/Tamil_model_new/data/tokens/gemma-3-1b-pt"; dst="$T/tokens"
m=json.load(open(src+"/meta.json"))
tr=np.fromfile(src+"/train.bin",dtype=np.uint32,count=300000); tr.tofile(dst+"/train.bin")
idx=np.load(src+"/val.idx.npy"); k=int(np.searchsorted(idx,20000)); n=int(idx[k])
np.fromfile(src+"/val.bin",dtype=np.uint32,count=n).tofile(dst+"/val.bin"); np.save(dst+"/val.idx.npy",idx[:k+1])
m["splits"]["train"]["tokens"]=300000; m["splits"]["val"]["tokens"]=n; m["splits"]["val"]["chars"]=int(m["splits"]["val"]["chars"]*n/idx[-1])
json.dump(m,open(dst+"/meta.json","w"))
print("test tokens:",300000,n)
PY
ARGS="--device cpu --no-compile --eval-every 10 --ckpt-every 10 --log-every 5 --warmup-steps 5"
echo "== first 20 steps"; $PY $R/scripts/pretrain.py $T/tokens $R/tokenizer/gemma-3-1b-pt $T/model $ARGS --max-steps 20 || true
echo "== same settings again: must say it is finished or continue cleanly"; $PY $R/scripts/pretrain.py $T/tokens $R/tokenizer/gemma-3-1b-pt $T/model $ARGS --max-steps 20
ls $T/model $T/model/checkpoints; cat $T/model/eval.tsv; tail -4 $T/model/samples.txt | cut -c1-300
$PY - <<PY
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
m=AutoModelForCausalLM.from_pretrained("$T/model/final"); t=AutoTokenizer.from_pretrained("$T/model/final")
print("loads with AutoModelForCausalLM:", sum(p.numel() for p in m.parameters()), "parameters; vocab", m.config.vocab_size, "tied", m.config.tie_word_embeddings, m.get_input_embeddings().weight is m.get_output_embeddings().weight)
PY
rm -rf $T; echo "finished: $(date)"
