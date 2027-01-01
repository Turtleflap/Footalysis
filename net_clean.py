"""Samme nett uten noise og frafall i treningen. Viser hva robust trening er verdt."""
import json, numpy as np; from net import *; from train import noisy
Z = np.load("data/frames.npz"); k = Z["y"] < 3; y, L, g = Z["y"][k], Z["L"][k], Z["m"][k]; P, S = Z["D"][k][:, 1:, :2], (Z["D"][k][:, 1:, 4] == 1)
T = {"clean": P, "noise 1 m": noisy(P, 1), "noise 2 m": noisy(P, 2), "noise 3 m": noisy(P, 3), "noise 5 m": noisy(P, 5), "20% missing": noisy(P, 0, .2), "30% missing": noisy(P, 0, .3), "tv only": np.where(S[..., None], P, np.nan)}
O = {n: np.zeros(len(y), int) for n in T}
for tr, te in GroupKFold(5).split(P, y, g):
    n = fit(P[tr], S[tr], L[tr], y[tr], aug=False)
    for t in T: O[t][te] = proba(n, T[t][te], L[te]).argmax(1)
R = {t: dict(f1=round(f1_score(y, o, average="macro"), 3), acc=round(accuracy_score(y, o), 3)) for t, o in O.items()}
json.dump(R, open("out/net_clean.json", "w"), ensure_ascii=False, indent=1); print(json.dumps(R, ensure_ascii=False))
