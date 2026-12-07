#!/bin/bash
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=48G
#SBATCH --time=08:00:00
#SBATCH --output=/scratch/pgopalan/Praveen_new_Bulgarian_Model/logs/build_%x_%j.out
# Assemble data/final from the cleaned sources (duplicates removed), then validate it.
# Priority order = order of the sources below. Wikipedia, Wikisource and Wikinews are the
# files cleaned on 6 December in bulgarian_pretraining (read only).
R=/scratch/pgopalan/Praveen_new_Bulgarian_Model
O=/scratch/pgopalan/bulgarian_pretraining/data/clean
export PATH=/scratch/pgopalan/tamil_base_model/tools/ocr-env/bin:$PATH
export PYTHONHASHSEED=0
cd $R/scripts
C=$R/data/clean; F=$R/data/final
rm -rf $F $R/survey/corpus_validation
python -u corpus_build.py $F literature=$C/chitanka_pd/pages.jsonl wikisource=$O/wikisource/pages.jsonl \
  legislation=$C/marcell/pages.jsonl plenary=$C/plenary/pages.jsonl committee=$C/committee/pages.jsonl \
  wikinews=$O/wikinews/pages.jsonl wikipedia=$O/wikipedia/pages.jsonl
echo "=== validation"
python -u corpus_validate.py $F $R/survey/corpus_validation.md $R/survey/corpus_validation
cat $F/dedup_stats.tsv; du -sh $F
