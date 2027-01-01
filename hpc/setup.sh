#!/bin/bash
# Two steps, both safe to run again:   bash hpc/setup.sh env      and then     bash hpc/setup.sh data        hpc/start.sh runs both for you.
set -e; cd "$(dirname "$0")/.."; type module >/dev/null 2>&1 || . /etc/profile; [ -z "$BLOKK_DATA" ] && [ -f hpc/where.sh ] && . hpc/where.sh; export BLOKK_DATA="${BLOKK_DATA:-$HOME/blokk_data}"; mkdir -p "$BLOKK_DATA"
if [ "$1" != data ]; then
  PY=$(module avail python3 2>&1 | grep -o 'python3/3\.1[0-3]\.[0-9]*' | sort -Vu | tail -1 || true); [ -n "$PY" ] && module load $PY; python3 -c 'import sys; assert sys.version_info >= (3, 10), "needs Python 3.10 or newer"'; echo "using ${PY:-$(python3 --version)}"
  E="$(dirname "$BLOKK_DATA")/blokk_env"; [ -f "$E/bin/activate" ] || python3 -m venv "$E"
  printf '%s\n' '# written by hpc/setup.sh' 'type module >/dev/null 2>&1 || . /etc/profile' "${PY:+module load $PY}" ". \"$E/bin/activate\"" "export BLOKK_DATA=\"$BLOKK_DATA\" PYTHONUNBUFFERED=1 MPLCONFIGDIR=/tmp YOLO_OFFLINE=\${YOLO_OFFLINE:-}" > hpc/where.sh; . hpc/where.sh
  # torch 2.7 is built for CUDA 12, which runs on both older and newer GPU drivers
  pip install -q --no-cache-dir -U pip; pip install -q --no-cache-dir torch==2.7.1 torchvision==0.22.1 ultralytics==8.4.268 scikit-learn scipy ijson imageio-ffmpeg huggingface_hub
  pip uninstall -q -y opencv-python opencv-python-headless; pip install -q --no-cache-dir "opencv-python-headless<5"      # the GPU nodes may lack the screen libraries that the normal one needs
  python -c "import cv2, torch, ijson, sklearn, imageio_ffmpeg; from ultralytics import YOLO; YOLO('yolo26m.pt'); YOLO('yolo26n.pt'); print('installed: torch', torch.__version__, 'cv2', cv2.__version__)"      # compute nodes may not have internet, so fetch the weights now
fi
[ "$1" = env ] && exit 0
. hpc/where.sh
python - <<'P'
import os, sys, time
from huggingface_hub import snapshot_download
def get(*p):
    for k in range(5):
        try: snapshot_download("atomscott/soccertrack-v2", repo_type="dataset", revision="v1.2", local_dir=os.environ["BLOKK_DATA"], allow_patterns=list(p), max_workers=4); return True
        except Exception as e: print(f"attempt {k + 1} failed, {type(e).__name__}: {str(e)[:300]}", flush=True); time.sleep(20*(k + 1))
    return False
M = os.environ.get("BLOKK_MATCHES", "128057 117093").split(); half = lambda m: get(f"videos/{m}/{m}_panorama_1st_half.mp4", f"gsr/{m}/{m}_1st.json", f"bas/{m}/{m}_12_class_events.json", f"raw/{m}/{m}_keypoints.json")
print(f"match {M[0]} for the site, 6 GB", flush=True); a = half(M[0]); print("marked clips, 3.5 GB", flush=True); b = get("mot/*.txt", "mot/clips/*.mp4")
for m in M[1:]: print(f"match {m} for the site, 6 GB", flush=True); print("ok" if half(m) else f"left out {m}", flush=True)
sys.exit(0 if a or b else 1)                                          # one half of the data is enough to do something useful
P
python - <<'P'
import sys; sys.path.insert(0, "video")
import cv2
from dataset import boxes, camera, clip, events, path, video
def see(f, m):
    try: print(m, f(m), flush=True)
    except BaseException as e: print(m, "PROBLEM", type(e).__name__, e, flush=True)
def one(m): c = cv2.VideoCapture(clip(m)); return f"{int(c.get(3))}x{int(c.get(4))}, {int(c.get(7))} frames in the clip, {len(boxes(m))} marked"
def two(m): c = cv2.VideoCapture(video(m)); camera(m, (int(c.get(3)), int(c.get(4)))); path(f"gsr/{m}/{m}_1st.json"); return f"{len(events(m))} events in the first half"
for m in "117092 117093 118575 118576 118577 118578 128058 132877".split(): see(one, m)
for m in ("128057", "117093"): see(two, m)
P
du -sh "$BLOKK_DATA"
