"""Original graphic rig. Units in a 360 by 640 design space."""
import math, functools
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from bisect import bisect_right
INK='#202444'
WHITE='#FFF5DB'
def track(rows,f,ease=True):
    j=bisect_right([r[0] for r in rows],f)-1
    if j<0:return rows[0][1:]
    if j>=len(rows)-1:return rows[-1][1:]
    a,b=rows[j:j+2];t=(f-a[0])/(b[0]-a[0])
    if ease:t=t*t*(3-2*t)
    return [x+(y-x)*t for x,y in zip(a[1:],b[1:])]
class Canvas:
    def __init__(self,scale,base=None):
        self.s=scale; self.im=base.copy() if base else Image.new('RGB',(360*scale,640*scale),'#FFE0AD')
        self.d=ImageDraw.Draw(self.im)
    def pt(self,x,y):return round(x*self.s),round(y*self.s)
    def oval(self,x,y,w,h,c,l=0):
        self.d.ellipse([self.pt(x-w,y-h),self.pt(x+w,y+h)],fill=c,outline=INK if l else None,width=round(l*self.s))
    def box(self,x,y,w,h,c,r=0,l=0):
        self.d.rounded_rectangle([self.pt(x,y),self.pt(x+w,y+h)],round(self.s*r),fill=c,outline=INK if l else None,width=round(self.s*l))
    def line(self,pts,c,w):
        self.d.line([self.pt(x,y) for x,y in pts],fill=c,width=max(1,round(self.s*w)),joint='curve')
    def curve(self,x,y,w,h,c,b):
        self.line([(x+w*j/14,y+h*(1-(j/14)**2)) for j in range(-14,15)],c,b)
    def limb(self,p,c,w):
        for col,t in [(INK,w+5),(c,w)]:
            self.line(p,col,t)
            for x,y in p:self.oval(x,y,t/2,t/2,col)
