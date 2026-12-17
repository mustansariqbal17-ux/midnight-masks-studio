# Timeline and constraint helpers. Distances use scene units.
def arc(t,begin,end):
 return sin(pi*max(0,min(1,(t-begin)/(end-begin))))**2
def animate_scenery(t,idx,aim_location):
 sunset=q(t,15,34)
 key.energy=3.25-.59*sunset;key.color=lerp((1,.88,.74),(1,.505,.228),sunset)
 rim.energy=210+270*sunset
 sky.color_ramp.elements[0].color=tuple(lerp((.009,.035,.33),(.107,.061,.313),sunset))+(1,)
 sky.color_ramp.elements[1].color=tuple(lerp((.29,.61,1.05),(1.46,.466,.129),sunset))+(1,)
 flag.rotation_euler.y=.15*sin(9*t)
 for i,o in enumerate(foam):
  u=(i/38+t*.34)%1;o.location=(3.17-7.6*u,-1.07-.08*sin(i*14)-u*.59,.08-.08*sin(t*4)+.055*sin(t*14+i*1.4));o.scale=(.183+.16*u,.05+.08*u,.046+.074*cos(i*41)**2)
 cam.data.dof.use_dof=idx not in (2,5,7,17)
 cam.data.dof.focus_distance=(cam.location-aim_location).length
 cam.data.dof.aperture_fstop=1.45 if idx in (0,1,3,4,9,10,11,12,13,14,16,18,19,20,21) else 3.65
def step(t):
 # A half-open stance, a second foot plant and a recoil into the laugh.
 f=.9*q(t,2.28,2.77)+.88*q(t,2.72,3.2)
 x=18.83-f
 for j,(a,d,shoe,joint) in enumerate(legs):
  k=2*j-1
  z=2.31+.088*sin(15*t)*q(t,2.84,3.27)-.175*arc(t,2.56,2.98)
  landing=2.32+.424*j
  stride=q(t,landing,landing+.452)
  toe=V((18.84+.29*k-stride*(1.86-.135*k),-.11+.13*k,.168+.43*arc(t,landing,landing+.452)))
  hip=V((x+k*.179,0,z-.48))
  mid=.5*(toe+hip)+V((-.138,-.345-.222*arc(t,landing,landing+.452),.032))
  shoe.location=toe;shoe.rotation_euler.z=.16*k-.38
  joint.location=mid;link(a,hip,mid,.079);link(d,mid,toe,.075)
 return x,z
