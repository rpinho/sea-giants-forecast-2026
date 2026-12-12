#!/bin/bash
# FishBase / SeaLifeBase v25.04 tables used here (public, no login), from the rfishbase parquet mirror.
set -euo pipefail
cd "$(dirname "$0")/.."
for db in fb slb; do
  mkdir -p data/raw/$db
  for f in species families genera popchar; do
    curl -sfL -o data/raw/$db/$f.parquet "https://huggingface.co/datasets/cboettig/fishbase/resolve/main/data/$db/v25.04/parquet/$f.parquet"
  done
done
(cd data/raw && shasum -a 256 -c ../SHA256_fishbase.txt)
# SMM marine mammal list (web page, not redistributed here; this analysis used the April 2026 version)
mkdir -p data/raw/smm
curl -sfL -A "Mozilla/5.0" -o data/raw/smm/smm_list.html "https://marinemammalscience.org/science-and-publications/list-marine-mammal-species-subspecies/"
