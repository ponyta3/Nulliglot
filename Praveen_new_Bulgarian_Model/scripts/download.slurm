#!/bin/bash
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=4G
#SBATCH --time=2-00:00:00
#SBATCH --output=/scratch/pgopalan/Praveen_new_Bulgarian_Model/logs/download_%x_%j.out
# One download per job, chosen by WHAT: plenary, committee, marcell or chitanka.
#   sbatch --job-name=bgn_plenary --export=ALL,WHAT=plenary scripts/download.slurm
R=/scratch/pgopalan/Praveen_new_Bulgarian_Model
export PATH=/scratch/pgopalan/tamil_base_model/tools/ocr-env/bin:$PATH
cd $R
case "$WHAT" in
  plenary|committee) python -u scripts/download_parliament.py data/raw/parliament $WHAT ;;
  chitanka) python -u scripts/download_chitanka_pd.py data/raw/chitanka_pd scripts/pd_authors.tsv ;;
  marcell)
    mkdir -p data/raw/marcell && cd data/raw/marcell
    U=https://huggingface.co/datasets/DCL-IBL/IfGPT-OPEN-Dataset/resolve/main
    for f in IfGPT_MARCELL.tar.gz README.md; do
      [ -s $f ] || python -u -c "import sys, urllib.request, shutil
r = urllib.request.urlopen(urllib.request.Request(sys.argv[1], headers={'User-Agent': 'research-downloader/1.0'}), timeout=300)
shutil.copyfileobj(r, open(sys.argv[2] + '.part', 'wb'), 1 << 20)" $U/$f $f && mv $f.part $f
    done
    sha256sum IfGPT_MARCELL.tar.gz; ls -la; tar -tzf IfGPT_MARCELL.tar.gz | head -20; tar -tzf IfGPT_MARCELL.tar.gz | wc -l ;;
  *) echo "unknown WHAT=$WHAT"; exit 2 ;;
esac
du -sh $R/data/raw/*
