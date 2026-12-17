"""Reusable facial controls and camera inserts for bank_lib rigs, sampled at 30 fps."""
import bpy,os,sys,math
from mathutils import Vector
from math import sin,cos,pi
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import bank_lib as L
out=Path(__file__).resolve().parents[1]/'performance_work'
out.mkdir(exist_ok=True)
def ease(x):
    x=max(0,min(1,x));return x*x*(3-2*x)
def key(o,f,*paths):
    for path in paths:o.keyframe_insert(data_path=path,frame=f)
class Face:
    def __init__(self,rig):
        hp=rig['head']
        self.parts=[(ob,ob.location.copy(),ob.scale.copy()) for ob in hp.children if any(x in ob.name for x in ['_eyeW','_iris','_pupil','_brow','_mouth']) and 'ridge' not in ob.name]
        self.mouth=next((o for o,_,_ in self.parts if '_mouth' in o.name),None)
        if self.mouth:
            self.mouth.data.bevel_depth=.006
            self.mouth.data.materials[0]=L.principled('smile','#481422')
    def pose(self,f,focus,raise_brow,smile,blink):
        for ob,p,r in self.parts:
            side=1 if p.x>0 else -1
            if '_mouth' in ob.name:
                for j,q in enumerate(ob.data.splines[0].points):
                    x=(j-1.5)/1.5
                    q.co=(x*(.033+.012*abs(smile)),-.123+.011*x*x,-.022+smile*.026*x*x,1)
                    key(q,f,'co')
            elif '_brow' in ob.name:
                ob.location=(p.x,-.126,p.z+.012*raise_brow+.003*side*focus)
                ob.rotation_euler.y=side*(.19*raise_brow-.19*(1-raise_brow))
                key(ob,f,'location','rotation_euler')
            else:
                white='_eyeW' in ob.name
                ob.location=(p.x+(0 if white else .007*focus),p.y-.006,p.z)
                ob.scale=(r.x*1.22,r.y,r.z*max(.055,(1-blink)*(1.26+.34*raise_brow)))
                key(ob,f,'location','scale')
