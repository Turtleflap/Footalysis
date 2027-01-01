"""Video -> player positions in metres, teams and block. One fixed camera that sees the whole pitch.
    python pipeline.py clip.mp4 camera.npz out.json --weights yolo26m.pt"""
import argparse, json, cv2, numpy as np, torch
from scipy.optimize import linear_sum_assignment as lsa
from sklearn.cluster import AgglomerativeClustering
from torchvision.ops import nms
from ultralytics import YOLO
from camera import Camera, Lp, Wp

def detect(model, img, conf, tile, over, dev):                         # wide frame in overlapping tiles, so far-away players keep their pixels
    h, w = img.shape[:2]; xs = sorted({*range(0, max(w - tile, 0) + 1, tile - over), max(w - tile, 0)}); T = [img[:, x:x + tile] for x in xs]; B, S = [], []
    for x, r in zip(xs, model.predict(T, imgsz=tile, conf=conf, classes=None if len(model.names) < 10 else [0], verbose=False, device=dev)):
        b = r.boxes.xyxy.cpu(); names = [r.names[int(c)] for c in r.boxes.cls]; k = torch.tensor([n in ("person", "player") for n in names], dtype=torch.bool)
        k &= ~(((b[:, 0] < 4) & (x > 0)) | ((b[:, 2] > tile - 4) & (x + tile < w))) if len(b) else k          # cut by a tile edge: the neighbour tile has it whole
        b = b[k]; b[:, [0, 2]] += x; B.append(b); S.append(r.boxes.conf.cpu()[k])
    B, S = torch.cat(B), torch.cat(S); k = nms(B, S, .5); return B[k].numpy(), S[k].numpy()

def shirt(lab, b):                                                     # colour of the brightest half of the upper body. Skips grass, shadow folds and dark numbers.
    x0, y0, x1, y1 = b; w, h = x1 - x0, y1 - y0; c = lab[int(y0 + .18*h):int(y0 + .5*h) + 1, int(x0 + .25*w):int(x1 - .25*w) + 1].reshape(-1, 3).astype("f4")
    g = c[c[:, 1] > 118]; g = g if len(g) > 5 else c; return np.median(g[g[:, 0] >= np.median(g[:, 0])], 0) if len(g) else np.array([0, 128, 128.])

FW = np.array([.35, 1.3, 1.3], "f4")                                   # sun and shade change lightness most, so it counts least
def teams(C, w):                                                       # C: median colour per track, w: track length. The two largest colour groups are the teams.
    g = AgglomerativeClustering(None, distance_threshold=26, linkage="average").fit(C*FW).labels_; u = np.unique(g); n = np.array([w[g == q].sum() for q in u]); a, b = u[np.argsort(-n)][:2]
    m = [np.average(C[g == q], 0, w[g == q]) for q in (a, b)]; return np.where(g == a, 0, np.where(g == b, 1, 2)), m

def track(F, dt, vmax=9.5, keep=1.6):                                  # Hungarian matching on the pitch, in metres
    T, live = [], []
    for i, (P, K, B) in enumerate(F):
        live = [t for t in live if (i - t["i"][-1])*dt <= keep]
        if live and len(P):
            q = np.array([np.add(t["p"][-1], np.multiply(t["v"], (i - t["i"][-1])*dt)) for t in live]); D = np.hypot(*(q[:, None] - P[None]).transpose(2, 0, 1)); gap = np.array([(i - t["i"][-1])*dt for t in live])[:, None]
            D2 = D + np.minimum(np.linalg.norm((np.array([np.median(t["c"][-9:], 0) for t in live])[:, None] - K[None])*FW, axis=2)/9, 5); r, c = lsa(np.where(D < 1.5 + vmax*gap*.7, D2, 1e3)); ok = D2[r, c] < 1.5 + vmax*gap[r, 0]*.7 + 3; pairs = dict(zip(c[ok], r[ok]))
        else: pairs = {}
        for j in range(len(P)):
            t = live[pairs[j]] if j in pairs else None
            if t is None: t = dict(i=[], p=[], b=[], c=[], v=np.zeros(2)); T.append(t); live.append(t)
            if t["i"]: t["v"] = .6*t["v"] + .4*np.clip((P[j] - t["p"][-1])/((i - t["i"][-1])*dt), -vmax, vmax)
            t["i"].append(i); t["p"].append(P[j]); t["b"].append(B[j]); t["c"].append(K[j])
    return T

