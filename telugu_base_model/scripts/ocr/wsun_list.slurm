#!/bin/bash
#SBATCH --job-name=te_wsun_list
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=8G
#SBATCH --time=01:00:00
#SBATCH --output=/scratch/pgopalan/telugu_base_model/logs/wsun_list_%j.out
# List the Telugu Wikisource pages not yet proofread.   sbatch wsun_list.slurm
# Output: survey/wikisource_unproofread/ and a books.tsv in data/ocr/books/wsun<k>/ for each set.
set -e
R=/scratch/pgopalan/telugu_base_model
O=$R/survey/wikisource_unproofread
module load gnu12/12.3.0 python/3.11.7-cx
python -u $R/scripts/ocr/wsun_list.py $R/data/raw/wikimedia/tewikisource-latest-pages-articles.xml.bz2 \
  $R/survey/exclusions/tewikisource_flags.tsv $R/survey/pd_book_pool/pd_prose_candidates.tsv $O
for f in $O/wsun*.tsv; do
  s=$(basename $f .tsv); mkdir -p $R/data/ocr/books/$s; cp $f $R/data/ocr/books/$s/books.tsv
done
