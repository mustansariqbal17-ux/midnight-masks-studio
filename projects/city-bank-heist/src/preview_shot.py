"""Run in Blender: preview_shot.py -- <shot_id> <f,f,...> [width height samples]"""
import sys, os, bpy
sys.path.insert(0, os.path.dirname(__file__))
import shots
args = sys.argv[sys.argv.index('--') + 1:]
shot = args[0]
row = shots.BY_SHOT[shot]
idx = row['index']
moments = [int(x) for x in args[1].split(',')] if len(args) > 1 and args[1] != 'auto' else [0, row['frames'] // 2, row['frames'] - 1]
res = (int(args[2]), int(args[3])) if len(args) > 3 else (360, 640)
samples = int(args[4]) if len(args) > 4 else 12
fn = getattr(shots, f'shot_{idx:02d}_{shot}')
outdir = f'/tmp/bank_bl_test/shot_{idx:02d}'
os.makedirs(outdir, exist_ok=True)
fn(row['frames'], samples, res)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = res
for f in moments:
    f = max(0, min(row['frames'] - 1, f))
    sc.frame_set(f)
    sc.render.filepath = os.path.join(outdir, f'f{f:04d}.png')
    if sc.camera:
        rr = bpy.data.objects.get('crewLead_root')
        print('CAMDBG', shot, 'frame', sc.frame_current, 'camloc', tuple(round(v, 2) for v in sc.camera.matrix_world.translation), 'lead', tuple(round(v, 2) for v in rr.matrix_world.translation) if rr else None, flush=True)
    bpy.ops.render.render(write_still=True)
    print('PREVIEW', shot, f, flush=True)
print('PREVIEW_DONE', shot)
