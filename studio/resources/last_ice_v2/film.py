import bpy as b,bmesh,math,random,sys,os,json
from math import sin,cos,pi,sqrt
from mathutils import Vector as V
from pathlib import Path
os.chdir(Path(__file__).parent)
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene
sc.render.engine='BLENDER_WORKBENCH'
sh=sc.display.shading
sh.light='STUDIO';sh.studio_light='paint.sl';sh.color_type='OBJECT';sh.show_object_outline=True;sh.object_outline_color=(.035,.018,.045)
sh.show_cavity=True;sh.cavity_type='WORLD';sh.curvature_ridge_factor=1.4
sc.display.matcap_ssao_distance=.28
sc.display.render_aa='5'
sc.view_settings.view_transform='Standard'
sc.render.resolution_x=1080;sc.render.resolution_y=1920;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG';sc.render.image_settings.compression=10
sc.world=b.data.worlds.new('Day');sc.world.color=(.13,.53,.96)
cam=b.data.objects.new('Lens',b.data.cameras.new('Lens'));sc.collection.objects.link(cam);sc.camera=cam
cam.data.sensor_fit='HORIZONTAL';cam.data.lens=55
rng=random.Random(12)
ink='241832';milk='fff5d8';white='fffdf6';red='e33b34';gold='ffb321';lemon='ffdb35';cyan='44ceea';teal='087880';sea='249ecd';blue='254783';wood='a74c2c';tan='e28c43';pink='fc7d76';green='5fa038'
def rgb(c):return tuple((int(c[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
def obj(mesh,col,p,d=(1,1,1),parent=None):
 o=b.data.objects.new('prop',mesh);sc.collection.objects.link(o);o.parent=parent;o.location=p;o.scale=d;o.color=rgb(col);return o
def root(p=(0,0,0),parent=None):return obj(None,ink,p,parent=parent)
models={}
def shape(key,col,p,d,parent=None):
 if key not in models:
  m=b.data.meshes.new(key);bm=bmesh.new()
  if key=='ball':bmesh.ops.create_uvsphere(bm,u_segments=24,v_segments=14,radius=1)
  if key=='box':bmesh.ops.create_cube(bm,size=1)
  if key=='tube':bmesh.ops.create_cone(bm,cap_ends=True,segments=28,radius1=1,radius2=1,depth=1)
  if key=='roof':bmesh.ops.create_cone(bm,cap_ends=True,segments=16,radius1=1,radius2=0,depth=1)
  bm.to_mesh(m);bm.free();models[key]=m
  if key=='ball':
   for f in m.polygons:f.use_smooth=True
 return obj(models[key],col,p,d,parent)
def ball(*a):return shape('ball',*a)
def box(c,p,d,g=None,r=0):
 o=shape('box',c,p,d,g)
 if r:
  o.data=o.data.copy()
  for v in o.data.vertices:v.co=V(tuple(x*y for x,y in zip(v.co,d)))
  o.scale=(1,1,1);m=o.modifiers.new('rounded','BEVEL');m.width=r;m.segments=3
 return o
def tube(c,p,r,h,g=None):return shape('tube',c,p,(r,r,h),g)
def link(o,a,z,r):
 a=V(a);z=V(z);o.location=(a+z)*.5;o.scale=(r,r,max(.001,(z-a).length));o.rotation_euler=(z-a).to_track_quat('Z','Y').to_euler()
def rod(c,a,z,r,g=None):
 o=tube(c,a,r,1,g);link(o,a,z,r);return o
def disk(c,p,r,h,g=None):
 o=tube(c,p,r,h,g);o.rotation_euler.x=pi/2;return o
def text(s,p,size,c,g=None):
 d=b.data.curves.new('type','FONT');d.body=s;d.align_x='CENTER';d.align_y='CENTER';d.size=size;d.extrude=.008;d.bevel_depth=.005
 o=obj(d,c,p,parent=g);o.rotation_euler.x=pi/2;return o
def smooth(x):
 x=max(0,min(1,x));return x*x*(3-2*x)
def q(t,a,z):return smooth((t-a)/(z-a))
def lerp(a,z,k):return V(a).lerp(V(z),k)
def keys(t,ls):
 for (a,p),(z,r) in zip(ls,ls[1:]):
  if t<z:return lerp(p,r,q(t,a,z))
 return V(ls[-1][1])
# Harbor panorama
box(sea,(0,13,-.28),(160,80,.45))
for i in range(140):
 x,y=rng.uniform(-22,23),rng.uniform(3,28)
 box(rng.choice(['59d6ed','a1eced','16759e']),(x,y,-.035),(rng.uniform(.2,2),.1,.018))
for i in range(-7,8):
 ball(rng.choice(['568e99','5f9c97','70a7a8']),(i*4,27,0),(6,4,rng.uniform(3,7)))
 for j in range(3):ball('fff5de',(i*4+j,23,10+3*sin(i*17)+.5*(j%2)),(1.7,1,.7+.45*(j%2)))
for i in range(-8,9):
 x=i*2.35;y=16+sin(i);h=rng.uniform(1.5,3.8)
 box(rng.choice([milk,'e7ae74','ff8761','ffd85e']),(x,y,h/2),(2.2,2,h))
 box(red,(x,y,h),(2.36,2.22,.26))
 for j in [-.62,0,.62]:box(blue,(x+j,y-1.02,h-.6),(.35,.06,.7))
for side in [-1,1]:
 x=side*8
 for j in range(4):tube([white,red][j%2],(x,12,j*1.25+.625),.92-j*.07,1.25)
 tube(ink,(x,12,5),1,.2);tube(gold,(x,12,5.55),.65,.92);shape('roof',red,(x,12,6.3),(1,1,.8))
boat=root()
for z,d,c in [(.45,(6,2,.85),blue),(.9,(6.2,2.05,.24),red),(1.52,(4.7,1.8,1.1),milk),(2.1,(5,2,.18),gold),(2.52,(2.5,1.45,.75),white),(2.95,(2.8,1.6,.16),blue)]:
 box(c,(0,0,z),d,boat,.07)
for j in range(-3,4):disk(teal,(j*.62,-.92,1.57),.21,.08,boat)
for j in [-1,1]:
 tube(red,(j*.8,0,3.39),.27,.8,boat);tube(ink,(j*.8,0,3.8),.31,.15,boat)
smoke=[ball(milk,(0,0,0),(.35,)*3,boat) for _ in range(7)]
# Boardwalk, awning, stalls
for j in range(15):box([tan,'bc6436','da8141'][j%3],(0,2.8-j*.48,-.04),(16,.465,.16))
for x in range(-7,8,2):tube(wood,(x,2.6,.69),.105,1.35)
rod(wood,(-8,2.6,1.26),(8,2.6,1.26),.075)
for s in [-1,1]:
 for j in range(3):
  x=s*(3.55+j*1.8);y=1.35
  box([teal,red,blue][j],(x,y,.65),(1.68,1,1.24))
  for i in range(7):box([milk,[red,teal,gold][j]][i%2],(x-.75+i*.25,y,2.9),(.25,1.72,.18)).rotation_euler.x=.36
  for u in [-.74,.74]:tube(wood,(x+u,y,1.98),.046,1.72)
  for k in range(13):ball(rng.choice([gold,lemon,red,green]),(x+rng.uniform(-.7,.7),y+rng.uniform(-.4,.4),1.35+rng.random()*.14),(.15,)*3)
 for j in range(2):tube(wood,(s*3.04,.8-j*1.85,2.84),.094,5.68)
canopy_start=set(sc.objects)
for i in range(19):
 x=(i-9)*.355;c=[red,milk][i%2]
 box(c,(x,0,5.78),(.355,3.3,.14)).rotation_euler.x=.16
 box(c,(x,-1.62,5.32),(.355,.1,.4));disk(c,(x,-1.62,5.13),.177,.1)
canopy=list(set(sc.objects)-canopy_start)
for j in range(24):
 x=(j-12)*.64;z=5.3-.95*cos(x*.61)
 rod(ink,(x,1.85,z),(x+.64,1.85,5.3-.95*cos((x+.64)*.61)),.019)
 shape('roof',[gold,red,teal,milk][j%4],(x,1.85,z-.25),(.235,.038,.53)).rotation_euler.y=pi
# counter
box(teal,(0,-.75,1),(5.95,1.65,2))
for i in range(19):box(['0d7880','117075'][i%2],((i-9)*.31,-1.59,1),(.295,.08,1.91))
for z in [.25,1.72]:box(gold,(0,-1.65,z),(6,.09,.065))
text('LEMONADE',(0,-1.68,1.02),.64,milk)
for s in [-1,1]:
 disk(gold,(s*2.35,-1.69,1),.39,.08);disk(lemon,(s*2.35,-1.75,1),.31,.07)
 for j in range(6):rod(milk,(s*2.35,-1.8,1),(s*2.35+.31*cos(j*pi/3),-1.8,1+.31*sin(j*pi/3)),.017)
for i in range(5):box(['e19751','ecaa61'][i%2],(0,-.1-i*.353,2.04),(6.3,.35,.15),None,.024)
for s in [-1,1]:
 for i in range(6):ball(lemon,(s*(2.68+.138*cos(i*2)), -.011+.134*sin(i*2),2.27+.25*(i==5)),(.18,.15,.15))
# bell and clock
bell=root((2.45,-1.72,5.08))
tube(gold,(0,0,-.35),.25,.5,bell);ball(gold,(0,0,-.13),(.25,.25,.21),bell);tube(gold,(0,0,-.6),.34,.09,bell);ball(wood,(0,0,-.72),(.11,)*3,bell)
clock=(0,1.03,4.76)
disk(wood,clock,.59,.18);disk(milk,(0,.92,4.76),.53,.08)
for i in range(12):ball(ink,(.435*sin(i*pi/6),.86,4.76+.435*cos(i*pi/6)),(.029,.024,.029))
hour=rod(ink,(0,.81,4.76),(0,.81,5),.033);minute=rod(red,(0,.8,4.76),(0,.8,5.12),.019)
# CAST
class Seller:
 def __init__(self,s):
  self.s=s;self.x=1.21*s;c=teal if s<0 else red
  self.body=g=root();self.head=h=root((0,-.12,.83),g)
  ball(c,(0,0,-.03),(.435,.315,.69),g)
  box(milk,(0,-.293,-.17),(.53,.09,.64),g,.04)
  disk(gold,(0,-.36,-.11),.135,.03,g)
  ball(white,(0,0,0),(.68,.581,.668),h)
  if s<0:
   for j in [-1,1]:
    ball(wood,(j*.581,.115,-.13),(.244,.39,.43),h)
    ball(ink,(j*.46,.23,-.47),(.19,.18,.32),h)
   ball('71332c',(0,.04,.37),(.72,.6,.4),h)
   for i in range(5):ball('743328',((i-2)*.237,-.386,.395+.095*sin(i)),(.235,.18,.199),h)
   disk(lemon,(.52,-.539,.44),.165,.07,h)
   for i in range(6):ball(milk,(.52+.137*cos(i*pi/3),-.574,.44+.137*sin(i*pi/3)),(.074,.037,.074),h)
   ball(red,(0,.02,.64),(.42,.39,.21),h)
  else:
   ball(blue,(0,.03,.49),(.731,.67,.32),h)
   ball(red,(0,-.405,.407),(.72,.47,.086),h)
   disk(milk,(0,-.615,.601),.135,.042,h);text('L',(0,-.649,.602),.185,red,h)
  self.eyes=[];self.arms=[]
  for j in [-1,1]:
   e=root((j*.215,-.557,.012),h)
   ball(ink,(0,0,0),(.075,.046,.134),e)
   ball(white,(.016,-.044,.05),(.023,.01,.031),e)
   brow=box(ink,(j*.211,-.54,.214),(.227,.042,.046),h,.013)
   self.eyes.append((e,brow))
   ball(pink,(j*.38,-.461,-.146),(.096,.031,.049),h)
   a=tube(ink,(0,0,0),.065,1);d=tube(ink,(0,0,0),.06,1);hand=root()
   ball(ink,(0,0,0),(.128,.104,.112),hand);ball(ink,(-j*.088,-.038,.045),(.074,.079,.072),hand)
   self.arms.append((a,d,hand,ball(ink,(0,0,0),(.067,)*3)))
  self.mouth=m=root((0,-.553,-.189),h)
  ball(ink,(0,0,0),(.203,.047,.134),m)
  ball('f55c5e',(0,-.04,-.056),(.116,.02,.052),m)
  ball(white,(0,-.041,.051),(.166,.016,.052),m)
 def pose(self,t,bounce,tilt,turn,mood,hands,look):
  s=self.s;g=self.body;g.location=(self.x,.38,3.054+bounce);g.rotation_euler.y=tilt
  self.head.rotation_euler=(.09+.06*sin(5*t),-.45*tilt+.067*sin(4*t),turn)
  for j,(e,br) in zip([-1,1],self.eyes):
   e.location.x=.212*j+look*.047;e.location.z=-.031+.023*sin(3*t+s)
   e.scale.z=.11 if (t+.5*s)%2.34<.115 or mood=='laugh' else (1.24 if mood=='shock' else .93)
   br.rotation_euler.y=j*dict(shock=.19,laugh=-.24,smirk=-.33,sad=.43,happy=-.09)[mood]
   br.location.z=.244 if mood in ('shock','laugh') else .172+.023*sin(6*t+j)
  self.mouth.scale=dict(shock=(.51,1,.98),laugh=(1.18,1,1.14+.24*sin(24*t)),smirk=(.76,1,.29),sad=(.46,1,.35),happy=(.95,1,.71))[mood]
  self.mouth.location.x=.059 if mood=='smirk' else 0
  for j,(a,d,hand,joint),end in zip([-1,1],self.arms,hands):
   start=V((self.x+j*.355+tilt*.19,.195,g.location.z+.17));end=V(end)
   axis=(end-start).normalized();bend=V((j*.8,-.48,-.88));bend=(bend-axis*bend.dot(axis)).normalized()
   elbow=(start+end)*.5+bend*min(.49,sqrt(max(.012,.965**2-((end-start).length/2)**2)))
   link(a,start,elbow,.067);link(d,elbow,end,.062);joint.location=elbow;hand.location=end
girl=Seller(-1);boy=Seller(1)
def icecube(g):
 box('6fd6fc',(0,0,.32),(1.015,.82,.64),g,.092)
 box('bcf4ff',(0,0,.623),(.938,.738,.054),g,.026)
 for x,y,z,w in [(-.31,-.414,.44,.132),(-.19,-.414,.47,.069),(.31,-.414,.24,.067)]:
  rod(white,(x,y,z),(x+w,y,z+w),.021,g)
 for j in [-1,1]:
  rod('d5f9ff',(.12*j,-.412,.582),(.08*j,-.412,.461),.007,g)
  rod('d5f9ff',(.08*j,-.412,.461),(.18*j,-.412,.354),.008,g)
  rod('d5f9ff',(.18*j,-.412,.354),(.15*j,-.412,.302),.006,g)
 for x,z in [(.14,.49),(.22,.43),(-.33,.19)]:ball('c6ffff',(x,-.407,z),(.036,.018,.036),g)
blocks=[]
for s in [-1,1]:
 g=root();icecube(g);blocks.append(g)
 x=s*1.21
 box('3c5460',(x,-.758,2.139),(1.51,1.18,.055),None,.025)
 for j in [-1,1]:
  box('668294',(x+j*.738,-.758,2.203),(.042,1.18,.14))
  box('89a1aa',(x,-.758+j*.568,2.203),(1.51,.043,.14))
# Scarf folds rotate up on two sides and curve over the top
base=root();box(red,(0,0,.021),(1.17,.991,.04),base)
sides=[]
for s in [-1,1]:
 hinge=root((s*.55,0,.025),base)
 box(red,(s*.352,0,0),(.71,.982,.044),hinge)
 cap=root((s*.701,0,0),hinge)
 box(red,(s*.306,0,0),(.614,.982,.053),cap)
 for k in [.41,.49,.59]:box(milk if k!=.49 else gold,(s*k,0,0),(.034,.997,.062),cap)
 for k in range(9):rod(red,(s*.61,(k-4)*.106,0),(s*.678,(k-4)*.106,0),.021,cap)
 sides.append((hinge,cap))
front=root((0,-.504,.022),base)
box(red,(0,-.349,0),(1.151,.703,.051),front)
for i in [-.455,-.38,.38,.455]:box(gold,(i,-.348,-.03),(.035,.696,.012),front)
for i in [-.58,-.52,-.11]:box(milk,(0,i,-.042),(1.15,.027,.012),front)
for i in range(12):rod(red,((i-5.5)*.092,-.68,0),((i-5.5)*.092,-.77,0),.025,front)
coin=root()
disk(gold,(0,0,0),.219,.085,coin)
for s in [-1,1]:
 disk(lemon,(0,s*.051,0),.178,.027,coin);text('1',(0,s*.074,0),.27,wood,coin)
water=box(cyan,(1.21,-.76,2.193),(1.39,1.05,.001),None,.0003)
hole=disk(ink,(.599,-1.354,2.177),.053,.01)
puddle=ball('4cc7ea',(-1.2,-1.508,2.119),(.01,.01,.002))
trail=ball(cyan,(0,-1.465,2.123),(.5,.035,.011))
drop=ball('8debff',(0,-1.465,2.143),(.088,.061,.051))
glasses=[]
for i in range(2):
 g=root();glasses.append(g)
 tube('9ce6ed',(0,0,.046),.233,.092,g);tube('ffc920',(0,0,.334),.207,.548,g);tube('b8f6ff',(0,0,.618),.231,.044,g)
 rod(red,(.06,.08,.55),(.144,.08,.97),.024,g);disk(lemon,(-.158,-.16,.606),.134,.042,g)
 for k in range(4):rod(milk,(-.158,-.19,.606),(-.158+.12*cos(k*pi/2),-.19,.606+.12*sin(k*pi/2)),.011,g)
 rod(milk,(.115,-.178,.16),(.115,-.178,.5),.015,g)
chips=[root() for _ in range(2)]
for g in chips:icecube(g);g.scale=(.33,)*3
# Fibre cross section on a separate miniature stage
macro_bg=box('223159',(30,2,3),(18,.5,20))
for k in range(8):
 a=V((26,0,k*.48+1.35))
 for i in range(1,33):
  z=V((26+i*.25,.17*sin(i*.77+k),k*.48+1.35+.122*sin(i*.74+k*2)))
  rod([red,pink,'ff9257'][k%3],a,z,.086);a=z
bubbles=[ball('a4f1ff',(30+(i%5-2)*.77,-.35,1.58+(i//5)*.48),(.115,)*3) for i in range(30)]
arrows=[]
for i in range(4):
 g=root();arrows.append(g);tube(gold,(0,0,.26),.04,.49,g);shape('roof',gold,(0,0,-.052),(.131,.131,.242),g).rotation_euler.x=pi
text('AIR',(30,-.8,3.38),.55,white)
gulls=[]
for k in range(5):
 g=root()
 for j in [-1,1]:
  rod(white,(0,0,0),(.23*j,0,.18),.046,g)
  rod(white,(.23*j,0,.18),(.53*j,0,.22),.031,g)
 gulls.append(g)
for j in range(7):
 x=-2.68+j*.89
 ball('874225',(x,-.94,2.115),(.33,.33,.005)) if j in (0,6) else None
# Direction. Each view specifies focus point, width, horizontal orbit, elevation.
shots=[
(0,(-1.21,-.75,2.59,2.83,-.64,.64),(-1.21,-.75,2.59,2.36,-.25,.39)),
(1.16,(-1.21,-.46,3.0,3.49,.31,.28),(-1.21,-.52,3.06,2.79,.13,.17)),
(2.29,(18.83,0,2.24,3.37,-.48,.097),(17.07,0,2.94,2.46,-.09,.025)),
(4.48,(1,0,3.44,2.69,-.34,.17),(.37,-.6,3.72,1.86,-.12,.11)),
(6.28,(.2,-.6,3.45,2.35,.24,.3),(0,-1.05,2.31,1.72,.09,.58)),
(7.64,(0,-.68,2.62,4.63,.04,1.31),(0,-.68,2.62,4.38,-.05,1.43)),
(9.6,(0,-.6,3.14,5.29,.31,.21),(0,-.3,3.25,6.43,.03,.16)),
(11.97,(-4.1,8,1.93,7.65,-.28,.1),(-2.08,8,1.96,6.38,-.035,.17)),
(14.18,(0,.9,4.73,1.68,.1,.03),(0,.9,4.72,1.32,-.04,.03)),
(15.04,(1.21,-.75,2.4,2.59,.57,.59),(1.21,-.75,2.3,1.97,.24,.46)),
(16.82,(1.25,.01,3.86,2.17,-.17,.07),(.89,-.04,3.65,2.26,-.36,.11)),
(17.77,(-.7,-1.37,2.28,2.55,.43,.82),(-1.17,-1.38,2.24,1.71,.04,.71)),
(19.63,(.62,-.5,2.9,3.34,-.28,.29),(.03,-1.01,2.29,1.72,-.12,.48)),
(21.13,(-1.21,-1.42,2.22,1.77,-.35,.72),(.51,-1.36,2.21,1.42,-.03,.51)),
(23.23,(.58,-1.37,2.19,.93,.22,.38),(.61,-1.37,2.18,.72,-.18,.46)),
(24.6,(.6,-1.37,2.25,1.78,.11,.95),(-.43,-1.45,2.19,3.45,-.12,1.1)),
(27.21,(-1.2,-.9,2.56,2.3,.41,.32),(-1.26,-1.28,2.64,.82,.03,.09)),
(28.34,(30,0,3.5,4.21,-.09,.1),(30,0,3.19,3.13,.08,.04)),
(31.49,(2.45,-1.72,4.63,1.63,.15,-.06),(2.45,-1.72,4.45,2.17,-.12,.01)),
(32.97,(1.14,0,3.38,2.43,-.18,.12),(1.12,0,3.35,2.05,-.28,.09)),
(34.29,(-.79,-.94,2.59,3.16,-.21,.52),(-.58,-.93,2.62,2.81,.17,.55)),
(36.13,(.31,-.77,2.85,3.06,.31,.42),(-.51,-.94,2.84,3.08,.05,.41)),
(38.19,(0,-.6,2.95,3.7,-.13,.23),(0,0,3.28,4.76,.12,.08))]
def pose(t):
 for j,g in enumerate(gulls):
  g.location=(-3.86+(t-13)*1.9+j*.86,10+j*.66,4.88+.51*sin(t*3+j))
  g.scale.z=cos(8*t+j)
 sc.world.color=lerp((.13,.53,.96),(.99,.44,.156),q(t,24,33))
 idx=max(i for i,(st,_,_) in enumerate(shots) if t>=st)
 for o in canopy:o.hide_render=idx==5
 macro_bg.hide_render=idx!=17;sea_insert.hide_render=idx!=7
 cam.data.clip_start=6.57+1.26*(1-q(t,11.97,13.04)) if idx==7 else .03
 st,p1,p2=shots[idx];end=shots[idx+1][0] if idx+1<len(shots) else 41.15
 u=(t-st)/(end-st);v=.11*u+.89*smooth(u)
 if idx in [1,3,5,7,10,12,13,15,16,19,22]:v=.17*u+.83*smooth(u/.68)
 if idx in [0,8,11,17,18]:v=.13*u+.87*smooth((u-.19)/.68)
 x,y,z,w,a,e=[f+(g-f)*v for f,g in zip(p1,p2)]
 if idx==2:
  x=18.83-.9*q(t,2.28,2.77)-.88*q(t,2.72,3.2)
  z=2.16+.77*q(t,3.18,4.3);w=3.55-1.51*q(t,3.18,4.3)
 if idx==5:
  # Travel from one hand-held block to its twin before revealing the pair.
  x=-.86+1.67*q(t,7.64,8.69)-.81*q(t,8.69,9.58)
  w=3.14+.08*q(t,7.64,8.78)+1.32*q(t,8.8,9.6)
  a=-.24+.54*q(t,7.64,9.6);e=1.24+.27*q(t,7.72,9.51)
 if idx==17:
  # Move into the air trapped between strands. The arrows stop at different depths.
  x=29.55+.84*q(t,28.34,29.82)-.39*q(t,29.82,31.42)
  z=3.93-.82*q(t,28.4,30.69)
  a=-.32+.65*q(t,28.36,31.21)
  w=4.1-1.78*q(t,28.63,30.45)+.61*q(t,30.45,31.49)
 if idx==19:
  x=1.48-.36*q(t,33,33.8);z=3.13+.43*q(t,33,33.88)
  a=.16-.48*q(t,33.1,34.29)
 if idx==22:
  # Let the glasses fill the frame at impact, then reveal the closing smiles.
  w=3.59+.96*q(t,38.19,39.2)-1.49*q(t,39.32,40.25)+1.73*q(t,40.35,41.155)
  x=-.47+.89*q(t,38.19,39.29)-.42*q(t,39.32,40.18)
  z=2.72+.86*q(t,38.64,40.07)-.28*q(t,40.33,41.14)
  a=-.22+.53*q(t,38.19,40.25)-.28*q(t,40.28,41.15)
 if idx==7:
  x=-16+t;z=2.57;w=7.22-1.08*v;e=.39-.081*v
 if idx==4:z+=.476*arc(t,6.17,7.13)
 if idx==10:z+=.13*arc(t,16.85,17.7)
 aim=V((x,y,z));cam.location=aim+V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))*w*55/36
 cam.rotation_euler=(aim-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.rotation_euler.rotate_axis('Z',.025*sin(t*2) if idx!=15 else -.13)
 boat.location=(-16+1.0*t if t<14.2 else -2+(t-14)*.23,8,.08*sin(t*4))
 for j,o in enumerate(smoke):
  k=(j/7+t*.49)%1;o.location=(.81-2.65*k,0,4.07+k*1.8);o.scale=(.38*sin(pi*k),)*3
 tm=4.32+.68*q(t,10,14.2)+q(t,15,31.53)
 for o,r,h,depth in [(hour,.26,tm*pi/6,.81),(minute,.38,tm*2*pi,.793)]:link(o,(0,depth,4.76),(r*sin(h),depth,4.76+r*cos(h)),.027)
 bell.rotation_euler.y=.8*sin((t-31.47)*12)*q(t,31.46,31.6)*(1-q(t,32.5,33.7))
 for i,o in enumerate(bubbles):
  o.scale=(.117+.024*sin(5*t+i),)*3
  o.location.x=30+(i%5-2)*.77+.133*sin(6*t+i)
  o.location.z=1.58+(i//5)*.48+.086*cos(5*t+i*2)
 for i,o in enumerate(arrows):o.location=(28.8+i*.8,-.61,4.87-.83*q(t,28.38+i*.13,29.14+i*.15)-.145*q(t,29.5,31.4)+.058*sin(9*t+i))
 # Reset to show both starting blocks, then replay from above.
 fold=t if t<7.64 else (t-9.72 if t<34.29 else 2.06-3.32*(t-34.29))
 lift=.39*(1-q(t,8.33,9.58)) if 7.64<=t<10 else 0
 spacing=.52*(1-q(t,7.74,9.3)) if idx==5 else 0
 def raise_block(i):
  if idx!=5:return lift
  return .67*(1-q(t,8.12+.28*i,9.18+.3*i))+.16*arc(t,7.68+.2*i,8.34+.18*i)
 base.location=(-1.21,-.759,2.17)
 grip=[]
 for i,(hinge,cap) in enumerate(sides):
  s=i*2-1;angle=q(fold,-.19+i*.47,.76+i*.48)*pi/2
  hinge.rotation_euler.y=-s*angle;hinge.location.z=.027+.061*i*q(fold,.8,1.55);cap.rotation_euler.y=-s*q(fold,.53+i*.45,1.25+i*.4)*pi/2
  ag=angle-s*cap.rotation_euler.y
  grip.append((-1.21+s*(.55+.7*cos(angle)+.53*cos(ag)),-.98,2.22+hinge.location.z+.70*sin(angle)+.53*sin(ag)))
 front.rotation_euler.x=-pi/2*q(fold,1.08,1.73)
 melt=1-q(t,12.2,22.8)
 for i,o in enumerate(blocks):
  size=(1-.36*q(t,14,33)) if not i else melt
  o.location=((i*2-1)*(1.21-spacing),-.76,2.216+raise_block(i));o.scale=(max(.004,size),)*3
 water.scale.z=.104*(1-melt)*(1-.68*q(t,23.2,32))+.001
 water.location.z=2.17+water.scale.z/2
 leak=q(t,15.94,17.76);trail.location.y=-1.48;trail.location.x=.59-.90*leak;trail.scale.x=.01+.94*leak;trail.scale.y=.062*leak;trail.scale.z=.023*leak
 puddle.scale=(.517*leak,.143*leak,.014*leak)
 prog=((t-23.16)*.7)%1 if t<23.23 else (.32*q(t,23.36,24.6) if t<24.6 else .32+.68*q(t,24.6,26.72))
 drop.location=(.596-1.77*prog**2,-1.374-.094*smooth(prog*4),2.17-.043*smooth(prog*4)+.017*sin(prog*pi))
 drop.scale=V((.081,.056,.062))*leak
 # Token toss, abortive reach and payment
 coin.location=keys(t,[(4.47,(1,-.45,2.47)),(5.46,(.55,-.58,3.39)),(5.68,(.46,-.64,3.48)),(6.73,(.05,-.95,3.35)),(7.16,(0,-1.04,2.19)),(7.25,(0,-1.04,2.33)),(7.44,(0,-1.04,2.19)),(36.35,(0,-1.04,2.19)),(36.74,(0,-.924,3.31)),(37.55,(-.808,-1.107,3.23)),(37.99,(-1.23,-1.52,2.255))])
 if 5.68<t<7.16:coin.location.z=3.48+(t-5.68)*(3.12-2.697*(t-5.68))

 coin.rotation_euler.x=pi*3.5*q(t,5.68,7.15)-pi/2*q(t,36.33,36.75)+pi*.5*q(t,37.59,37.99)
 coin.scale=(q(t,4.42,4.64),)*3
 # drinks
 for i,g in enumerate(glasses):
  dest=1.03 if i else -.57
  g.location=keys(t,[(32.97,(1.79,-.5,2.12)),(33.44,(1.49,-.58,2.98)),(34.29,(1.49,-.58,2.98))]) if i and t<34.29 else keys(t,[(34.29,(-.322+.624*i,-1.483,2.12)),(38.26,(-.322+.624*i,-1.483,2.12)),(38.61,(-.322+.624*i,-1.483,2.411)),(39.33,(dest,-.66,2.46)),(40.07,(dest,-.62,2.97)),(41.1,(dest,-.63,3.04+.04*sin(t*6)))])
  if t>39.48:
   cheers=q(t,39.54,40.3)*(1-q(t,40.34,40.97))
   g.location.x+=(.224*(2*i-1)-dest)*cheers
   g.location.z+=.18*cheers
  g.scale=(float(t>=(32.97 if i else 34.29)),)*3
  k=q(t,35.03+.315*i,35.51+.315*i)
  chips[i].location=lerp((-1.24,-.8,2.59),g.location+V((0,0,.589)),k)+V((0,0,2.85*k*(1-k)))
  chips[i].scale=(.256*q(t,34.98+.315*i,35.05+.315*i),)*3
  chips[i].rotation_euler.y=.39*sin(k*8)
 la=(-2.14,-.65,2.24);ra=(-.35,-.44,2.24);lb=(.36,-.43,2.25);rb=(2.08,-.62,2.26)
 if t<2.3 or 9.6<=t<11.97 or 34.29<=t<35.1:
  la,ra=grip
 if 7.64<=t<9.6:
  la,ra,lb,rb=[(x+spacing*(1 if j<2 else -1),-.76,2.53+raise_block(j//2)) for j,x in enumerate((-1.77,-.65,.65,1.77))]
 if 2.28<t<4.47:
  lb=(.74,-.41,3.13+.084*sin(15*t));rb=(1.71,-.37,3.46+.11*sin(15*t))
 if 4.47<=t<7.64:lb=keys(t,[(4.47,(1,-.45,2.4)),(5.46,(.54,-.59,3.18)),(5.68,(.46,-.64,3.27)),(5.91,(.4,-.69,3.67)),(6.53,lb)])
 if 18<t<23.5:lb=keys(t,[(18,lb),(19.64,(.98,-.52,3.32)),(20.8,(.065,-1,2.37)),(21.25,(.065,-1,2.37)),(22,lb)])
 if 23.23<=t<27.21:
  lb=(.25,-.18,3.19+.07*sin(t*5))
 if 32.97<=t<34.29:
  glasses[1].location+=V((.113,0,.085))*arc(t,33.28,34.14)
  rb=glasses[1].location+V((.215,0,.32))

 if 36.13<=t<38.19:
  lb=coin.location+V((.17,0,.087)) if t<37.59 else lerp((-.44,-1.24,3.177),lb,q(t,37.59,38.18))
  ra=coin.location+V((-.19,.02,.04)) if t>37.46 else lerp(ra,(-.80,-1.22,3.13),q(t,36.8,37.46))
 if t>=38.19:
  la=glasses[0].location+V((-.23,0,.31));ra=glasses[1].location+V((-.21,0,.34)) if t<39.36 else lerp((.82,-.66,2.5),(-.56,-.5,2.4),q(t,39.36,39.91))
  lb=lerp(lb,glasses[1].location+V((.222,0,.3)),q(t,38.84,39.37))
 direction(t,idx,la,ra,lb,rb)
 animate_scenery(t,idx,aim)
 return idx
exec(Path("harbour.py").read_text())
exec(Path("action.py").read_text())
exec(Path('look.py').read_text())
args=sys.argv[sys.argv.index('--')+1:]
if args[0]=='pick':frames=list(map(int,args[1:]))
elif args[0]=='test':frames=[round(30*(a+.63*((shots[i+1][0] if i+1<len(shots) else 41.1)-a))) for i,(a,_,_) in enumerate(shots)]
elif args[0]=='polish':frames=[f for a,z in [(230,288),(851,945),(990,1029),(1146,1235)] for f in range(a,z)]
else:frames=range(*map(int,args))
for f in frames:
 dst=Path('preview' if args[0] in ('test','pick') else 'frames')/('%04d.png'%f)
 if dst.exists() and args[0]!='test' and not os.environ.get("UPDATE"):continue
 pose(f/30);sc.render.filepath=str(dst.absolute());b.ops.render.render(write_still=True)
