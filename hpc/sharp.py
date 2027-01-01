"""Make the chosen clips again with a sharper picture (2880 pixels wide). No GPU needed, about a minute per clip.
    cd ~/blokk-hpc && . hpc/where.sh && python hpc/sharp.py            # writes to site/sharp"""
import glob, json, os, subprocess, sys, cv2, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H); sys.path.insert(0, R + "/video")
from dataset import RUN, camera, video
O = R + "/site/sharp"; os.makedirs(O, exist_ok=True)
for f in sorted(glob.glob(R + "/site/clips/[0-9]*_*.js")):
    s = open(f).read(); j = json.loads(s[s.index("]=") + 2:].strip().rstrip(";")); m, t = j["id"].split("_"); v = video(m); c = cv2.VideoCapture(v); W, h = int(c.get(3)), int(c.get(4)); cam = camera(m, (W, h)); tr = f"{RUN}/clips/{j['id']}"
    y = cam.pixel([[x, z] for x in np.linspace(-52, 52, 30) for z in (-34, 34)])[:, 1]; y0 = int(max(y.min() - 110, 0))//2*2; q = int(min(y.max() + 60, h) - y0)//2*2
    subprocess.run([sys.executable, R + "/video/read_block.py", tr + ".json", tr + "_ev.json", v, O, j["id"], "--title", j["title"], "--crop", "0", str(y0), str(W), str(q), "--start", t, "--seconds", str(j["n"]/j["rate"]), "--names", *["Blue" if n == "Light blue" else n for n in j["names"]], "--quality", j["quality"], "--width", str(min(W, 2880)), "--kbit", "3200"], check=True)
if os.path.exists(O + "/index.js"): os.remove(O + "/index.js")
print("done:", *sorted(os.listdir(O)))
