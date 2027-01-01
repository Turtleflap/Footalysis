"""One night on one GPU: build the training set, then fine-tune YOLO26 until the time is up. Safe to submit again, it continues where it stopped."""
import argparse, datetime, os, shutil, sys, time
from ultralytics import YOLO
from dataset import RUN
from prepare import build
T0 = time.time()
if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--train", nargs="+", default=["117092", "118575", "118576", "118577", "118578", "128058"]); a.add_argument("--val", nargs="+", default=["117093", "132877"]); a.add_argument("--hours", type=float, default=7.6, help="total time for this run"); a.add_argument("--until", help="also stop at this clock time, for example 2027-01-01T12:00"); a.add_argument("--model", default="yolo26m.pt"); a.add_argument("--imgsz", type=int, default=1280); a.add_argument("--batch", type=int, default=16); a.add_argument("--device", default=0); a.add_argument("--every", type=int, default=12, help="use every n-th frame"); a.add_argument("--limit", type=int); a = a.parse_args()
    data, n = build(a.train, a.val, a.every, limit=a.limit); left = a.hours - (time.time() - T0)/3600 - .2; left = min(left, (datetime.datetime.fromisoformat(a.until).timestamp() - time.time())/3600 - .1) if a.until else left
    if a.until and left < .5: sys.exit(f"less than half an hour left before {a.until}, so no training")
    print(f"{sum(n.values())} pictures, training for {left:.2f} hours", flush=True); run = f"{RUN}/runs/players"; last = f"{run}/weights/last.pt"
    YOLO(last if os.path.exists(last) else a.model).train(data=data, imgsz=a.imgsz, batch=a.batch, device=a.device, epochs=100, time=max(left, .01), patience=50, cos_lr=True, close_mosaic=5, scale=.4, seed=0, project=f"{RUN}/runs", name="players", exist_ok=True, plots=False)
    best = f"{run}/weights/best.pt"; r = YOLO(best).val(data=data, imgsz=a.imgsz, device=a.device, plots=False, verbose=False); print(f"validation on unseen matches: AP50 {r.box.map50:.3f}, AP50-95 {r.box.map:.3f}, finds {r.box.mr:.0%} of the players", flush=True); shutil.copy(best, f"{RUN}/players.pt"); print("saved", f"{RUN}/players.pt")
