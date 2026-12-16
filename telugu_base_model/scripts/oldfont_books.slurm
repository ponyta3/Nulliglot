#!/bin/bash
#SBATCH --job-name=te_oldfont
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=08:00:00
#SBATCH --output=/scratch/pgopalan/telugu_base_model/logs/oldfont_books_%j.out
# Old-font books released by their authors, publisher or government: download, convert, clean.
#   sbatch oldfont_books.slurm                 all three steps
#   sbatch --export=ALL,STEPS=clean oldfont_books.slurm     (any of: fetch convert clean overlap)
#   data/raw/oldfont_books/books.tsv (the list, from survey/oldfont_books/books.tsv)
#     -> data/raw/oldfont_books/*.pdf -> data/interim/oldfont_books -> data/clean/oldfont_books
set -e
R=/scratch/pgopalan/telugu_base_model
module load gnu12/12.3.0 python/3.11.7-cx
PY=$R/tools/pdf-env/bin/python
C=$R/data/clean
LEX="$C/wikipedia $C/wikisource $C/wikibooks $C/wikiquote $C/factly $C/auchithyam $C/sahithivani $C/blogs $C/ammanudi"
STEPS=${STEPS:-fetch convert clean overlap}
cd $R/scripts
date
case " $STEPS " in *" fetch "*) python -u fetch_oldfont_books.py $R/data/raw/oldfont_books/books.tsv $R/data/raw/oldfont_books;; esac
case " $STEPS " in *" convert "*) (cd font_conversion && $PY -I convert_all.py $R/data/raw/oldfont_books $R/data/interim/oldfont_books --workers 8);; esac
case " $STEPS " in *" clean "*)
  rm -rf $C/oldfont_books
  $PY clean_oldfont_books.py $R/data/interim/oldfont_books $C/oldfont_books --books $R/data/raw/oldfont_books/books.tsv --lexicon $LEX ${EXTRA:-};; esac
case " $STEPS " in *" overlap "*)
  $PY overlap_with_corpus.py $C/oldfont_books $C/oldfont_books/overlap.tsv $C/wikipedia $C/wikisource $C/wikibooks $C/wikiquote $C/factly $C/auchithyam $C/sahithivani $C/blogs $C/ammanudi;; esac
date
