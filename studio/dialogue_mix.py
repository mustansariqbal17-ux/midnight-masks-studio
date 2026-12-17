"""Local speech mastering and timing. Rows use 30 fps. Arrays are 48kHz."""
import numpy as np,subprocess
from scipy.signal import butter,sosfilt,resample_poly
from scipy.ndimage import uniform_filter1d
from piper_tts import PiperVoice,SynthesisConfig

def record(model,lines,rows,bed):
    if len(lines)!=len(rows):raise ValueError('One spoken line per beat required')
    narrator=PiperVoice.load(str(model))
    mono=np.zeros(len(bed),dtype='f')
    speech=[];caps=[];timings=[]
    for row,line in zip(rows,lines):
        start=row['line_start']
        room=(row['line_end']-start)*1600
        raw=np.concatenate([c.audio_float_array for c in narrator.synthesize(line,SynthesisConfig(length_scale=.965,noise_scale=.34,noise_w_scale=.39))])
        active=np.flatnonzero(abs(raw)>.006)
        raw=raw[max(0,active[0]-650):active[-1]+1000]
        a=resample_poly(raw,48000,narrator.config.sample_rate)
        speed=max(.94,len(a)/(room-1800))
        if speed>1.25:raise ValueError('Shorten line before rendering: '+line)
        if speed>1.001 or speed<.999:
            res=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar','48000','-i','-','-af',f'atempo={speed:.5f}','-f','f32le','-'],input=a.astype('<f4').tobytes(),capture_output=True,check=True)
            a=np.frombuffer(res.stdout,'<f4')
        a=sosfilt(butter(2,78,fs=48000,btype='highpass',output='sos'),a)
        a+=.21*sosfilt(butter(2,[1650,4200],btype='bandpass',fs=48000,output='sos'),a)
        rms=np.sqrt(np.maximum(0,uniform_filter1d(a*a,4800)))
        a*=np.clip((.092/(rms+.005))**.46,.52,1.7)
        a*=.129/max(np.sqrt(np.mean(a*a)),.0001)
        a=.89*np.tanh(a/.89)
        a[-380:]*=np.linspace(1,0,380)
        j=start*1600
        if len(a)>room+1000 or np.any(mono[j:j+len(a)]):raise ValueError('voice overlap: '+line)
        mono[j:j+len(a)]=a;speech.append((start,a))
        timings.append([start,round(len(a)/48000,3),round(speed,3)])
        words=line.split();weights=np.cumsum([0]+[len(w)+3 for w in words])
        for k in range(0,len(words),2):caps.append((start+int(len(a)/1600*weights[k]/weights[-1]),' '.join(words[k:k+2]).upper()))
    envelope=uniform_filter1d(abs(mono),7200)
    duck=uniform_filter1d(np.clip(envelope*26,0,1),4800)
    mix=bed*(1-.51*duck[:,None])+mono[:,None]
    return mix.astype('f'),speech,caps,timings
