"""SoccerTrack v2, release v1.2 (CC BY 4.0), checked against the files on Hugging Face on 31 December 2026.
mot/<id>.txt + mot/clips/<id>.mp4   four minutes per match, a box around all 22 players in every frame, frames from 0
videos/ gsr/ bas/ raw/              whole halves, positions in metres, events and marked pitch points"""
import glob, json, os, numpy as np
from camera import Camera, fit
DATA = os.environ.get("BLOKK_DATA", os.path.expanduser("~/blokk_data")); RUN = f"{DATA}/{os.environ.get('BLOKK_RUN', 'night')}"     # raw data | everything one run makes
def path(p):
    f = f"{DATA}/{p}"
    if not os.path.exists(f): raise FileNotFoundError(f"missing {f}. Run hpc/setup.sh")
    return f
clip = lambda m: path(f"mot/clips/{m}.mp4")
video = lambda m: path(f"videos/{m}/{m}_panorama_1st_half.mp4")

def boxes(m):                                                          # {frame: [n, 4] x y w h}
    a = np.loadtxt(path(f"mot/{m}.txt"), delimiter=",", usecols=(0, 2, 3, 4, 5)); f = a[:, 0].astype(int); o = np.argsort(f, kind="stable"); u, i = np.unique(f[o], return_index=True); return dict(zip(u.tolist(), np.split(a[o, 1:], i[1:])))

def camera(m, size):                                                   # marked points, in metres from the far left corner, y towards the camera
    J = json.load(open(path(f"raw/{m}/{m}_keypoints.json"))); xy = np.array([[float(v) for v in k.strip("()").split(",")] for k in J]); xy = np.c_[xy[:, 0] - 52.5, 34 - xy[:, 1]]; px = np.array(list(J.values()), float).reshape(-1, 2)
    p, *_ = fit(px, xy, [], size=size); c = Camera(p, px, xy); e = np.hypot(*(c.pitch(px) - xy).T); print(f"{m}: camera fitted to {len(px)} points, median error {np.nanmedian(e):.2f} m", flush=True); return c

def positions(m, step=5):                                              # {frame from 0: [(side, role, x, y)]}, y turned so it points away from the camera
    import ijson
    out = {}
    with open(path(f"gsr/{m}/{m}_1st.json"), "rb") as f:
        for a in ijson.items(f, "annotations.item", use_float=True):
            b, t = a.get("bbox_pitch"), a.get("attributes") or {}
            if not b or t.get("role") is None or b.get("x_bottom_middle") is None: continue
            k = int(str(a["image_id"])[-6:]) - 1
            if k % step == 0: out.setdefault(k, []).append(({"left": 0, "right": 1}.get(t.get("team"), 2), t["role"], float(b["x_bottom_middle"]), -float(b["y_bottom_middle"])))
    return out

def events(m):                                                         # [[seconds from the first frame, acting side, label]], first half
    J = json.load(open(path(f"bas/{m}/{m}_12_class_events.json"))); return sorted([(a["frame"] - 1)/25, {"left": 0, "right": 1}[a["team"]], a["label"].upper()] for a in J["actions"] if a["gameTime"].startswith("1") and a.get("team") in ("left", "right"))
