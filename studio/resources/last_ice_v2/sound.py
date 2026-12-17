import io,json,zipfile,math
import numpy as np,soundfile as sf,pyloudnorm as pyln
from scipy.signal import resample_poly,butter,sosfilt
R=48000
N=1235*1600
meter=pyln.Meter(R)
def read(p,speed=1):
 x,r=sf.read(p)
 if x.ndim==2:x=x.mean(1)
 return resample_poly(x,R,round(r*speed))
def gain(x,lufs):return x*10**((lufs-meter.integrated_loudness(x))/20)
def insert(out,t,x,pan=0):
 a=round(R*t);n=min(len(x),N-a)
 if n>0:out[a:a+n]+=x[:n,None]*np.sqrt([.5-.46*pan,.5+.46*pan])
vo=np.zeros((N,2));sfx=vo.copy();music=vo.copy()
v=read('audio/read.wav')
v=sosfilt(butter(2,80,fs=R,btype='highpass',output='sos'),v)
insert(vo,0,np.tanh(v*2.35));vo=gain(vo,-16.7)
pack=zipfile.ZipFile('audio/imp.zip');log=[]
def fx(t,name,db,speed=1,pan=0,i=0):
 f=f'Audio/{name}_{i:03d}.ogg';x=read(io.BytesIO(pack.read(f)),speed)
 x=x[np.argmax(np.abs(x)>.06*abs(x).max()):]
 insert(sfx,t,x*10**(db/20)/max(.0001,abs(x).max()),pan)
 log.append([t,f,db,speed,pan])
for t,p in [(.12,-.42),(.88,-.26),(1.61,-.38),(10.2,-.31),(11.28,-.25),(27.38,-.18),(34.41,-.41)]:
 fx(t,'footstep_carpet',-21,.74,p,2);fx(t+.084,'impactSoft_medium',-19,1.18,p,1)
# Heel strikes for the two planted steps on the second pier.
for mark,pitch,pan in [(2.768,1.09,.46),(3.19,.93,-.19)]:
 fx(mark,'footstep_wood',-14,pitch,pan,2)
 fx(mark+.024,'impactWood_medium',-24,pitch*.83,pan,1)
for t in [1.72,9.49,9.57,35.51,35.825,40.3]:
 fx(t,'impactGlass_light',-15,1.18 if t>20 else .89,.14,1)
 fx(t+.069,'impactGlass_medium',-23,1.38,-.14,2)
for t,d in [(4.92,-18),(5.75,-14),(7.15,-13),(7.29,-20),(7.43,-22),(20.85,-25),(36.46,-17),(37.99,-13)]:
 fx(t,'impactMetal_light',d,1.47,.06,2)
for t in [7.16,9.57,14.27,14.8,19.72,24.74,33.17,38,39.41]:
 fx(t,'impactWood_light',-20,.85,0,1)
fx(31.58,'impactBell_heavy',-13,1.31,.21,0);fx(32.13,'impactBell_heavy',-18,1.59,.16,1)
def tone(length,hz,vol,decay,metal=False):
 t=np.arange(int(R*length))/R
 a=sum(np.sin(2*np.pi*hz*k*t)*g*np.exp(-decay*k*t) for k,g in [(1,1),(2.01,.36),(3.02,.17),(4.12 if metal else 4,.14)])
 return a*(1-np.exp(-t*530))*vol*np.minimum(1,(length-t)*21)
for t in (5.71,7.16,37.98):insert(sfx,t,tone(.83,1480,.067,5,True))
for t in (31.55,32.1):insert(sfx,t,tone(1.6,698,.096,2.3,True),.3)
# Stereo wash, strongest during the harbour cutaway.
harbor=np.random.default_rng(51)
t0=np.arange(N)/R
for side in [-1,1]:
 def surf(lo,hi):
  return sosfilt(butter(2,[lo,hi],fs=R,btype='bandpass',output='sos'),harbor.normal(size=N))
 waves=surf(100,650)+.17*surf(1100,4300)
 swell=(.62+.32*np.sin(2.82*t0+side*.7)+.07*np.sin(8.1*t0))*(.008+.087*np.exp(-((t0-13.02)/.93)**4)+.027*np.exp(-((t0-2.92)/.83)**2))
 insert(sfx,0,waves*swell,side*.88)
for i in range(3):
 t0=np.arange(14400)/R
 a=2*np.pi*np.cumsum(1280+290*np.sin(np.pi*t0/.30)-t0*1970)/R
 insert(sfx,12.49+i*.335,.014*(np.sin(a)+.26*np.sin(2*a))*np.sin(np.pi*t0/.30)**2,.54-i*.34)
for t in [12.17,12.79]:
 for hz in [185,277,371]:
  a=np.arange(round(.48*R))/R;insert(sfx,t,.029*np.sin(a*hz*2*np.pi)*np.sin(np.pi*a/.48)**.52,-.33)
for i,t in enumerate([15.21,16.09,17.88,18.6,21.63,22.42,23.29,23.91,25.1,26.66,29.75,30.33]):
 a=np.arange(round(R*.21))/R;insert(sfx,t,.13*np.sin(2*np.pi*((510+i%3*80)*a+2400*a*a))*np.exp(-23*a)*(1-np.exp(-380*a)),.45-i*.07)
rng=np.random.default_rng(196)
for t,p in [(1.15,-.4),(2.38,.6),(6.31,.16),(11.96,-.36),(17.74,-.4),(21.4,.36),(24.65,-.6),(27.76,.05),(34.3,-.52),(38.68,.22)]:
 a=np.arange(round(.44*R))/R;x=sosfilt(butter(2,[380,1700],fs=R,btype='bandpass',output='sos'),rng.standard_normal(len(a)))
 insert(sfx,t,x*.083*np.sin(np.pi*a/.44)**3,p)
# Original pizzicato score, four-bar theme with a rest over the reveal.
beat=.25
for j in range(164):
 t=.02+j*beat
 if 20.5<t<23.2 or 31.3<t<33:continue
 root=[50,45,47,43,50,47,40,45][(j//8)%8];third=3 if root in [47,40] else 4
 def pluck(n,amp,d=6):
  insert(music,t,tone(.83,440*2**((n-69)/12),amp,d),.22*sinpan)
 sinpan=math.sin(j*2)
 if j%4==0:pluck(root-12 if j%8==0 else root-5,.47,5)
 if j%4==2:
  for n in [root+7,root+12,root+third+12]:pluck(n,.19,9)
 if j%8 in (0,3,5,6) and t<39:
  pluck(root+[24,0,0,19,0,12+third,19,0][j%8],.17,6.9)
for n in [50,57,62,66,74]:insert(music,40.06,tone(1.05,440*2**((n-69)/12),.26,3.15))
music=gain(music,-31.9)
mix=gain(vo+music+sfx,-14.6)
mix=np.tanh(mix*1.025)
print([(meter.integrated_loudness(w),abs(w).max()) for w in [vo,sfx,music,mix]])
for name,x in [('mix',mix),('score',music),('effects',sfx),('voice',vo)]:sf.write('audio/'+name+'.wav',x,R)
json.dump(sorted(log),open('audio/foley.json','w'),indent=1)
