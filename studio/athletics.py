"""Race blocking in metres. +Z is down the track."""
from stage import Stage
from math import sin,cos,sqrt,pi
import random
from PIL import ImageDraw
from coast import font
ink='211834';white='fff7df';gold='ffce31';red='ff392f';blue='2254de'
def smooth(t):
    t=min(1,max(t,0))
    return t*t*(3-2*t)
def mix(a,b,t):return tuple(x+(y-x)*t for x,y in zip(a,b))
def arena(g):
    B=g.box
    B((0,-.06,0),(80,.05,105),'5bba58')
    for j in range(-72,75,6):B((0,-.03,j),(5,.03,3),'cf5442')
    for i in range(-4,5):B((1.25*i,.002,0),(.023,.002,75),white)
    for j in range(-42,49,3):
        for i in [-3,-1,1,3]:B((1.25*i,.004,j),(.135,.002,.035),gold)
    for j in (0,36):
        B((0,.005,j),(5,.002,.055),white)
        for i in range(-20,20):B((i*.25+.125,.005,j+.2),(.124,.002,.12),ink if i%2 else white)
    rng=random.Random(83)
    for k in [-1,1]:
        for j in range(-45,60,6):
            B((k*6,.46,j),(.14,.46,2.99),blue if j%12 else '12336a')
            for l in range(5):B((k*5.84,.45,j+l*.35-1),(.025,.23,.08),gold)
            for i in range(7):
                x=k*(8+i*.86);y=.3+i*.45
                B((x,y-.2,j),(.44,.25,3),'35466a')
                for m in range(8):
                    z=j+m*.74-2.65
                    B((x,y+.29,z),(.21,.28,.24),rng.choice([blue,red,white,gold,'24b6a0','4d2046']))
                    B((x,y+.71,z),(.145,.15,.155),rng.choice(['fcae6a','834236','e3a472']))
            B((k*13,5,j),(.13,2.1,.14),white)
            B((k*11,7,j),(3,.09,2.97),'21517d')
            B((k*8,7,j),(.08,.18,2.96),white)
            if j%18==0:
                B((k*7,5,j),(.08,5,.08),'69728a')
                B((k*7,10,j),(.14,.86,1.45),ink)
                for l in range(5):
                    for m in range(3):B((k*6.84,9.5+m*.5,j-1+l*.5),(.06,.19,.19),white)
        for i in range(32):
            x=rng.uniform(-35,35);y=rng.uniform(2,14);z=k*rng.uniform(65,79)
            B((x,y/2,z),(1.8,y/2,2),'5686a0')
            for j in range(int(y)):B((x,j,z-k*2.05),(1.4,.12,.04),'b4e3e7')
    g.flush()
def hurdle(g,x,z,drop):
    for k in [-1,1]:
        a=x+.49*k
        g.box((a,.04,z-.26),(.037,.04,.32),ink)
        g.rod((a,.04,z),(a,.04+.7*cos(drop),z+.7*sin(drop)),.032,white)
    for i in range(-4,5):g.box((x+i*.12,.04+.7*cos(drop),z+.7*sin(drop)),(.06,.055,.03),red if i%2 else white)
