"""Compare coded impact markers with the decoded local audio envelope."""
from pathlib import Path
import json,sys,numpy as np
folder=Path(sys.argv[1]);d=json.loads((folder/'scene.json').read_text())
r=np.loadtxt(folder/'qa/level_10ms.csv',delimiter=',')
for f,typ in d['sounds']:
 t=f/30
 w=r[(r[:,0]>=t-.01)&(r[:,0]<t+.067)]
 if len(w)==0:raise ValueError(f'missing audio window {f}')
 i=np.argmax(w[:,1])
 print(f'{f:3} {typ:7}: peak {w[i,1]:.1f} dB RMS at {w[i,0]:.2f}s ({(w[i,0]-t)*30:+.1f} frames)')
 if w[i,1]<-60:raise ValueError('silent contact region')
