"""Evidence renders + projection data for The Mouse That Filled the Theater (runs inside Blender).

  ../../tools/blender/Blender.app/Contents/MacOS/Blender -b -t 6 --python-exit-code 1 -P evidence_render.py
Writes evidence/renders/*.png and evidence/proj.json.  Measurement + CSV/JSON is done by shadow_evidence.py (venv python).
"""
import sys, os, json, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); os.chdir(HERE)
os.environ.setdefault('SIZE', '60'); os.environ.setdefault('SAMPLES', '12')
import film
import bpy, numpy as np
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view

sc = bpy.context.scene
sc.render.resolution_percentage = int(os.environ.get('SIZE', '60'))
W = sc.render.resolution_x * sc.render.resolution_percentage // 100
H = sc.render.resolution_y * sc.render.resolution_percentage // 100
EV = HERE / 'evidence'; (EV / 'renders').mkdir(parents=True, exist_ok=True)
TH = film.TH; CAM = film.CAM; cam_data = film.cam_data
LAMP_L = V(film.LAMP_L); SCR_Y = float(TH.screen_y); SB = TH.screen_bounds

AUD_POS = V((0.70, -5.95, 1.66)); AUD_TGT = V((-0.05, 2.55, 1.98)); AUD_LENS = 36.0     # locked audience camera (same as S11/S05)
SIDE_POS = V((4.55, 2.30, 1.55)); SIDE_TGT = V((0.0, 2.50, 1.12)); SIDE_LENS = 26.0    # side evidence camera (light path in one frame)

CUR_CAM = [None, None, 36.0]

def set_cam(pos, tgt, lens, fstop=None):
    CAM.location = pos
    CAM.rotation_euler = (V(tgt) - V(pos)).to_track_quat('-Z', 'Y').to_euler()
    cam_data.lens = lens
    cam_data.dof.use_dof = fstop is not None
    if fstop is not None:
        cam_data.dof.focus_distance = (V(tgt) - V(pos)).length; cam_data.dof.aperture_fstop = fstop

def place(Yp, lamp_loc=None, mouse_hidden=False, cat_hidden=False):
    """Put the trolley on the track at Yp with the paper mouse in its cradle, lamp on, dust hidden."""
    film.proof_pose(0.01)                      # baseline: lamp on, Tilly pushing pose, dust hidden
    TH.carriage.location = (0, Yp, 0)
    spin = -(film.Y_FAR - Yp) / 0.055
    from mathutils import Matrix
    for w, base in TH.wheels:
        w.location = base; w.rotation_euler = (Matrix.Rotation(spin, 3, 'X') @ Matrix.Rotation(math.pi / 2, 3, 'Y')).to_euler()
    TH.holder_post.rotation_euler = (0, 0, 0)
    TH.mouse.parent = TH.holder_post; TH.mouse.location = (0, 0, TH.holder_mouse_local_z); TH.mouse.rotation_euler = (0, 0, 0)
    TH.mouse.hide_render = mouse_hidden
    for o in TH.mouse.children_recursive: o.hide_render = mouse_hidden
    film.lamp_light.data.energy = 640.0
    TH.lens.material_slots[0].material = film.MATS['glow_lamp']
    if lamp_loc is not None:
        film.lamp_light.location = lamp_loc
        film.lamp_light.rotation_euler = (V(film.SCR_CENTRE) - V(lamp_loc)).to_track_quat('-Z', 'Y').to_euler()
    else:
        film.lamp_light.location = LAMP_L
        film.lamp_light.rotation_euler = (V(film.SCR_CENTRE) - LAMP_L).to_track_quat('-Z', 'Y').to_euler()
    for d in film.DUST: d.hide_render = True
    if cat_hidden:
        film.CAT.body.hide_render = True
        for o in film.CAT.body.children_recursive: o.hide_render = True
    film.CAM.location = CUR_CAM[0]; film.CAM.rotation_euler = (V(CUR_CAM[1]) - V(CUR_CAM[0])).to_track_quat('-Z', 'Y').to_euler()
    cam_data.lens = CUR_CAM[2]; cam_data.dof.use_dof = False
    bpy.context.view_layer.update()

