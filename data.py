"""SkillCorner open data (MIT) -> one npz with player positions and phase labels at 2 Hz.
Coordinates are flipped so the team in possession always attacks towards +x."""
import csv, json, glob, os, sys
import numpy as np
RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "raw")
PH = ["high_block", "medium_block", "low_block", "defending_direct", "defending_transition", "defending_quick_break", "defending_set_play", "chaotic"]

def load(mid, step=5):
    m = json.load(open(f"{RAW}/m_{mid}.json")); L, W = m["pitch_length"], m["pitch_width"]
    team = {p["id"]: p["team_id"] for p in m["players"]}
    gk = {p["id"] for p in m["players"] if p["player_role"]["acronym"] == "GK"}
    lab = {}
    for r in csv.DictReader(open(f"{RAW}/{mid}.csv")):
        for f in range(int(r["frame_start"]), int(r["frame_end"]) + 1):
            lab[f] = (PH.index(r["team_out_of_possession_phase_type"]), int(r["team_in_possession_id"]), r["attacking_side"] == "left_to_right", int(r["index"]))
    prev, out = {}, []
    for line in open(f"{RAW}/t_{mid}.jsonl"):
        d = json.loads(line); f = d["frame"]; pos = {p["player_id"]: (p["x"], p["y"], p["is_detected"]) for p in d["player_data"]}
        prev[f] = pos; prev.pop(f - 11, None)
        if f % step or f not in lab or len(pos) < 20: continue
        y, tid, ltr, pi = lab[f]; s = 1 if ltr else -1; old = prev.get(f - 10, {})
        def side(atk):
            a = np.full((11, 5), np.nan); i = 1                       # row 0 = goalkeeper
            for k, (x, yy, det) in pos.items():
                if (team[k] == tid) != atk: continue
                j = 0 if k in gk else i; i += k not in gk
                if j > 10: continue
                ox, oy, _ = old.get(k, (x, yy, det)); a[j] = s*x, s*yy, s*(x-ox), s*(yy-oy), det
            return a
        b = d["ball_data"]; ball = (s*b["x"], s*b["y"]) if b["x"] is not None else (np.nan, np.nan)
        D, A = side(False), side(True)
        if np.isnan(D[1:, 0]).sum() > 1 or np.isnan(A[1:, 0]).sum() > 1: continue
        out.append((D, A, ball, y, f, pi, tid, L, W))
    c = list(zip(*out))
    return dict(D=np.array(c[0], "f4"), A=np.array(c[1], "f4"), ball=np.array(c[2], "f4"), y=np.array(c[3]), f=np.array(c[4]), ph=np.array(c[5]), atk=np.array(c[6]), L=np.array(c[7], "f4"), W=np.array(c[8], "f4"), m=np.full(len(out), int(mid)))

if __name__ == "__main__":
    from multiprocessing import Pool
    ids = [os.path.basename(p)[2:-6] for p in sorted(glob.glob(f"{RAW}/t_*.jsonl"))]
    with Pool(2) as p: R = p.map(load, ids)
    Z = {k: np.concatenate([r[k] for r in R]) for k in R[0]}
    np.savez_compressed("data/frames.npz", **Z)
    print(len(Z["y"]), "frames,", len(ids), "matches,", {PH[i]: int((Z["y"] == i).sum()) for i in range(8)})
    print("visible outfield defenders: mean %.1f of 10" % np.nansum(Z["D"][:, 1:, 4], 1).mean(), "| all 22: %.1f" % (np.nansum(Z["D"][..., 4], 1) + np.nansum(Z["A"][..., 4], 1)).mean())
