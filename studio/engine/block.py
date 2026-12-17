"""Turn compact original direction into an editable pose sheet with ballistic motion."""
import math
def block(plan):
    scene=plan['set'];kind=plan['item'];ending=plan['ending']
    if ending not in ('catch','bonk','escape'):raise ValueError('unsupported ending')
    release=int(plan['release']);impact=int(plan['bounce']);finish=int(plan['finish'])
    if not (25<=release<=50 and 60<=impact<=80 and 98<=finish<=120):raise ValueError('timing outside brief')
    sign={'left':-1,'right':1}[plan['side']]
    color={'red':'#E04838','teal':'#147F81','violet':'#8555C4','blue':'#3276C5'}[plan['shirt']]
    radius=32
    start=(180,330);floor=(180+sign*103,530)
    end={'catch':(180,332),'bonk':(180+sign*17,237),'escape':(180-sign*145,471)}[ending]
    prop=[]
    def key(f,x,y,rot=0,sq=1):
        prop.append([f,round(x,2),round(y,2),radius,round(rot),sq])
    key(0,*start);key(release-11,180-sign*20,370,-22*sign);key(release,180+sign*23,316,14*sign)
    def arc(first,last,src,dst,lift,ang,turn):
        for f in range(first+1,last+1):
            t=(f-first)/(last-first)
            key(f,src[0]+(dst[0]-src[0])*t,src[1]+(dst[1]-src[1])*t-4*lift*t*(1-t),sign*(ang+t*turn))
    arc(release,impact,(180+sign*23,316),floor,39,14,190)
    key(impact+1,floor[0],538,205*sign,.75)
    key(impact+2,floor[0],530,209*sign,1)
    arc(impact+2,finish,floor,end,{'catch':78,'bonk':88,'escape':143}[ending],209,310)
    if ending=='bonk':
        arc(finish,finish+18,end,(180-sign*119,530),43,519,170)
        key(finish+19,180-sign*119,538,690*sign,.75);key(finish+22,180-sign*121,530,697*sign)
    elif ending=='escape':arc(finish,finish+8,end,(-50 if sign>0 else 410,548),7,519,66)
    else:key(finish+5,180,363,520*sign);key(145,180,327,520*sign)
    poses=[]
    def pose(f,x,y,eye,mood,cx,cy,spread):
        poses.append([f,180+x*sign,y,eye,mood,cx-spread,cy,cx+spread,cy])
    pose(0,0,224,1,.6,180,330,32)
    pose(release-11,-16,255,.52,-.74,180-sign*20,370,32)
    pose(release,17,209,1,.78,180+sign*23,316,32)
    pose(min(release+9,impact-5),19,219,1,.5,180+sign*22,303,85)
    pose(impact-4,21,250,.8,.28,180,376,111)
    pose(impact+3,18,256,.15,-.46,180,384,107)
    pose(impact+10,-9,210,1.34,-.7,180,331,108)
    pose(finish-6,-16,216,1.19,-.4,180,322,83)
    good=ending=='catch'
    pose(finish,-5,230,.25 if not good else .8,-.55,180,332,32 if good else 104)
    pose(finish+5,-15,255,.1,-.4,180,363,32 if good else 121)
    pose(145,0,222,1,1 if good else -.96,180,327,32 if good else 97)
    pose(149,0,223,1,.96 if good else -.8,180,327,32 if good else 97)
    cues=[[release-10,'squeak'],[release,'swish'],[impact,'bounce'],[finish,'pop' if good else 'thud'],[143,'bell' if good else 'squeak']]
    grips=[[f,h] for f in [0,release]+([finish,145] if good else []) for h in ['left','right']]
    return dict(frames=150,set=scene,item=kind,actor=poses,prop=prop,camera=[[0,180,320,1.27],[release-3,180,320,1],[impact-8,floor[0],498,1.7],[impact+7,180,320,1],[finish+7,180,283,1.47]],sounds=cues,contact=finish,shirt=color,grips=grips)
