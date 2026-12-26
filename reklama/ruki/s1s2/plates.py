"""plates.py : a room of its own behind the hands for each site, from the pictures of the site -> plate_s1.png, plate_s2.png (1296x2304). plate_s3.png is the light hall with white roses (p_day.png)."""
import cv2,numpy as np
R='/home/user/'
def cover(f,w=1296,h=2304,x=.5,y=.5,z=1.):
    a=cv2.imread(f).astype('f4')/255;k=max(w/a.shape[1],h/a.shape[0])*z;a=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC);X=int((a.shape[1]-w)*x);Y=int((a.shape[0]-h)*y);return np.clip(a[Y:Y+h,X:X+w],0,1)
def bokeh(b,r):
    # a lens blur: the small lights open into soft discs
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(r,r)).astype('f4');return np.clip(cv2.filter2D(b**2.4,-1,k/k.sum()),0,None)**(1/2.4)
def lay(b,f,x,y,w,al=1.,blur=0,flip=False,rot=0):
    q=cv2.imread(f,-1).astype('f4')/255;q=q[:,::-1] if flip else q;q=np.dstack([q[...,:3]*q[...,3:],q[...,3]]);k=w/q.shape[1];q=cv2.resize(q,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC)
    p=60;q=cv2.copyMakeBorder(q,p,p,p,p,cv2.BORDER_CONSTANT);h,ww=q.shape[:2]
    if rot: q=cv2.warpAffine(q,cv2.getRotationMatrix2D((ww/2,h/2),rot,1),(ww,h))
    q=cv2.warpAffine(q,np.float32([[1,0,x-p],[0,1,y-p]]),(b.shape[1],b.shape[0]))
    if blur: q=cv2.GaussianBlur(q,(0,0),blur)
    q=np.clip(q*al,0,1);return b*(1-q[...,3:])+q[...,:3]
def lift(b,g,m,tint):
    # to the light: the darks come up in the colour of the site
    b=b**g;return b*(1-m)+m*np.array(tint,'f4')
yy=np.linspace(0,1,2304,dtype='f4')[:,None,None]
# S1 the rose garden at sunset
b=bokeh(cover(R+'s1/public/media/s1/scene-garden-720.webp',z=1.0),15);b=lift(b,.62,.26,(.90,.80,1.0));b=b+np.exp(-((yy-.36)/.17)**2)*np.array([.06,.09,.12],'f4')
b=lay(b,R+'s1/public/media/s1/roses-left.webp',60,1880,520,.96,4.);b=lay(b,R+'s1/public/media/s1/roses-right.webp',720,1880,520,.96,4.)
cv2.imwrite('plate_s1.png',(np.clip(b,0,1)*255).astype('u1'))
# S2 the palace and the lemon trees at noon
b=bokeh(cover(R+'s2/public/media/world/day.webp'),21);b=lift(b,.80,.20,(.86,.95,1.0))
b=lay(b,R+'s2/public/media/world/garland.webp',84,176,1128,1.,2.6)
cv2.imwrite('plate_s2.png',(np.clip(b,0,1)*255).astype('u1'))
# S3 the light hall with the ring of roses
b=np.clip(cv2.resize(cv2.imread('p_day.png'),(1296,2304),interpolation=cv2.INTER_CUBIC).astype('f4')/255,0,1)**1.12;b=bokeh(b,17)*np.array([1.10,1.02,.97],'f4');hot=np.clip(b.min(2)-.52,0,1);b=b+cv2.GaussianBlur(hot,(0,0),50)[...,None]*np.array([.35,.6,.8],'f4')*.25
cv2.imwrite('plate_s3.png',(np.clip(b,0,1)*255).astype('u1'))
