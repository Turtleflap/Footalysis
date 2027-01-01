"""Pixel <-> pitch metres for one fixed wide-angle camera, from a handful of clicked landmarks.
Pitch: origin in the centre, x to the right, y away from the camera, metres. Lens: fisheye with four terms.
    python camera.py clip.mp4 landmarks.json camera.npz"""
import json, sys, cv2, numpy as np
from scipy.optimize import least_squares
from scipy.interpolate import LinearNDInterpolator, RBFInterpolator
Lp, Wp = 105., 68.

def project(p, X):                                                     # p: rvec3 cam3 fx fy cx cy k1..k4 | X [N,2] on the ground
    R, _ = cv2.Rodrigues(p[:3]); Q = (np.c_[X, np.zeros(len(X))] - p[3:6]) @ R.T; r = np.hypot(Q[:, 0], Q[:, 1]); th = np.arctan2(r, Q[:, 2])
    t = th*(1 + p[10]*th**2 + p[11]*th**4 + p[12]*th**6 + p[13]*th**8); s = np.where(r > 1e-9, t/np.maximum(r, 1e-9), 0)
    return np.c_[p[6]*Q[:, 0]*s + p[8], p[7]*Q[:, 1]*s + p[9]]

def lines(step=.5):                                                    # points along every painted line
    a, b = Lp/2, Wp/2; S = [(-a, -b, a, -b), (-a, b, a, b), (-a, -b, -a, b), (a, -b, a, b), (0, -b, 0, b)]
    for s in (-1, 1): S += [(s*a, -20.16, s*(a-16.5), -20.16), (s*a, 20.16, s*(a-16.5), 20.16), (s*(a-16.5), -20.16, s*(a-16.5), 20.16), (s*a, -9.16, s*(a-5.5), -9.16), (s*a, 9.16, s*(a-5.5), 9.16), (s*(a-5.5), -9.16, s*(a-5.5), 9.16)]
    P = [np.linspace(q[:2], q[2:], max(int(np.hypot(q[2]-q[0], q[3]-q[1])/step), 2)) for q in S]; t = np.linspace(0, 2*np.pi, 120); P.append(np.c_[9.15*np.cos(t), 9.15*np.sin(t)])
    for s in (-1, 1): t = np.linspace(-.926, .926, 40); P.append(np.c_[s*(a - 11 - 9.15*np.cos(t)), 9.15*np.sin(t)])
    return np.concatenate(P)

def fit(px, xy, near, img=None, size=(4096, 1080)):
    w, h = size; best = None
    obj = lambda p: np.r_[(project(p, xy) - px).ravel(), 1.*np.array([d(p) for d in near])]
    ts = np.linspace(-Lp/2, Lp/2, 211); T = np.c_[ts, np.full(211, -Wp/2)]
    near = [(lambda q: (lambda p: np.interp(q[0], *(lambda u: (u[np.argsort(u[:, 0]), 0], u[np.argsort(u[:, 0]), 1]))(project(p, T))) - q[1]))(q) for q in near]
    for back in (10, 20, 35):
        for hgt in (6, 12, 20):
            for f in (900, 1400, 2000):
                cam = np.array([0, -Wp/2 - back, hgt]); z = np.array([0, 0, 0.]) - cam; z /= np.linalg.norm(z); x = np.array([1., 0, 0]); y = np.cross(z, x); r, _ = cv2.Rodrigues(np.stack([x, y, z]))
                try: s = least_squares(obj, np.r_[r.ravel(), cam, f, f, w/2, h/2, 0, 0, 0, 0], x_scale=np.r_[.05, .05, .05, 1, 1, 1, 50, 50, 50, 50, .05, .05, .02, .01], loss="soft_l1", f_scale=8, max_nfev=300)
                except Exception: continue
                if best is None or s.cost < best.cost: best = s
    p = best.x; e0 = np.hypot(*(project(p, xy) - px).T)
    return p, e0, np.hypot(*(project(p, xy) - px).T)

class Camera:                                                           # lens model + a smooth correction, since the panorama is stitched from several lenses
    def __init__(s, p, px, xy, near=()):
        s.p, s.px, s.xy = p, np.asarray(px, float), np.asarray(xy, float); T = project(p, np.c_[np.linspace(-Lp/2, Lp/2, 1051), np.full(1051, -Wp/2)]); a, b = project(p, xy), np.asarray(px, float)
        for q in near: k = np.hypot(*(T - q).T).argmin(); a, b = np.r_[a, T[k:k+1]], np.r_[b, [q]]
        s.rbf = RBFInterpolator(a, b - a, kernel="thin_plate_spline", smoothing=3000.); g = np.stack(np.meshgrid(np.arange(-58, 58.1, 1), np.arange(-39, 39.1, 1), indexing="ij"), -1).reshape(-1, 2); s.inv = LinearNDInterpolator(s.pixel(g), g)
    def pixel(s, X): u = project(s.p, np.atleast_2d(np.asarray(X, float))); return u + s.rbf(u)
    def pitch(s, u): return s.inv(np.atleast_2d(u))
    def grid(s, st=2.5): return [s.pixel([[x, y] for y in np.arange(-37.5, 37.6, st)]).round(1).tolist() for x in np.arange(-55, 55.1, st)]
    @staticmethod
    def load(f): z = np.load(f); return Camera(z["p"], z["px"], z["xy"], z["near"])

def draw(img, cam, col=(0, 0, 255)):
    o = img.copy()
    for u in cam.pixel(lines(.25)): cv2.circle(o, tuple(int(v) for v in u), 1, col, -1)
    return o

if __name__ == "__main__":
    v, l, out = sys.argv[1:4]; J = json.load(open(l)); ok, img = cv2.VideoCapture(v).read(); px, xy = (np.array([k[i] for k in J["points"]], float) for i in (0, 1)); near = np.array(J.get("near_touchline", [])).reshape(-1, 2)
    p, a, _ = fit(px, xy, near, None, img.shape[1::-1]); np.savez(out, p=p, px=px, xy=xy, near=near); c = Camera.load(out); e = np.hypot(*(c.pixel(xy) - px).T); m = np.hypot(*(c.pitch(px) - xy).T)
    loo = [np.hypot(*(Camera(p, np.delete(px, i, 0), np.delete(xy, i, 0), near).pitch(px[i:i+1]) - xy[i])[0]) for i in range(len(px))]
    print(f"lens model alone: {np.median(a):.1f} px | with correction: {np.median(e):.1f} px, {np.nanmedian(m):.2f} m | leave one landmark out: median {np.nanmedian(loo):.2f} m, worst {np.nanmax(loo):.2f} m"); print("camera at", p[3:6].round(1), "m"); cv2.imwrite(out.replace(".npz", ".jpg"), draw(img, c))
