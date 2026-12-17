"""Bake every animated channel of the film into an editable .blend and save it with the mix packed.

Run with Blender:
  ../../tools/blender/Blender.app/Contents/MacOS/Blender -b -t 6 --python-exit-code 1 -P bake.py
Writes deliverables/The Mouse That Filled the Theater.blend and bake_report.json.
The animation functions in film.py/players.py are evaluated once per frame here; the .blend itself is driven only by
keyframes, so it can be opened, scrubbed and rendered by anyone without the Python.
"""
import sys, os, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); os.chdir(HERE)
os.environ.setdefault('SIZE', '100'); os.environ.setdefault('SAMPLES', '8')
import film
import bpy, numpy as np
from mathutils import Vector as V

sc = bpy.context.scene
N = film.TOTAL
bpy.context.view_layer.update()
allobjs = list(bpy.data.objects)
print('scene objects', len(allobjs))

# ---------------- pass 1: which objects actually move or change visibility?
cand = set()
prev = {}
for f in range(0, N, 45):
    film.pose(f / film.FPS)
    for o in allobjs:
        cur = (tuple(o.location), tuple(o.rotation_euler), tuple(o.scale), bool(o.hide_render))
        p = prev.get(o.name)
        if p is not None and cur != p: cand.add(o.name)
        prev[o.name] = cur
# characters/props that must be included even if their range did not show in the sample
for root in (film.TILLY.root, film.BAZ.root, film.CAT.body, film.TH.carriage, film.TH.mouse, film.TH.holder_post):
    cand.add(root.name)
    for c in root.children_recursive: cand.add(c.name)
lights = [o for o in bpy.data.objects if o.type == 'LIGHT']
print('animated objects', len(cand), 'lights', len(lights))

tracked = [bpy.data.objects[n] for n in cand]
props = [('location', 3), ('rotation_euler', 3), ('scale', 3)]
data = {n: {p: np.zeros((N, k)) for p, k in props} for n in cand}
hided = {n: np.zeros(N) for n in cand}
lenergy = {L.name: np.zeros(N) for L in lights}
l_loc = {L.name: np.zeros((N, 3)) for L in lights}
l_rot = {L.name: np.zeros((N, 3)) for L in lights}
cam_lens = np.zeros(N); cam_focus = np.zeros(N); cam_fstop = np.zeros(N); cam_dof = np.zeros(N)
PM = film.TH.mouse                                   # the paper mouse's parent switches at release; bake its WORLD transform
mworld_loc = np.zeros((N, 3)); mworld_rot = np.zeros((N, 3))
lamp_on = np.zeros(N)                                # lamp state per frame (the lens switches material at 9.98 s → keyed visibility on two lens discs)

# ---------------- pass 2: sample every frame
for f in range(N):
    film.pose(f / film.FPS)
    for o in tracked:
        d = data[o.name]
        d['location'][f] = o.location[:]
        d['rotation_euler'][f] = o.rotation_euler[:]
        d['scale'][f] = o.scale[:]
        hided[o.name][f] = 1.0 if o.hide_render else 0.0
    for L in lights:
        lenergy[L.name][f] = L.data.energy
        l_loc[L.name][f] = L.location[:]
        l_rot[L.name][f] = L.rotation_euler[:]
    bpy.context.view_layer.update()                  # world matrices needed for the paper mouse's parent switch
    _loc, _quat, _scl = PM.matrix_world.decompose()
    mworld_loc[f] = _loc[:]; mworld_rot[f] = _quat.to_euler('XYZ')[:]
    lamp_on[f] = 1.0 if film.lamp_ramp(f / film.FPS) > 0.02 else 0.0
    cam_lens[f] = film.cam_data.lens
    cam_dof[f] = 1.0 if film.cam_data.dof.use_dof else 0.0
    cam_focus[f] = film.cam_data.dof.focus_distance
    cam_fstop[f] = film.cam_data.dof.aperture_fstop
    if f % 150 == 0: print('sampled', f, flush=True)

# the paper mouse is stored unparented in the .blend: its world transform is what the render needs
data[PM.name]['location'] = mworld_loc
data[PM.name]['rotation_euler'] = mworld_rot
PM.parent = None

# lens: the lit lens keeps its material; a dark twin (same place) is shown only while the lamp is off — both keyed on hide_render
lit_discs = [film.TH.lens, film.TH.lamp_tail]; dark_discs = []
for d in lit_discs:
    dd = d.copy(); dd.data = d.data.copy(); dd.name = d.name + '_dark'
    sc.collection.objects.link(dd)
    dd.matrix_world = d.matrix_world.copy()
    for sl in dd.material_slots: sl.material = film.MATS['glow_lamp_off']
    d.material_slots[0].material = film.MATS['glow_lamp']
    dark_discs.append(dd)

# ---------------- create actions and fcurves
def _channelbag(ad):
    act = ad.action
    try:
        return act.layers[0].strips[0].channelbag(ad.action_slot)
    except Exception:
        return act

def _find_fc(ad, path, idx):
    if not (ad and ad.action): return None
    fc = ad.action.fcurves.find(path, index=idx)
    if fc is not None: return fc
    try:
        return _channelbag(ad).fcurves.find(path, index=idx)
    except Exception:
        return None

