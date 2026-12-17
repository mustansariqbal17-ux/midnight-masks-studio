import numpy as np
r=np.loadtxt('comparison/rig.csv',skiprows=1,delimiter=',')
d=np.linalg.norm(np.diff(r[:,3:].reshape(-1,4,5)[:,:,:3],axis=0),axis=-1)
print('Overall maximum hand travel in each shot')
for n in range(1,24):
 ids=np.where((np.diff(r[:,2])==0)&(r[:-1,2]==n))[0];i=ids[d[ids].max(axis=1).argmax()]
 print(n,i,d[i].round(3))
