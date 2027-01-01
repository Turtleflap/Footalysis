"""Pipeline against the dataset's own positions: how many players, how far off, and is the block the same?"""
import numpy as np
from scipy.optimize import linear_sum_assignment as lsa
from read_block import block

def compare(O, R, G, f0=0, step=5, lags=range(-60, 61, 5), lim=6):     # G: {frame: [(side, role, x, y)]}, f0: video frame of the first sample
    at = lambda i, k: np.array([t["p"][i - t["i0"]] for t in O["tracks"] if t["team"] == k and t["i0"] <= i < t["i0"] + len(t["p"])]).reshape(-1, 2)
    gt = lambda f, k: np.array([q[2:] for q in G.get(f, []) if q[0] == k and q[1] == "player"], float).reshape(-1, 2)
    def score(l):
        E, tp, ng, n = [], 0, 0, 0
        for i in range(O["n"]):
            for k in (0, 1):
                g, p = gt(f0 + i*step + l, k), at(i, k)
                if len(g) < 8: continue
                ng += len(g); n += len(p)
                if len(p): e = np.hypot(*(g[:, None] - p[None]).transpose(2, 0, 1)); e = e[lsa(e)]; E += list(e[e < lim]); tp += (e < lim).sum()
        return (np.median(E) if len(E) > 50 else 99, tp/max(ng, 1), tp/max(n, 1), l)
    e, rec, pre, l = min(score(l) for l in lags); M = np.zeros((3, 3), int)
    for i in range(O["n"]):
        k = R["side"][i]; s = -1 if k == 0 else 1; g = gt(f0 + i*step + l, k)
        if len(g) >= 9 and not R["turn"][i]: M[block(g*s).argmax(), R["c"][i]] += 1
    return dict(error=round(float(e), 2), found=round(float(rec), 3), right=round(float(pre), 3), lag=l, block=round(float(np.trace(M)/max(M.sum(), 1)), 3), samples=int(M.sum()))
def text(q): return f"On this clip it finds {q['found']:.0%} of the outfield players and places them {q['error']:.1f} m from the dataset’s own positions (median). The block shown is the same as with those positions {q['block']:.0%} of the time."