def render(name):
    sc.render.filepath = str(EV / 'renders' / name)
    bpy.ops.render.render(write_still=True)

def mouse_world_verts():
    dg = bpy.context.evaluated_depsgraph_get(); out = []
    for o in [TH.mouse] + list(TH.mouse.children_recursive):
        if o.type != 'MESH' or o.hide_render: continue
        mw = o.matrix_world; me = o.data
        for v in me.vertices:
            out.append(mw @ v.co)
    return out

def project_from_lamp(verts, L):
    xs = []; zs = []
    for w in verts:
        if w.y <= L.y + 0.01: continue
        k = (SCR_Y - L.y) / (w.y - L.y)
        p = L + (w - L) * k
        xs.append(p.x); zs.append(p.z)
    return dict(x0=min(xs), x1=max(xs), z0=min(zs), z1=max(zs), height=max(zs) - min(zs), width=max(xs) - min(xs))

def world_bbox(verts):
    return dict(x0=min(v.x for v in verts), x1=max(v.x for v in verts), y0=min(v.y for v in verts), y1=max(v.y for v in verts),
                z0=min(v.z for v in verts), z1=max(v.z for v in verts))

def screen_homography_px(pos, tgt, lens):
    """Project the four screen corners (X,Z on the plane Y=SCR_Y) to pixel coords; returns the 4 corners + homography."""
    set_cam(pos, tgt, lens)
    bpy.context.view_layer.update()
    out = {}
    for key, (x, z) in dict(bl=(SB['x0'], SB['z0']), br=(SB['x1'], SB['z0']), tl=(SB['x0'], SB['z1']), tr=(SB['x1'], SB['z1'])).items():
        c = world_to_camera_view(sc, CAM, V((x, SCR_Y, z)))
        out[key] = [c.x * W, (1.0 - c.y) * H]
    return out

# ------------------------------------------------------------------ three measured track positions
POSITIONS = [('far', float(film.Y_FAR)), ('mid', 0.5 * (film.Y_FAR + film.Y_NEAR)), ('near', float(film.Y_NEAR))]
proj = dict(W=W, H=H, screen=SB, SCR_Y=SCR_Y, lamp=[LAMP_L.x, LAMP_L.y, LAMP_L.z], positions=[])
CUR_CAM[:] = [AUD_POS, AUD_TGT, AUD_LENS]
corners = screen_homography_px(AUD_POS, AUD_TGT, AUD_LENS)
proj['screen_corners_px_audience'] = corners
for name, Yp in POSITIONS:
    # mouse shown
    place(Yp); render(f'aud_{name}_shown.png')
    verts = mouse_world_verts(); bb = world_bbox(verts)
    pred = project_from_lamp(verts, LAMP_L)
    # predicted with the simple formula using the mesh height
    f = (SCR_Y - LAMP_L.y) / (Yp - LAMP_L.y)
    pred_formula = dict(f=f, height=bb['z1'] - bb['z0'], z0=LAMP_L.z + (bb['z0'] - LAMP_L.z) * f, z1=LAMP_L.z + (bb['z1'] - LAMP_L.z) * f)
    # mouse hidden (same camera, same everything)
    place(Yp, mouse_hidden=True); render(f'aud_{name}_hidden.png')
    # side evidence view for this position
    CUR_CAM[:] = [SIDE_POS, SIDE_TGT, SIDE_LENS]; place(Yp); render(f'side_{name}.png'); CUR_CAM[:] = [AUD_POS, AUD_TGT, AUD_LENS]
    proj['positions'].append(dict(name=name, Yp=Yp, f=f, pred_mesh=pred, pred_formula=pred_formula, mouse_bbox=bb))
    print('POS', name, round(Yp, 3), 'f', round(f, 3), 'pred z', round(pred['z0'], 3), round(pred['z1'], 3), 'h', round(pred['height'], 3))

