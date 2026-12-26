"""layer.py SITE LANG : the phrase and the order line as whole-frame pictures -> w_SITE/L_cap.png, L_pill.png"""
import cv2,numpy as np,sys
s,l=sys.argv[1:3]
def pm(q): return np.dstack([q[...,:3]*q[...,3:],q[...,3]])
def put(q,y,f):
    a=np.zeros((1920,1080,4),'f4');a[y:y+q.shape[0]]=q;k=np.maximum(a[...,3:],1e-4);cv2.imwrite(f,(np.dstack([np.clip(a[...,:3]/k,0,1),a[...,3]])*255+.5).astype('u1'))
c=pm(cv2.imread(f'w_{s}/cap_{l}.png',-1).astype('f4')/255);h,w=int(round(c.shape[0]*.84)),int(round(1080*.84));q=np.zeros((h,1080,4),'f4');q[:,(1080-w)//2:(1080-w)//2+w]=cv2.resize(c,(w,h),interpolation=cv2.INTER_AREA)
put(q,118,f'w_{s}/{l}_cap.png');put(pm(cv2.imread(f'pill_{l}.png',-1).astype('f4')/255),331,f'w_{s}/{l}_pill.png')
