"""Small DeepSets network for the same task as train.py, light enough to run in a browser without a server.
Each player is encoded alone, then pooled with mean and max over the players that were seen, so gaps are fine."""
import json, sys, numpy as np, torch, torch.nn as nn, torch.nn.functional as Fn
from sklearn.metrics import f1_score, accuracy_score
from sklearn.model_selection import GroupKFold
torch.manual_seed(0); torch.set_num_threads(2)

class Net(nn.Module):
    def __init__(s, h=48):
        super().__init__(); s.a, s.b, s.c, s.d = nn.Linear(2, h), nn.Linear(h, h), nn.Linear(2*h, h), nn.Linear(h, 3)
    def forward(s, x, m):
        z = Fn.relu(s.b(Fn.relu(s.a(x)))); m = m[..., None]
        return s.d(Fn.relu(s.c(torch.cat([(z*m).sum(1) / m.sum(1).clamp(min=1), (z*m + (m-1)*1e3).amax(1).clamp(min=0)], 1))))

def prep(P, L):
    x = np.stack([(L[:, None]/2 - P[..., 0])/50, P[..., 1]/34], -1); m = np.isfinite(x[..., 0])
    return torch.tensor(np.nan_to_num(x), dtype=torch.float32), torch.tensor(m, dtype=torch.float32)

def fit(P, S, L, y, ep=12, bs=512, aug=True):
    x, m = prep(P, L); s = torch.tensor(S, dtype=torch.float32); y = torch.tensor(y); n = Net(); steps = ep*(len(y)//bs + 1)
    o = torch.optim.AdamW(n.parameters(), 4e-3, weight_decay=1e-4); sch = torch.optim.lr_scheduler.OneCycleLR(o, 8e-3, total_steps=steps)
    for _ in range(ep):
        for i in torch.randperm(len(y)).split(bs):
            X, M = x[i], m[i]; B = len(i); r = torch.rand(B, 1)
            if aug: X = X + torch.randn_like(X) * torch.rand(B, 1, 1) * torch.tensor([3/50, 3/34])          # 0-3 m position error
            if aug: M = M * torch.where(r < .33, torch.ones_like(M), torch.where(r < .66, s[i], (torch.rand_like(M) > .2).float()))   # all, TV view, random dropout
            X = X * torch.where(torch.rand(B, 1, 1) < .5, torch.tensor([1., -1.]), torch.tensor([1., 1.]))                     # mirror left/right
            l = Fn.cross_entropy(n(X, M), y[i]); o.zero_grad(); l.backward(); o.step(); sch.step()
    return n.eval()

@torch.no_grad()
def proba(n, P, L): x, m = prep(P, L); return n(x, m).softmax(1).numpy()

if __name__ == "__main__":
    from train import noisy
    Z = np.load("data/frames.npz"); k = Z["y"] < 3; y, L, g = Z["y"][k], Z["L"][k], Z["m"][k]
    P, S = Z["D"][k][:, 1:, :2], (Z["D"][k][:, 1:, 4] == 1)
    T = {"clean": P, "noise 1 m": noisy(P, 1), "noise 2 m": noisy(P, 2), "noise 3 m": noisy(P, 3), "noise 5 m": noisy(P, 5), "20% missing": noisy(P, 0, .2), "30% missing": noisy(P, 0, .3), "tv only": np.where(S[..., None], P, np.nan)}
    O = {n: np.zeros((len(y), 3), "f4") for n in T}
    for i, (tr, te) in enumerate(GroupKFold(5).split(P, y, g)):
        n = fit(P[tr], S[tr], L[tr], y[tr])
        for t in T: O[t][te] = proba(n, T[t][te], L[te])
        torch.save(n.state_dict(), f"out/fold{i}.pt"); np.save(f"out/fold{i}_matches.npy", np.unique(g[te]))
    R = {t: dict(f1=round(f1_score(y, o.argmax(1), average="macro"), 3), acc=round(accuracy_score(y, o.argmax(1)), 3)) for t, o in O.items()}
    pr = O["clean"]; c = pr.max(1); R["calibration"] = [[round(float(c[b].mean()), 3), round(float((pr.argmax(1) == y)[b].mean()), 3), int(b.sum())] for lo in (.33, .5, .6, .7, .8, .9) for b in [(c >= lo) & (c < (lo + .1 if lo > .33 else .5))] if b.any()]
    json.dump(R, open("out/net_messy.json", "w"), ensure_ascii=False, indent=1); np.savez_compressed("out/pred_net.npz", tv=O["tv only"], ren=pr, idx=np.where(k)[0]); print(json.dumps(R, ensure_ascii=False))
    print("parameters", sum(p.numel() for p in Net().parameters()))
