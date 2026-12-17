"""Search all reference records locally and return a compact directing brief."""
from pathlib import Path
import argparse,csv,re,json
p=argparse.ArgumentParser()
p.add_argument('query',nargs='+')
p.add_argument('--era',choices=['E1','E2','E3'])
p.add_argument('--limit',type=int,default=3,choices=range(1,7))
a=p.parse_args()
root=Path(__file__).resolve().parent/'archive'
rows=list(csv.DictReader((root/'library.csv').open()))
terms=set(re.findall(r'[a-z0-9]+',' '.join(a.query).lower()))
# Expand common actions to related staging vocabulary.
for trigger,other in [('jar','stuck resistance lid'),('grip','hand contact'),('cat','animal chase'),('emotion','loss relief'),('thriller','suspicion dread')]:
 if trigger in terms:terms.update(other.split())
def score(r):
 text=' '.join(r[k] for k in ['title','mechanism','emotion','staging','family','foley_proposal']).lower()
 return sum(1 for t in terms if re.search(r"\b"+re.escape(t),text))
hits=[r for r in rows if (not a.era or r['era']==a.era) and score(r)]
print(len(rows),'searched,',len(hits),'matches. Editorial notes and estimated event times. Verify against local media.')
for r in sorted(hits,key=score,reverse=True)[:a.limit]:
 i=r['id'];tr=json.loads((root/'transitions'/(i+'.json')).read_text())
 print(f"{r['era']} #{r['rank']} {i} • {r['title']} • {r['seconds']}s • {r['wps']} words/s • {r['mix_lufs']} LUFS")
 print(r['mechanism'],r['staging'],r['emotion'],sep=' / ')
 print('Proposed Foley',r['foley_proposal'],'| first changes',tr['event_times'][:4])
 print('studio/archive/records/'+i+'.md','|','studio/archive/strips/'+i+'.jpg')
