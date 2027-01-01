"""Ground truth for the demo clip, read from the minimap burned into the authors' video. The map's top is the far side. Sides: 0 left (blue), 1 right (white, red dots)."""
import cv2, sys, numpy as np
X0, X1, Y0, Y1 = 1681, 2410, 553, 1025
def dots(f):
    a = f[505:1065, 1605:2490].astype(int); o = []
    for k, m in enumerate([(a[..., 0] > 190) & (a[..., 2] < 90) & (a[..., 1] < 90), (a[..., 2] > 190) & (a[..., 0] < 90) & (a[..., 1] < 90)]):
        n, _, st, ce = cv2.connectedComponentsWithStats(m.astype("u1"), connectivity=8)
        for i in range(1, n):
            x, y = ((ce[i][0] + 1605 - X0)/(X1 - X0) - .5)*105, (.5 - (ce[i][1] + 505 - Y0)/(Y1 - Y0))*68
            if st[i, 4] > 45 and abs(y) < 36: o.append((k, x, y, st[i, 4]))      # a red object outside the pitch shines through the map
    return o
def possession(f):                                                     # colour of the action text at the top left: red = right side acts, cyan = left side
    a = f[60:120, 8:660].astype(int); r = ((a[..., 2] > 180) & (a[..., 0] < 80)).sum(); c = ((a[..., 0] > 180) & (a[..., 1] > 150) & (a[..., 2] < 80)).sum(); return 1 if r > 400 else 0 if c > 400 else -1
if __name__ == "__main__":
    c = cv2.VideoCapture(sys.argv[1]); G, Q = [], []
    while True:
        ok, f = c.read()
        if not ok: break
        G.append(dots(f)); Q.append(possession(f))
    np.savez(sys.argv[2], g=np.array(G, dtype=object), q=np.array(Q), allow_pickle=True); print(len(G), "frames, dots per frame", np.bincount([len(g) for g in G]), "possession changes", [(i/25, q) for i, q in enumerate(Q) if q >= 0 and (i == 0 or Q[i-1] != q)])
