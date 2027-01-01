#!/bin/bash
# Once, in Terminal on your Mac:   bash tv/setup_mac.sh
set -e; cd "$(dirname "$0")/.."; M=~/blokk_models; mkdir -p $M
[ -d ~/blokk_env ] || python3 -m venv ~/blokk_env; . ~/blokk_env/bin/activate; pip install -q -U pip; pip install -q torch torchvision ultralytics scikit-learn scipy lsq-ellipse shapely pyyaml matplotlib
[ -d $M/PnLCalib ] || git clone -q --depth 1 https://github.com/mguti97/PnLCalib.git $M/PnLCalib
for f in SV_kp SV_lines; do [ -s $M/$f ] || curl -L --fail -o $M/$f https://github.com/mguti97/PnLCalib/releases/download/v1.0.0/$f; done
[ -s $M/yolo26m.pt ] || curl -L --fail -o $M/yolo26m.pt https://github.com/ultralytics/assets/releases/download/v8.4.0/yolo26m.pt
python -c "import torch; print('Ready. GPU on this Mac:', torch.backends.mps.is_available())"
