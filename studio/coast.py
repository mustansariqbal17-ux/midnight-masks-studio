"""Original coastal theatre. All coordinates in 360x640 design units."""
from engine.art import Canvas
from engine.finish import normalize
from produce import here,require,voice
from proof_render import render
from math import sin,cos,pi,ceil
from functools import lru_cache
from PIL import Image,ImageFont,ImageDraw
import numpy as np,json,sys,subprocess,tempfile
I='#10203c';W='#fff1cf';Y='#ffc442';R='#ee5741';C='#8be5df'
@lru_cache(2)
def sky(day):
    colors=[[31,23,71],[64,94,154],[237,134,135]] if not day else [[59,169,199],[255,203,140],[255,135,98]]
    return Image.fromarray(np.stack([np.interp(np.arange(1920),[0,600,1120],v) for v in zip(*colors)],axis=1).astype('uint8')[:,None,:]).resize((1080,1920))
@lru_cache(20)
def font(size):return ImageFont.truetype(str(here/'resources/Baloo2-ExtraBold.ttf'),size)
def draw(s,m,u,t,cap,index):
    day=s in ('dawn','relief')
    calm=day or s=='harbor'
    blackout=s=='dark' and u>.39
    g=Canvas(3,sky(day));e,b,l=g.oval,g.box,g.line
    def poly(c,*pts):g.d.polygon([g.pt(*q) for q in pts],fill=c)
    def glow(x,y,r):
        d=ImageDraw.Draw(g.im,'RGBA')
        for j in range(10,0,-1):
            a=r*j/10;d.ellipse([g.pt(x-a,y-a),g.pt(x+a,y+a)],fill=(255,208,89,16))
    phase=t*(1.3 if calm else 3);wave=sin(phase)*(.28 if calm else 1)
    flash=(u*4)%1<.37 and u<.74
    glow(251,169,115);e(251,169,44,44,W)
    for j in range(44):
        x=(j*151-t*(4+j%4))%490-65;y=56+j*81%250
        if j%4:e(x,y,1,1,W)
        else:e(x,y,60,8,'#79679b' if not day else '#ffe4b7')
    for j in range(10):
        x=j*48-44-14*u
        poly('#394677',(x-55,370),(x,282+40*sin(j*4)),(x+85,370))
    def water(k):
        y=349+k*53
        col=['#306897','#245186','#143967','#102d56','#102746','#0d203c'][k]
        pts=[(x,y+((3 if calm else 11+3*k))*sin(.036*x+phase+k*2)+4*cos(x*.09-t*4)) for x in range(-10,381,4)]
        poly(col,*pts,(390,650),(-10,650));l(pts,C if k<3 else '#347497',3)
        for j in range(12):
            x=(j*93-30*t)%405-36
            l([(x,y+26+j%4*6),(x+10+j%5*5,y+25+j%4*6)],'#ffca80' if abs(x-245)<30 else '#499ebe',2)
    water(0)
    if s=='harbor':
        for j in range(9):
            x=j*49-44+u*25;y=276+27*sin(j*5)
            b(x,y,48,368-y,['#814368','#b36766','#423766'][j%3])
            poly(I,(x-4,y),(x+24,y-34),(x+52,y))
            for q in range(2):b(x+8+19*q,y+9,10,17,Y,2)
    water(1)
    if s in ('tower','dark','beam','storm'):
        for j in range(5):
            x=12+j*30
            poly(I,(x-60,467),(x,313+40*sin(j*7)),(x+62,467))
            poly('#454677',(x,313+40*sin(j*7)),(x+62,467),(x+29,418))
    if s=='storm':
        poly(I,(0,458),(0,298),(38,346),(67,319),(105,436))
        for j in range(14):
            e(83+j*3+13*sin(j+phase),400-abs(59*cos(j+phase)),3,5,W)
    if s in ('tower','dark','beam','lens'):
        x=113
        poly(W,(78,169),(147,169),(172,350),(53,350))
        poly(R,(72,217),(152,203),(158,249),(65,264))
        poly('#9691ad',(127,174),(147,169),(172,350),(139,350))
        b(94,288,32,58,I,15);b(55,165,112,14,I,4);b(73,101,75,64,I)
        poly(R,(61,103),(111,61),(161,103));l([(111,60),(111,38)],I,4)
        b(81,111,59,45,'#485b84' if blackout else Y)
        if not blackout:
            h=.67 if s=='beam' else .42*cos(phase)
            ImageDraw.Draw(g.im,'RGBA').polygon([g.pt(110,134),g.pt(370,84+250*h),g.pt(370,205+250*h)],fill=(255,239,157,110))
            glow(111,133,92);e(111,133,19,19,W)
        for j in range(3):b(81+(20*j+t*15)%59,110,3,48,I)
        l([(54,163),(54,145),(166,145),(166,163)],I,3)
    if s in ('storm','flash','harbor','dawn','beam'):
        x=(254-103*u if s=='storm' else 103+96*(1-(1-u)**2) if s=='harbor' else 105+133*u);y=371+wave*12
        a=(.04 if calm else .24)*cos(phase)
        def q(i,j):return (x+i*cos(a)-j*sin(a),y+j*cos(a)+i*sin(a))
        def hull(c,*pts):poly(c,*[q(*p) for p in pts])
        l([q(-17,-120),q(-17,0)],I,6)
        l([q(-17,-115),q(74,0)],I,2)
        hull(R,(-17,-120),(-61,-110+wave*6),(-17,-100))
        hull(W,(-57,-63),(6,-63),(16,0),(-57,0))
        for j in range(3):hull(I,(-51+j*19,-56),(-38+j*19,-56),(-38+j*19,-33),(-51+j*19,-33))
        hull(I,(-86,-14),(95,-24),(58,37),(-62,37))
        l([q(-83,-7),q(87,-16)],R,10)
        e(*q(37,3),12,12,W);e(*q(37,3),7,7,I)
        e(*q(-16,-77),8,8,Y)
        if s=='flash' and flash:glow(*q(-16,-77),102);e(*q(-16,-77),16,16,W)
    for k in range(2,6):water(k)
    if s in ('keeper','relief','sailor','switch'):
        man=s=='sailor';coat=R if man else Y
        if not man:
            for x in [0,83,278,350]:b(x,0,12,432,I)
            for y in [40,157,389]:b(0,y,360,15,I)
            b(0,402,360,240,'#472d4b')
        else:l([(20,0),(20,470),(360,470)],I,12)
        v=.5-.5*cos(pi*min(1,max(0,(u-.25)*3)))
        x=(75 if s=='switch' else 132)+29*v+8*wave;y=240+8*wave+19*v
        if s=='switch':y+=112*max(0,(u-.72)/.28)
        b(x-87,y+77,182,287,coat,77,5)
        b(x-45,y+108,13,242,W,5)
        e(x,y+72,90,41,I);e(x,y+70,88,32,'#36848b')
        e(x,y,82,95,I);e(x+10,y,71,82,'#ed9769',3);e(x+19,y-5,59,71,'#ffc28b')
        if man:e(x+11,y+54,67,44,I);e(x+23,y+43,37,25,'#ffc28b')
        e(x,y-59,83,53,coat,4);b(x-86,y-76,184,34,coat,15,4)
        b(x-76,y-70,156,6,'#ffdf97',3)
        for j in [-1,1]:
            xx=x+22+j*29;yy=y-3
            blink=max(.06,min(1,abs(u-.73)*28))
            e(xx,yy,20,25*blink,W,2);px=xx+9*sin(4*u+.3);e(px,yy,10,16*blink,I)
            if blink>.5:e(px+3,yy-6,4,4,W)
            h={'fear':9,'resolve':-9,'wonder':4,'joy':1}[m]
            l([(xx-17,yy-34-h*j),(xx+17,yy-34+h*j)],I,6)
        e(x+24,y+19,11,6,'#d97753')
        if m in ('fear','wonder'):e(x+24,y+43,12,6+5*wave,I)
        else:g.curve(x+23,y+40,19,10 if m=='joy' else -3,I,4)
        if s=='switch':
            b(207,451,161,190,I,12);b(220,463,130,17,C,7)
            hx,hy=305+105*cos(-1.86-1.39*v),358+105*sin(-1.86-1.39*v)
            b(264,318,82,81,I,16);e(305,358,32,32,Y,4)
            l([(305,358),(hx,hy)],I,23);l([(305,358),(hx,hy)],'#e5a447',15)
            e(hx,hy,34,34,R,4)
        elif man:
            angle=v*1.6-2.4
            for j in range(8):
                a=angle+j*pi/4
                l([(213,428),(213+98*cos(a),428+98*sin(a))],I,16)
                l([(213,428),(213+98*cos(a),428+98*sin(a))],'#994e37',10)
            for col,width in [(I,23),('#c47540',14)]:
                l([(213+80*cos(j*pi/36),428+80*sin(j*pi/36)) for j in range(73)],col,width)
            e(213,428,24,24,Y,5)
            hx,hy=213+80*cos(angle),428+80*sin(angle)
        elif m=='joy':hx,hy=x+104+17*sin(15*u),y+64-100*v
        else:hx,hy=x+96-30*v,y+126-85*v
        g.limb([(x+62,y+138),(x+70+15*wave,y+185-57*v),(hx-13,hy+13)] if m=='joy' or s=='switch' else [(x-54,y+156),(x-12,y+208),(hx-13,hy+13)],coat,47)
        e(hx,hy,27,23,'#ffbf87',4)
        for j in range(3):b(hx-10,hy-21+12*j,37,13,'#ffbf87',6,2)
    if s=='lens' and u<.52:
        b(0,0,360,640,I)
        for j in range(14):
            b(25,94+j*16,315,14,'#579cac' if u<.29 else Y,7)
        for j in range(5):b(24+(j*64+210*u*u)%307,90,10,230,I)
        b(0,314,360,326,'#254366')
        for j in range(20):
            a=7*u*u+j*pi/10
            l([(193,410),(193+121*cos(a),410+121*sin(a))],'#d78436',24)
        for r,c in [(110,Y),(90,I),(36,'#c16d3c'),(22,W)]:e(193,410,r,r,c)
        a=7*u*u-2.9
        hx,hy=193+97*cos(a),410+97*sin(a)
        g.limb([(-20,527),(hx-42,hy+25),(hx,hy)],Y,48)
        e(hx,hy,32,28,'#ffc28b',5)
        e(hx,hy,16,16,R,4)
        for j in range(3):b(hx-26,hy-24+j*12,29,13,'#ffc28b',6,2)
        if u>.29:glow(178,199,154)
    if s in ('storm','flash','sailor','tower','dark','beam'):
        for j in range(100):
            x=(j*79-90*t)%390;y=(j*139+440*t)%670
            l([(x,y),(x-6,y+14)],'#92b3d0',1)
    if s=='storm':
        for j in range(3):
            x=77*j-86+61*u
            poly(I,(x-65,660),(x,435+30*sin(j*5)),(x+75,660))
            l([(x-13,489+30*sin(j*5)),(x,435+30*sin(j*5)),(x+12,470+30*sin(j*5))],C,4)
    if s=='keeper':
        e(312,277,6,6,Y if u<.6 else I)
        if u<.6:glow(312,277,64*(1-u))
    if s=='harbor':
        for j in range(4):
            x=300+j*39-u*47
            b(x,358,17,190,I,4);b(x,366,17,13,W)
        b(254+46*(1-u),398,176,22,'#623d4c')
    z=1+.29*u;cx,cy=180,300
    if s in ('dawn','harbor','relief'):z=1.36-.6*u;cx=166+45*u
    if s=='dark':z=1.45-.7*u;cy=230
    if s=='switch':cx=195;cy=327
    if s=='storm':cx=216-116*u
    if u>.52:
        z=1.18+.48*u
        if s in ('tower','dark','lens'):cx,cy=110,182
        elif s=='switch':cx,cy=251,326
        elif s in ('flash','storm','harbor','dawn'):cx,cy=199,344
        elif s=='beam':cx,cy=188+38*u,295
        elif s=='relief':cx,cy=211,228;z=1.74-.65*u
        else:cx,cy=176,242
    if s=='lens' and u>.52:z+=.92;cx,cy=110,144
    w,h=360/z,640/z;left=min(360-w,max(0,cx-w/2));top=min(640-h,max(0,cy-h/2))
    im=g.im.resize((1080,1920),Image.Resampling.BILINEAR,box=(left*3,top*3,min(1080,(left+w)*3),min(1920,(top+h)*3)))
    d=ImageDraw.Draw(im);size=111
    while d.textlength(cap,font(size))>900:size-=4
    d.text((520,1480 if s in ('switch','sailor','lens') else 1360),cap,W if index%2 else Y,font(size),anchor='mm',stroke_width=10,stroke_fill=I)
    return im