@functools.lru_cache(6)
def scene(name,scale):
    g=Canvas(scale);e,b,l=g.oval,g.box,g.line
    if name in ('court','park','dusk'):
        night=name=='dusk'
        b(0,0,360,640,'#685994' if night else '#83D6DF')
        e(267,108,60,60,'#FFE193')
        for x,y in [(46,120),(302,169),(161,80)]:
            for dx,dy,r in [(-23,6,14),(0,0,23),(21,5,16)]:e(x+dx,y+dy,r,r*.7,WHITE)
        for k in range(12):
            x=k*34-10; y=172+int(51*math.sin(k*7))
            b(x,y,36,230,['#5989A6','#6688AA','#739FC0'][k%3],2)
            for u in range(3):
                for v in range(7):b(x+5+u*9,y+10+v*15,4,7,'#FFDA8D' if night else '#9BC3C8')
        for k in range(12):
            e(k*35,316+24*math.sin(k),54,81,'#257A80');e(k*35,352,45,53,'#4AB68E')
        b(0,385,360,255,'#65B876' if name=='park' else '#E57E54')
        for x in range(-400,800,96):l([(180+(x-180)*.3,385),(x,640)],'#FFB979',1)
        for y in [402,446,522,628]:l([(0,y),(360,y)],'#F7BB86',2)
        g.curve(180,475,233,82,WHITE,4)
        for x in range(-10,380,26):l([(x,286),(x,390)],'#315777',2)
        for y in (289,364,385):l([(0,y),(360,y)],INK,4)
        if name=='court':
            b(298,138,12,251,INK,5);b(240,100,115,85,WHITE,8,4);b(270,133,55,40,'#E95547',3);b(275,138,45,30,WHITE)
            for k in range(6):l([(262+k*14,178),(277+k*8,224)],WHITE,2)
            for y in range(188,225,9):l([(264+(y-185)*.32,y),(330-(y-185)*.32,y)],WHITE,2)
            b(256,171,82,9,'#FC5838',4,2)
    elif name in ('workshop','kitchen'):
        b(0,0,360,640,'#F6C785' if name=='kitchen' else '#80B5BE')
        for y in range(0,440,40):
            l([(0,y),(360,y)],WHITE,1)
            for x in range((y//40%2)*40,360,80):l([(x,y),(x,y+40)],WHITE,1)
        b(77,56,209,245,WHITE,15,3);b(87,66,189,223,'#74D6E3',8);e(207,136,42,42,'#FFF4B7')
        for x in range(88,265,22):b(x,211+24*math.sin(x),23,76,'#42938C',4)
        for x in [150,213]:b(x,66,5,223,WHITE)
        for x in [0,291]:
            for y in (174,269,364):
                b(x,y,69,9,INK,3)
                for a in (x+6,x+37):
                    b(a,y-41,26,40,'#E14B56' if name=='kitchen' else '#397996',5,2);b(a,y-43,26,7,'#F9B942',2);b(a+4,y-27,18,10,WHITE)
        b(0,405,360,235,'#C56B40')
        for y in range(421,640,36):l([(0,y),(360,y)],'#EF9C65',3)
    else:raise ValueError('Unknown set '+name)
    return g.im
def actor(g,pose,prop,skin,shirt):
    x,y,eye,mood,hx,hy,kx,ky=pose
    e,b,l=g.oval,g.box,g.line
    e(x,553,100,15,'#9C5341')
    hip=x+(180-x)*.22
    for side in [-1,1]:
        foot=180+side*52
        g.limb([(hip+side*27,y+155),(hip+side*54,y+198),(foot,530)],'#374777',32)
        b(foot-23,521,54,30,WHITE,13,3);b(foot-21,541,50,7,'#F35A38',2)
    b(hip-65,y+55,130,126,shirt,36,4)
    g.curve(hip,y+87,54,13,WHITE,6)
    for side,xx,yy in [(-1,hx,hy),(1,kx,ky)]:
        sx=hip+side*56
        elbow=((sx+xx)/2+side*29,(y+89+yy)/2+35)
        g.limb([(sx,y+90),elbow,(xx,yy)],skin,24)
        g.limb([(sx,y+90),((sx+elbow[0])/2,(y+90+elbow[1])/2)],shirt,35)
    e(x,y-18,82,83,INK)
    for a in [-1,1]:e(x+72*a,y+5,17,24,skin,3)
    e(x,y,76,80,skin,4)
    for i in range(-3,4):e(x+i*20,y-61+abs(i)*4,19,22,INK)
    b(x-72,y-68,144,19,shirt,9,2);b(x-48,y-64,53,4,WHITE,2)
    for side in [-1,1]:
        xx=x+29*side;yy=y+2
        e(xx+side*12,y+29,12,6,'#EC795A')
        if eye>.13:
            e(xx,yy,21,24*eye,'#FFFFFF',2)
            px=xx+np.clip((prop[0]-xx)*.08,-9,9);py=yy+eye*np.clip((prop[1]-yy)*.065,-9,9)
            e(px,py,10,13*eye,INK);e(px-3,py-3*eye,3,3*eye,WHITE)
        else:g.curve(xx,yy,15,-5,INK,4)
        l([(xx-side*15,y-20-9*eye-6*mood),(xx+side*12,y-24-9*eye)],INK,5)
    if eye>1.1:e(x,y+43,12,16,INK)
    else:g.curve(x,y+44,21,16*mood,INK,5)
def hands(g,pose,skin):
    for a,(x,y) in enumerate([pose[4:6],pose[6:8]]):
        g.oval(x,y,18,18,skin,3)
        for j in range(3):g.box(x-13+j*8,y-13,11,17,skin,5,1.6)
        g.oval(x+(-1 if a else 1)*12,y+5,7,9,skin,1.6)
def item(g,name,p):
    x,y,r,angle,squash=p
    e,b,l=g.oval,g.box,g.line
    a=r/squash;h=r*squash
    e(x,562,a*.9,5,'#9C5341')
    if name in ('ball','melon','planet'):
        e(x,y,a,h,{'ball':'#FF802E','melon':'#6DD67A','planet':'#B583FA'}[name],3)
        def point(u,v):
            t=math.radians(angle)
            return x+a*(u*math.cos(t)-v*math.sin(t)),y+h*(u*math.sin(t)+v*math.cos(t))
        if name=='planet':
            for dx,dy,rad in [(-.36,.16,.19),(.46,-.34,.17),(-.09,-.73,.1),(.08,.56,.13)]:
                e(x+dx*a,y+dy*h,a*rad,h*rad,'#8250C4')
            ring=[(x+a*1.52*math.cos(t/18*math.pi),y+h*(.25*math.sin(t/18*math.pi)-.35*math.cos(t/18*math.pi))) for t in range(19)]
            l(ring,INK,7);l(ring,'#FFDE65',4)
            e(x-.35*a,y-.49*h,.14*a,.09*h,WHITE)
            return
        if name=='melon':
            for k in [-1,0,1]:
                l([(x+a*(.48*k*math.cos(j*.11)+.14*math.sin(angle*.01745)),y+h*j/10) for j in range(-9,10)],'#208253',3)
            e(x-.36*a,y-.45*h,.14*a,.09*h,WHITE)
            return
        for sign in [-1,1]:
            l([point(sign*(.66-.35*(j/12)**2),j/15) for j in range(-12,13)],INK,2)
        for u,v in [(1,0),(0,1)]:l([point(-u,-v),point(u,v)],INK,2)
        e(x-.36*a,y-.45*h,.14*a,.09*h,WHITE)
    elif name=='star':
        pts=[(x+a*(1 if i%2==0 else .5)*math.sin(i*math.pi/5+angle*.01745),y-h*(1 if i%2==0 else .5)*math.cos(i*math.pi/5+angle*.01745)) for i in range(10)]
        g.d.polygon([g.pt(*q) for q in pts],fill='#FFD84D',outline=INK,width=g.s*3)
    else:raise ValueError(name)
