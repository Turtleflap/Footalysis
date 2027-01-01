"""Draw the defending shape on a piece of the match. PRIVATE file for your own screen: the broadcast must not go on GitHub, Netlify or the cluster.
    python tv/match.py measure "match.mp4" work/bit.jsonl --fps 5 --start 1500 --end 1525
    python tv/overlay.py "match.mp4" work/bit.jsonl privat/bit.mp4 --teams Brazil:yellow Norway:red --ignore green black"""
import argparse, os, sys, cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path += [HERE, HERE + "/../video"]
from calib import pixel
from match import interpret, load
BGR = [(216, 211, 159), (160, 147, 59), (92, 79, 11)]; WORD = ["High block", "Mid block", "Low block"]
def label(img, s, x, y, z, bar=None):
    f = cv2.FONT_HERSHEY_DUPLEX; (w, h), _ = cv2.getTextSize(s, f, z, 2); cv2.rectangle(img, (x, y - h - 14), (x + w + 26, y + 12), (43, 35, 20), -1)
    if bar: cv2.rectangle(img, (x - 12, y - h - 14), (x, y + 12), bar, -1)
    cv2.putText(img, s, (x + 13, y), f, z, (255, 255, 255), 2, cv2.LINE_AA)
if __name__ == "__main__":
    a = argparse.ArgumentParser(); [a.add_argument(x) for x in ("video", "data", "out")]; a.add_argument("--teams", nargs=2, required=True); a.add_argument("--ignore", nargs="*", default=[]); a = a.parse_args(); teams = [q.split(":") for q in a.teams]; F = load(a.data, teams, a.ignore); O = interpret(F); T = np.array([f["t"] for f in F]); os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    p = np.array([o["p"] if o else [0, 0, 0] for o in O]); G = [p[(abs(T - t) < 1.) & (p.sum(1) > 0)] for t in T]; cls = [int(g.mean(0).argmax()) if len(g) else -1 for g in G]
    c = cv2.VideoCapture(a.video); fps = c.get(5); c.set(0, T[0]*1000); W, H = int(c.get(3)), int(c.get(4)); v = cv2.VideoWriter(a.out, cv2.VideoWriter_fourcc(*"mp4v"), fps, (W, H)); t = T[0]
    while t <= T[-1]:
        ok, img = c.read()
        if not ok: break
        i = int(np.searchsorted(T, t, "right") - 1); o = O[i]
        if o and t - T[i] < .6:
            j = min(i + 1, len(T) - 1); w = min((t - T[i])/max(T[j] - T[i], 1e-6), 1) if T[j] - T[i] < .5 else 0; P = np.array(F[i]["P"])*(1 - w) + np.array(F[j]["P"])*np.sign(np.sum(np.array(F[i]["P"])*np.array(F[j]["P"])))*w; X = F[i]["X"][F[i]["k"] == o["k"]]; h = cv2.convexHull(X.astype("f4"))[:, 0]
            Q = np.concatenate([np.linspace(h[n], h[(n + 1) % len(h)], 12) for n in range(len(h))]); u = pixel(P, Q).astype(int); m = img.copy(); cv2.fillPoly(m, [u], BGR[cls[i]]); img = cv2.addWeighted(m, .42, img, .58, 0); cv2.polylines(img, [u], True, (255, 255, 255), 2, cv2.LINE_AA)
            x = o["s"]*(52.5 - o["last"]); b = pixel(P, np.c_[np.full(30, x), np.linspace(X[:, 1].min(), X[:, 1].max(), 30)]).astype(int); cv2.polylines(img, [b], False, (63, 210, 255), 5, cv2.LINE_AA); label(img, f"{teams[o['k']][0]} defending: {WORD[cls[i]]}", 112, 180, 1.4, BGR[cls[i]]); label(img, f"{o['last']:.0f} m to goal", 112, 245, .95)
        v.write(img); t += 1/fps
    v.release(); print("wrote", a.out)
