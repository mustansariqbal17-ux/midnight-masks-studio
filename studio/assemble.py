"""Join reviewed independent scene masters or previews with frame-aligned audio."""
import argparse,json,subprocess,sys,tempfile,re,hashlib,time
from pathlib import Path
from produce import stamp,make,require,here
def assemble(book,final):
    folder=book.resolve().parent
    paths=[(folder/name).resolve() for name in json.loads(book.read_text())['scenes']]
    require(len(paths)>1 and len(set(p.parent for p in paths))==len(paths),'use at least two distinct scene folders')
    require(all(folder in p.parents and p.name=='scene.json' for p in paths),'use a scene.json in each episode subfolder')
    rev='master' if final else 'preview'
    inputs=[];filters=[];captions=[];offset=0;parts=[];strip=[]
    for j,p in enumerate(paths):
        make(p,final)
        sub=p.parent/rev
        frames=json.loads(p.read_text())['frames']
        inputs+=['-i',str(sub/'film.mp4')]
        filters.append(f'[{j}:v]setpts=PTS-STARTPTS[v{j}];[{j}:a]aresample=48000,apad,atrim=end_sample={frames*1600},asetpts=PTS-STARTPTS[a{j}]')
        parts.append(f'[v{j}][a{j}]')
        cap=sub/'captions.srt'
        if cap.exists():
            for block in cap.read_text().strip().split('\n\n'):
                num,ts,words=block.split('\n',2)
                def shift(m):
                    h,mi,s,ms=map(int,m.groups())
                    return stamp(offset+round((((h*60+mi)*60+s)+ms/1000)*30))
                ts=re.sub(r'(\d+):(\d+):(\d+),(\d+)',shift,ts)
                captions.append(f'{len(captions)+1}\n{ts}\n{words}\n')
        strip.append(dict(scene=str(p.relative_to(folder)),start_frame=offset,frames=frames,hash=json.loads((sub/'receipt.json').read_text())['fingerprint']))
        offset+=frames
    filters.append(''.join(parts)+f'concat=n={len(parts)}:v=1:a=1[v][a]')
    dest=folder/('episode_'+rev)
    with tempfile.TemporaryDirectory(dir=folder) as td:
        out=Path(td);mp4=out/'film.mp4'
        subprocess.run(['ffmpeg','-v','error',*inputs,'-filter_complex',';'.join(filters),'-map','[v]','-map','[a]','-r','30','-c:v','libx264','-crf','16','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',str(mp4)],check=True)
        if captions:
            from engine.finish import normalize
            normalize(mp4)
            (out/'captions.srt').write_text('\n'.join(captions))
        subprocess.run([sys.executable,str(here/'preview_check.py'),str(mp4),str(out/'qa')],check=True)
        m=json.loads((out/'qa/metrics.json').read_text())
        require(m['frames']==offset and m['audio'] and float(m['peak_dbtp'][0])<=-1 and not m['black_frames'],'assembly QC failed, inspect source scenes')
        subprocess.run(['ffmpeg','-v','error','-i',str(mp4),'-an','-c:v','copy',str(out/'silent.mp4')],check=True)
        (out/'timeline.json').write_text(json.dumps(strip,indent=2))
        (out/'sha256.txt').write_text(hashlib.sha256(mp4.read_bytes()).hexdigest()+'  film.mp4\n')
        if dest.exists():dest.rename(dest.with_name(dest.name+'-'+str(time.time_ns())))
        out.rename(dest)
    print(dest/'film.mp4')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('book',type=Path);p.add_argument('--final',action='store_true')
    a=p.parse_args();assemble(a.book,a.final)
