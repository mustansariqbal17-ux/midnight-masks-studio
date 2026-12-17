# Hand-built scenic details and rig attachments.
def surface(o,k):
 o['surface']=k;return o
for s in [-1,1]:
 x=s*3.04
 for z in [2.32,4.74,4.82]:
  tube('794127',(x,-1.05,z),.112,.063)
 rod(wood,(x,-1.05,4.53),(x-s*.97,-1.05,5.5),.07)
 for j in range(2):
  for i in range(3):tube('bc9060',(x,.8-j*1.85,2.75+.061*i),.105,.055)
 for i in range(5):
  x=s*(5.1+i*1.34)
  tube(wood,(x,13,.88),.12,2)
  for k in range(3):ball(['246c58','478554','79a54b'][k],(x+.27*sin(k*4),13,2+k*.47),(.95,.88,1.06))
# Boat brass trim, cabin windows, life rings, rails and mooring posts.
def hoop(c,x,y,z,r,w,g):
 pts=[(x+r*cos(k*pi/10),y,z+r*sin(k*pi/10)) for k in range(21)]
 for i in range(20):rod(white if i%5==0 else c,pts[i],pts[i+1],w,g)
for i in range(-3,4):
 disk(gold,(i*.62,-.923,1.57),.243,.055,boat)
 box('416289',(i*.62-.054,-.969,1.635),(.18,.011,.034),boat).rotation_euler.y=-.47
for i in [-1,0,1]:
 box(ink,(i*.72,-.757,2.52),(.59,.089,.43),boat,.04)
 box('558da2',(i*.72,-.806,2.53),(.51,.01,.35),boat)
for s in [-1,1]:
 hoop(red,s*2.35,-1.096,.64,.244,.069,boat)
 for j in range(4):
  x=s*(1.54+.415*j);rod(milk,(x,-.985,.97),(x,-.985,1.34),.021,boat)
 rod(milk,(s*1.54,-.985,1.34),(s*2.79,-.985,1.34),.028,boat)
 rod(ink,(0,0,3.66),(s*2.38,0,1.32),.021,boat)
 for j in range(4):
  ball(ink,(s*(.57+j*.35),-1.027,.59),(.093,.033,.093),boat)
tube(wood,(0,0,3.86),.04,1.92,boat)
flag=box(red,(-.395,0,4.52),(.76,.042,.44),boat)
text('B A Y   0 6',(0,-1.04,.59),.212,white,boat)
foam=[]
for i in range(38):
 foam.append(ball('d5fcfa',(0,0,0),(.19,.065,.064),boat))
# Wooden slats, nail heads, and lemons with pointed leaves
for s in [-1,1]:
 for j in range(5):
  ball('603829',(s*2.95,-.1-j*.353,2.116),(.034,.034,.011))
 for k in range(3):
  o=ball(green,(s*2.68+.089*k,-.028,2.69),(.197,.069,.038));o.rotation_euler=(.42,k*.48-.5,.86*k)
 for k in range(4):
  z=2.99+.072*k
  box(milk,(s*3.042,-1.067,z),(.206,.18,.045))
# A row of festoon bulbs, high above headroom
bulb_start=set(sc.objects)
for j in range(13):
 x=(j-6)*.45;z=5.01+.042*x*x
 rod(ink,(x,-1.39,z),(x+.45,-1.39,5.01+.042*(x+.45)**2),.012)
 tube(wood,(x,-1.39,z-.053),.043,.099)
 surface(ball('ffca68',(x,-1.39,z-.162),(.072,.072,.094)),'light')
canopy.extend(set(sc.objects)-bulb_start)
# Garments and props
for person in [girl,boy]:
 g=person.body
 for s in [-1,1]:
  rod(milk,(s*.174,-.3,.11),(s*.32,-.14,.396),.041,g)
  disk(gold,(s*.179,-.368,.068),.034,.018,g)
  rod(milk,(0,-.364,-.11),(s*.093,-.366,-.11),.012,g)
  ball('e59469',(s*.342,-.486,-.093),(.022,.016,.016),person.head)
  ball('db755d',(s*.394,-.453,-.076),(.021,.013,.017),person.head)
  ball('dc785f',(s*.301,-.512,-.116),(.018,.012,.016),person.head)
 for o in person.arms:
  for j in [-1,1]:
   ball(ink,(.048*j,-.052,-.058),(.049,.067,.064),o[2])
# A second, open part of the pier for the rival's two-step.
for i in range(25):
 x=12.6+i*.48
 box([tan,'cb7c37','ad5733'][i%3],(x,-.45,-.05),(.462,7,.17))
 for j in [-1,1]:tube('4e2b21',(x,-.45+j*2.25,.035),.027,.012)
for j in range(7):
 x=13+j*1.65
 tube(wood,(x,2.48,.606),.127,1.36)
 for k in range(3):tube('deb577',(x,2.48,.96+.065*k),.148,.058)
 if j<6:
  for k in range(6):
   def knot(a):return (x+a*1.65,2.48,1-.33*sin(a*pi))
   rod('c98943',knot(k/6),knot((k+1)/6),.034)
for x in [14.78,15.86,20.92,22.02]:
 for i in range(3):
  box('bc622b',(x,.46,.197+i*.254),(1,.89,.241))
 for s in [-1,1]:box('794227',(x+s*.421,-.006,.458),(.104,.075,.79))
 for k in range(8):ball([gold,lemon,green][k%3],(x+.33*sin(k*1.8),.42+.325*cos(k*1.8),.962+.095*sin(k*3)),(.17,)*3)
for s in [-1,1]:
 x=18+s*3.54
 rod(wood,(x,1.8,0),(x,1.8,6),.078)
for k in range(12):
 x=14.46+k*.59;z=5.23+.055*(x-18)**2
 rod(ink,(x,1.8,z),(x+.59,1.8,5.23+.055*(x+.59-18)**2),.014)
 shape('roof',[red,lemon,milk,teal][k%4],(x,1.8,z-.25),(.22,.042,.48)).rotation_euler.x=pi
legs=[]
for j in [-1,1]:
 legs.append((tube(ink,(0,0,0),.08,1),tube(ink,(0,0,0),.078,1),ball(ink,(0,0,0),(.167,.296,.123)),ball(ink,(0,0,0),(.083,)*3)))
# Life around the far inlet.
for x in [12.5,16.,20.5,23.]:
 y=9+sin(x);tube(wood,(x,y,1.9),.047,3.9)
 box(blue,(x,y,.26),(2.56,.93,.43),None,.19)
 for k in [-1,1]:
  m=b.data.meshes.new('Canvas')
  m.from_pydata([(x+.07*k,y,.66),(x+1.15*k,y,.66),(x+.07*k,y,3.25+.38*k)],[],[(0,1,2)])
  obj(m,red if k==1 else white,(0,0,0))
# Details for fibre cutaway
for k in range(7):
 for j in range(19):
  a=j*.39+26.4
  o=ball('ffb071',(a,-.13,1.35+k*.48+.122*sin((a-26)*2.96+k*2)),(.068,.028,.099))
  o.rotation_euler.y=.72

# A second water surface under the ferry for the long lens.
sea_insert=box(sea,(0,5.55,-.077),(42,5.13,.074))
