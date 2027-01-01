"""Tracks -> what the viewer sees: who defends, which block, last line and team length. Then a small web clip next to it.
    python read_block.py tracks.json events.json clip.mp4 ../site/clips demo --title "..." """
import argparse, json, os, re, shutil, subprocess, numpy as np
try: FF = __import__("imageio_ffmpeg").get_ffmpeg_exe()            # comes with libx264, which the ffmpeg on a cluster often lacks
except ImportError: FF = shutil.which("ffmpeg")
HERE = os.path.dirname(os.path.abspath(__file__)); W = {k: np.array(v) for k, v in json.loads(re.sub(r"^window\.NET=|;$", "", open(HERE + "/../site/data/model.js").read())).items()}
lin = lambda n, x: x @ W[n + ".weight"].reshape(-1, x.shape[-1]).T + W[n + ".bias"]; relu = lambda x: np.maximum(x, 0)
def block(P, L=105.):                                                  # P [n,2], x towards the goal being defended
    z = relu(lin("b", relu(lin("a", np.c_[(L/2 - P[:, 0])/50, P[:, 1]/34])))); v = lin("d", relu(lin("c", np.r_[z.mean(0), z.max(0)]))); e = np.exp(v - v.max()); return e/e.sum()
def ma(a, n): a = np.asarray(a, float); k = np.ones(n)/n; f = lambda c: np.convolve(np.pad(c, n//2, "edge"), k, "valid"); return f(a) if a.ndim == 1 else np.stack([f(c) for c in a.T], 1)

def defending(ev, n, rate, hold=1.5):                                  # ev: [[seconds, acting side]]. A turnover counts when the other side keeps the ball for `hold` seconds.
    ev = [[max(e[0], 0), e[1]] for e in ev]; s = np.full(n, 1 - ev[0][1]); cur = ev[0][1]
    for i, (t, k) in enumerate(ev):
        nxt = next((u for u, q in ev[i + 1:] if q != k), n/rate)
        if k != cur and nxt - t >= hold: cur = k; s[int(t*rate):] = 1 - k
    return s

def read(O, ev):
    n, r = O["n"], O["rate"]; side = defending(ev, n, r); pr, last, front, m = np.zeros((n, 3)), np.zeros(n), np.zeros(n), np.zeros(n)
    for i in range(n):
        k = side[i]; s = -1 if k == 0 else 1; P = np.array([t["p"][i - t["i0"]] for t in O["tracks"] if t["team"] == k and t["i0"] <= i < t["i0"] + len(t["p"])]).reshape(-1, 2)*s; m[i] = len(P)
        if len(P) < 6: pr[i], last[i], front[i] = pr[i-1], last[i-1], front[i-1]; continue
        pr[i], last[i], front[i] = block(P), 52.5 - P[:, 0].max(), 52.5 - P[:, 0].min()
    cut = [0, *(np.where(np.diff(side))[0] + 1), n]; w = int(r) | 1
    for a, b in zip(cut, cut[1:]):
        if b - a > w: pr[a:b], last[a:b], front[a:b] = ma(pr[a:b], w), ma(last[a:b], w), ma(front[a:b], w)
    c = pr.argmax(1); turn = np.zeros(n, bool)
    for a in cut[1:-1]: turn[a:a + int(1.2*r)] = True
    seg = []                                                           # chapters: merge readings shorter than two seconds into the one before
    for i in range(n):
        key = (int(side[i]), int(c[i]))
        if turn[i]: continue
        if seg and seg[-1][2:] == list(key): seg[-1][1] = i
        else: seg.append([i, i, *key])
    out = []
    for q in seg:
        if q[1] - q[0] < 2*r and out and out[-1][2] == q[2]: out[-1][1] = q[1]
        elif out and out[-1][2:] == q[2:]: out[-1][1] = q[1]
        elif q[1] - q[0] >= 1*r or not out: out.append(q)
    for a, q in zip([0] + [q[1] + 1 for q in out], out): c[a:q[1] + 1] = q[3]
    if out: c[out[-1][1]:] = out[-1][3]
    return dict(side=side.tolist(), turn=turn.astype(int).tolist(), c=c.tolist(), p=pr.round(2).tolist(), last=last.round(1).tolist(), front=front.round(1).tolist(), chapters=[[int(q[0]), int(q[1]), q[2], q[3]] for q in out])

if __name__ == "__main__":
    a = argparse.ArgumentParser(); [a.add_argument(x) for x in ("tracks", "events", "video", "out", "id")]; a.add_argument("--title", default=""); a.add_argument("--crop", type=int, nargs=4, help="x y w h"); a.add_argument("--cover", type=int, nargs=4, help="x y w h, area hidden behind the top view"); a.add_argument("--blank", type=int, nargs=4, help="x y w h, painted black"); a.add_argument("--quality", default=""); a.add_argument("--width", type=int, default=1920); a.add_argument("--names", nargs=2, default=["Blue", "White"]); a.add_argument("--start", type=float, default=0); a.add_argument("--seconds", type=float); a.add_argument("--kbit", type=int, default=1700); a = a.parse_args()
    O = json.load(open(a.tracks)); R = read(O, json.load(open(a.events))); x, y, w, h = a.crop or [0, 0, *O["size"]]; os.makedirs(a.out, exist_ok=True)
    G = [[[round((u - x)/w, 4), round((v - y)/h, 4)] for u, v in row] for row in O["grid"]]; T = [dict(t=t["team"], i=t["i0"], p=np.round(t["p"], 1).ravel().tolist()) for t in O["tracks"] if t["team"] < 2]
    J = dict(id=a.id, title=a.title, quality=a.quality, names=a.names, rate=O["rate"], n=O["n"], aspect=round(w/h, 4), grid=G, cover=[round((a.cover[0] - x)/w, 4), round((a.cover[1] - y)/h, 4), round(a.cover[2]/w, 4), round(a.cover[3]/h, 4)] if a.cover else None, tracks=T, **R)
    open(f"{a.out}/{a.id}.js", "w").write(f"(window.CLIP=window.CLIP||{{}})['{a.id}']=" + json.dumps(J, separators=(",", ":")) + ";")
    import cv2                                                         # frames are read the same way as in pipeline.py, so graphics and picture cannot drift apart
    c = cv2.VideoCapture(a.video); fps = c.get(5); c.set(cv2.CAP_PROP_POS_FRAMES, int(a.start*fps)) if a.start else None; H = int(round(h*a.width/w/2))*2; n = int((a.seconds or 1e6)*fps)
    f = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{a.width}x{H}", "-r", str(fps), "-i", "-", "-an", "-c:v", "libx264", "-preset", "slow", "-b:v", f"{a.kbit}k", "-maxrate", f"{2*a.kbit}k", "-bufsize", f"{4*a.kbit}k", "-pix_fmt", "yuv420p", "-g", "50", "-movflags", "+faststart", f"{a.out}/{a.id}.mp4"], stdin=subprocess.PIPE)
    while n > 0:
        ok, img = c.read(); n -= 1
        if not ok: break
        if a.blank: q = a.blank; img[q[1]:q[1] + q[3], q[0]:q[0] + q[2]] = 0
        f.stdin.write(cv2.resize(img[y:y + h, x:x + w], (a.width, H), interpolation=cv2.INTER_AREA).tobytes())
    f.stdin.close(); assert f.wait() == 0, "ffmpeg failed"
    subprocess.run([FF, "-v", "error", "-y", "-i", f"{a.out}/{a.id}.mp4", "-frames:v", "1", "-q:v", "4", f"{a.out}/{a.id}.jpg"], check=True)
    ids = sorted(f[:-3] for f in os.listdir(a.out) if f.endswith(".js") and f != "index.js"); f = f"{a.out}/index.js"; old = json.loads(open(f).read()[len("window.CLIPS="):-1]) if os.path.exists(f) else []; L = [q for q in old if q["id"] in ids and q["id"] != a.id] + [dict(id=a.id, title=a.title)]; open(f, "w").write("window.CLIPS=" + json.dumps(L) + ";")
    B = ["high", "mid", "low"]; print(a.id, f"{os.path.getsize(f'{a.out}/{a.id}.mp4')/1e6:.1f} MB", [(f"{q[0]/O['rate']:.0f}-{q[1]/O['rate']:.0f}s", a.names[q[2]], B[q[3]]) for q in R["chapters"]])
