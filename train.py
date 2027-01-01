"""High, mid or low block from the ten outfield defenders only. No ball, no opponents.
Baseline with gradient boosted trees. Cross-validated by match, so every test match is unseen."""
import json, numpy as np, warnings
from scipy.spatial import ConvexHull
from sklearn.ensemble import HistGradientBoostingClassifier as HGB
from sklearn.metrics import f1_score, accuracy_score, confusion_matrix
from sklearn.model_selection import GroupKFold
warnings.filterwarnings("ignore"); rng = np.random.default_rng(0)

def feats(P, L):                                                       # P [N,10,2], NaN = not seen
    d = np.sort(L[:, None] / 2 - P[..., 0], 1); y = P[..., 1]; ys = np.sort(y, 1)   # d = metres from own goal
    q = lambda a, p: np.nanpercentile(a, p, 1)
    return np.c_[d, ys, np.nanmean(d, 1), np.nanstd(d, 1), np.nanmean(y, 1), np.nanstd(y, 1), np.nanmax(d, 1) - np.nanmin(d, 1),
                 np.nanmax(y, 1) - np.nanmin(y, 1), q(d, 25), q(d, 50), q(d, 75), np.diff(d, axis=1).max(1), np.isfinite(d).sum(1)]

def noisy(P, s=0., drop=0., r=rng):
    Q = P + r.normal(0, s, P.shape).astype("f4") if s else P.copy()
    if drop: Q[r.random(P.shape[:2]) < drop] = np.nan
    return Q

if __name__ == "__main__":
    Z = np.load("data/frames.npz"); k = Z["y"] < 3; y, L, g, ball = Z["y"][k], Z["L"][k], Z["m"][k], Z["ball"][k]
    P, seen = Z["D"][k][:, 1:, :2], Z["D"][k][:, 1:, 4] == 1
    V = np.where(seen[..., None], P, np.nan); ok = seen.sum(1) >= 4
    tests = {"clean": P, **{f"noise {s} m": noisy(P, s) for s in (.5, 1, 2, 3, 5)}, **{f"{int(100*x)}% missing": noisy(P, 0, x) for x in (.1, .2, .3)}, "tv only": V}
    F = {n: feats(Q, L) for n, Q in tests.items()}
    A = np.r_[feats(P, L), feats(noisy(P, 2, .1), L), feats(V, L)]     # clean + noise and dropout + TV view
    H = dict(max_iter=250, learning_rate=.08, max_leaf_nodes=31, l2_regularization=1., random_state=0)
    pred = {t: {n: np.zeros_like(y) for n in F} for t in ("clean", "messy")}; prob = np.zeros((len(y), 3)); base = np.zeros_like(y)
    for tr, te in GroupKFold(5).split(P, y, g):
        c = HGB(**H).fit(F["clean"][tr], y[tr]); N = len(y); a = np.r_[tr, tr + N, tr + 2*N]
        r = HGB(**H).fit(A[a], np.tile(y[tr], 3))
        for n in F: pred["clean"][n][te], pred["messy"][n][te] = c.predict(F[n][te]), r.predict(F[n][te])
        prob[te] = r.predict_proba(F["clean"][te])
        h = F["clean"][:, 20]; b = HGB(max_iter=30, max_leaf_nodes=4).fit(h[tr, None], y[tr]); base[te] = b.predict(h[te, None])
    S = lambda p, m=slice(None): dict(f1=round(f1_score(y[m], p[m], average="macro"), 3), acc=round(accuracy_score(y[m], p[m]), 3))
    R = dict(n=len(y), matches=len(set(g)), always_mid=S(np.ones_like(y)), mean_height_rule=S(base), **{t: {n: S(p) for n, p in d.items()} for t, d in pred.items()})
    R["confusion"] = confusion_matrix(y, pred["clean"]["clean"], normalize="true").round(3).tolist()
    pf = [f1_score(y[g == m], pred["clean"]["clean"][g == m], average="macro") for m in sorted(set(g))]; R["per_match"] = dict(min=round(min(pf), 3), max=round(max(pf), 3))
    json.dump(R, open("out/trees.json", "w"), ensure_ascii=False, indent=1); np.savez_compressed("out/pred.npz", prob=prob, pred=pred["clean"]["clean"], idx=np.where(k)[0])
    print(json.dumps(R, ensure_ascii=False, indent=1))
