import json,subprocess
from pathlib import Path
import numpy as np
r=json.loads(Path('verification.json').read_text())
for k,v in r.items():
 assert not v['black'] and v['decoded']==1235
 assert v['streams'][0]['r_frame_rate']=='30/1'
 print(k,v['decoded'],v['exact_repeats'][:15])
q=json.loads(Path('comparison/blend_check.json').read_text())
assert len(q)==11
print('largest source frame difference',max(x['mean_absolute_8bit_error'] for x in q.values()))
print('captions',len(json.load(open('captions.json'))))
assert len(Path('comparison/timeline.csv').read_text().splitlines())==1236
