"""Normalize dialogue in the encoded master with an AAC safety margin."""
import subprocess,json
from pathlib import Path
def normalize(path,peak=-2.5,limit=False):
    base=['ffmpeg','-v','info','-i',str(path)]
    log=subprocess.run(base+['-vn','-af','loudnorm=I=-14:TP={peak}:LRA=8:print_format=json'.format(peak=peak),'-f','null','-'],capture_output=True,text=True,check=True).stderr
    data=json.loads(log[log.rindex('{'):log.rindex('}')+1])
    opts='loudnorm=I=-14:TP={peak}:LRA=8:linear=true:measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:measured_thresh={input_thresh}:offset={target_offset}'.format(peak=peak,**data)
    if limit:
        gain=-12.5-float(data['input_i'])
        opts=f'volume={gain}dB,aresample=96000,alimiter=limit=0.68:attack=5:release=80:level=false:latency=true,aresample=48000'
    new=path.with_name('normalized.mp4')
    subprocess.run(['ffmpeg','-v','error','-i',str(path),'-c:v','copy','-af',opts,'-ar','48000','-ac','1','-c:a','aac','-b:a','160k','-movflags','+faststart',str(new)],check=True)
    new.replace(path)
