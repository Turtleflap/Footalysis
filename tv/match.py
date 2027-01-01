"""A whole TV match -> who defends, in which block, and for how long. Runs on your own computer. Only numbers are saved, no pictures.
    python tv/match.py measure "match.mp4" work/match.jsonl            # slow part, can be stopped and started again
    python tv/match.py read work/match.jsonl --teams Brazil:yellow Norway:red --ignore green black --truth tv/fifa_bra_nor.json"""
import argparse, json, os, sys, time, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path += [HERE, HERE + "/../video"]
COL = dict(yellow=(200, 118, 190), red=(125, 185, 160), blue=(110, 135, 85), white=(235, 128, 126), black=(40, 128, 128), green=(130, 85, 150), skyblue=(190, 118, 108), orange=(165, 160, 185), purple=(80, 155, 100))      # Lab, 0-255
FW = np.array([.35, 1.3, 1.3])

def measure(a):
    import cv2, torch
    from ultralytics import YOLO
    from calib import Calib
    from pipeline import shirt
    dev = a.device or ("cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"); C, m = Calib(dev), YOLO(a.weights); c = cv2.VideoCapture(a.video); fps = c.get(5); end = min(a.end or 1e9, c.get(7)/fps); os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    seen = {round(json.loads(l)["t"], 2) for l in open(a.out)} if os.path.exists(a.out) else set(); T = [round(t, 2) for t in np.arange(a.start, end, 1/a.fps) if round(t, 2) not in seen]; print(f"{len(T)} frames to go on {dev}", flush=True)
    if not T: return
    c.set(0, T[0]*1000); n = int(round(c.get(0)/1000*fps)); t0 = time.time()
    with open(a.out, "a") as f:
        for i, t in enumerate(T):
            if t*fps - n > 90: c.set(0, t*1000); n = int(round(t*fps))
            while n < round(t*fps): c.grab(); n += 1
            ok, img = c.read(); n += 1
            if not ok: break
            h, w = img.shape[:2]; g = cv2.cvtColor(img[int(.3*h):], cv2.COLOR_BGR2HSV); grass = float(((g[..., 0] > 28) & (g[..., 0] < 75) & (g[..., 1] > 60)).mean()); r = dict(t=t, grass=round(grass, 2))
            if grass > .6:
                q = C(img)
                if q:
                    y = m.predict(img, imgsz=w, conf=.08, classes=[0, 32], verbose=False, device=dev)[0].boxes; b, k, s = y.xyxy.cpu().numpy(), y.cls.cpu().numpy(), y.conf.cpu().numpy(); lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB); p = (k == 0) & (s > .25); u = np.where(k == 32)[0]
                    r.update(q, b=b[p].round(1).tolist(), c=[shirt(lab, v).round().tolist() for v in b[p]], ball=[*((b[u[s[u].argmax()]][:2] + b[u[s[u].argmax()]][2:])/2).round(1).tolist(), round(float(s[u].max()), 2)] if len(u) else None)
            f.write(json.dumps(r, separators=(",", ":")) + "\n"); f.flush()
            if i % 50 == 49: e = (time.time() - t0)/(i + 1); print(f"{t/60:.1f} min into the match, {e:.2f} s per frame, about {e*(len(T) - i - 1)/60:.0f} min left", flush=True)

def load(f, teams, ignore=()):                                                    # jsonl -> frames with positions in metres, team 0/1/2 and the ball
    from calib import ground
    R = sorted((json.loads(l) for l in open(f)), key=lambda r: r["t"]); K = [r for r in R if "P" in r]; good = [r for r in K if r["err"] < 6 and r["n"] >= 8]; med = np.median([r["pos"] for r in good], 0); ref = np.array([COL[c] for c in [c for _, c in teams] + list(ignore)], float); F = []
    for r in K:
        if np.linalg.norm(np.array(r["pos"]) - med) > 14 or r["err"] > 8 or not r["b"]: continue      # the main camera stands still, so a very different position means another camera or a bad fit
        b = np.array(r["b"]); X = ground(r["P"], np.c_[(b[:, 0] + b[:, 2])/2, b[:, 3]]); D = np.linalg.norm((np.array(r["c"], float)[:, None] - ref[None])*FW, axis=2); k = np.where(D.min(1) < 55, np.minimum(D.argmin(1), 2), 2); on = (abs(X[:, 0]) < 53.5) & (abs(X[:, 1]) < 35)
        B = ground(r["P"], np.array([r["ball"][:2]]))[0] if r["ball"] else None; F.append(dict(t=r["t"], P=r["P"], X=X[on], k=k[on], b=b[on], ball=B))
    print(f"{len(R)} frames looked at, {len(K)} with a pitch, {len(F)} from the main camera at {med.round(1)} m"); return F

