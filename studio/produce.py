"""Local graphic Shorts production runner. All input is data, no generated code execution."""
import argparse,sys,subprocess,json,hashlib,shutil,tempfile,math
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from engine.art import Canvas,scene,actor,hands,item,track,INK
from proof_render import render
here=Path(__file__).resolve().parent
def require(test,message):
    if not test: raise ValueError(message)
def validate(d):
    n=d['frames']
    require(type(n)==int and 30<=n<=5400,'frames must be 30–5400')
    for name,size in [('actor',9),('prop',6),('camera',4)]:
        rows=d[name]
        require(rows and all(len(r)==size and all(type(v) in (float,int) and math.isfinite(v) for v in r) for r in rows),name+' row width '+str(size))
        require(rows[0][0]==0 and all(type(r[0])==int and 0<=r[0]<n for r in rows) and all(a[0]<b[0] for a,b in zip(rows,rows[1:])),name+' must start at 0 with ordered frames')
    for f,x,y,eye,mood,*arms in d['actor']:
        require(0<=eye<=1.4 and -1<=mood<=1 and 75<=y<=345,'actor eye, expression or y out of range')
    for f,x,y,r,a,s in d['prop']:require(4<=r<=115 and .45<=s<=1.7,'invalid radius or squash')
    for f,x,y,z in d['camera']:require(1<=z<=2.8,'camera zoom must be 1–2.8')
    require(0<=d['contact']<n,'invalid contact')
    require(all(0<=f<n and typ in ('bounce','pop','swish','bell','thud','spark','squeak') for f,typ in d['sounds']),'invalid sound')
    require(any(abs(f-d['contact'])<=2 for f,_ in d['sounds']),'missing contact sound')
    require(d['set'] in ['court','park','dusk','workshop','kitchen'] and d['item'] in ['planet','ball','melon','star'],'unsupported asset')
    for f,hand in d.get('grips',[]):
        require(0<=f<n and hand in ('left','right'),'grip frame or hand')
        pose=track(d['actor'],f);p=track(d['prop'],f,False);j=4 if hand=='left' else 6
        gap=abs(math.hypot(pose[j]-p[0],pose[j+1]-p[1])-p[2])
        require(gap<15,f'hand misses edge at frame {f} by {gap:.1f} units')
def effect(typ):
    hz,duration,fall,noise={'bounce':(235,.21,16,.09),'thud':(105,.28,12,.2),'pop':(730,.14,21,.04),'swish':(260,.3,7,.86),'bell':(1090,.6,6,.005),'spark':(1560,.35,12,.01),'squeak':(860,.24,8,.05)}[typ]
    t=np.arange(round(48000*duration))/48000
    wave=np.sin(2*np.pi*hz*(t-(.02 if typ in ('bell','spark') else .39)*t*t/duration))
    return .46*(1-np.exp(-650*t))*np.exp(-fall*t)*((1-noise)*wave+noise*np.random.default_rng(hz).normal(size=len(t)))
def voice(d):
    if not d.get('lines'):return [],[]
    from piper_tts import PiperVoice,SynthesisConfig
    from scipy.signal import resample_poly
    v=PiperVoice.load(str(next((here.parent/'assets/voice/piper').glob('*/*.onnx'))))
    cues=[];subs=[];end=0
    for frame,line in d['lines']:
        a=np.concatenate([c.audio_float_array for c in v.synthesize(line,SynthesisConfig(length_scale=.94,noise_scale=.4,noise_w_scale=.5))])
        active=np.flatnonzero(abs(a)>.012);a=a[max(0,active[0]-320):active[-1]+500]
        a=resample_poly(a,48000,v.config.sample_rate);a=a*.59/max(.01,abs(a).max())
        require(frame>=end,'voice overlap, next free frame '+str(end))
        end=frame+math.ceil(len(a)/1600);require(end<=d['frames'],'extend frames to '+str(end))
        cues.append((frame,a));words=line.split()
        for j in range(0,len(words),2):
            at=lambda k:frame+round(min(k,len(words))*(end-frame)/len(words))
            subs.append((at(j),at(j+2),' '.join(words[j:j+2])))
    return cues,subs
def stamp(f):
    t=round(f*1000/30);return f'{t//3600000:02}:{t//60000%60:02}:{t//1000%60:02},{t%1000:03}'