def runner(g,x,z,phase,m,second=False,run=0,jump=0,fall=0,bend=0,grip=None,look=0,wave=0,t=0):
    B,E,L=g.box,g.ball,g.rod
    suit=blue if second else red
    skin='874335' if second else 'ffad6f';hair='251930' if second else '62302a'
    h=.96+.076*run*(-cos(phase*2))+.68*jump-.65*fall-.37*bend
    hip=(x,h,z);lean=.11*run+.42*bend+.49*fall
    neck=(x,h+.51-.25*bend-.41*fall,z+lean)
    mid=mix(hip,neck,.51)
    L(hip,neck,.19,suit);E(neck,(.213,.135,.155),suit)
    E(hip,(.21,.143,.185),ink)
    B((x,mid[1],mid[2]+.186),(.13,.095,.012),white)
    for j in range(2 if second else 1):B((x-.034*j,mid[1],mid[2]+.201),(.012,.06,.006),ink)
    for k in [-1,1]:
        a=phase+(pi if k<0 else 0)
        f=(a/(2*pi))%1
        dz=.45-2.7*f if f<1/3 else -.45+.9*smooth((f-1/3)*1.5)
        lift=.49*sin(pi*(f-1/3)*1.5) if f>=1/3 else 0
        ankle=(x+.126*k,.114+lift*run*(1-jump)+jump*(.84-.17*k),z+dz*run*(1-jump)+k*(jump*.69+.17*bend)-.65*fall)
        thigh=(x+.119*k,h,z)
        dy=h-ankle[1];d=ankle[2]-z
        r=max(.01,sqrt(dy*dy+d*d))
        off=sqrt(max(.001,.213-r*r*.25))
        knee=(x+.14*k,(h+ankle[1])*.5+off*d/r,(z+ankle[2])*.5+off*dy/r)
        if fall>.01:knee=mix(knee,(x+.14*k,.109,z-.05),fall)
        L(thigh,knee,.092,skin);L(thigh,mix(thigh,knee,.61),.112,ink);E(knee,(.092,)*3,skin)
        L(knee,ankle,.075,skin);L(ankle,mix(ankle,knee,.36),.083,white)
        ax,ay,az=ankle;E((ax,ay,az+.06),(.105,.1,.201),gold if second else '2ddbc9')
        E((ax,ay-.065,az+.06),(.111,.048,.21),ink)
        shoulder=(x+.203*k,neck[1]-.04,neck[2])
        swing=-cos(a+.48)*run
        elbow=(x+k*(.28+.17*jump),shoulder[1]-.30+.12*abs(swing),shoulder[2]+swing*.31-.11*run)
        hand=(x+k*(.30+.3*jump),elbow[1]-.266+.42*run+.13*swing,elbow[2]+.14+.19*run)
        if grip is not None and k==(1 if second else -1):
            hand=grip;elbow=mix(shoulder,hand,.5);elbow=(elbow[0],elbow[1]-.115,elbow[2]-.08)
        elif fall:
            hand=mix(hand,(x+k*.32,.093,z+.76),fall);elbow=mix(shoulder,hand,.46)
        elif wave:
            elbow=mix(elbow,(x+k*.48,neck[1]+.19,z),wave)
            hand=mix(hand,(x+k*(.59+.12*sin(t*9)),neck[1]+.52,z+.08),wave)
        L(shoulder,elbow,.074,skin);L(elbow,hand,.066,skin)
        E(elbow,(.075,)*3,skin);E(shoulder,(.102,)*3,suit);E(hand,(.094,.108,.094),skin)
        L(mix(elbow,hand,.68),mix(elbow,hand,.85),.076,white)
    y=neck[1]+.35-.145*fall+.021*sin(t*6);z=neck[2]+.088+.23*fall
    def P(a,b,c):return (x+a*cos(look)+c*sin(look),y+b,z+c*cos(look)-a*sin(look))
    E(P(0,.04,-.045),(.334,.359,.331),hair,look)
    E(P(0,0,.025),(.317,.325,.311),skin,look)
    E(P(0,.233,0),(.339,.172,.338),hair,look)
    for j in range(7):E(P((j-3)*.085,.287+.03*sin(j*4),.12),(.103,.134,.136),hair)
    E(P(0,.197,.01),(.349,.052,.352),suit,look)
    blink=max(.06,min(1,abs((t+.5*second)%2.13-1)*21))
    fear=m=='fear';happy=m=='joy'
    for k in [-1,1]:
        E(P(k*.3,-.012,0),(.061,.084,.06),skin)
        E(P(k*.119,.005,.305),(.093,(.105 if fear else .084)*blink,.043),white,look)
        E(P(k*.119+.024*sin(look*2),.001,.34),(.046,.065*blink,.022),ink,look)
        if blink>.7:E(P(k*.115,.027,.361),(.012,)*3,white)
        slope=.038 if fear else -.04 if m=='resolve' else .01
        L(P(k*.046,.132+slope,.324),P(k*.195,.13-slope,.276),.018,ink)
    E(P(0,-.073,.329),(.041,.029,.029),'bc573b')
    if fear or happy:
        E(P(0,-.161,.298),(.111 if happy else .064,.052+.018*sin(10*t),.028),ink,look)
        if happy:E(P(0,-.14,.327),(.085,.022,.008),white,look)
    else:L(P(-.071,-.164,.298),P(.071,-.156,.298),.014,ink)
