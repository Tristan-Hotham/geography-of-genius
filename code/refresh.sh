#!/usr/bin/env bash
# Re-fetch every source and rebuild the whole study (second edition). Usage:
#   bash code/refresh.sh             # fetch, then rebuild
#   bash code/refresh.sh --no-fetch  # rebuild from the raw files already downloaded (never touches the network)
#   DOI=https://doi.org/10.5281/zenodo.NNNN bash code/refresh.sh --no-fetch   # fill the DOI (default: all-versions DOI)
# Raw inputs live in $GG_RAW (default /home/claude/newdata/raw_new19/geography-of-genius); the biography file is read
# in place from $GG_LAOUENAN. Everything is written inside the study folder. The random check (qa_check_draw.py,
# qa_check_fetch.py, qa_check_verdicts.py) was drawn once after the code was frozen; its verdict file in qa/ is read as it
# stands. Copy the GIF to the GIF folder by hand (GG_COPY_GIF=1 python3 code/10_gif.py).
set -euo pipefail
export PYTHONHASHSEED=0
export DOI="${DOI:-https://doi.org/10.5281/zenodo.25134680}"
cd "$(dirname "$0")"
if [[ "${1:-}" == "--no-fetch" ]]; then
  export GG_NO_FETCH=1
fi
python3 01_fetch.py
python3 02_extract.py
python3 03_edition1.py
python3 04_places.py
python3 05_populations.py
python3 06_analyse.py
python3 07_audit.py
python3 qa_check_summary.py
python3 08_figures.py
python3 09_page.py
python3 ../reddit/collage.py
python3 10_gif.py
python3 10b_header.py
python3 11_paper.py
python3 12_release.py
echo "done"
