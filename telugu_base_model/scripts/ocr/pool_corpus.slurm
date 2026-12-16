#!/bin/bash
#SBATCH --job-name=te_pool_corpus
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=64G
#SBATCH --time=02:00:00
#SBATCH --output=/scratch/pgopalan/telugu_base_model/logs/pool_corpus_%j.out
# Book pool into the corpus: choose the books (pool_select.py), put their text together with the
# pages already proofread at Wikisource left out (ocr_assemble.py), copy the chosen books to
# data/clean/ocr_books. Uses only the Python standard library.
set -e
R=/scratch/pgopalan/telugu_base_model
PY=$R/tools/pdf-env/bin/python
C=$R/data/clean
P=$R/survey/ocr_pool
LEX="$C/wikipedia $C/wikisource $C/wikibooks $C/wikiquote $C/factly $C/auchithyam $C/sahithivani $C/blogs $C/ammanudi"
cd $R/scripts/ocr
$PY pool_select.py $R/survey/pd_book_pool/pd_prose_candidates.tsv $R/survey/wikisource_unproofread/pool_overlap.tsv $P/left_out_by_hand.tsv $R/data/ocr/books $P
L=""; T=""
for s in sample pool1 pool2 pool3 pool4 pool5 pool6 pool7 pool8; do L="$L $R/data/ocr/books/$s/lines"; T="$T $R/data/ocr/books/$s/books.tsv"; done
rm -rf $R/data/interim/ocr_books $C/ocr_books
$PY -u ocr_assemble.py --lines $L --lists $T --out $R/data/interim/ocr_books --lexicon $LEX --pages-wanted $P/pool_pages_wanted.tsv
mkdir -p $C/ocr_books
awk -F'\t' '$2=="in"{print $1}' $P/books_in_corpus.tsv | while read b; do
  if [ -f $R/data/interim/ocr_books/$b.txt ]; then cp $R/data/interim/ocr_books/$b.txt $C/ocr_books/; fi
done
cp $P/books_in_corpus.tsv $R/data/interim/ocr_books/assemble_stats.tsv $R/data/interim/ocr_books/join_test.log $C/ocr_books/
echo books in corpus: $(ls $C/ocr_books/*.txt | wc -l) words: $(cat $C/ocr_books/*.txt | wc -w)