stage=None
def draw(s,m,u,t,cap,index):
    global stage
    if stage is None:stage=Stage()
    g=stage
    race=s in ('sprint','chase','jump','trip','start','finish')
    r=smooth(u*2) if s=='start' else int(race)
    distance={'start':3*u*u,'sprint':4+7*u,'chase':11+6*u,'jump':17+6*u,'trip':23+6*u,'finish':32+6*u}.get(s,27)
    if s=='podium':distance=39
    z=distance
    f=smooth((u-.46)*2.65) if s=='trip' else int(s in ('down','turn','reach'))
    v=smooth((u-.21)*1.48) if s=='lift' else 0
    if s=='lift':f=1-v
    focus=-.625 if s in ('down','trip') else .625 if s in ('turn','start','jump','chase','sprint','podium') else 0
    target=(focus,1.08,z)
    side=1 if s in ('start','jump','sprint','reach','finish') else -1
    eye=(side*(4.1-1.1*u),1.45, z+3.2)
    if s in ('sprint','chase','jump','trip','finish'):
        eye=(side*(5.93-u),.38+.6*u,z+1.4-2.1*u)
        if u>.54 and s in ('sprint','chase','finish'):eye=(.6,1.03,z+5.23);target=(0,1.14,z)
        if s=='jump':target=(.625,1.18+.49*sin(pi*u),z)
        if s=='trip':target=(-.625,1.12-.64*f,z-.42*f);eye=(-4.6+u,.28+u,z+1.65)
    if s in ('down','turn','podium','start'):
        if u<.49:
            eye=(focus+side*(1.25-2*u),1.82 if s!='down' else .58,z+2.62-.35*u)
            target=(focus,.76 if s=='down' else 1.74-.57*(1-r) if s=='start' else 1.77,z+(.98 if s=='down' else .29))
        elif s=='down':eye=(-2.4,2.53,z+2.1);target=(-.625,.52,z)
        elif s=='turn':eye=(-1.18,.64,z+2.6);target=(.42,1.51,z)
    if s in ('reach','lift','walk'):
        target=(0,1.01,z+.23);eye=(2.9-5.8*u,1.9-u,z+5.15)
        if s=='reach' and u>.56:eye=(.28,1.31,z+1.96);target=(0,.73,z+.42)
    if s=='wide':eye=(6-9*u,7-3*u,z+10);target=(0,0,z)
    if s=='walk':
        z=27+u*4;target=(0,1,z);eye=(1.64-3*u,1.05,z+5.14);r=.72
    if s=='lift' and u>.64:eye=(-1.44,1.71,z+3.55);target=(0,1.34,z)
    if s=='jump' and u>.72:eye=(-1.3,.3,z+4.6);target=(0,1.2,z)
    if s=='walk' and u>.61:eye=(.51,.44,z+2.95);target=(0,1.12,z)
    g.begin(eye,target,2.42)
    arena(g)
    for k in [-1,1]:
        for pos in (20,26):hurdle(g,.625*k,pos,1.53*f if pos==26 and k<0 else 0) if pos>z-8 and pos<z+9 and not (pos==26 and s in ('walk','lift','reach','turn','down')) else None
    a=smooth((u-.12)*1.4) if s=='reach' else 1
    grip=(0,.71+.45*v,z+.35)
    for k in [-1,1]:
        second=k<0
        d=z
        if s=='trip' and second:d=z-(z-26.67)*f
        if s=='trip' and not second:d+=.29
        leap=max(0,cos((d-(20 if s=='jump' else 26))*pi/3.2))**2 if s in ('jump','trip') and abs(d-(20 if s=='jump' else 26))<1.6 and not(second and s=='trip') else 0
        bend=(1-r)*.85 if s=='start' else (a if s=='reach' else 1-v if s=='lift' else 0)*int(not second)
        face='fear' if second and f>.3 else m
        gphase=d*2*pi/2.7
        hand=grip if s in ('lift','walk','finish') else None
        if s=='walk' or s=='finish':hand=(0,1.13+.056*sin(gphase),z+.18)
        if s=='reach':hand=mix((.36*k,.15 if second else .89,z+.59),grip,a)
        runner(g,.625*k,d,gphase,face,second,r*(1-f if second else 1),leap,f if second else 0,bend,hand,-k*(.94*smooth(3*u) if s=='turn' else .64 if s in ('lift','reach','walk') else .07),smooth(u*3) if s=='podium' else 0,t)
    im=g.end();p=ImageDraw.Draw(im);size=89
    while p.textlength(cap,font(size))>870:size-=4
    p.text((519,1310),cap,font=font(size),anchor='mm',fill='#fff8e5',stroke_width=9,stroke_fill='#181333')
    return im