def smooth(t, n):                                                      # fill short gaps, then a light average
    i = np.arange(t["i"][0], t["i"][-1] + 1); f = lambda a: np.stack([np.interp(i, t["i"], c) for c in np.array(a, float).T], 1); w = lambda a: np.stack([np.convolve(np.pad(c, n//2, "edge"), np.ones(n)/n, "valid") for c in a.T], 1)
    return i, w(f(t["p"])), w(f(t["b"]))

def run(a):
    cam = Camera.load(a.camera); m = YOLO(a.weights); c = cv2.VideoCapture(a.video); fps = c.get(cv2.CAP_PROP_FPS); st = max(round(fps/a.rate), 1); F, C, n = [], [], 0
    if a.start: c.set(cv2.CAP_PROP_POS_FRAMES, int(a.start*fps))
    while a.seconds is None or n < a.seconds*fps:
        ok, img = c.read()
        if not ok: break
        if n % st == 0:
            B, _ = detect(m, img, a.conf, a.tile, a.overlap, a.device); P = cam.pitch(np.c_[(B[:, 0] + B[:, 2])/2, B[:, 3] - .02*(B[:, 3] - B[:, 1])]) if len(B) else np.zeros((0, 2))
            k = np.isfinite(P).all(1) & (abs(P[:, 0]) < Lp/2 + 1) & (P[:, 1] < Wp/2 + .8) & (P[:, 1] > -Wp/2 - .2); lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB); C += [shirt(lab, b) for b in B[k]]; F.append((P[k], B[k]))
        n += 1
    return finish(F, C, st/fps, cam, [int(c.get(3)), int(c.get(4))], a)

def finish(F, C, dt, cam, size, a):
    if len(C) < 5*len(F): raise RuntimeError(f"only {len(C)/max(len(F), 1):.1f} players found per frame")
    s = np.cumsum([0] + [len(f[0]) for f in F]); C = np.array(C, "f4"); T = [t for t in track([(f[0], C[s[i]:s[i + 1]], f[1]) for i, f in enumerate(F)], dt) if len(t["i"])*dt >= a.min_track]; out = []
    k, col = teams(np.array([np.median(t["c"], 0) for t in T]), np.array([len(t["i"]) for t in T]))
    for t, q in zip(T, k): i, p, b = smooth(t, a.smooth); out.append(dict(team=int(q), i0=int(i[0]), p=p.round(2).tolist(), b=b.round(1).tolist()))
    left = np.mean([np.mean([q[0] for q in t["p"]]) for t in out if t["team"] == 0]) <= np.mean([np.mean([q[0] for q in t["p"]]) for t in out if t["team"] == 1])
    if not left:                                                       # team 0 is always the one defending the left goal
        col = col[::-1]
        for t in out: t["team"] = {0: 1, 1: 0, 2: 2}[t["team"]]
    rgb = [cv2.cvtColor(np.uint8([[q]]), cv2.COLOR_LAB2RGB)[0, 0].tolist() for q in col]; O = dict(rate=1/dt, n=len(F), size=size, colours=rgb, grid=cam.grid(), tracks=out); json.dump(O, open(a.out, "w"), separators=(",", ":"))
    per = [[sum(t["team"] == k and t["i0"] <= i < t["i0"] + len(t["p"]) for t in out) for i in range(len(F))] for k in (0, 1)]; print(f"{len(F)} samples at {1/dt:.0f} Hz, {len(out)} tracks, players per team: median {np.median(per[0]):.0f} and {np.median(per[1]):.0f}, shirt colours {rgb}"); return O

if __name__ == "__main__":
    q = argparse.ArgumentParser(); [q.add_argument(x) for x in ("video", "camera", "out")]; q.add_argument("--weights", default="yolo26m.pt")
    for k, v in dict(rate=5., conf=.2, tile=1280, overlap=240, start=0., min_track=1., smooth=3).items(): q.add_argument("--" + k.replace("_", "-"), type=type(v), default=v)
    q.add_argument("--seconds", type=float); q.add_argument("--device"); run(q.parse_args())
