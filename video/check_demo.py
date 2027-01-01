"""How far are the pipeline's players from the ground truth? Demo clip only."""
import json, sys, numpy as np
from scipy.optimize import linear_sum_assignment as lsa
O = json.load(open(sys.argv[1])); G = np.load(sys.argv[2], allow_pickle=True)["g"]
def score(lag, lim=6):
    E, X, tp, ng, n = [], [], 0, 0, 0
    for i in range(O["n"]):
        f = round(i*25/O["rate"]) + lag
        if not 0 <= f < len(G): continue
        for k in (0, 1):
            g = np.array([q[1:3] for q in G[f] if q[0] == k], float).reshape(-1, 2); g = g[np.argsort(g[:, 0]*(1 if k == 0 else -1))][1:]     # without the keeper
            p = np.array([t["p"][i - t["i0"]] for t in O["tracks"] if t["team"] == k and t["i0"] <= i < t["i0"] + len(t["p"])]).reshape(-1, 2); n += len(p); ng += len(g)
            if len(g) and len(p): D = np.hypot(*(g[:, None] - p[None]).transpose(2, 0, 1)); r, c = lsa(D); e = D[r, c]; X += list((p[c] - g[r])[e < lim]); E += list(e[e < lim]); tp += (e < lim).sum()
    return tp/max(ng, 1), tp/max(n, 1), np.median(E), np.percentile(E, 90), np.mean(X, 0)
best = min(range(-50, 51), key=lambda l: score(l)[2]); r = score(best)
print(f"minimap runs {best/25:+.2f} s against the video. At that offset: found {r[0]:.0%} of outfield players, {r[1]:.0%} of reported players are right, position error median {r[2]:.2f} m, 90th percentile {r[3]:.2f} m, mean offset {r[4].round(2)}")
if len(sys.argv) > 3:                                                  # same block from video as from the dataset's own positions?
    from read_block import read, block
    R = read(O, json.load(open(sys.argv[3]))); M = np.zeros((3, 3), int); dl = []
    for i in range(O["n"]):
        f = round(i*25/O["rate"]) + best
        if not 0 <= f < len(G) or R["turn"][i]: continue
        k = R["side"][i]; s = -1 if k == 0 else 1; g = np.array([q[1:3] for q in G[f] if q[0] == k], float)*s; g = g[np.argsort(-g[:, 0])][1:]; P = np.array([t["p"][i - t["i0"]] for t in O["tracks"] if t["team"] == k and t["i0"] <= i < t["i0"] + len(t["p"])])*s
        if len(g) >= 9: M[block(g).argmax(), R["c"][i]] += 1; dl.append(abs(g[:, 0].max() - P[:, 0].max()))
    print(f"block shown agrees with dataset positions in {np.trace(M)}/{M.sum()} samples ({np.trace(M)/M.sum():.0%}), last line off by median {np.median(dl):.1f} m\nrows dataset, columns shown (high, mid, low)\n{M}")
