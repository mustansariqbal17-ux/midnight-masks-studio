import json,subprocess,os
import numpy as np,cv2
from PIL import Image,ImageFont,ImageDraw
from pathlib import Path
cv2.setNumThreads(2)
lines=json.load(open('lines.json'))
words=json.load(open('aligned.json'))
k=next(i for i,w in enumerate(words) if w[-1]=='o')
words[k:k+2]=[[words[k][0],words[k+1][1],"o'clock"]]
assert len(words)==sum(len(l.split()) for _,_,l in lines)
cards=[];count=0
for start,end,l in lines:
 toks=l.split();seq=words[count:count+len(toks)];count+=len(toks)
 ts=[max(start,min(end-.16,w[0])) for w in seq];ts[0]=start
 if 'slowed' in toks:ts[-5:]=[29.82,30.03,30.15,30.49,30.99]
 if 'scarf?' in toks:ts[3]=28.26
 i=0
 while i<len(toks):
  j=i+1
  if j<len(toks) and len(toks[i]+toks[j])<=12 and not toks[i].endswith(('?',',','.')) and (len(toks[i])<=4 or len(toks[j])<=3 or ts[j]-ts[i]<.18):j+=1
  cards.append((ts[i],ts[j] if j<len(toks) else end,' '.join(toks[i:j])))
  i=j
json.dump(cards,open('captions.json','w'),indent=1)
def stamp(t):
 n=round(t*1000);return '00:00:%02d,%03d'%(n//1000,n%1000)
open('The Last Ice.srt','w').write(''.join(f'{i+1}\n{stamp(a)} --> {stamp(z)}\n{w}\n\n' for i,(a,z,w) in enumerate(cards)))
font=ImageFont.truetype('Baloo2-ExtraBold.ttf',103)
def title(w):
 d=Image.new('RGBA',(968,200));ctx=ImageDraw.Draw(d)
 ctx.text((484,111),w,font=font,fill=(30,13,20,172),stroke_width=13,stroke_fill=(24,14,29,165),anchor='mm')
 ctx.text((484,102),w,font=font,fill='white',stroke_width=10,stroke_fill=(27,17,30),anchor='mm')
 return cv2.cvtColor(np.array(d.crop(d.getbbox())),cv2.COLOR_RGBA2BGRA)
cache={w:title(w) for _,_,w in cards}
def overlay(im,t):
 for a,z,w in cards:
  if a<=t<z:
   scale=.85+.15*min(1,(t-a)/.071)
   fg=cv2.resize(cache[w],None,fx=scale,fy=scale,interpolation=cv2.INTER_AREA)
   h,l=fg.shape[:2];x=(1080-l)//2;y=1290-h//2
   roi=im[y:y+h,x:x+l];alpha=fg[:,:,3:]/255.
   roi[:]=(roi*(1-alpha)+fg[:,:,:3]*alpha).astype(np.uint8)
   break
# Optical falloff and partial shadow lift, independent of exposure in the set.
y,x=np.ogrid[-1:1:1920j,-1:1:1080j]
falloff=np.stack([np.clip((x**2+y**2-.18)*.054,0,.13)]*3,axis=2).astype('float32')
shade=1-falloff
def grade(img):
 # Mild highlight rolloff and a softer shoulder on high-contrast geometry.
 blurred=cv2.GaussianBlur(img,(3,3),.72)
 out=cv2.addWeighted(img,.68,blurred,.32,0)
 out=cv2.multiply(out,shade,dtype=cv2.CV_8U)
 # Ease chroma while keeping the luminance of the lit materials.
 gray=cv2.cvtColor(out,cv2.COLOR_BGR2GRAY)
 return cv2.addWeighted(out,.835,cv2.cvtColor(gray,cv2.COLOR_GRAY2BGR),.165,0)
def stream(path,audio):
 cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-framerate','30','-i','-']
 if audio:cmd+=['-i','audio/mix.wav','-c:a','aac','-b:a','224k']
 return subprocess.Popen(cmd+['-c:v','libx264','-threads','3','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',path],stdin=subprocess.PIPE)
if __name__=='__main__':
 import time
 master=stream('The Last Ice.mp4',True)
 silent=stream('Silent.mp4',False)
 prev=None
 for f in range(1235):
  path=Path('frames/%04d.png'%f)
  if os.getenv('FOLLOW'):
   # Wait for the writer to finish the current frame.
   start=time.monotonic()
   while not Path('frames/%04d.png'%min(f+1,1234)).exists():
    if time.monotonic()-start>180:raise RuntimeError('No render output')
    time.sleep(.4)
   while True:
    if path.exists() and path.stat().st_size>20:
     with open(path,'rb') as stream:
      stream.seek(-8,2)
      if stream.read(4)==b'IEND':break
    if time.monotonic()-start>180:raise RuntimeError('Incomplete frame '+str(f))
    time.sleep(.18)
  img=cv2.imread(str(path));assert img is not None,f
  img=grade(img)
  # Blend very briefly only for the shifts in time and the diagram.
  for edge in [230,360,426,851,945]:
   if edge<=f<edge+5:
    if f==edge:anchor=prev
    w=(f-edge+1)/6
    composed=cv2.addWeighted(anchor,1-w,img,w,0)
    break
  else:composed=img
  prev=img
  silent.stdin.write(composed.tobytes())
  captioned=composed.copy();overlay(captioned,f/30)
  master.stdin.write(captioned.tobytes())
  if f%100==0:print('encoded',f,flush=True)
 for proc in (master,silent):
  proc.stdin.close()
  assert proc.wait()==0
