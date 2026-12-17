"""Small animation previews. Use the project venv. No source media required."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess, wave
from PIL import Image
import numpy as np

def render(draw, cues, output, frames=150, fps=30, width=360, height=640, contact=75):
    """draw(frame) -> PIL image. cues = [(frame_index, mono float samples at 48 kHz), ...]."""
    out=Path(output).resolve()
    if out.exists():raise FileExistsError(out)
    if not 0<=contact<frames:raise ValueError('Contact outside frame range')
    out.parent.mkdir(exist_ok=True,parents=True)
    rate=48000
    mix=np.zeros(round(frames*rate/fps))
    for f,samples in cues:
        if f<0 or f>=frames:raise ValueError('Audio cue outside timeline')
        a=round(f*rate/fps)
        b=min(a+len(samples),len(mix))
        mix[a:b]+=samples[:b-a]
    if not np.isfinite(mix).all():raise ValueError('Invalid samples')
    mix*=min(1,.69/max(1e-8,float(np.max(np.abs(mix)))))
    indices=sorted(set(max(0,min(frames-1,contact+j)) for j in range(-6,7)))
    strip=Image.new('RGB',(108*len(indices),192))
    with TemporaryDirectory(dir=out.parent) as tmp:
        tmp=Path(tmp)
        with wave.open(str(tmp/'mix.wav'),'wb') as w:
            w.setparams((1,2,rate,0,'NONE','NONE'))
            w.writeframes((mix*32767).astype('<i2').tobytes())
        args=['ffmpeg','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{width}x{height}','-r',str(fps),'-i','-','-i',str(tmp/'mix.wav'),'-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',str(tmp/'proof.mp4')]
        with subprocess.Popen(args,stdin=subprocess.PIPE) as proc:
            for j in range(frames):
                im=draw(j).convert('RGB').resize((width,height),Image.Resampling.LANCZOS)
                if j in indices:strip.paste(im.resize((108,192)),(indices.index(j)*108,0))
                proc.stdin.write(im.tobytes())
            proc.stdin.close()
            if proc.wait():raise RuntimeError('video encode failed')
        (tmp/'proof.mp4').rename(out)
    strip.save(out.with_suffix('.contact.png'))
