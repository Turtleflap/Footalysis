"""TV camera: finds the pitch in one frame at a time with PnLCalib (GPL-2.0-or-later, weights CC BY 4.0). Our axes: x to the right, y away from the camera."""
import os, sys, yaml, cv2, numpy as np, torch
PNL = os.environ.get("PNLCALIB", os.path.expanduser("~/blokk_models/PnLCalib")); sys.path.insert(0, PNL)
from model.cls_hrnet import get_cls_net
from model.cls_hrnet_l import get_cls_net as get_cls_net_l
from utils.utils_calib import FramebyFrameCalib
from utils.utils_heatmap import get_keypoints_from_heatmap_batch_maxpool as kpm, get_keypoints_from_heatmap_batch_maxpool_l as lpm, complete_keypoints, coords_to_dict

class Calib:
    def __init__(s, dev):
        d = os.path.dirname(PNL); s.dev, s.n = dev, []
        for net, c, w in ((get_cls_net, "hrnetv2_w48.yaml", "SV_kp"), (get_cls_net_l, "hrnetv2_w48_l.yaml", "SV_lines")): m = net(yaml.safe_load(open(f"{PNL}/config/{c}"))); m.load_state_dict(torch.load(f"{d}/{w}", map_location="cpu", weights_only=True)); s.n.append(m.eval().to(dev))
    @torch.no_grad()
    def __call__(s, img):                                              # -> P (3x4), camera position, reprojection error, number of points, or None
        h, w = img.shape[:2]; x = torch.from_numpy(cv2.cvtColor(cv2.resize(img, (960, 540), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB)).permute(2, 0, 1)[None].float().div(255).to(s.dev)
        a, b = s.n[0](x).cpu(), s.n[1](x).cpu(); k, l = coords_to_dict(kpm(a[:, :-1]), threshold=.3434), coords_to_dict(lpm(b[:, :-1]), threshold=.7867); k, l = complete_keypoints(k[0], l[0], w=960, h=540, normalize=True)
        c = FramebyFrameCalib(iwidth=w, iheight=h, denormalize=True); c.update(k, l); r = c.heuristic_voting(refine_lines=True)
        if not r: return None
        q = r["cam_params"]; T = np.eye(4)[:3]; T[:, 3] = -np.array(q["position_meters"]); u, v = q["principal_point"]; P = np.array([[q["x_focal_length"], 0, u], [0, q["y_focal_length"], v], [0, 0, 1]]) @ np.array(q["rotation_matrix"]) @ T
        P = P*np.array([1, -1, 1, 1]); return dict(P=(P/np.linalg.norm(P)).tolist(), pos=[float(v) for v in q["position_meters"]], err=float(r.get("rep_err", 0)), n=len(k))      # PnLCalib has y towards the camera

def ground(P, u): q = np.linalg.solve(np.array(P)[:, [0, 1, 3]], np.c_[u, np.ones(len(u))].T).T; return q[:, :2]/q[:, 2:]     # pixels -> metres
def pixel(P, X): q = np.c_[X, np.zeros(len(X)), np.ones(len(X))] @ np.array(P).T; return q[:, :2]/q[:, 2:]                     # metres -> pixels
