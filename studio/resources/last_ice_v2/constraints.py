# Scene-space audit of fingertip reach. All distances in native scene units.
import csv
target_rows=[]
def box_distance(p,half):
 return sqrt(sum(max(abs(a)-r,0)**2 for a,r in zip(p,half)))
def radial_distance(p,r,half,axis):
 return math.hypot(max(abs(p[axis])-half,0),max(sqrt(sum(p[k]**2 for k in range(3) if k!=axis))-r,0))
def inspect_pose(f,t):
 row=[f,round(t,5),1+max(i for i,(st,_,_) in enumerate(shots) if t>=st)]
 for person in [girl,boy]:
  for j,(upper,fore,hand,joint) in enumerate(person.arms):
   row.extend(round(x,5) for x in (*hand.location,upper.scale.z,fore.scale.z))
 def check(name,i,dist):
  target_rows.append([f,round(t,5),name,i,round(dist,5),round(max(0,dist-.128),5)])
 gloves=[a[2].location.copy() for p in [girl,boy] for a in p.arms]
 if .01<=t<=.745 or .47<=t<=1.61:
  for i,(hinge,cap) in enumerate(sides):
   if (.01<=t<=.745 and i==0) or (.47<=t<=1.61 and i==1):
    v=cap.matrix_basis.inverted() @ (hinge.matrix_basis.inverted() @ (base.matrix_basis.inverted() @ gloves[i]))
    check('scarf side',i,box_distance(v-V(((-1 if i==0 else 1)*.306,0,0)),(.307,.491,.0265)))
 if 1.09<=t<=1.68:
  v=front.matrix_basis.inverted() @ (base.matrix_basis.inverted() @ gloves[0])
  check('scarf hem',0,box_distance(v-V((0,-.349,0)),(.575,.352,.026)))
 if 7.7<=t<=9.55:
  for i,v in enumerate(gloves):
   check('ice lift',i,box_distance(v-blocks[i//2].location-V((0,0,.32)),(.508,.41,.32)))
 for a,z,i in [(4.75,5.68,2),(36.35,37.56,2),(37.53,37.98,1)]:
  if a<=t<=z:check('coin',i,radial_distance(coin.matrix_basis.inverted() @ gloves[i],.219,.0425,1))
 for a,z,i,g in [(33.05,34.26,3,1),(38.23,41.12,0,0),(38.23,39.25,1,1),(39.29,41.12,2,1)]:
  if a<=t<=z:check('drink',i,radial_distance(gloves[i]-glasses[g].location-V((0,0,.334)),.207,.274,2))
 return row
