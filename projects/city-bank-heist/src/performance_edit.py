"""Alternate edit from the owner's original raw renders, using existing shot timing and stereo Foley."""
from pathlib import Path
import sys,subprocess,json,os
import numpy as np
from scipy.io import wavfile
from PIL import Image,ImageFont,ImageDraw
out=Path(__file__).resolve().parents[1]/"performance_work"
out.mkdir(exist_ok=True)
p=out.parent;root=p.parents[1]
sys.path.insert(0,str(root/'studio'))
from voice_timeline import load_whisper,find_piper_model
from dialogue_mix import record
from dialogue import align
script=[
"Four thieves raided a bank. They left every dollar behind.",
"They had one night to save their family bakery.",
"The vault held enough cash to buy a hundred bakeries.",
"Their leader wanted one tiny brass door.",
"One number mattered. Seven. The box the bank claimed was empty.",
"Inside was the one document the president thought he had hidden forever.",
"The original deed. And the address? The very building they were standing in.",
"Years earlier, the president faked the owner's signature and took her building.",
"The fake carried his personal seal. That gave him away.",
"The clerk matched the seal and recorded the real deed.",
"At sunrise, the family got their bakery back. They kept the steel door.",
"They turned the vault into a giant freezer for cakes."
]
tl=json.loads((p/'timeline.json').read_text());rows=tl['shots'];n=tl['frames']
def ff(*args,**kw):return subprocess.run(['ffmpeg','-v','error','-y',*map(str,args)],check=True,**kw)
def read(name):
    rate,data=wavfile.read(p/f'audio/stems/{name}.wav')
    assert rate==48000
    return data.astype('f')/32768
if '--picture-only' in sys.argv:
    caps=json.loads((out/'cards.json').read_text())
    ends=[entry[2] for entry in caps]
    caps=[(entry[0],entry[1]) for entry in caps]
else:
    mix=read('music')+read('ambience')+read('sfx')
    mix,speech,caps,timings=record(find_piper_model(),script,rows,mix)
    (out/'timing.json').write_text(json.dumps(timings))
    caps,stats=align(speech,n,caps,model=load_whisper())
    (out/'script.txt').write_text('\n'.join(script))
    (out/'alignment.json').write_text(json.dumps(stats))
    wavfile.write(out/'mix.wav',48000,mix)
    ff('-i',out/'mix.wav','-af','loudnorm=I=-14:TP=-2.6:LRA=8,aresample=96000,alimiter=limit=0.657:attack=5:release=80:level=false:latency=true','-ar',48000,out/'mix_master.wav')
for j in range(1,len(caps)):
    caps[j]=(max(caps[j][0],caps[j-1][0]+11),caps[j][1])
def ts(f):
    ms=round(1000*f/30);return f'00:00:{ms//1000:02},{ms%1000:03}'
ends=[]
for i,(f,c) in enumerate(caps):ends.append(min(caps[i+1][0] if i+1<len(caps) else n,f+36))
(out/'captions.srt').write_text(''.join(f'{i+1}\n{ts(f)} --> {ts(ends[i])}\n{c}\n\n' for i,(f,c) in enumerate(caps)))
(out/'cards.json').write_text(json.dumps([[f,c,ends[j]] for j,(f,c) in enumerate(caps)]))
(out/'captions.json').write_text(json.dumps([dict(start=f,end=ends[j],text=c) for j,(f,c) in enumerate(caps)]))
if "--speech" in sys.argv:sys.exit(0)
import cv2
font=root/'studio/resources/Baloo2-ExtraBold.ttf'
def label(txt,size,accent=False):
    while True:
        ft=ImageFont.truetype(str(font),size)
        if ft.getlength(txt)<876:break
        size-=3
    im=Image.new('RGBA',(1080,150))
    ImageDraw.Draw(im).text((518,76),txt,font=ft,anchor='mm',fill='#ffda79' if accent else '#fff7e7',stroke_width=9,stroke_fill='#101021')
    return np.array(im)
cards=[label(c,88,any(w in c for w in ['SEVEN','FORGERY','FREEZER','DOLLAR','MARA'])) for f,c in caps]
tags={8:label('YEARS EARLIER',52,True),10:label('COUNTY RECORDS',48,True)}
def overlay(im,card,y):
    dest=im[y:y+150];alpha=card[:,:,3:4].astype('f')/255
    dest[:]=dest*(1-alpha)+card[:,:,2::-1]*alpha
def get(i,k):
    return cv2.imread(str(Path(os.environ.get('BANK_RAW',p/'renders'))/f'shot_{i:02d}/f_{k:04d}.png'))
def crop(im,z,x=.5,y=.5):
    w,h=int(1080/z),int(1920/z);a=max(0,min(1080-w,int(1080*x-w/2)));b=max(0,min(1920-h,int(1920*y-h/2)))
    return cv2.resize(im[b:b+h,a:a+w],(1080,1920),interpolation=cv2.INTER_LINEAR)
lut=np.clip((np.arange(256)/255)**.85*252,0,255).astype('uint8')
lut2=np.clip((np.arange(256)/255)**.95*252,0,255).astype('uint8')
args=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-framerate','30','-i','-','-i',str(out/'mix_master.wav'),'-c:v','libx264','-preset','fast','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',str(out/'encoding.mp4')]
with subprocess.Popen(args,stdin=subprocess.PIPE) as pipe:
    j=-1
    for row in rows:
        i=row['index'];print(i,flush=True)
        for f in range(row['start'],row['end']):
            k=f-row['start'];u=k/row['frames']
            im=get(i,k)
            if i==1 and k<36:im=crop(get(2,68+k),1.55,.52,.56)
            elif i==1 and k>84:im=crop(get(4,k-85),1.24,.33,.53)
            elif i==2 and u>.62:im=crop(im,1.35,.52,.56)
            elif i==3 and u<.38:im=crop(im,1.32,.49,.5)
            elif i==4 and u>.47:im=crop(im,1.33,.64,.48)
            elif i==5 and u<.38:im=crop(im,1.6,.29,.54)
            elif i==5 and u>.67:im=crop(im,1.35,.7,.44)
            elif i==6 and u>.54:im=crop(im,1.45,.47,.42)
            elif i==8 and u<.51:im=crop(im,1.3,.39,.56)
            elif i==9 and u<.48:im=crop(im,1.29,.49,.45)
            elif i==10 and u>.67:im=crop(im,1.25,.5,.54)
            elif i==12 and k>=61:im=crop(im,2.13+.42*(k-61)/83,.658,.418)
            for start,amount,name in [(157,54,'dash'),(409,42,'clue'),(1017,39,'guilt'),(1412,42,'home')]:
                if start<=f<start+amount:
                    im=cv2.imread(str(out/'frames'/f'{name}-{f-start:03}.png'))
            if i in (5,6,9,10,11) and not 1412<=f<1454:
                im=crop(im,1+.079*u)
            im=cv2.LUT(im,lut if i<7 else lut2)
            if i in tags:overlay(im,tags[i],147)
            while j+1<len(caps) and caps[j+1][0]<=f:j+=1
            if j>=0 and f<ends[j]:overlay(im,cards[j],1280 if i!=12 else 1350)
            pipe.stdin.write(im.tobytes())
    pipe.stdin.close()
    assert pipe.wait()==0

(out/'encoding.mp4').replace(out/'film.mp4')
