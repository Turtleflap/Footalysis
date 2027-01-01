"""Make the site clips from tracks that make_clips.py already saved. No GPU needed.   python video/render_clips.py 128057 2560 1445"""
import json, os, subprocess, sys, cv2, numpy as np
from camera import Camera
from dataset import RUN, positions, video
from evaluate import compare, text
from make_clips import HERE, names
from read_block import read
mid, T, L = sys.argv[1], [int(t) for t in sys.argv[2:]], 32.
v = video(mid); c = cv2.VideoCapture(v); size = int(c.get(3)), int(c.get(4)); fps = c.get(5); cam = Camera.load(f"{RUN}/clips/{mid}.npz"); G = positions(mid); log = []
y = cam.pixel([[x, z] for x in np.linspace(-52, 52, 30) for z in (-34, 34)])[:, 1]; y0 = int(max(y.min() - 110, 0))//2*2; h = int(min(y.max() + 60, size[1]) - y0)//2*2
for t in T:
    tr = f"{RUN}/clips/{mid}_{t}"; O = json.load(open(tr + ".json")); q = compare(O, read(O, json.load(open(tr + "_ev.json"))), G, int(t*fps)); print(t, q, flush=True)
    if not (q["found"] > .9 and q["error"] < 2 and q["block"] > .8): print(t, "left out: needs over 90% of the players found, under 2 m error and over 80% right block", flush=True); continue
    subprocess.run([sys.executable, f"{HERE}/read_block.py", tr + ".json", tr + "_ev.json", v, f"{HERE}/../site/clips", f"{mid}_{t}", "--title", f"University match {mid}, {t//60}:{t % 60:02d}", "--crop", "0", str(y0), str(size[0]), str(h), "--start", str(t), "--seconds", str(L), "--names", *names(tr + ".json"), "--quality", text(q)], check=True)
    log.append(dict(match=mid, start=float(t), weights="players.pt", **q))
json.dump(log, open(f"{HERE}/../site/clips/results.json", "w"), indent=1); print("RENDER OK", len(log))
