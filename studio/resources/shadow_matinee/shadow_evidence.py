"""Measure the cast shadow in the rendered pixels and compare with the geometric prediction.

Run after evidence_render.py with the project venv:
    ../../.venv/bin/python shadow_evidence.py
Reads evidence/proj.json + evidence/renders/*.png, writes:
  evidence/shadow_measurements.csv   one row per track position (predicted vs measured, errors, verdict)
  evidence/shadow_evidence.json      full record incl. negative test and contact summary
  evidence/contacts.csv              contact / action report (from evidence/contacts_raw.csv)
  evidence/overlay_{far,mid,near}.png + evidence/shadow_gallery.jpg
"""
import json, csv, os
import numpy as np, cv2
from pathlib import Path
HERE = Path(__file__).resolve().parent; os.chdir(HERE)
EV = HERE / 'evidence'
proj = json.load(open(EV / 'proj.json'))
W, H = proj['W'], proj['H']
cv2.setNumThreads(2)

def load(name):
    im = cv2.imread(str(EV / 'renders' / name), cv2.IMREAD_COLOR)
    assert im is not None and im.shape[1] == W and im.shape[0] == H, (name, None if im is None else im.shape)
    return im.astype(np.float32) / 255.0

def lum(bgr): return 0.114 * bgr[:, :, 0] + 0.587 * bgr[:, :, 1] + 0.299 * bgr[:, :, 2]

c = proj['screen_corners_px_audience']
quad = np.array([c['tl'], c['tr'], c['br'], c['bl']], dtype=np.float32)
inquad = np.zeros((H, W), np.uint8); cv2.fillPoly(inquad, [quad.round().astype(np.int32)], 1); inquad = inquad.astype(bool)
# homography screen-plane (X, Z) -> pixel (u, v)  [corners: (x0,z1)=tl, (x1,z1)=tr, (x1,z0)=br, (x0,z0)=bl]
SB = proj['screen']
src = np.array([[SB['x0'], SB['z1']], [SB['x1'], SB['z1']], [SB['x1'], SB['z0']], [SB['x0'], SB['z0']]], dtype=np.float32)
Hm = cv2.getPerspectiveTransform(src, quad)
Hinv = np.linalg.inv(Hm)
def px2world(pts):
    p = np.array(pts, dtype=np.float32).reshape(-1, 1, 2)
    q = cv2.perspectiveTransform(p, Hinv).reshape(-1, 2); return q
def world2px(x, z):
    p = cv2.perspectiveTransform(np.array([[[x, z]]], dtype=np.float32), Hm).reshape(2); return float(p[0]), float(p[1])

def measure(shown, hidden):
    Ls, Lh = lum(shown), lum(hidden)
    ref = np.median(Lh[inquad])
    # other rig lights (key, fill, work lights) also reach the canvas, so the real cast shadow is a partial darkening (~35 %):
    # shadowed pixel = inside the canvas quad, lit in the unshadowed (mouse-hidden) render, and at least 0.12 darker (0..1) in the shown render
    mask = inquad & (Lh > 0.50 * ref) & ((Lh - Ls) > 0.12)
    # drop isolated speckle (dust / noise): keep pixels with >= 4 neighbours in mask
    m = mask.astype(np.float32); nb = cv2.blur(m, (3, 3))
    mask = mask & (nb > 0.45)
    ys, xs = np.nonzero(mask)
    if len(xs) < 30: return None
    u0, u1, v0, v1 = xs.min(), xs.max(), ys.min(), ys.max()
    # map the four bbox corners (pixel) to the screen plane; take the extents
    corners = px2world([[u0, v0], [u1, v0], [u0, v1], [u1, v1]])
    x0, x1 = float(corners[:, 0].min()), float(corners[:, 0].max())
    z0, z1 = float(corners[:, 1].min()), float(corners[:, 1].max())
    return dict(x0=x0, x1=x1, z0=z0, z1=z1, height=z1 - z0, width=x1 - x0, px_bbox=[int(u0), int(v0), int(u1), int(v1)], px_count=int(mask.sum()), canvas_ref=float(ref), mask=mask)

