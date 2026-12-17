import numpy as np,cv2,glob,json
res={}
for p in sorted(glob.glob('preview/baked*.png')):
 n=int(p[-8:-4])-1
 from pathlib import Path
 f=Path('frames/%04d.png'%n)
 if not f.exists():continue
 im=cv2.imread(str(f));r=cv2.imread(p)
 err=cv2.absdiff(im,r)
 res[n]={'mean_absolute_8bit_error':round(float(err.mean()),5),'pct_over_10':round(float(100*(err>10).mean()),4)}
print(res)
json.dump(res,open('comparison/blend_check.json','w'),indent=1)