def _new_fc(ad, path, idx, group):
    cb = _channelbag(ad)
    return cb.fcurves.new(data_path=path, index=idx, action_group=group)

def fill(owner, path, index, values, interp='LINEAR'):
    if values is None: return False
    idx = 0 if index < 0 else index
    owner.keyframe_insert(data_path=path, index=index, frame=0)
    ad = owner.animation_data
    fc = _find_fc(ad, path, idx)
    if fc is None:
        fc = _new_fc(ad, path, idx, owner.name)
    n = len(values)
    have = len(fc.keyframe_points)
    if n > have: fc.keyframe_points.add(n - have)
    co = np.empty(2 * n, dtype=np.float32); co[0::2] = np.arange(n); co[1::2] = values
    fc.keyframe_points.foreach_set('co', co)
    for kp in fc.keyframe_points: kp.interpolation = interp
    fc.update(); return True

chans = 0; objs_used = 0
for o in tracked:
    d = data[o.name]; used = False
    for path, k in props:
        arr = d[path]
        for i in range(k):
            col = arr[:, i]
            if float(np.ptp(col)) > 1e-7 or (path == 'scale' and float(np.ptp(col)) > 1e-9):
                chans += fill(o, path, i, col); used = True
    h = hided[o.name]
    if h.min() != h.max():
        chans += fill(o, 'hide_render', -1, h, interp='CONSTANT'); used = True
    if used: objs_used += 1
for L in lights:
    chans += fill(L.data, 'energy', -1, lenergy[L.name])
    for i in range(3):
        if float(np.ptp(l_loc[L.name][:, i])) > 1e-9: chans += fill(L, 'location', i, l_loc[L.name][:, i])
        if float(np.ptp(l_rot[L.name][:, i])) > 1e-9: chans += fill(L, 'rotation_euler', i, l_rot[L.name][:, i])
for d, dd in zip(lit_discs, dark_discs):
    chans += fill(d, 'hide_render', -1, 1.0 - lamp_on, interp='CONSTANT')
    chans += fill(dd, 'hide_render', -1, lamp_on, interp='CONSTANT')
chans += fill(film.cam_data, 'lens', -1, cam_lens)
chans += fill(film.cam_data, 'dof.use_dof', -1, cam_dof, interp='CONSTANT')
chans += fill(film.cam_data, 'dof.focus_distance', -1, cam_focus)
chans += fill(film.cam_data, 'dof.aperture_fstop', -1, cam_fstop)
print('fcurves written', chans, 'on', objs_used, 'objects')
# after creating all fcurves, verify evaluation at sample frames by comparing scene values against the recorded arrays
sc.frame_start = 0; sc.frame_end = N - 1
mismatch = 0; checked = 0
for f in (0, 240, 480, 700, 900, 1200, 1421):
    sc.frame_set(f)
    for o in tracked[:]:
        d = data[o.name]
        for k, path, prop in ((0, 'location', 'location'), (1, 'rotation_euler', 'rotation_euler'), (2, 'scale', 'scale')):
            cur = np.array(getattr(o, prop)[:], dtype=np.float32)
            exp = d[path][f]
            if float(np.abs(cur - exp).max()) > 1e-4:
                mismatch += 1
                if mismatch < 12: print('MISMATCH', o.name, prop, f, np.round(cur, 3), np.round(exp, 3))
            checked += 1
    for L in lights:
        if abs(L.data.energy - lenergy[L.name][f]) > 1e-3: mismatch += 1; print('LIGHT MISMATCH', L.name, f, L.data.energy, lenergy[L.name][f])
    if abs(film.cam_data.lens - cam_lens[f]) > 1e-4: mismatch += 1; print('LENS MISMATCH', f, film.cam_data.lens, cam_lens[f])
print('EVAL CHECK', checked, 'channels sampled,', mismatch, 'mismatches')

# ---------------- scene setup: range, markers, audio, save
sc.frame_start = 0; sc.frame_end = N - 1; sc.render.fps = 30
sc.frame_set(0)
for a, z, sid, name in film.SHOTS:
    m = sc.timeline_markers.new(f'{sid} {name}', frame=int(round(a * film.FPS)))
sc.timeline_markers.new('END', frame=N - 1)
sc.camera = film.CAM
# audio in the sequencer, packed into the .blend
se = sc.sequence_editor_create()
snd = bpy.data.sounds.load(str(HERE / 'audio' / 'mix.wav'))
strip = se.sequences.new_sound('The Mouse That Filled the Theater', str(HERE / 'audio' / 'mix.wav'), channel=1, frame_start=0)
try:
    bpy.ops.file.pack_all()
    print('packed all external files')
except Exception as e:
    print('pack_all warn', e)
out = HERE / 'deliverables' / 'The Mouse That Filled the Theater.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
report = dict(frames=N, fps=30, animated_objects=objs_used, tracked=len(tracked), fcurves=chans, markers=len(sc.timeline_markers),
              actions=len([a for a in bpy.data.actions if a.users > 0]), blend=str(out), blend_bytes=os.path.getsize(out),
              audio_strip=dict(name=strip.name, frames=int(getattr(strip, 'frame_final_duration', strip.frame_final_end - strip.frame_start)), packed=bool(snd.packed_file)))
json.dump(report, open('bake_report.json', 'w'), indent=1)
print('BAKE DONE', report)
