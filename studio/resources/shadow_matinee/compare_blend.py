"""Compare the .blend validation renders with the original raw frames (mean abs difference on 0..255)."""
import json, os
import numpy as np, cv2
from pathlib import Path
HERE = Path(__file__).resolve().parent; os.chdir(HERE)
info = json.load(open('validate/blend_info.json'))
rows = []
for f in info['frames']:
    a = cv2.imread(str(HERE / 'frames' / f'{f:04d}.png'))
    b = cv2.imread(str(HERE / 'validate' / 'renders' / f'val_{f:04d}.png'))
    assert a is not None and b is not None, f
    if a.shape != b.shape: b = cv2.resize(b, (a.shape[1], a.shape[0]))
    d = np.abs(a.astype(np.int16) - b.astype(np.int16))
    rows.append(dict(frame=f, mean_abs=round(float(d.mean()), 3), max_abs=int(d.max()), pct_over_8=round(float((d > 8).mean() * 100), 2)))
best = max(r['mean_abs'] for r in rows)
out = dict(frames=rows, worst_mean_abs=best, verdict='PASS' if best <= 2.0 else 'FAIL', threshold_mean_abs=2.0)
json.dump(out, open('validate/compare.json', 'w'), indent=1)
for r in rows: print(r)
print('VERDICT', out['verdict'], 'worst mean abs', best)