rows = []; out = {'positions': [], 'negative': None}
gallery = []
for p in proj['positions']:
    name = p['name']; shown = load(f'aud_{name}_shown.png'); hidden = load(f'aud_{name}_hidden.png')
    m = measure(shown, hidden)
    pred = p['pred_mesh']; pf = p['pred_formula']
    # the trolley tabletop (top 0.98 m, near edge at Yp-0.26) is also in the beam and shadows the bottom of the canvas:
    # the mouse's own shadow is visible from max(mouse bottom, table-edge shadow top) upward
    table_top = proj['lamp'][2] + (0.98 - proj['lamp'][2]) * (proj['SCR_Y'] - proj['lamp'][1]) / ((p['Yp'] - 0.26) - proj['lamp'][1])
    ez0 = max(pred['z0'], table_top); eh = pred['z1'] - ez0
    rec = dict(name=name, Yp=p['Yp'], f=p['f'], predicted=pred, formula=pf, table_shadow_top=table_top, expected_visible_z0=ez0,
               measured={k: v for k, v in m.items() if k != 'mask'})
    # visible height above the trolley/table line: below ez0 the canvas is shadowed by the trolley itself (or covered by the trolley's image)
    z0v = max(m['z0'], ez0); hmeas = m['z1'] - z0v
    err = dict(z1=m['z1'] - pred['z1'], height=hmeas - eh,
               height_pct=100.0 * (hmeas - eh) / eh, width=m['width'] - pred['width'], x0=m['x0'] - pred['x0'], x1=m['x1'] - pred['x1'])
    rec['measured']['visible_height_m'] = hmeas; rec['measured']['z0_clamped_for_height'] = z0v
    tol = 0.07
    verdict = 'PASS' if (abs(err['z1']) <= tol and abs(err['x0']) <= tol and abs(err['x1']) <= tol and abs(err['height_pct']) <= 10.0) else 'FAIL'
    rec['error'] = err; rec['verdict'] = verdict
    out['positions'].append(rec)
    rows.append(dict(position=name, trolley_Y_m=round(p['Yp'], 3), magnification_f=round(p['f'], 3),
                     predicted_height_m=round(pred['height'], 3), expected_visible_height_m=round(eh, 3), measured_visible_height_m=round(hmeas, 3), height_err_m=round(err['height'], 3), height_err_pct=round(err['height_pct'], 1),
                     expected_visible_z0=round(ez0, 3), table_shadow_top=round(table_top, 3), predicted_z0=round(pred['z0'], 3), measured_dark_bottom_z0=round(m['z0'], 3), predicted_z1=round(pred['z1'], 3), measured_top_z1=round(m['z1'], 3),
                     pred_x0=round(pred['x0'], 3), measured_x0=round(m['x0'], 3), pred_x1=round(pred['x1'], 3), measured_x1=round(m['x1'], 3),
                     mesh_height_m=round(pf['height'], 3), formula_projected_height_m=round(pf['height'] * p['f'], 3),
                     measured_width_m=round(m['width'], 3), predicted_width_m=round(pred['width'], 3), width_err_m=round(err['width'], 3), verdict=verdict))
    # overlay image: shown + measured bbox (green) + predicted bbox (yellow) + predicted mask outline
    ov = (shown * 255).astype(np.uint8).copy()
    cv2.polylines(ov, [quad.round().astype(np.int32)], True, (255, 255, 255), 1)
    u0, v0, u1, v1 = m['px_bbox']; cv2.rectangle(ov, (u0, v0), (u1, v1), (0, 220, 0), 2)
    pp = [world2px(pred['x0'], pred['z0']), world2px(pred['x1'], pred['z0']), world2px(pred['x1'], pred['z1']), world2px(pred['x0'], pred['z1'])]
    cv2.polylines(ov, [np.array(pp, np.float32).round().astype(np.int32)], True, (0, 220, 255), 1)
    cv2.putText(ov, f'{name}: Yp={p["Yp"]:.2f} f={p["f"]:.2f}  pred h={pred["height"]:.2f} m  measured h={m["height"]:.2f} m', (10, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (20, 20, 20), 3)
    cv2.putText(ov, f'{name}: Yp={p["Yp"]:.2f} f={p["f"]:.2f}  pred h={pred["height"]:.2f} m  measured h={m["height"]:.2f} m', (10, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    cv2.imwrite(str(EV / f'overlay_{name}.png'), ov)
    gallery.append(ov)
    print(name, 'pred z1', round(pred['z1'], 3), 'x', round(pred['x0'], 3), round(pred['x1'], 3), 'h', round(eh, 3), '| measured z1', round(m['z1'], 3), 'x', round(m['x0'], 3), round(m['x1'], 3), 'h', round(hmeas, 3), '| err z1', round(err['z1'], 3), 'x', round(err['x0'], 3), round(err['x1'], 3), 'h', round(err['height'], 3), f"({err['height_pct']:.1f}%)", verdict)

# negative test
neg = proj['negative']
shown = load('aud_neg_lampmoved_shown.png'); hidden = load('aud_neg_lampmoved_hidden.png')
m = measure(shown, hidden)
nom = neg['pred_with_nominal_lamp']; mv = neg['pred_with_moved_lamp']
e_nom = dict(z1=m['z1'] - nom['z1'], z0=m['z0'] - nom['z0'], height=m['height'] - nom['height'])
e_mv = dict(z1=m['z1'] - mv['z1'], z0=m['z0'] - mv['z0'], height=m['height'] - mv['height'])
neg_check_fails_as_required = abs(e_nom['z1']) > 0.15 or abs(e_nom['z0']) > 0.15
out['negative'] = dict(lamp_offset=neg['lamp_offset'], measured={k: v for k, v in m.items() if k != 'mask'},
                       err_vs_nominal_lamp=e_nom, err_vs_moved_lamp=e_mv,
                       verdict='PASS (inconsistent state rejected)' if neg_check_fails_as_required else 'FAIL (check did not reject)')
print('NEG measured z', round(m['z0'], 3), round(m['z1'], 3), '| vs nominal err', round(e_nom['z1'], 3), round(e_nom['z0'], 3), '| vs moved-lamp pred err', round(e_mv['z1'], 3), round(e_mv['z0'], 3), out['negative']['verdict'])

# contacts
_raw = EV / 'contacts_raw.csv'; _fin = EV / 'contacts.csv'
rows_c = list(csv.DictReader(open(_raw if _raw.exists() else _fin)))
grip = [float(r['distance_m']) for r in rows_c if r['actor'] == 'Tilly' and r['target'] == 'push_bar' and 10.9 <= float(r['t']) <= 17.75]
wheel = [float(r['distance_m']) for r in rows_c if r['actor'] == 'trolley' and r['target'] == 'rail']
paw_hit = [float(r['distance_m']) for r in rows_c if r['actor'] == 'cat' and r['target'] == 'paper_cradle']
paw_tab = [abs(float(r['distance_m'])) for r in rows_c if r['actor'] == 'cat' and r['target'] == 'table_top' and 29.6 <= float(r['t']) <= 36.8]
paw_tab_all = [abs(float(r['distance_m'])) for r in rows_c if r['actor'] == 'cat' and r['target'] == 'table_top']
out['contacts'] = dict(
    grip_samples=len(grip), grip_mean_mm=round(1000 * float(np.mean(grip)), 2), grip_max_mm=round(1000 * float(np.max(grip)), 2),
    wheel_rail_samples=len(wheel), wheel_rail_max_mm=round(1000 * float(np.max(wheel)), 2),
    paw_cradle_samples=len(paw_hit), paw_cradle_mm=[round(1000 * v, 1) for v in paw_hit],
    paw_table_samples_standing=len(paw_tab), paw_table_mean_mm=round(1000 * float(np.mean(paw_tab)), 1), paw_table_max_mm=round(1000 * float(np.max(paw_tab)), 1),
    paw_table_samples_all=len(paw_tab_all), paw_table_max_all_mm=round(1000 * float(np.max(paw_tab_all)), 1),
    paw_cradle_min_centre_distance_mm=round(1000 * float(np.min(paw_hit)), 1),
    paw_ellipsoid_semi_axes_mm=proj.get('contacts_key', {}).get('paw_ellipsoid_semi_axes_mm'),
    paw_ellipsoid_r2_at_strike=proj.get('contacts_key', {}).get('T_HIT_paw_ellipsoid_r2'),
    paw_overlaps_cradle=proj.get('contacts_key', {}).get('T_HIT_paw_overlaps_cradle'),
    grip_window_note='grip_samples cover 10.9-17.75 s (the pushing window); contacts.csv also holds 12 rows from 17.76-18.3 s where the hands leave the bar',
    floor_landing_mesh_lowest_z_m=proj.get('contacts_key', {}).get('mouse_rest_mesh_lowest_z'),
    floor_landing_gap_mm=proj.get('contacts_key', {}).get('mouse_rest_floor_gap_mm'),
    negative_test_note='the moved-lamp shadow is cut by the left edge of the canvas (measured x0 = -1.70 = screen edge; predicted width 4.00 m vs measured 1.56 m), so the test proves the nominal-lamp check rejects the inconsistent state (top edge -0.98 m) and does not by itself validate the moved-lamp prediction',
    key=proj.get('contacts_key'))
if (EV / 'contacts_raw.csv').exists(): os.replace(EV / 'contacts_raw.csv', EV / 'contacts.csv')
json.dump(out, open(EV / 'shadow_evidence.json', 'w'), indent=1)
with open(EV / 'shadow_measurements.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
# gallery
h0, w0 = gallery[0].shape[:2]
g = np.zeros((h0, w0 * 3, 3), np.uint8)
for i, im in enumerate(gallery[:3]): g[:, i * w0:(i + 1) * w0] = im
cv2.imwrite(str(EV / 'shadow_gallery.jpg'), g, [cv2.IMWRITE_JPEG_QUALITY, 90])
print('contacts:', out['contacts']['grip_mean_mm'], 'mm grip; wheel', out['contacts']['wheel_rail_max_mm'], 'mm; paw-cradle', out['contacts']['paw_cradle_mm'], 'mm; paw-table mean', out['contacts']['paw_table_mean_mm'], 'mm')
