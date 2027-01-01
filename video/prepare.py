"""Training set from the marked four-minute clips. All 22 players are marked, so everyone else (referee, coaches, crowd) teaches the model what a player is not."""
import cv2, numpy as np, os, yaml
from dataset import RUN, boxes, clip

def build(train, val, every=12, tile=1280, over=240, limit=None):
    root = f"{os.environ.get('BLOKK_PICS') or RUN}/yolo"; n = {}                 # BLOKK_PICS: another disk for the pictures
    for sp, M in (("train", train), ("val", val)):
        for d in ("images", "labels"): os.makedirs(f"{root}/{d}/{sp}", exist_ok=True)
        for m in M:
            done = f"{root}/{sp}_{m}.done"
            if os.path.exists(done): n[m] = int(open(done).read()); continue
            try: G = boxes(m); c = cv2.VideoCapture(clip(m)); f = k = 0
            except (SystemExit, Exception) as e: print(f"{m}: left out, {e}", flush=True); continue
            while c.grab() and (limit is None or f < limit):
                if f % every == 0 and f in G:
                    _, img = c.retrieve(); h, w = img.shape[:2]; B = np.c_[G[f][:, :2], G[f][:, :2] + G[f][:, 2:]]; B[:, [1, 3]] = B[:, [1, 3]].clip(0, h)
                    H = min(h, tile)                                   # two matches have taller frames: cut to the band where the players are
                    y0 = int(np.clip(B[:, 1].min() - 60, 0, h - H))
                    for x in sorted({*range(0, max(w - tile, 0) + 1, tile - over), max(w - tile, 0)}):
                        R = []
                        for b in B:
                            a, z = max(b[0], x), min(b[2], x + tile); t, u = max(b[1], y0) - y0, min(b[3], y0 + H) - y0
                            if z - a > .6*(b[2] - b[0]) and u - t > 4: R.append(f"0 {((a + z)/2 - x)/tile:.5f} {(t + u)/2/H:.5f} {(z - a)/tile:.5f} {(u - t)/H:.5f}")
                        if R or f % (8*every) == 0: assert cv2.imwrite(f"{root}/images/{sp}/{m}_{f}_{x}.jpg", img[y0:y0 + H, x:x + tile], [1, 92]), "could not save a picture, is the disk full?"; open(f"{root}/labels/{sp}/{m}_{f}_{x}.txt", "w").write("\n".join(R)); k += 1
                f += 1
            open(done, "w").write(str(k)); n[m] = k; print(f"{m}: {k} pictures", flush=True)
    yaml.safe_dump(dict(path=root, train="images/train", val="images/val", names={0: "player"}), open(f"{root}/data.yaml", "w")); return f"{root}/data.yaml", n