def insert(name,n):
    walk=name=='dash';baker=name=='home';boss=name=='guilt'
    sc=L.new_scene(name,n,10,(1080,1920))
    sc.eevee.use_raytracing=False
    sc.render.use_persistent_data=True
    L.world('#425471',strength=.34)
    dark=L.principled('wall','#71392b' if baker or boss else '#173350',rough=.36)
    brass=L.principled('brass','#ecad4a',metallic=.62,rough=.29)
    glow=L.principled('glow','#fff8d4',emit='#ffb566',estr=5)
    L.cube('floor',(0,0,-.08),(10,12,.16),dark)
    for i in range(-6,7):
        L.cube('panel',(i*.6,2,1.35),(.592,.22,3),dark,.012)
        for j in range(5):
            L.cube('trim',(i*.6,1.866,j*.56),(.58,.06,.023),brass)
            L.cube('lock',(i*.6,1.85,j*.56+.28),(.11,.025,.036),brass,.006)
        L.sphere('bulb',(i*.48,1.42,2.16+.08*cos(i)),.049,glow)
    for k in [-1,1]:
        L.cube('rail',(1.21*k,0,.035),(.044,10,.018),brass)
        for j in range(-2,4):
            L.cube('pillar',(k*1.45,j*.79,1.55),(.26,.23,3.1),dark,.025)
            L.cube('strip',(k*1.30,j*.79,1.55),(.04,.055,2.9),glow)
    if boss or baker:
        # Foreground cast and the light sources remain in the same coordinate system.
        wood=L.principled('shelf','#704128',rough=.44)
        bread=L.principled('bread','#eaaa52',rough=.82)
        L.cube('paneling',(0,1.31,1.72),(4,.04,2.65),wood)
        for level in range(4):
            z=1.08+level*.345
            L.cube('shelf',(0,1.15,z),(3,.32,.037),wood,.008)
            for i in range(-6,7):
                if baker:
                    L.sphere('loaf',(.222*i,1.11,z+.083),(.105,.115,.074),bread)
                    for k in (-1,0,1):
                        L.sphere('score',(.222*i+.043*k,1.058,z+.136),(.011,.034,.012),glow)
                else:
                    for k in range(3):
                        x=.22*i+.066*k
                        L.cube('ledger',(x,1.115,z+.155),(.064,.19,.272),dark if (i+k)%2 else wood,.006)
                        L.cube('foil',(x,1.016,z+.226),(.046,.01,.013),brass)
        for k in (-1,1):L.sphere('lamp',(.39*k,.88,1.94),(.074,.074,.11),glow)
    rig=L.build_person(name,'vance' if boss else 'leader',masked=not(boss or baker),apron=baker,cap=baker,glasses=boss,gloves=not(baker or boss),hair='#d3c6af' if boss else '#64442d')
    face=Face(rig)
    L.area('softbox',(.24,-3.4,2.32),(0,0,1.43),'#ffe7cd',230 if walk else 97,2.2)
    if baker:
        L.area('sun',(-.8,-.43,2.7),(0,0,1.39),'#ffbd67',75,1.2)
    L.area('key',(-1.4,-1.65,2.92),(0,0,1.62),'#ffe1b9',112,1.65)
    L.area('fill',(1.3,-1.35,1.61),(0,0,1.6),'#8fc7ff',48,1.3)
    L.area('rim',(.15,.75,2.46),(0,0,1.45),'#ffb154',119,1.12)
    cam=L.link(bpy.data.objects.new('portrait',bpy.data.cameras.new('lens')))
    sc.camera=cam;cam.data.lens=41 if walk else 58;cam.data.clip_start=.025
    cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=4 if walk else 2.8
    for f in range(n):
        u=f/(n-1);shift=ease((u-.17)*4);resolve=ease((u-.52)*3)
        glance=1-2*ease((u-.07)*11)+1.35*resolve
        blink=max(0,1-abs(f-round(.43*n))/2.5)
        face.pose(f,glance,.95*shift-(.62 if boss else .27)*resolve,(-.55 if boss else 1)*resolve-.25,blink)
        if walk:
            phase=u*4*pi
            L.walk_pose(rig,(0,1.32-u*2.98,.024),0,phase,stride=29,arm_swing=29,lean=7)
            rig['head'].rotation_euler.z=.34*sin(u*pi*2)
            # Each stance covers half a stride. Solve two-link legs in the sagittal plane.
            hip_height=.815+.026*sin(phase)**2
            rig['root'].location.z=hip_height-.93+.055
            rig['root'].location.x=.034*sin(phase)
            for side,offset in [('L',0),('R',.5)]:
                t=(2*u+offset)%1
                swing=max(0,2*t-1)
                dz=.155*sin(pi*swing)**2
                dy=.745*(2*t-.5)-1.49*ease(swing)
                drop=hip_height-dz
                knee=2*math.acos(min(1,math.hypot(dy,drop)/.88))
                hip=math.atan2(dy,drop)-knee/2
                rig['hip'+side].rotation_euler.x=hip
                rig['knee'+side].rotation_euler.x=knee
                for shoe in rig['knee'+side].children:
                    if '_shoe' in shoe.name or '_sole' in shoe.name:
                        base=-.065
                        height=.005 if '_shoe' in shoe.name else -.033
                        angle=hip+knee
                        shoe.location=(0,base*cos(angle)+height*sin(angle),-.44-base*sin(angle)+height*cos(angle))
                        shoe.rotation_euler.x=-hip-knee
                        key(shoe,f,'location','rotation_euler')
            eye=(.8-.97*u,-2.09-u*2.98,.76+.47*u);aim=(0,1.32-u*2.98,1.02)
        else:
            look=(12-19*shift+6*resolve) if not boss else 16-21*shift
            L.set_pose(rig,lean=2+4*shift-5*resolve,twist=7-14*shift,side_lean=1.6*sin(2*pi*u),head=(look,14*glance,4-8*shift),bob=.012*sin(2*pi*u),armL=(8+17*shift,12,17+32*shift),armR=(9+18*shift,10+26*resolve,15+45*resolve))
            eye=(.12-.24*u,-1.41+.18*u,1.73+.04*sin(pi*u));aim=(0,-.08,1.66)
        L.key_character(rig,f)
        cam.location=eye;direction=Vector(aim)-cam.location
        cam.rotation_euler=direction.to_track_quat('-Z','Y').to_euler()
        cam.data.dof.focus_distance=direction.length-(.07 if walk else .12)
        key(cam,f,'location','rotation_euler');key(cam.data.dof,f,'focus_distance')
    return sc
scenes=[insert(s,n) for s,n in [('dash',54),('clue',42),('guilt',39),('home',42)]]
for s in scenes:s.frame_set(0)
bpy.context.window.scene=scenes[0]
bpy.ops.wm.save_as_mainfile(filepath=str(out/'performance.blend'),compress=True)
for sc in scenes:
    bpy.context.window.scene=sc
    if os.getenv('INSERT_ONLY') and sc.name not in os.environ['INSERT_ONLY'].split(','):continue
    proof=os.getenv('PROOF')
    folder=out/('proof' if proof else 'frames');folder.mkdir(exist_ok=True)
    if proof:sc.render.resolution_percentage=33
    for f in ([1,sc.frame_end//2,sc.frame_end-1] if proof else range(sc.frame_end+1)):
        sc.frame_set(f);sc.render.filepath=str(folder/f'{sc.name}-{f:03}.png')
        bpy.ops.render.render(write_still=True)