# ------------------------------------------------------------------ negative test: lamp moved, everything else unchanged
Yp = float(film.Y_NEAR)
NEG_OFFSET = V((0.55, 0.0, 0.12))
neg_lamp = LAMP_L + NEG_OFFSET
place(Yp, lamp_loc=neg_lamp); render('aud_neg_lampmoved_shown.png')
verts = mouse_world_verts()
pred_neg = project_from_lamp(verts, neg_lamp)
pred_nominal = project_from_lamp(verts, LAMP_L)
place(Yp, lamp_loc=neg_lamp, mouse_hidden=True); render('aud_neg_lampmoved_hidden.png')
film.lamp_light.location = LAMP_L; film.lamp_light.rotation_euler = (V(film.SCR_CENTRE) - LAMP_L).to_track_quat('-Z', 'Y').to_euler()
proj['negative'] = dict(name='lamp_moved', Yp=Yp, lamp_offset=[NEG_OFFSET.x, NEG_OFFSET.y, NEG_OFFSET.z], lamp=[neg_lamp.x, neg_lamp.y, neg_lamp.z],
                        pred_with_moved_lamp=pred_neg, pred_with_nominal_lamp=pred_nominal)
print('NEG pred moved-lamp z', round(pred_neg['z0'], 3), round(pred_neg['z1'], 3), ' vs nominal', round(pred_nominal['z0'], 3), round(pred_nominal['z1'], 3))

# ------------------------------------------------------------------ contact / action sampling across the film
import csv
rows = []
def rec(frame, t, actor, part, target, dist):
    rows.append(dict(frame=frame, t=round(t, 3), actor=actor, part=part, target=target, distance_m=round(float(dist), 4), gap_mm=round(float(dist) * 1000.0, 1)))
frames = list(range(0, film.TOTAL, 1))
TH.mouse.hide_render = False
for _o in TH.mouse.children_recursive: _o.hide_render = False   # the negative-test render left the mouse hidden
carr = TH.carriage
for f in frames:
    t = f / film.FPS
    film.pose(t)
    bpy.context.view_layer.update()
    cm = carr.matrix_world
    if 10.66 <= t < 18.30:
        # Tilly's two hands on the push-bar
        for key, limb, hl in (('L', film.TILLY.armL, TH.handle_local[0]), ('R', film.TILLY.armR, TH.handle_local[1])):
            g = cm @ V(hl); d = (limb.e.location - g).length
            if f % 4 == 0: rec(f, t, 'Tilly', f'hand_{key}', 'push_bar', d)
    if 10.66 <= t < 17.8:
        # wheel on rail (X gauge) — check every 8th frame
        if f % 8 == 0:
            for w, base in TH.wheels:
                wp = cm @ V(base); railx = 0.29 if base[0] > 0 else -0.29
                rec(f, t, 'trolley', 'wheel', 'rail', abs(wp.x - railx))
    if f in (865, 866, 867):
        # paw at the paper cradle (holder) at the strike
        hold = TH.holder_post.matrix_world
        top = hold @ V((0, 0, 0.075))
        for key, limb in (('FL', film.CAT.FL), ('FR', film.CAT.FR)):
            rec(f, t, 'cat', f'paw_{key}', 'paper_cradle', (limb.e.location - top).length)
    if t >= film.T_CAT_LAND and f % 10 == 0:
        # paws resting on the trolley table top (z = 0.98)
        for key, limb in (('FL', film.CAT.FL), ('FR', film.CAT.FR), ('HL', film.CAT.HL), ('HR', film.CAT.HR)):
            rec(f, t, 'cat', f'paw_{key}', 'table_top', limb.e.location.z - 0.028 - 0.98)     # paw ball centre sits 0.028 above the surface
    if f in (878, 879, 880, 900, 920, 921, 922, 940):
        # paper mouse release from the cradle: distance from the cradle centre to the mouse root (in world space)
        bpy.context.view_layer.update()
        hold = TH.holder_post.matrix_world @ V((0, 0, TH.holder_mouse_local_z))
        world_pm = (TH.holder_post.matrix_world @ V(TH.mouse.location)) if TH.mouse.parent else TH.mouse.location.copy()
        rec(f, t, 'paper_mouse', 'root', 'cradle_origin', (world_pm - hold).length)
    if f in (921, 922, 940, film.TOTAL - 1):
        # paper-mouse floor contact: lowest vertex of the mouse mesh against the stage floor (z = 0)
        bpy.context.view_layer.update()
        zmin = min(v.z for v in mouse_world_verts())
        rec(f, t, 'paper_mouse', 'mesh_lowest_vertex', 'stage_floor', zmin)   # signed: negative would mean the mesh passes under the floor
    if f % 30 == 0:
        rec(f, t, 'trolley', 'carriage', 'track_Y', 0.0)

