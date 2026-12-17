"""Audit and package a local graphic production. Reference clips are excluded."""
from pathlib import Path
from zipfile import ZipFile,ZIP_STORED,ZIP_DEFLATED
import sys,json,hashlib,subprocess,re
from produce import validate,require,here
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pack(root):
    root=Path(root).resolve();m=root/'master'
    source=root/'scene.json';d=json.loads(source.read_text());validate(d)
    files=[]
    for version in ('preview','master'):
        p=root/version;rec=json.loads((p/'receipt.json').read_text())
        require(digest(source)==digest(p/'scene.json'),'render the current scene first')
        for name,h in rec['files'].items():
            f=(p/name).resolve()
            require(p in f.parents and digest(f)==h,'missing or changed file '+name)
        if version=='preview':fp=rec['fingerprint']
        else:require(fp==rec['fingerprint'],'preview/master version mismatch')
    qc=json.loads((m/'qa/metrics.json').read_text())
    require(qc['dimensions']==[1080,1920] and qc['frames']==d['frames'] and qc['audio'] and not qc['black_frames'],'master fails QC')
    frames=subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,duration','-of','json',str(m/'film.mp4')])
    streams=json.loads(frames)['streams']
    require({s['codec_name'] for s in streams}=={'h264','aac'} and all(abs(float(s['duration'])-d['frames']/30)<.05 for s in streams),'A/V duration mismatch')
    review=root/'PREVIEW_REVIEW.md'
    require(review.is_file() and len(review.read_text().strip())>90,'write a specific visual review before packaging')
    files=[source,review,m/'film.mp4',m/'silent.mp4',m/'locked.png',m/'qa/phone.jpg',m/'qa/metrics.json',m/'film.contact.png']
    for optional in ['master/captions.srt','master/dialogue.npz','brief.txt','direction.json']:
        if (root/optional).is_file():files.append(root/optional)
    require(all(root in f.resolve().parents for f in files),'unexpected external file')
    name=root/(root.name+'-'+digest(m/'film.mp4')[:10]+'.zip')
    tmp=name.with_suffix('.partial')
    with ZipFile(tmp,'w') as z:
        for p in files:z.write(p,p.relative_to(root),compress_type=ZIP_STORED if p.suffix=='.mp4' else ZIP_DEFLATED)
        z.writestr('SHA256SUMS.txt',''.join(digest(p)+'  '+str(p.relative_to(root))+'\n' for p in files))
        z.writestr('REBUILD.txt','Edit scene.json in a new episode folder under the local Lantern & Ink repair studio. Run ./studio/run projects/slug/scene.json then repeat with --final. Local rig, dependencies and optional Piper voice required. This bundle contains no archive footage.\n')
    with ZipFile(tmp) as z:require(z.testzip() is None,'archive verification failed')
    tmp.replace(name);print('Verified',name)
if __name__=='__main__':pack(sys.argv[1])
