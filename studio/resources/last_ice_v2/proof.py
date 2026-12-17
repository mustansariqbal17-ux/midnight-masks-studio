import cv2,numpy as np,sys
from finish import overlay,grade
cv2.setNumThreads(2)
fs=list(map(int,sys.argv[1:]))
dest=np.zeros((288*((len(fs)+5)//6),162*6,3),np.uint8)
for i,f in enumerate(fs):
 a=cv2.imread('frames/%04d.png'%f)
 if a is None:continue
 a=grade(a);overlay(a,f/30);a=cv2.resize(a,(162,288),interpolation=3)
 cv2.putText(a,str(f),(4,16),0,.4,(0,0,0),2);cv2.putText(a,str(f),(4,16),0,.4,(255,255,255),1)
 x=i%6*162;y=i//6*288;dest[y:y+288,x:x+162]=a
cv2.imwrite('preview/proof.jpg',dest)
