"""Run in Blender: render saved bank_heist.blend scene-by-scene with per-frame resume.
Env: BANK_BLEND, BANK_RES (default from scene), BANK_SAMPLES (default 12), BANK_ONLY=1,2, BANK_OUT=renders
"""
import bpy, os, sys, time
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
blend = os.environ.get('BANK_BLEND', os.path.join(P, 'bank_heist.blend'))
bpy.ops.wm.open_mainfile(filepath=blend)
only = set(int(x) for x in os.environ.get('BANK_ONLY', '').split(',') if x.strip())
res = os.environ.get('BANK_RES', '')
samples = os.environ.get('BANK_SAMPLES', '')
outroot = os.environ.get('BANK_OUT', os.path.join(P, 'renders'))
if not os.path.isabs(outroot): outroot = os.path.join(P, outroot)
for sc in sorted([s for s in bpy.data.scenes if s.get('shot_index') is not None], key=lambda s: s['shot_index']):
    idx = int(sc['shot_index'])
    if only and idx not in only: continue
    bpy.context.window.scene = sc
    if res:
        rx, ry = [int(x) for x in res.split('x')]; sc.render.resolution_x, sc.render.resolution_y = rx, ry
    if samples:
        sc.eevee.taa_render_samples = int(samples)
    outdir = os.path.join(outroot, f'shot_{idx:02d}'); os.makedirs(outdir, exist_ok=True)
    n = int(sc.get('shot_frames', int(sc.frame_end - sc.frame_start + 1)))
    maxf = os.environ.get('BANK_MAXF', '')
    if maxf: n = min(n, int(maxf))
    t0 = time.time(); done = 0
    for f in range(n):
        path = os.path.join(outdir, f'f_{f:04d}.png')
        if os.path.isfile(path) and os.path.getsize(path) > 5000:
            continue
        sc.frame_set(f)
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        done += 1
        if done % 10 == 0 or f == n - 1:
            el = time.time() - t0
            print(f'RENDER shot {idx:02d} frame {f+1}/{n} rendered_now={done} elapsed={el:.0f}s avg={el/max(1,done):.2f}s', flush=True)
    print(f'SHOT_DONE {idx:02d} {sc.name} total_new={done} elapsed={time.time()-t0:.0f}s', flush=True)
print('RENDER_ALL_DONE', flush=True)
