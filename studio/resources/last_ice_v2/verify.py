import cv2,json,numpy as np,subprocess,hashlib
from pathlib import Path
cv2.setNumThreads(2)
reports={}
for file in ['The Last Ice.mp4','Silent.mp4']:
 meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=width,height,duration,codec_name,r_frame_rate,nb_frames,sample_rate','-of','json',file]))
 cap=cv2.VideoCapture(file);n=0;still=[];black=[];last=None;out=[]
 while True:
  ok,f=cap.read()
  if not ok:break
  assert f.shape==(1920,1080,3)
  im=cv2.resize(f,(180,320),interpolation=cv2.INTER_AREA)
  if im.mean()<6:black.append(n)
  if last is not None and np.array_equal(im,last):still.append(n)
  if n in (18,53,92,167,262,332,391,482,561,622,712,890,963,1063,1125,1209):out.append(im)
  last=im;n+=1
 cap.release()
 assert n==1235 and not black
 if file.startswith('The'):
  assert abs(float(meta['streams'][1]['duration'])-n/30)<.05
  cv2.imwrite('Storyboard.jpg',np.vstack([np.hstack(out[i:i+4]) for i in range(0,16,4)]))
 reports[file]=dict(decoded=n,black=black,exact_repeats=still,streams=meta['streams'],sha256=hashlib.sha256(Path(file).read_bytes()).hexdigest())
print(reports)
Path('verification.json').write_text(json.dumps(reports,indent=2))