def direction(t,idx,la,ra,lb,rb):
 gx=-1.21;bx=1.21
 smile=q(t,38.63,39.59)
 windup=arc(t,4.43,5.39);release=arc(t,5.38,6.61)
 reach=q(t,19.47,20.84)*(1-q(t,21.05,21.8))
 shock=arc(t,16.81,17.76)+arc(t,23.23,24.09)
 fold=arc(t,-.28,1.74)+arc(t,9.62,11.65)+arc(t,34.31,35.18)
 trade=arc(t,36.16,38.26);toast=arc(t,39.47,41.11)
 gx+=.28*trade+.17*toast-.156*fold*cos(4*t)
 bx+=-.34*reach-.258*trade-.157*toast+.12*windup-.15*release
 girl.x=gx;boy.x=bx
 girlY=-.133*fold+.175*trade+.131*toast
 boyY=-.232*reach-.154*trade+.145*windup-.18*release+.2*shock-.16*toast
 girlB=.046*sin(t*4)-.16*fold+.125*toast-.114*trade
 boyB=.046*cos(t*4)+.164*shock-.233*reach-.164*windup+.171*release-.186*trade+.116*toast
 girlLook=.24+.086*sin(t*3.2)-.26*fold
 boyLook=-.29+.074*cos(t*3.9)+.25*release
 for leg in legs:
  for o in leg:o.hide_render=idx!=2
 if idx==2:
  bx,h=step(t);boy.x=bx;boyB=h-3.054
  laugh=q(t,2.83,3.18)
  boyY=-.2+(.35+.19*sin(15*t))*laugh
  boyLook=-.28+.153*sin(7*t)
  lb=lerp((bx-.56,-.27,h-.51),(bx-.89,-.58,h+.47+.171*sin(15*t)),q(t,2.38,2.93))
  rb=lerp((bx+.63,-.25,h-.53),(bx+.11,-.39,h-.085+.113*sin(15*t)),q(t,2.56,3.02))
 if idx in [0,1,6,20]:
  k=t if idx<=1 else t-9.72 if idx==6 else 2.06-3.32*(t-34.29)
  if idx==20:
   # Release each flap as it swings outward, then prepare to lift the chips.
   la=lerp(la,(-1.67,-.74,2.78),q(t,34.71,34.94))
   ra=lerp(ra,(-.41,-.72,2.61),q(t,34.59,34.85))
  if -.24<k<2.65:
   # The left glove releases the first flap and lifts the bound front edge.
   theta=-front.rotation_euler.x
   corner=V((-1.61,-1.263-.712*cos(theta),2.252+.712*sin(theta)))
   u=q(k,.77,1.087)
   la=lerp(la,corner,u)+V((0,-.19,1.64))*u*(1-u)
   ra=V(ra)+V((.036,.04,.016))
   if k>1.66:
    la=lerp(la,(-1.91,-1.08,2.735),q(k,1.68,2.1))
    ra=lerp(ra,(-.536,-1.076,2.735),q(k,1.68,2.13))
 if idx in (0,1,5,6,20):
  # Keep the rival's left hand out of the sweeping scarf.
  if idx!=5:lb=(.759,-.09,2.64)
 if idx==3:
  lb=lerp(coin.location+V((.036,-.017,-.198)),lb,q(t,5.68,5.84))
  rb=lerp(rb,(1.79,-.3,3.087),arc(t,4.51,6.42))
 if idx==19:
  lb=keys(t,[(32.97,lb),(33.58,(.92,-.44,3.215)),(33.9,(.71,-.57,3.45)),(34.29,(.46,-.6,2.91))])
  boyY+=.125*arc(t,33.21,34.08)
  boyB-=.101*arc(t,33.4,34.23)
 if idx==10:
  rb=lerp(rb,(1.68,-.39,3.84),q(t,17.0,17.48))
 if idx==12:lb=V(lb)+V((-.032,.001,-.042))*reach
 if idx==20:
  # Blend the release into the pickup. The second glove waits for the first.
  if t>=34.57:
   # Let go at the counter edge. Sweep around the block instead of
   # snapping from its front to the top when the direction reverses.
   la=keys(t,[(34.57,(-1.61,-1.972,2.252)),(34.76,(-1.92,-1.404,2.84)),(34.92,(-1.67,-.74,2.78))])
  ra=lerp(ra,(-.41,-.72,2.61),q(t,34.56,34.83))
 if idx==20 and t>=34.92:
  for i in range(2):
   a=34.91+.31*i
   hand=chips[i].location+V(((-1 if i==0 else 1)*.16,0,.063))
   start=V((-1.67,-.74,2.78)) if i==0 else V((-.41,-.72,2.61))
   end=V((-1.53,-.43,2.81)) if i==0 else V((.22,-.29,2.81))
   hand=lerp(lerp(start,hand,q(t,a-.01,a+.14)),end,q(t,a+.46,a+.72))
   if i==0:la=hand
   else:ra=hand
 if idx==21:
  ra=lerp((-1.05,-.57,2.73),coin.location+V((-.195,-.02,.018)),q(t,36.71,37.53))
  lb=lerp(coin.location+V((.185,0,.04)),(.65,-.54,2.47),q(t,37.56,37.95))
 if idx==22:
  la=glasses[0].location+V((-.222,0,.311))
  ra=lerp(glasses[1].location+V((-.218,0,.341)),(-.63,-.36,2.59),q(t,39.25,39.92))
  lb=lerp((.46,-.46,2.52),glasses[1].location+V((.223,0,.312)),q(t,38.95,39.29))
  rb=lerp(rb,(2.08,-.21,3.27),toast)
 girl.pose(t,girlB,girlY,girlLook,'shock' if 17<t<21 else 'happy' if t>27 else 'smirk',[la,ra],1)
 mood='laugh' if idx==2 and t>2.93 else 'shock' if 16.97<t<18 or 23<t<27 else 'sad' if 27<t<38.88 else 'happy' if t>38.88 else 'smirk'
 boy.pose(t,boyB,boyY,boyLook,mood,[lb,rb],-1)
 for person,down in [(girl,.25*fold+.23*trade),(boy,.37*reach+.14*windup+.33*trade+.143*shock-.288*float(idx==2))]:
  person.head.rotation_euler.x+=down
  person.head.rotation_euler.y+=.098*sin(5*t+person.s)+.15*toast*person.s
  # Follow the head curvature as the gaze changes.
  for eye,brow in person.eyes:
   eye.location.z-=down*.137
   eye.location.y=-.58*sqrt(max(.1,1-(eye.location.x/.68)**2-(eye.location.z/.668)**2))-.003
   eye.rotation_euler.z=eye.location.x*.96
   brow.location.z+=.048*shock