with open(EV / 'contacts_raw.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=['frame', 't', 'actor', 'part', 'target', 'distance_m', 'gap_mm']); w.writeheader(); w.writerows(rows)
# summary of key contact instants
key = {}
film.pose(film.T_HIT - 0.01); bpy.context.view_layer.update()
hold = TH.holder_post.matrix_world; top = hold @ V((0, 0, 0.075))
key['T_HIT_paw_to_cradle_m'] = {k: round((getattr(film.CAT, k).e.location - top).length, 4) for k in ('FL', 'FR')}
# the paws are ellipsoids (end_scale x CAT_S): test whether the cradle-top point lies inside them (normalised ellipsoid radius^2)
SEMI = (0.06 * 0.62, 0.085 * 0.62, 0.04 * 0.62)
key['paw_ellipsoid_semi_axes_mm'] = [round(1000 * v, 1) for v in SEMI]
key['T_HIT_paw_ellipsoid_r2'] = {}
for k in ('FL', 'FR'):
    d = top - getattr(film.CAT, k).e.location
    key['T_HIT_paw_ellipsoid_r2'][k] = round((d.x / SEMI[0]) ** 2 + (d.y / SEMI[1]) ** 2 + (d.z / SEMI[2]) ** 2, 3)
key['T_HIT_paw_overlaps_cradle'] = {k: bool(v < 1.0) for k, v in key['T_HIT_paw_ellipsoid_r2'].items()}
key['T_HIT_cat_paw_world'] = {k: [round(v, 3) for v in getattr(film.CAT, k).e.location] for k in ('FL', 'FR')}
key['cradle_top_world'] = [round(v, 3) for v in top]
key['T_RELEASE_mouse_world'] = None
film.pose(film.T_RELEASE + 0.001); bpy.context.view_layer.update()
key['T_RELEASE_mouse_world'] = [round(v, 3) for v in TH.mouse.location]
key['T_RELEASE_table_top_z'] = 0.98
film.pose(film.T_MOUSE_LAND + 0.3); bpy.context.view_layer.update()
key['mouse_landed_world'] = [round(v, 3) for v in TH.mouse.location]
bpy.context.view_layer.update()
key['mouse_rest_mesh_lowest_z'] = round(min(v.z for v in mouse_world_verts()), 4)
key['mouse_rest_floor_gap_mm'] = round(1000.0 * max(0.0, key['mouse_rest_mesh_lowest_z'] - 0.0), 1)
key['lantern_energy_on'] = 640.0
proj['contacts_key'] = key
json.dump(proj, open(EV / 'proj.json', 'w'), indent=1)
print('EVIDENCE RENDER DONE', len(rows), 'contact rows')
