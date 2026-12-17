"""Re-open the delivered .blend (auto-exec disabled) and render validation frames with the baked keyframes only."""
import sys, os, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
OUT = HERE / 'validate'; (OUT / 'renders').mkdir(parents=True, exist_ok=True)
import bpy
sc = bpy.context.scene
frames = [int(x) for x in os.environ.get('VALFRAMES', '120,200,320,480,660,820,960,1150,1330').split(',')]   # 120,200 = lamp off; the rest lamp on
info = dict(file=bpy.data.filepath, frames=frames, fps=sc.render.fps, frame_start=sc.frame_start, frame_end=sc.frame_end,
            res=(sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage), samples=getattr(sc.eevee, 'taa_render_samples', None),
            markers=len(sc.timeline_markers), actions=len([a for a in bpy.data.actions if a.users > 0]),
            objects=len(bpy.data.objects), packed=[s.name for s in bpy.data.sounds if s.packed_file],
            sequences=[(s.name, s.type, s.frame_start, s.frame_final_duration) for s in (sc.sequence_editor.sequences_all if sc.sequence_editor else [])])
print('BLEND INFO', json.dumps(info))
for f in frames:
    sc.frame_set(f)
    sc.render.filepath = str(OUT / 'renders' / f'val_{f:04d}.png')
    bpy.ops.render.render(write_still=True)
json.dump(info, open(OUT / 'blend_info.json', 'w'), indent=1)
print('VALIDATE RENDER DONE')
