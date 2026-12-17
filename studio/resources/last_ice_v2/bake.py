# Bake the mathematical animation to native editable channels.
from pathlib import Path
import os
os.chdir(Path(__file__).parent)
exec(Path('film.py').read_text().split('args=sys.argv')[0])
sc.render.fps=30;sc.frame_start=1;sc.frame_end=1235
sc.render.filepath='//export/'
sc.render.image_settings.compression=75
exec(Path("constraints.py").read_text())
rows=[]
items=list(sc.objects)
def transforms(o):return tuple(o.location),tuple(o.rotation_euler),tuple(o.scale),o.hide_render
pose(0);initial={o:transforms(o) for o in items}
channels=set()
for f in range(0,1235,5):
 pose(f/30)
 for o in items:
  for k,(v,x) in enumerate(zip(initial[o],transforms(o))):
   if v!=x:channels.add((o,['location','rotation_euler','scale','hide_render'][k]))
for i,(at,_,_) in enumerate(shots):
 sc.timeline_markers.new('%02d '%(i+1)+['The ice','Fold','Laugh','Bet','Toss','Two blocks','Stall','Ferry','Five','Melt','Notice','Puddle','Reach','Trace','Leak','Slope','Wool','Air','Bell','Warm','Two drinks','Pay','Cheers'][i],frame=1+math.ceil(30*at))
for o,name in [(girl.body,'Nell'),(boy.body,'Pip'),(coin,'Gold token'),(base,'Winter scarf'),(boat,'Six o clock ferry'),(bell,'Brass bell'),(glasses[0],'Her lemonade'),(glasses[1],'His lemonade')]:o.name=name
for f in range(1235):
 pose(f/30)
 rows.append(inspect_pose(f,f/30))
 for o,path in channels:
  o.keyframe_insert(data_path=path,frame=f+1)
  if path=='hide_render':
   o.hide_viewport=o.hide_render;o.keyframe_insert(data_path='hide_viewport',frame=f+1)
 cam.data.keyframe_insert(data_path='clip_start',frame=f+1)
 for attr in ['use_dof','focus_distance','aperture_fstop']:cam.data.dof.keyframe_insert(data_path=attr,frame=f+1)
 for light in [key,rim]:
  light.keyframe_insert(data_path='energy',frame=f+1)
  light.keyframe_insert(data_path='color',frame=f+1)
 for e in sky.color_ramp.elements:e.keyframe_insert(data_path='color',frame=f+1)
with open('comparison/contacts.csv','w') as fp:
 out=csv.writer(fp);out.writerow(['frame','time','target','hand','distance_to_solid','gap_outside_glove']);out.writerows(target_rows)
with open('comparison/rig.csv','w') as fp:
 out=csv.writer(fp);out.writerow(['frame','time','shot']+[person+'_'+axis for person in ('Nell_L','Nell_R','Pip_L','Pip_R') for axis in ('x','y','z','upper','forearm')]);out.writerows(rows)
sc.frame_set(1)
for screen in b.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   sp=area.spaces.active;sp.region_3d.view_perspective='CAMERA';sp.overlay.show_overlays=False;sp.shading.type='SOLID';sp.shading.light='STUDIO';sp.shading.color_type='OBJECT';sp.shading.studio_light='paint.sl';sp.shading.show_object_outline=True
sc.sequence_editor_create().strips.new_sound('The Last Ice',str(Path('audio/mix.wav').absolute()),channel=1,frame_start=1)
sc.render.use_sequencer=False
b.ops.file.pack_all()
b.ops.wm.save_as_mainfile(filepath=str(Path('The Last Ice.blend').absolute()),compress=True)
