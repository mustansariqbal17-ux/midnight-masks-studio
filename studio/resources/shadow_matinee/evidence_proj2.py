"""Adds the image-space top edge of the trolley tabletop (per track position) to evidence/proj.json (Blender)."""
import sys, os, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); os.chdir(HERE)
os.environ.setdefault('SIZE', '60')
import film, bpy
from mathutils import Vector as V, Matrix
from math import pi
from bpy_extras.object_utils import world_to_camera_view
sc = bpy.context.scene
sc.render.resolution_percentage = int(os.environ.get('SIZE', '60'))
W = sc.render.resolution_x * sc.render.resolution_percentage // 100; H = sc.render.resolution_y * sc.render.resolution_percentage // 100
TH = film.TH; CAM = film.CAM
EV = HERE / 'evidence'; proj = json.load(open(EV / 'proj.json'))
def table_v_top(Yp):
    film.proof_pose(0.01)
    TH.carriage.location = (0, Yp, 0)
    for d in film.DUST: d.hide_render = True
    CAM.location = (0.70, -5.95, 1.66); CAM.rotation_euler = (V((-0.05, 2.55, 1.98)) - V(CAM.location)).to_track_quat('-Z', 'Y').to_euler()
    film.cam_data.lens = 36.0; film.cam_data.dof.use_dof = False
    bpy.context.view_layer.update()
    vs = []
    for sx in (-0.33, 0.33):
        for sy in (-0.23, 0.23):
            c = world_to_camera_view(sc, CAM, V((sx, Yp + sy, 0.985)))
            vs.append((1.0 - c.y) * H)
    return min(vs)
for p in proj['positions']:
    p['table_img_v_top'] = table_v_top(float(p['Yp']))
neg = proj['negative']; neg['table_img_v_top'] = table_v_top(float(neg['Yp']))
json.dump(proj, open(EV / 'proj.json', 'w'), indent=1)
print('table img tops', [(p['name'], round(p['table_img_v_top'], 1)) for p in proj['positions']], round(neg['table_img_v_top'], 1), 'H', H)
