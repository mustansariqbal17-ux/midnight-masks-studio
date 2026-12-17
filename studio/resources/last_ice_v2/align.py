import glob,json
from faster_whisper import WhisperModel
m=WhisperModel(glob.glob('../../raw/models/models--Systran--faster-whisper-base.en/snapshots/*')[0],device='cpu',compute_type='int8',cpu_threads=4)
import subprocess,numpy as np
s,_=m.transcribe(np.frombuffer(subprocess.check_output(['ffmpeg','-loglevel','error','-i','audio/read.wav','-ar','16000','-f','f32le','-']),dtype='float32'),word_timestamps=True,initial_prompt=' '.join(x[2] for x in json.load(open('lines.json'))))
json.dump([[w.start,w.end,w.word.strip()] for a in s for w in a.words],open('aligned.json','w'))
