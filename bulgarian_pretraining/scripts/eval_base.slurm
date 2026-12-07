#!/bin/bash
#SBATCH --job-name=bg_eval_base
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=24G
#SBATCH --time=02:00:00
#SBATCH --output=/scratch/pgopalan/bulgarian_pretraining/logs/eval_base_%j.out
# Passage questions (likelihood choice, plain prompt) and perplexity (plain text, repeated
# passage) for the original bul_100m and for a continued run, on the CPU.
#   sbatch eval_base.slurm <run>
set -e
module load gnu12/12.3.0 python/3.11.7-cx
R=/scratch/pgopalan/bulgarian_pretraining
PY=/scratch/pgopalan/project_Praveen/venv/bin/python
export PYTHONUNBUFFERED=1 HF_HUB_OFFLINE=1 OMP_NUM_THREADS=8
RUN=$1
O=$R/eval/results; mkdir -p $O
cd $R/eval
for pair in original=/scratch/pgopalan/project_Praveen/models/bul_100m $RUN=$R/models/$RUN/best; do
  name=${pair%%=*}; m=${pair#*=}
  echo "== $name: passage questions"; $PY eval_passage_qa.py --model $m --device cpu --out $O/passage_qa_$name.json
  echo "== $name: perplexity";        $PY eval_perplexity.py --model $m --device cpu --out $O/perplexity_$name.json
done
$PY - <<PYEOF
import json
for n in ("original", "$RUN"):
    print(n, json.dumps(json.load(open("$O/passage_qa_%s.json" % n))["summary"]))
    print(n, json.dumps(json.load(open("$O/perplexity_%s.json" % n)), ensure_ascii=False)[:3000])
PYEOF
