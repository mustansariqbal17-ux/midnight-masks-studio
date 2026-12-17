"""Run in Blender: build all 12 original scenes into one editable bank_heist.blend."""
import sys, os, time, bpy
SRC = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, SRC)
P = os.path.dirname(SRC)
import shots
RES = tuple(int(x) for x in os.environ.get('BANK_RES', '1080x1920').split('x'))
SAMPLES = int(os.environ.get('BANK_SAMPLES', '12'))
t0 = time.time()
for i, row in enumerate(shots.TIMELINE['shots'], 1):
    fn = getattr(shots, f"shot_{i:02d}_{row['shot']}")
    t = time.time(); fn(row['frames'], SAMPLES, RES)
    sc = bpy.context.scene
    sc['shot_id'] = row['shot']; sc['shot_index'] = i
    sc['shot_frames'] = row['frames']
    sc.render.filepath = f'//renders/shot_{i:02d}/f_'
    print('SCENE_BUILT', i, row['shot'], sc.name, row['frames'], round(time.time() - t, 1), flush=True)
# clean out the factory-startup scene so the deliverable contains only the film
for s in list(bpy.data.scenes):
    if s.get('shot_index') is None and len(bpy.data.scenes) > 1:
        bpy.data.scenes.remove(s)
bpy.context.window.scene = bpy.data.scenes.get('01_skyline')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(P, 'bank_heist.blend'), compress=True)
# editable text/document/audio references sidecar
print('BUILD_ALL_OK', round(time.time() - t0, 1), 'seconds', flush=True)
