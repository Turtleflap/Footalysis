"""Find lively half minutes in the test matches, run the pipeline on them and put the best on the site."""
import argparse, json, os, subprocess, sys, cv2, numpy as np
from types import SimpleNamespace as NS
from dataset import RUN, camera, events, positions, video
from evaluate import compare, text
from pipeline import run
from read_block import read
HERE = os.path.dirname(os.path.abspath(__file__))

def windows(ev, length, n, end):                                       # many actions, one to three real turnovers, no stops in play
    W = []
    for t in np.arange(5, end - length, 5.):
        q = [e for e in ev if t <= e[0] < t + length]
        if len(q) < 8 or any(e[2] in ("OUT", "GOAL", "FREE KICK", "THROW IN") for e in q): continue
        s = sum(a[1] != b[1] for a, b in zip(q, q[1:])); W.append((len(q) - 3*abs(s - 2), t))
    out = []
    for _, t in sorted(W, reverse=True):
        if all(abs(t - u) > length for u in out): out.append(t)
        if len(out) == n: break
    return out

def names(f):                                                          # what to call the teams: their shirt colour
    L = {"White": (235, 235, 235), "Black": (35, 35, 40), "Red": (190, 45, 50), "Blue": (50, 100, 185), "Light blue": (120, 180, 225), "Green": (40, 130, 70), "Yellow": (225, 205, 60), "Orange": (225, 120, 40), "Purple": (110, 60, 140), "Grey": (130, 130, 130)}
    n = [min(L, key=lambda k: np.linalg.norm(np.array(L[k]) - q)) for q in json.load(open(f))["colours"]]; return n if n[0] != n[1] else ["Left team", "Right team"]

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--matches", nargs="+", default=["128057", "117093"]); a.add_argument("--base", default="yolo26m.pt"); a.add_argument("--length", type=float, default=32); a.add_argument("--tries", type=int, default=8); a.add_argument("--keep", type=int, default=2, help="clips per match"); a.add_argument("--end", type=float, default=2650); a.add_argument("--device", default="0"); a = a.parse_args()
    os.makedirs(f"{RUN}/clips", exist_ok=True); log = []; own = f"{RUN}/players.pt"; W = [a.base] + ([own] if os.path.exists(own) else []); good = lambda q: q["found"]*q["right"] - .05*q["error"]
    def attempt(mid, v, t, w, G, ev, fps, tag):
        tr = f"{RUN}/clips/{mid}_{int(t)}{tag}.json"; O = run(NS(video=v, camera=f"{RUN}/clips/{mid}.npz", out=tr, weights=w, rate=5., conf=.25, tile=1280, overlap=240, start=t, seconds=a.length, min_track=1., smooth=3, device=a.device)); e = [[x[0] - t, x[1]] for x in ev if t - 12 <= x[0] < t + a.length]; json.dump(e, open(tr[:-5] + "_ev.json", "w")); R = read(O, e); q = compare(O, R, G, int(t*fps))
        if q["lag"]:                                                   # seeking in the video landed a little off: move the events the same way and read again
            e = [[x[0] - q["lag"]/fps, x[1]] for x in e]; json.dump(e, open(tr[:-5] + "_ev.json", "w")); R = read(O, e); q = compare(O, R, G, int(t*fps), lags=[q["lag"]])
        return tr[:-5], q, R
    for mid in a.matches:
        try:
            v = video(mid); c = cv2.VideoCapture(v); size = int(c.get(3)), int(c.get(4)); fps = c.get(5); cam = camera(mid, size); np.savez(f"{RUN}/clips/{mid}.npz", p=cam.p, px=cam.px, xy=cam.xy, near=np.zeros((0, 2))); ev = events(mid); G = positions(mid); C = []; T = windows(ev, a.length, a.tries, a.end); w = W[0]
            def trial(t, m):
                try: return good(attempt(mid, v, t, m, G, ev, fps, "_test")[1])
                except Exception as e: print(f"{mid}: {os.path.basename(m)} failed on this window, {e}"); return -1.
            if len(W) > 1 and T:                                       # the night's model is only used if it beats the standard one on this match
                S = [np.mean([trial(t, m) for t in T[:2]]) for m in W]; w = W[int(np.argmax(S))]; print(f"{mid}: standard {S[0]:.3f}, trained tonight {S[1]:.3f}, using {os.path.basename(w)}", flush=True)
            for t in T: tr, q, R = attempt(mid, v, t, w, G, ev, fps, ""); kinds = len({(x[2], x[3]) for x in R["chapters"]}); C.append((kinds + 4*good(q) + 2*q["block"], t, q, tr)); print(mid, int(t), q, "chapters", kinds, flush=True)
            for s, t, q, tr in sorted(C, key=lambda x: -x[0])[:a.keep]:
                y = cam.pixel([[x, z] for x in np.linspace(-52, 52, 30) for z in (-34, 34)])[:, 1]; y0 = int(max(y.min() - 110, 0))//2*2; h = int(min(y.max() + 60, size[1]) - y0)//2*2
                subprocess.run([sys.executable, f"{HERE}/read_block.py", tr + ".json", tr + "_ev.json", v, f"{HERE}/../site/clips", f"{mid}_{int(t)}", "--title", f"University match {mid}, {int(t)//60}:{int(t) % 60:02d}", "--crop", "0", str(y0), str(size[0]), str(h), "--start", str(t), "--seconds", str(a.length), "--names", *names(tr + ".json"), "--quality", text(q)], check=True); log.append(dict(match=mid, start=t, weights=os.path.basename(w), **q))
        except Exception as e: print(f"{mid}: skipped, {type(e).__name__}: {e}", flush=True)
    json.dump(log, open(f"{HERE}/../site/clips/results.json", "w"), indent=1); print("\n".join(map(str, log)) or "no clips made")
