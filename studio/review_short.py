"""Review an English vertical 30fps Short. No network or publication."""
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
import argparse,json,sys,subprocess,hashlib,re,difflib
from faster_whisper import WhisperModel

def main():
    a=argparse.ArgumentParser()
    a.add_argument('folder',type=Path,help='contains film.mp4, captions.srt, script.txt, review_ranges.json')
    args=a.parse_args();p=args.folder.resolve();movie=p/'film.mp4'
    qa=p/'qa';qa.mkdir(exist_ok=True)
    subprocess.run([sys.executable,str(Path(__file__).with_name('preview_check.py')),str(movie),str(qa)],check=True)
    q=json.loads((qa/'metrics.json').read_text())
    def words(sentence):return re.findall(r'[a-z0-9]+',sentence.lower())
    cues=(p/'captions.srt').read_text().strip().split('\n\n')
    def ts(t):
        h,m,s,ms=map(int,re.split('[:,]',t));return ((h*60+m)*60+s)*1000+ms
    intervals=[];titles=[]
    for cue in cues:
        _,time,*text=cue.splitlines()
        intervals.append(tuple(ts(t) for t in time.split(' --> ')));titles.extend(text)
    script=words((p/'script.txt').read_text())
    ranges=json.loads((p/'review_ranges.json').read_text())
    shots=Image.new('RGB',(6*162,288*len(ranges)))
    for j,(kind,start,end) in enumerate(ranges):
        if not (0<=start<end<=q['frames']):raise ValueError(kind)
        indices=np.linspace(start,end-1,6,dtype=int)
        cmd=['ffmpeg','-v','error','-ss',str(start/30),'-i',str(movie),'-frames:v',str(end-start),'-vf','scale=162:288:flags=area','-pix_fmt','rgb24','-f','rawvideo','-']
        frames=np.frombuffer(subprocess.check_output(cmd),np.uint8).reshape(-1,288,162,3)
        for k,f in enumerate(indices):
            frame=Image.fromarray(frames[f-start])
            ImageDraw.Draw(frame).text((4,3),f'{kind} {f}',fill='white',stroke_fill='black',stroke_width=1)
            shots.paste(frame,(162*k,288*j))
    shots.save(qa/'acting.jpg',quality=95)
    root=Path(__file__).resolve().parents[1]
    models=root/'models'
    folder=models/'whisper-base.en'
    if not (folder/'model.bin').exists():
        folder=next(models.glob('**/models--Systran--faster-whisper-base.en/snapshots/*'))
    wm=WhisperModel(str(folder),device='cpu',compute_type='int8',local_files_only=True,cpu_threads=4)
    audio=subprocess.check_output(['ffmpeg','-v','error','-i',str(movie),'-vn','-ac','1','-ar','16000','-f','f32le','-'])
    segs,_=wm.transcribe(np.frombuffer(audio,'<f4'),language='en',beam_size=4,condition_on_previous_text=False)
    heard=words(' '.join(seg.text for seg in segs))
    seq=difflib.SequenceMatcher(None,script,heard,autojunk=False)
    uncertain=[(script[i:j],heard[k:l]) for t,i,j,k,l in seq.get_opcodes() if t!='equal']
    checks=dict(format=q['dimensions']==[1080,1920] and q['fps']==30,frames=40<=q['seconds']<=60 and not q['black_frames'],
                sound=q['audio'] and -16<=float(q['lufs'][0])<=-12 and float(q['peak_dbtp'][0])<=-1.5,
                captions=script==words(' '.join(titles)) and all(0<=x<y<=q['seconds']*1000+1 and y-x>=333 for x,y in intervals) and all(a[1]<=b[0] for a,b in zip(intervals,intervals[1:])),
                evidence=bool(ranges),transcription=seq.ratio()>=.92)
    report=dict(master_sha256=hashlib.sha256(movie.read_bytes()).hexdigest(),checks=checks,words=len(script),caption_count=len(cues),asr_similarity=round(seq.ratio(),4),listen_for=uncertain,review='Technical checks only. Inspect images and listen before artistic approval.')
    print(report);(qa/'review.json').write_text(json.dumps(report,indent=2))
    if not all(checks.values()):sys.exit(1)
if __name__=='__main__':main()
