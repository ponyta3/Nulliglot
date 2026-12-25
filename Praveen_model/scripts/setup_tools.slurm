#!/bin/bash
#SBATCH --job-name=pm_setup
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=8G
#SBATCH --time=02:00:00
#SBATCH --output=/scratch/pgopalan/Praveen_model/logs/setup_tools_%j.out
# One-time set-up of the data tools for Praveen_model:
#   venv/                       Python environment for the filter (pyarrow, fastText, tokenizers)
#   tools/lid.176.bin           fastText language-ID model (the full version of the model that
#                               run_mixed_language_audit.py uses)
#   tools/flores200_dataset/    FLORES-200 dev and devtest sentences (removed from the training text)
#   tokenizer/gemma-3-1b-pt/    Gemma 3 tokenizer files only, no model weights (condition 6)
module load gnu12/12.3.0 python/3.11.7-cx
R=/scratch/pgopalan/Praveen_model
export HF_HOME=/scratch/pgopalan/cache/hf_cache HF_HUB_DISABLE_TELEMETRY=1
echo "node: $(hostname)  job: $SLURM_JOB_ID  started: $(date)"
mkdir -p $R/tools $R/tokenizer
[ -x $R/venv/bin/python ] || python3 -m venv $R/venv
# numpy below 2: fastText 0.9.2 does not work with numpy 2. pyarrow below 20 still works with numpy 1.
$R/venv/bin/pip install --quiet --upgrade pip
$R/venv/bin/pip install --quiet "numpy<2" "pyarrow<20" fasttext-wheel huggingface_hub tokenizers transformers sentencepiece
$R/venv/bin/pip list 2>/dev/null | grep -i -E "^(numpy|pyarrow|fasttext|huggingface|tokenizers|transformers|sentencepiece)"
cd $R/tools
[ -s lid.176.bin ] || curl -sSfL -o lid.176.bin https://dl.fbaipublicfiles.com/fasttext/supervised-models/lid.176.bin
[ -d flores200_dataset ] || { curl -sSfL -o flores200_dataset.tar.gz https://dl.fbaipublicfiles.com/nllb/flores200_dataset.tar.gz && tar -xzf flores200_dataset.tar.gz; }
sha256sum lid.176.bin flores200_dataset.tar.gz
for c in tam_Taml mal_Mlym hin_Deva urd_Arab; do wc -l flores200_dataset/dev/$c.dev flores200_dataset/devtest/$c.devtest; done
echo "== Gemma 3 tokenizer (gated: needs the licence accepted on the Hugging Face account)"
$R/venv/bin/hf download google/gemma-3-1b-pt tokenizer.json tokenizer_config.json tokenizer.model special_tokens_map.json added_tokens.json --local-dir $R/tokenizer/gemma-3-1b-pt < /dev/null \
  && ls -la $R/tokenizer/gemma-3-1b-pt && (cd $R/tokenizer/gemma-3-1b-pt && sha256sum tokenizer* ) \
  || echo "GEMMA TOKENIZER DOWNLOAD FAILED"
$R/venv/bin/python - <<'PY'
import fasttext, pyarrow
m = fasttext.load_model("/scratch/pgopalan/Praveen_model/tools/lid.176.bin")
for t in ["இது ஒரு தமிழ் வாக்கியம், இன்று மழை பெய்கிறது.", "ഇത് ഒരു മലയാളം വാക്യമാണ്, ഇന്ന് മഴ പെയ്യുന്നു.", "यह एक हिंदी वाक्य है, आज बारिश हो रही है।", "یہ اردو کا ایک جملہ ہے، آج بارش ہو رہی ہے۔", "This is an English sentence about the weather."]:
    l, p = m.predict(t, k=1); print(l[0], round(float(p[0]), 3), t)
try:
    from transformers import AutoTokenizer
    tk = AutoTokenizer.from_pretrained("/scratch/pgopalan/Praveen_model/tokenizer/gemma-3-1b-pt")
    print("gemma tokenizer vocabulary:", len(tk), "bos", tk.bos_token_id, "eos", tk.eos_token_id)
    print(tk.tokenize("இது ஒரு தமிழ் வாக்கியம்"))
except Exception as e:
    print("GEMMA TOKENIZER LOAD FAILED:", repr(e)[:300])
PY
echo "finished: $(date)"
