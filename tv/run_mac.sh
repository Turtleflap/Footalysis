#!/bin/bash
# The whole match, one frame per second. Can be stopped with ctrl-c and started again.   bash tv/run_mac.sh ../Brazil*.mp4
set -e; V="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"; cd "$(dirname "$0")/.."; . ~/blokk_env/bin/activate; export PYTORCH_ENABLE_MPS_FALLBACK=1; mkdir -p work
caffeinate -i python tv/match.py measure "$V" work/bra_nor.jsonl
python tv/match.py read work/bra_nor.jsonl --teams Brazil:yellow Norway:red --ignore green black --truth tv/fifa_bra_nor.json
