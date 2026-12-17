"""Offline tests. No downloads, publishing or paid services."""
from pathlib import Path
import json,subprocess,sys,tempfile,copy,shutil
from produce import validate
root=Path(__file__).resolve().parent
source={'frames': 105, 'set': 'dusk', 'item': 'star', 'actor': [[0, 164, 232, 0.9, 0, 145, 338, 215, 338], [25, 172, 255, 0.5, -0.8, 145, 361, 215, 361], [40, 180, 217, 1.2, 0, 145, 305, 215, 305], [65, 195, 232, 1.25, 0.3, 74, 340, 292, 340], [104, 175, 241, 1, 1, 119, 371, 238, 389]], 'prop': [[0, 180, 338, 35, 0, 1], [25, 180, 361, 35, 0, 1], [40, 180, 305, 35, 0, 1], [60, 234, 69, 31, 260, 1], [75, 255, 93, 26, 335, 1], [104, 260, 72, 25, 375, 1]], 'grips': [[25, 'left'], [40, 'right']], 'camera': [[0, 180, 320, 1], [30, 180, 287, 1.28], [53, 180, 320, 1]], 'contact': 40, 'sounds': [[40, 'spark'], [75, 'bell']], 'lines': [[0, 'The star slipped away.']]}
def test():
    validate(source)
    for name,value in [('frames',1),('grips',[[0,'unknown']]),('sounds',[[3,'bounce']]),('camera',[[0,180,300,9]]),('prop',[[0,80,20,-5,0,1]]),('actor',[[0,1,2]])]:
        try:validate(dict(source,**{name:value}))
        except ValueError:pass
        else:raise RuntimeError('invalid '+name+' accepted')
    print('Rejected six malformed scenes')
    with tempfile.TemporaryDirectory() as td:
        d=Path(td);f=d/'scene.json';f.write_text(json.dumps(source))
        def run(*args,ok=True):
            v=subprocess.run([str(root/'run'),str(f),*args],capture_output=True,text=True)
            if (v.returncode==0)!=ok:raise RuntimeError(v.stderr)
            return v.stdout
        run('--final',ok=False)
        run()
        if 'cached' not in run():raise RuntimeError('cache miss')
        run('--final')
        metrics=json.loads((d/'master/qa/metrics.json').read_text())
        assert metrics['frames']==105 and metrics['dimensions']==[1080,1920] and metrics['audio']
        assert (d/'master/captions.srt').stat().st_size>25
        (d/'preview/film.mp4').write_bytes(b'bad')
        assert 'cached' not in run()
        f.write_text(json.dumps(dict(source,shirt='#FF9933')))
        run('--final',ok=False)
        print('PASS preview gate, voice, captions, cache hit, corruption recovery, 1080p, revision invalidation')
if __name__=='__main__':test()
