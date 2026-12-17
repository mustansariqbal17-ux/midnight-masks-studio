"""Stage only approved deliverables locally. No network operations."""
from pathlib import Path
import json,hashlib,zipfile,shutil
p=Path(__file__).resolve().parents[1]/'projects/city-bank-heist/performance_work'
d=p/'release'
d.mkdir(exist_ok=True)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
review=json.loads((p/'qa/review.json').read_text())
technical=json.loads((p/'qa/technical/metrics.json').read_text())
if not all(review['checks'].values()) or technical['verdict']!='PASS' or review['master_sha256']!=sha(p/'film.mp4'):
    raise SystemExit('Review failed or stale. Recheck the encoded master.')
items=['midnight-masks-v2.mp4','midnight-masks-v2.srt','midnight-masks-v2-edit-kit.zip']
shutil.copyfile(p/'film.mp4',d/items[0])
shutil.copyfile(p/'captions.srt',d/items[1])
with zipfile.ZipFile(d/items[2],'w',compression=zipfile.ZIP_DEFLATED) as z:
    for f in ['performance.blend','mix_master.wav','script.txt','captions.srt','captions.json','review_ranges.json','alignment.json','timing.json','qa/phone.jpg','qa/acting.jpg','qa/metrics.json','qa/review.json','qa/technical/metrics.json']:
        z.write(p/f,f)
with zipfile.ZipFile(d/items[2]) as z:
    if z.testzip():raise SystemExit('Corrupt archive')
(d/'SHA256SUMS.txt').write_text(''.join(sha(d/f)+'  '+f+'\n' for f in items))