def make(path,final=False):
    path=Path(path).resolve();d=json.loads(path.read_text());validate(d)
    root=path.parent;rev='master' if final else 'preview'
    fingerprint=hashlib.sha256(path.read_bytes()+b''.join((here/p).read_bytes() for p in ['engine/art.py','engine/finish.py','produce.py','proof_render.py','preview_check.py'])).hexdigest()
    if final:
        proof=root/'preview'/'receipt.json'
        require(proof.exists() and json.loads(proof.read_text())['fingerprint']==fingerprint,'render matching preview first')
    dest=root/rev
    if (dest/'receipt.json').exists():
        prior=json.loads((dest/'receipt.json').read_text())
        if prior['fingerprint']==fingerprint and all((dest/p).is_file() and hashlib.sha256((dest/p).read_bytes()).hexdigest()==h for p,h in prior['files'].items()):
            print('Verified cached output',dest/'film.mp4');return
    if final and d.get('lines'):
        vfile=root/'preview'/'dialogue.npz'
        vp=json.loads(proof.read_text())
        require(vfile.is_file() and hashlib.sha256(vfile.read_bytes()).hexdigest()==vp['files']['dialogue.npz'],'rebuild missing or corrupt preview dialogue')
        with np.load(vfile,allow_pickle=False) as tracks:
            voices=[(at,tracks[str(i)]) for i,(at,_) in enumerate(d['lines'])]
            subs=json.loads(str(tracks['subtitles']))
    else:voices,subs=voice(d)
    scale=4 if final else 2;size=1080 if final else 360
    font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',scale*19)
    def draw(f,locked=False):
        g=Canvas(scale,scene(d['set'],scale));pose=track(d['actor'],f);prop=track(d['prop'],f,False)
        skin=d.get('skin','#F5A06F')
        actor(g,pose,prop,skin,d.get('shirt','#DF4053'));item(g,d['item'],prop);hands(g,pose,skin)
        for at,typ in d['sounds']:
            if typ not in ('thud','bounce','pop','spark') or not 0<=f-at<7:continue
            x,y,r,*_=track(d['prop'],at,False);t=f-at
            for j in range(8):
                a=j*math.pi/4+.2
                g.line([(x+k*math.sin(a),y+k*math.cos(a)) for k in [r+t*3+2,r+t*2+13]],'#FFFDCA',3)
        if locked:return g.im
        x,y,z=next(q[1:] for q in reversed(d['camera']) if q[0]<=f)
        w,h=360/z,640/z;left=min(360-w,max(0,x-w/2));top=min(640-h,max(0,y-h/2))
        im=g.im.crop((g.pt(left,top)+g.pt(left+w,top+h))).resize(g.im.size,Image.Resampling.LANCZOS) if z!=1 else g.im
        for a,b,t in subs:
            if a<=f<b:
                ImageDraw.Draw(im).text(g.pt(180,441),t,font=font,fill='white',anchor='mm',stroke_width=2*scale,stroke_fill=INK)
        return im
    with tempfile.TemporaryDirectory(dir=root) as td:
        tmp=Path(td);out=tmp/'film.mp4'
        cues=[(f,effect(t)*(.35 if voices else 1)) for f,t in d['sounds']]+voices
        render(draw,cues,out,frames=d['frames'],width=size,height=size*16//9,contact=d['contact'])
        if voices:
            np.savez(tmp/'dialogue.npz',subtitles=json.dumps(subs),**{str(i):v for i,(_,v) in enumerate(voices)})
            from engine.finish import normalize
            normalize(out)
        strip=Image.new('RGB',(108*13,192))
        for j in range(13):strip.paste(draw(max(0,min(d['frames']-1,d['contact']+j-6)),True).resize((108,192)),(108*j,0))
        strip.save(tmp/'locked.png')
        if subs:(tmp/'captions.srt').write_text('\n'.join(f'{j}\n{stamp(a)} --> {stamp(b)}\n{t}\n' for j,(a,b,t) in enumerate(subs,1)))
        subprocess.run([sys.executable,str(here/'preview_check.py'),str(out),str(tmp/'qa')],check=True)
        m=json.loads((tmp/'qa/metrics.json').read_text())
        if m['peak_dbtp'] and float(m['peak_dbtp'][0])>-1:
            limited=tmp/'limited.mp4'
            gain=-2.6-float(m['peak_dbtp'][0])
            subprocess.run(['ffmpeg','-v','error','-i',str(out),'-c:v','copy','-af',f'volume={gain}dB','-c:a','aac','-b:a','160k','-movflags','+faststart',str(limited)],check=True)
            limited.replace(out)
            subprocess.run([sys.executable,str(here/'preview_check.py'),str(out),str(tmp/'qa')],check=True)
            m=json.loads((tmp/'qa/metrics.json').read_text())
        require(m['frames']==d['frames'] and m['fps']==30 and m['audio'] and m['peak_dbtp'] and float(m['peak_dbtp'][0])<=-1,'frame count, audio or headroom failed')
        require(m['active_pairs']>=d['frames']*.12 and not m['black_frames'],'too little action or black frames')
        subprocess.run(['ffmpeg','-v','error','-i',str(out),'-an','-c:v','copy',str(tmp/'silent.mp4')],check=True)
        shutil.copy2(path,tmp/'scene.json')
        files={str(p.relative_to(tmp)):hashlib.sha256(p.read_bytes()).hexdigest() for p in tmp.rglob('*') if p.is_file()}
        (tmp/'receipt.json').write_text(json.dumps(dict(fingerprint=fingerprint,files=files,caption_timing='estimated from phrase duration' if subs else 'none',visual_review='required'),indent=2))
        if dest.exists():
            import time
            dest.rename(root/(rev+'-'+str(time.time_ns())))
        tmp.rename(dest)
    print('Review',dest/'film.mp4',dest/'qa/phone.jpg',dest/'locked.png')
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('scene');parser.add_argument('--final',action='store_true')
    args=parser.parse_args();make(args.scene,args.final)
