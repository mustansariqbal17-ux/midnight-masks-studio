"""Fresh narration for 'The Mouse That Filled the Theater' — local Piper LJSpeech High model only (no network)."""
import numpy as np, json, glob
from scipy.io import wavfile
from piper_tts import PiperVoice, SynthesisConfig
lines = [
    "Backstage, stagehand Tilly held a paper mouse no bigger than her thumb.",
    "The great Baz swept in and promised the crowd a monster.",
    "The crowd leaned forward. He clicked on the lamp.",
    "Tilly slid her tiny performer down the rail, toward the light.",
    "The closer it crept, the larger its shadow climbed the screen.",
    "A paper mouse now towered over the whole stage.",
    "Nobody had noticed the theatre cat.",
    "She watched that twitching tail, crouched low, shifted her weight, and sprang.",
    "The holder tipped. The paper mouse tumbled out. And the cat landed square in the beam.",
    "Suddenly the monster on the screen had whiskers.",
    "The shadow took a bow, the whole house roared, and the mighty beast licked its paw.",
]
gaps = [0.22, 0.16, 0.42, 0.20, 0.24, 0.50, 0.42, 0.22, 0.34, 0.55, 0.0]
v = PiperVoice.load(glob.glob('../../assets/voice/piper/*/*.onnx')[0])
rate = v.config.sample_rate
audio = np.zeros(int(rate * 0.45)); times = []
for i, line in enumerate(lines):
    a = np.concatenate([x.audio_float_array for x in v.synthesize(line, SynthesisConfig(length_scale=0.93, noise_scale=0.52, noise_w_scale=0.55))])
    b = np.where(abs(a) > 0.012)[0]
    a = a[max(0, b[0] - 350): b[-1] + 500]
    start = len(audio) / rate
    audio = np.r_[audio, a, np.zeros(int(rate * gaps[i]))]
    times.append([round(start, 3), round(start + len(a) / rate, 3), line])
print(json.dumps(times, indent=1))
print("speech end", times[-1][1], "s; total words", sum(len(l.split()) for l in lines))
wavfile.write('audio/read.wav', rate, (np.clip(audio, -1, 1) * 28000).astype('int16'))
json.dump(times, open('lines.json', 'w'), indent=1)
