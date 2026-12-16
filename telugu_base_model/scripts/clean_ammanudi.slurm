#!/bin/bash
#SBATCH --job-name=te_amm
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=24G
#SBATCH --time=02:00:00
#SBATCH --output=/scratch/pgopalan/telugu_base_model/logs/clean_ammanudi_%j.out
# Clean the Ammanudi issues converted by font_conversion/convert_all.slurm.
#   data/interim/ammanudi  ->  data/clean/ammanudi          (issues that print the licence notice)
#                          ->  data/interim/ammanudi_all    (every issue with text, kept for comparison)
# The cleaned Wikimedia and web sources serve as word list for words broken at line ends.
# Uses only the Python standard library.
set -e
R=/scratch/pgopalan/telugu_base_model
PY=$R/tools/pdf-env/bin/python
C=$R/data/clean
LEX="$C/wikipedia $C/wikisource $C/wikibooks $C/wikiquote $C/factly $C/auchithyam $C/sahithivani $C/blogs"
cd $R/scripts
rm -rf $C/ammanudi $R/data/interim/ammanudi_all
date
echo "--- issues with the licence notice"; $PY clean_ammanudi.py $R/data/interim/ammanudi $C/ammanudi --issues notice --lexicon $LEX
echo "--- all issues with text";          $PY clean_ammanudi.py $R/data/interim/ammanudi $R/data/interim/ammanudi_all --issues all --lexicon $LEX > $R/logs/clean_ammanudi_all.txt
echo "files: $(ls $C/ammanudi/*.txt | wc -l) and $(ls $R/data/interim/ammanudi_all/*.txt | wc -l)"
date
