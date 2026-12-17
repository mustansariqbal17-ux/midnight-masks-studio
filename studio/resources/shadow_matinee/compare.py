"""Frame study with the same analysis settings as projects/last_ice_v2/compare.py (unchanged reference method).

Usage (project venv):
    ../../.venv/bin/python compare.py shadow_matinee=deliverables/Silent.mp4 QlDPMzGmYac=../../raw/videos/QlDPMzGmYac.mp4 ...
Writes comparison/<name>.csv (one row per decoded frame). Thresholds are not tuned; this is a profile comparison.
"""
import cv2 as c, numpy as np, csv, json, sys
from pathlib import Path
c.setNumThreads(2)
Path('comparison').mkdir(exist_ok=True)

def measure(name, path):
    cap = c.VideoCapture(str(path)); fps = cap.get(5); rows = []; last = None
    y, x = np.mgrid[0:256:4, 0:144:4].astype('float32'); xy = np.stack((x, y), -1).reshape(-1, 2)
    while True:
        ok, im = cap.read()
        if not ok: break
        im = c.resize(im, (144, 256), interpolation=c.INTER_AREA); gray = c.cvtColor(im, c.COLOR_BGR2GRAY)
        lum = gray.mean(); contrast = gray.std(); sat = c.cvtColor(im, c.COLOR_BGR2HSV)[:, :, 1].mean()
        edges = (c.Canny(gray, 65, 140) > 0)
        speed = local = area = jump = roll = zoom = 0.
        if last is not None:
            flow = c.calcOpticalFlowFarneback(last, gray, None, .5, 3, 15, 3, 5, 1.1, 0)[::4, ::4].reshape(-1, 2)
            good = (xy[:, 1] < 156) | (xy[:, 1] > 193)
            m, _ = c.estimateAffinePartial2D(xy[good], (xy + flow)[good], ransacReprojThreshold=.85, maxIters=150)
            if m is not None:
                base = xy @ (m[:, :2] - np.eye(2)).T + m[:, 2]; speed = np.median(np.linalg.norm(base, axis=1)) * fps / 1.44
                resid = np.linalg.norm(flow - base, axis=1) * fps / 1.44
                local = np.median(resid[good]); area = (resid[good] > 10).mean() * 100
                roll = np.degrees(np.arctan2(m[1, 0], m[0, 0])) * fps; zoom = (np.linalg.norm(m[:, 0]) - 1) * 100 * fps
            jump = c.absdiff(gray, last).mean()
        last = gray
        rows.append([len(rows), len(rows) / fps, lum, contrast, sat, 100 * edges.mean(), 100 * edges[:80].mean(), speed, local, area, jump, roll, zoom])
    cap.release(); a = np.asarray(rows)
    header = 'frame,time,brightness,contrast,saturation,edge_pct,top_edge_pct,camera_pct_width_s,residual_pct_width_s,active_pct,change,roll_deg_s,zoom_pct_s'
    np.savetxt('comparison/' + name + '.csv', a, delimiter=',', fmt='%.4f', header=header, comments='')
    print(name, len(a), 'fps', fps, 'median', np.round(np.median(a[:, 2:], axis=0), 2), 'p90 speed', np.round(np.percentile(a[:, 7], 90), 2), flush=True)

for arg in sys.argv[1:]:
    name, path = arg.split('=', 1)
    measure(name, Path(path))
