import numpy as np,json,glob
from scipy.io import wavfile
from piper_tts import PiperVoice,SynthesisConfig
lines=[
"She wrapped her ice in a winter scarf.",
"The other lemonade seller laughed.",
"He bet his last gold coin hers would melt first.",
"So they took two equal blocks,",
"set them side by side in the shade,",
"and waited for the six o'clock ferry.",
"By five, his tray was filling with water.",
"Then he spotted a puddle under her scarf.",
"He reached for the coin.",
"But look where that water was coming from.",
"His tray was leaking!",
"The counter tilted just enough to send it her way.",
"And that scarf? The air trapped between the fibers slowed the heat getting in.",
"When the ferry bell rang,",
"he had a warm drink.",
"She had enough ice for two.",
"He handed over his last coin.",
"She handed back an ice cold lemonade."
]
v=PiperVoice.load(glob.glob('../../assets/voice/piper/*/*.onnx')[0])
rate=v.config.sample_rate
audio=np.zeros(int(rate*.08)); times=[]
for i,line in enumerate(lines):
 a=np.concatenate([x.audio_float_array for x in v.synthesize(line,SynthesisConfig(length_scale=.94,noise_scale=.51,noise_w_scale=.54))])
 b=np.where(abs(a)>.012)[0];a=a[max(0,b[0]-400):b[-1]+800]
 start=len(audio)/rate
 audio=np.r_[audio,a,np.zeros(int(rate*(.25 if i in [1,5,8,10,13,14,15,16] else .10)))]
 times.append([round(start,3),round(start+len(a)/rate,3),line])
print(times)
wavfile.write('audio/read.wav',rate,(audio*28000).astype('int16'))
json.dump(times,open('lines.json','w'),indent=1)
