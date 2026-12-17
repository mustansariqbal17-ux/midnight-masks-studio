"""Word timestamps for the fresh narration using the local faster-whisper base.en model (offline)."""
import glob, json, subprocess, numpy as np
from faster_whisper import WhisperModel
m = WhisperModel(glob.glob('../../raw/models/models--Systran--faster-whisper-base.en/snapshots/*')[0], device='cpu', compute_type='int8', cpu_threads=4)
raw = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-i', 'audio/read.wav', '-ar', '16000', '-f', 'f32le', '-'])
s, _ = m.transcribe(np.frombuffer(raw, dtype='float32'), word_timestamps=True, initial_prompt=' '.join(x[2] for x in json.load(open('lines.json'))))
ws = [[round(w.start, 3), round(w.end, 3), w.word.strip()] for a in s for w in a.words]
json.dump(ws, open('aligned.json', 'w'))
print(len(ws), 'words;', 'script words:', sum(len(l.split()) for _, _, l in json.load(open('lines.json'))))
print(' '.join(w[2] for w in ws))