def make(p,rows,visual=draw,stadium=False):
    from bisect import bisect_right
    from scipy.signal import butter,sosfilt
    raw,_=voice({'lines':[(i*300,r[2]) for i,r in enumerate(rows)],'frames':300*len(rows)})
    duration=sum(len(a) for _,a in raw)/48000
    speed=duration/(41 if stadium else min(41,max(39,duration)))
    speech=[];starts=[];caps=[];cues=[];n=0;timeline=[]
    rng=np.random.default_rng(8)
    for i,((_,a),(s,m,line)) in enumerate(zip(raw,rows)):
        a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar','48000','-i','-','-af',f'atempo={speed}','-f','f32le','-'],input=a.astype('<f4').tobytes(),capture_output=True,check=True).stdout,'<f4')
        frames=ceil(len(a)/1600);starts.append(n);cues.append((n+2,a));speech.append((n+2,a))
        timeline.append([n,s,m,line])
        words=line.split();weights=np.cumsum([0]+[len(w)+3 for w in words])
        for j in range(0,len(words),2):caps.append((n+int(frames*weights[j]/weights[-1]),' '.join(words[j:j+2]).upper()))
        span=frames+9
        t=np.arange(span*1600)/48000
        freq={'fear':73.42,'wonder':110,'resolve':98,'joy':146.83}[m]
        bed=sum(np.sin(2*pi*freq*k*t) for k in (1,1.5,2.01,3))*.009
        wind=sosfilt(butter(2,900,fs=48000,output='sos'),rng.normal(size=len(t)))
        bed+=wind*(.088 if s=='storm' else .034)*(1+.55*np.sin(3*t))
        cues.append((n,bed*np.minimum(1,np.minimum(t,t[-1]-t)*6)))
        if stadium:
            from race_audio import foley
            cues.extend(foley(s,n,span,wind,t))
            n+=span
            continue
        for offset in ([0,.25,.5] if s=='flash' else [.58] if s=='switch' else [.39] if s=='dark' else [.12,.23,.31,.39,.46,.52] if s=='lens' else [.52]):
            f=n+round(span*offset);r=t[:36000]
            if s in ('switch','dark') or (s=='lens' and offset<.5):fx=.18*np.exp(-32*r)*(np.sin(1150*r)+wind[:len(r)]*3)
            elif s in ('flash','lens','harbor','dawn'):fx=.055*np.exp(-5*r)*(np.sin(3290*r)+.44*np.sin(4950*r))
            else:fx=.18*wind[:len(r)]*np.sin(pi*r/.75)**2+.075*np.sin(400*r-151*r*r)*np.exp(-6*r)
            cues.append((f,fx))
        n+=span
    require(1200<=n<=1800,'duration outside target')
    from dialogue import align
    caps,stats=align(speech,n,caps)
    (p/'speech.json').write_text(json.dumps(stats))
    def stamp(f):
        ms=round(f*1000/30);return f'00:00:{ms//1000:02},{ms%1000:03}'
    (p/'timeline.json').write_text(json.dumps(timeline,indent=2))
    (p/'captions.srt').write_text(''.join(f'{i+1}\n{stamp(f)} --> {stamp(caps[i+1][0] if i+1<len(caps) else n)}\n{c}\n\n' for i,(f,c) in enumerate(caps)))
    def frame(f):
        i=bisect_right(starts,f)-1;j=bisect_right(caps,(f,chr(0x10ffff)))-1
        return visual(*rows[i][:2],(f-starts[i])/((starts+[n])[i+1]-starts[i]),f/30,caps[j][1],j)
    with tempfile.TemporaryDirectory(dir=p) as tmp:
        out=here.parent.__class__(tmp)/'master.mp4'
        render(frame,cues,out,n,30,1080,1920,n//2)
        normalize(out,peak=-3.4,limit=True)
        qa=out.parent/'qa'
        subprocess.run([sys.executable,str(here/'preview_check.py'),str(out),str(qa)],check=True)
        q=json.loads((qa/'metrics.json').read_text())
        require(q['frames']==n and q['black_frames']==0 and q['active_pairs']>.96*n and float(q['peak_dbtp'][0])<=-1 and -16<=float(q['lufs'][0])<=-12,'failed decode or sound gate')
        (p/'qa').mkdir(exist_ok=True)
        for file in qa.iterdir():file.replace(p/'qa'/file.name)
        out.replace(p/'master.mp4')

