"""Run with the repair .venv. Inspect decoded video at phone size. Never scores acting."""
import sys,subprocess,json,re
from pathlib import Path
import numpy as np
from PIL import Image
p=Path(sys.argv[1]).resolve()
out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
def run(*args):return subprocess.check_output(args)
streams=json.loads(run('ffprobe','-v','error','-show_streams','-of','json',str(p)))['streams']
v=next(x for x in streams if x['codec_type']=='video')
fps=float(v['avg_frame_rate'].split('/')[0])/float(v['avg_frame_rate'].split('/')[1])
frames=np.frombuffer(run('ffmpeg','-v','error','-i',str(p),'-vf','scale=90:160:flags=area','-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-'),np.uint8).reshape(-1,160,90,3)
N=len(frames);y=np.dot(frames,[.299,.587,.114]).astype('float32')
d=np.abs(np.diff(y,axis=0));dif=d.mean((1,2))
sheet=Image.new('RGB',(540,640))
for k,j in enumerate(np.linspace(0,N-1,24,dtype=int)):sheet.paste(Image.fromarray(frames[j]),(90*(k%6),160*(k//6)))
sheet.save(out/'phone.jpg',quality=95)
info=dict(file=p.name,dimensions=[v['width'],v['height']],fps=fps,frames=N,seconds=N/fps,luma=round(float(y.mean()),1),active_pairs=int(np.sum(dif>.25)),black_frames=int(np.sum(y.mean((1,2))<4)),median_changed_pct=round(float(np.median((d>16).mean((1,2)))*100),2),largest_picture_changes_s=sorted(round((int(x)+1)/fps,3) for x in dif.argsort()[-5:]),audio=False)
if any(x['codec_type']=='audio' for x in streams):
 log=subprocess.run(['ffmpeg','-hide_banner','-i',str(p),'-vn','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr.split('Summary:')[-1]
 info.update(audio=True,lufs=re.findall(r'I:\s+([-\d.]+)',log),peak_dbtp=re.findall(r'Peak:\s+([-\d.]+)',log))
 a=np.frombuffer(run('ffmpeg','-v','error','-i',str(p),'-ac','1','-ar','12000','-f','f32le','-'),np.float32)
 rms=10*np.log10(1e-10+(a[:len(a)//120*120].reshape(-1,120)**2).mean(1))
 np.savetxt(out/'level_10ms.csv',np.c_[np.arange(len(rms))/100,rms],delimiter=',',header='seconds,rms_db',fmt='%.2f')
(out/'metrics.json').write_text(json.dumps(info,indent=2));print(info)
