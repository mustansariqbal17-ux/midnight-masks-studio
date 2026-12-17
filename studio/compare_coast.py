"""Compare like-for-like decoded proxies with the E3 film medians. No reference video is copied."""
import cv2,csv,subprocess,json,statistics as st,sys
from pathlib import Path
import numpy as np
p=Path(sys.argv[1])
refs=[r for r in csv.DictReader((Path(__file__).parent/'archive/library.csv').open()) if r['era']=='E3']
q=json.loads((p/'qa/metrics.json').read_text())
shots=json.loads((p/'timeline.json').read_text())
frames=subprocess.check_output(['ffmpeg','-v','error','-i',str(p/'master.mp4'),'-vf','scale=108:192:flags=fast_bilinear','-fps_mode','passthrough','-pix_fmt','bgr24','-f','rawvideo','-'])
values=[];prev=None
for frame in np.frombuffer(frames,'uint8').reshape(-1,192,108,3):
    g=cv2.cvtColor(cv2.resize(frame,(90,160),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
    values.append((g.mean(),g.std(),(cv2.Canny(g,60,150)>0).mean()*100,(cv2.absdiff(g,prev if prev is not None else g)>16).mean()*100))
    prev=g
assert len(values)==q['frames']
film=dict(zip(['luma','contrast','edge_pct','movement_pct'],map(st.median,zip(*values))))
film['seconds']=q['seconds']
film['wps']=sum(len(row[-1].split()) for row in shots)/q['seconds']
results={k:[round(float(v),2),round(st.median(float(x[k]) for x in refs),2)] for k,v in film.items()}
print(results)
(p/'qa/benchmark.json').write_text(json.dumps({'columns':['master','median of E3 group'],'references':len(refs),'measures':results,'note':'Descriptive only. Pixel change includes camera, subtitles and weather.'},indent=2))
from PIL import Image,ImageDraw
actions=[(a,b) for a,b in zip(shots,shots[1:]+[[q['frames']]]) if a[1] in ('switch','lens','sailor','dark','relief','jump','trip','turn','reach','lift','finish')]
if actions:
    im=Image.new('RGB',(648,len(actions)*192))
    array=np.frombuffer(frames,'uint8').reshape(-1,192,108,3)
    for j,(a,b) in enumerate(actions):
        for i,t in enumerate([.06,.23,.36,.48,.58,.82]):
            k=a[0]+int(t*(b[0]-a[0]))
            im.paste(Image.fromarray(array[k,:,:,::-1]),(i*108,j*192))
            ImageDraw.Draw(im).text((108*i+3,192*j+4),str(k),'white',stroke_width=1,stroke_fill='black')
    im.save(p/'qa/actions.jpg',quality=95)