def interpret(F, hold=2., settle=3.):
    from read_block import block
    t = np.array([f["t"] for f in F]); d = np.array([np.mean(f["X"][f["k"] == 1, 0]) - np.mean(f["X"][f["k"] == 0, 0]) if min((f["k"] == 0).sum(), (f["k"] == 1).sum()) > 3 else np.nan for f in F])
    right1 = np.array([np.nanmedian(d[abs(t - u) < 240]) > 0 for u in t])                              # does team 1 defend the right goal? Changes once, at half-time
    own, last = [], (-99, -1)                                                                          # who is on the ball
    for f in F:
        q = -1
        if f["ball"] is not None and len(f["X"]):
            e = np.hypot(*(f["X"] - f["ball"]).T); i = e.argmin(); q = int(f["k"][i]) if e[i] < 2.5 and f["k"][i] < 2 else -1
        own.append(q)
    pos, cur, since, cand = [], -1, -99, (-1, 0)
    for i, q in enumerate(own):
        if i and t[i] - t[i-1] > 8: cur, cand = -1, (-1, 0)                                            # a replay or a cut: start again
        if q >= 0 and q != cur:
            cand = cand if cand[0] == q else (q, t[i])
            if cur < 0 or t[i] - cand[1] >= hold: cur, since = q, cand[1] if cur >= 0 else t[i] - settle
        elif q == cur: cand = (-1, 0)
        pos.append((cur, t[i] - since))
    O = []
    for f, r1, (p, age) in zip(F, right1, pos):
        if p < 0: O.append(None); continue
        k = 1 - p; s = 1 if (k == 1) == r1 else -1; X = f["X"][f["k"] == k]*s
        O.append(dict(k=k, s=s, p=block(X), last=52.5 - X[:, 0].max(), n=len(X), settled=age >= settle) if len(X) >= 6 else None)
    return O

def read(a):
    teams = [q.split(":") for q in a.teams]; F = load(a.data, teams, a.ignore); O = interpret(F); S = {n: np.zeros(3) for n, _ in teams}
    for o in O:
        if o and o["settled"]: S[teams[o["k"]][0]][o["p"].argmax()] += 1
    truth = json.load(open(a.truth)) if a.truth else {}; out = {}
    for n, v in S.items():
        q = v/max(v.sum(), 1); out[n] = dict(frames=int(v.sum()), high=round(q[0], 3), mid=round(q[1], 3), low=round(q[2], 3)); g = truth.get(n); z = np.array([g["high"], g["mid"], g["low"]], float) if g else None
        print(f"{n:<10} {int(v.sum()):>5} frames   high {q[0]:.0%}  mid {q[1]:.0%}  low {q[2]:.0%}" + (f"   FIFA {' / '.join(f'{x:.0%}' for x in z/z.sum())}   average gap {abs(q - z/z.sum()).mean()*100:.0f} points" if g else ""))
    json.dump(out, open(os.path.splitext(a.data)[0] + "_result.json", "w"), indent=1)

if __name__ == "__main__":
    p = argparse.ArgumentParser(); s = p.add_subparsers(dest="cmd", required=True); m = s.add_parser("measure"); [m.add_argument(x) for x in ("video", "out")]; m.add_argument("--fps", type=float, default=1); m.add_argument("--start", type=float, default=0); m.add_argument("--end", type=float); m.add_argument("--weights", default=os.path.expanduser("~/blokk_models/yolo26m.pt")); m.add_argument("--device")
    r = s.add_parser("read"); r.add_argument("data"); r.add_argument("--teams", nargs=2, required=True); r.add_argument("--ignore", nargs="*", default=[], help="shirt colours of keepers and referee"); r.add_argument("--truth"); a = p.parse_args(); (measure if a.cmd == "measure" else read)(a)
