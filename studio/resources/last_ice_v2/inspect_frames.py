from finish import *
import sys
ts=list(map(float,sys.argv[1:]))
out=np.zeros((((len(ts)+7)//8)*240,1080,3),np.uint8)
for i,t in enumerate(ts):
 f=round(t*24);im=cv2.imread('frames/%04d.png'%f)
 if im is None:continue
 overlay(im,f/24)
 a=cv2.resize(im,(135,240),interpolation=cv2.INTER_AREA)
 cv2.putText(a,str(t),(3,16),0,.4,(10,10,10),2);cv2.putText(a,str(t),(3,16),0,.4,(255,255,255),1)
 x,y=i%8*135,i//8*240;out[y:y+240,x:x+135]=a
cv2.imwrite('preview/verify.jpg',out)
