#!/bin/bash
#SBATCH --job-name=te_ocr_asm
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=32G
#SBATCH --time=04:00:00
#SBATCH --output=/scratch/pgopalan/telugu_base_model/logs/ocr_assemble_%j.out
# Put the text of read books together.
#   sbatch --export=ALL,SETS="sample",OUT=data/interim/ocr_sample ocr_assemble.slurm
#   SETS: folders under data/ocr/books (each with lines/ and books.tsv); OUT: output folder under the project;
#   EXTRA: more options for ocr_assemble.py (--trim, --rule exact, --min-run N, --pages-wanted FILE).
# The cleaned text of the other sources serves as word list for words broken at line ends.
# Uses only the Python standard library.
set -e
R=/scratch/pgopalan/telugu_base_model
PY=$R/tools/pdf-env/bin/python
C=$R/data/clean
LEX="$C/wikipedia $C/wikisource $C/wikibooks $C/wikiquote $C/factly $C/auchithyam $C/sahithivani $C/blogs $C/ammanudi"
cd $R/scripts/ocr
L=""; T=""
for s in $SETS; do L="$L $R/data/ocr/books/$s/lines"; T="$T $R/data/ocr/books/$s/books.tsv"; done
date
$PY -u ocr_assemble.py --lines $L --lists $T --out $R/$OUT --lexicon $LEX ${EXTRA:-}
date
