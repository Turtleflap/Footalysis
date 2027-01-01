"""Weights and match data for the site. The exported network never saw the three matches shown (fold 0)."""
import base64, csv, json, os, numpy as np, torch
from net import Net, proba
RAW = "data/raw"; IDS = ["1886347", "1927964", "2015213"]; os.makedirs("site/data", exist_ok=True)
n = Net(); n.load_state_dict(torch.load("out/fold0.pt")); n.eval()
Z = np.load("data/frames.npz")
w = {k: [round(float(v), 5) for v in p.detach().numpy().ravel()] for k, p in n.state_dict().items()}
i = np.random.default_rng(1).choice(np.where((Z["y"] < 3) & (Z["m"] == int(IDS[0])))[0], 40, replace=False)      # reference for the JS test
chk = dict(P=np.where(np.isfinite(Z["D"][i][:, 1:, :2]), Z["D"][i][:, 1:, :2], 999).round(4).tolist(), L=Z["L"][i].tolist(), p=proba(n, Z["D"][i][:, 1:, :2], Z["L"][i]).round(5).tolist())
json.dump(chk, open("out/js_check.json", "w"))
open("site/data/model.js", "w").write("window.NET=" + json.dumps(w, separators=(",", ":")) + ";")
R = {a: json.load(open(f"out/{b}.json")) for a, b in (("messy", "net_messy"), ("clean", "net_clean"))}; T = json.load(open("out/trees.json"))
MET = dict(names=["No error", "1 m", "2 m", "3 m", "5 m"], clean=[R["clean"][k]["acc"] for k in ("clean", "noise 1 m", "noise 2 m", "noise 3 m", "noise 5 m")], messy=[R["messy"][k]["acc"] for k in ("clean", "noise 1 m", "noise 2 m", "noise 3 m", "noise 5 m")],
           acc=R["messy"]["clean"]["acc"], tv=R["messy"]["tv only"], tv_clean=R["clean"]["tv only"], rule=T["mean_height_rule"], n=T["n"], cal=R["messy"]["calibration"])
idx = []
for mid in IDS:
    m = json.load(open(f"{RAW}/m_{mid}.json")); L, W, H = m["pitch_length"], m["pitch_width"], m["home_team"]["id"]
    s = np.where(Z["m"] == int(mid))[0]; D, A, y, f, atk, ball = (Z[k][s] for k in ("D", "A", "y", "f", "atk", "ball"))
    ltr = {int(r["index"]): r["attacking_side"] == "left_to_right" for r in csv.DictReader(open(f"{RAW}/{mid}.csv"))}; sg = np.array([1 if ltr[p] else -1 for p in Z["ph"][s]])
    hd = atk != H                                                          # home team defends
    ho, aw = np.where(hd[:, None, None], D, A), np.where(hd[:, None, None], A, D)
    q = np.concatenate([ho, aw], 1); xy = q[..., :2] * sg[:, None, None]; b = ball * sg[:, None]
    I = np.where(np.isfinite(xy), (xy*10).round(), 32767).astype("<i2"); B = np.where(np.isfinite(b), (b*10).round(), 32767).astype("<i2")
    det = (np.nan_to_num(q[..., 4]).astype("u4") << np.arange(22, dtype="u4")).sum(1).astype("<u4")
    meta = (y | hd.astype(int) << 3 | (sg > 0).astype(int) << 4).astype("u1")
    e = lambda a: base64.b64encode(a.tobytes()).decode()
    per = json.load(open(f"{RAW}/m_{mid}.json"))["match_periods"]; p2 = per[1]["start_frame"]
    pr = proba(n, D[:, 1:, :2], Z["L"][s]).argmax(1); st = {}
    for t, dm in (("home", hd), ("away", ~hd)):
        k = dm & (y < 3); o = {}
        for nm, h in (("full", f > -1), ("h1", f < p2), ("h2", f >= p2)):
            c = np.bincount(pr[k & h], minlength=3) / max((k & h).sum(), 1); o[nm] = c.round(4).tolist()
        o["analyst"] = (np.bincount(y[k], minlength=3) / k.sum()).round(4).tolist(); o["minutes"] = round(k.sum()/120, 1); o["agree"] = round(float((pr[k] == y[k]).mean()), 4)
        dd = Z["L"][s][k][:, None]/2 - D[k][:, 1:, 0]; yy = D[k][:, 1:, 1]
        o["length"] = [round(float(np.nanmean((np.nanmax(dd, 1) - np.nanmin(dd, 1))[pr[k] == c])), 1) if (pr[k] == c).any() else None for c in range(3)]
        o["width"] = [round(float(np.nanmean((np.nanmax(yy, 1) - np.nanmin(yy, 1))[pr[k] == c])), 1) if (pr[k] == c).any() else None for c in range(3)]
        def spell(c, gap=2):                                                # longest unbroken spell in block c
            best, a = (0, 0), None
            for j in range(len(f)):
                on = k[j] and pr[j] == c and (a is None or f[j] - f[j-1] <= 5*gap)
                if on: a = j if a is None else a; best = max(best, (j - a, a))
                else: a = j if k[j] and pr[j] == c else None
            return [int(best[1]), round((best[0]+1)/2, 1)]
        o["spell"] = [spell(0), spell(1), spell(2)]; st[t] = o
    md = dict(id=mid, home=m["home_team"]["short_name"], away=m["away_team"]["short_name"], score=[m["home_team_score"], m["away_team_score"]], date=m["date_time"][:10], L=L, W=W, n=len(s), p2=p2, start=[per[0]["start_frame"], p2], stats=st)
    open(f"site/data/{mid}.js", "w").write(f"(window.MATCH=window.MATCH||{{}})['{mid}']=" + json.dumps(dict(pos=e(I), ball=e(B), det=e(det), meta=e(meta), f=e(f.astype('<i4'))), separators=(",", ":")) + ";")
    idx.append(md); print(md["home"], md["score"], md["away"], md["date"], {t: (st[t]["full"], st[t]["analyst"], st[t]["agree"], st[t]["h1"], st[t]["h2"], st[t]["length"], st[t]["width"], st[t]["spell"]) for t in st})
open("site/data/index.js", "w").write("window.MATCHES=" + json.dumps(idx, separators=(",", ":")) + ";window.METRICS=" + json.dumps(MET, separators=(",", ":"), ensure_ascii=False) + ";")
print(MET); print({p: os.path.getsize("site/data/" + p)//1024 for p in os.listdir("site/data")})
