"""Match original caption text to the rendered speech stem, retaining unknown words."""
from difflib import SequenceMatcher
import numpy as np,re
from scipy.signal import resample_poly
from produce import here
def align(cues,n,refs,model=None):
    from faster_whisper import WhisperModel
    if model is None:
        folder=next((here.parent/'raw/models/models--Systran--faster-whisper-base.en/snapshots').glob('*'))
        model=WhisperModel(str(folder),device='cpu',compute_type='int8',cpu_threads=4,local_files_only=True)
    stem=np.zeros(n*1600,np.float32)
    for f,a in cues:stem[f*1600:f*1600+len(a)]=a
    segs,_=model.transcribe(resample_poly(stem,1,3),language='en',beam_size=1,word_timestamps=True,condition_on_previous_text=False)
    words=[w for seg in segs for w in seg.words]
    norm=lambda w:re.sub('[^a-z]','',w.lower())
    orig=[norm(w) for _,cap in refs for w in cap.split()]
    match=SequenceMatcher(None,orig,[norm(w.word) for w in words],autojunk=False)
    mapping={i+k:round(30*words[j+k].start) for i,j,size in match.get_matching_blocks() for k in range(size)}
    result=[];i=0
    for idx,(f,c) in enumerate(refs):
        pos=mapping.get(i,f)
        if idx==0 or abs(pos-f)>7:pos=f
        result.append((max(result[-1][0]+8 if result else 0,min(pos,n-8*(len(refs)-idx))),c))
        i+=len(c.split())
    return result,dict(aligned=len(mapping),total=len(orig))
