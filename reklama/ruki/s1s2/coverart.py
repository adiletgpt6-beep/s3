"""coverart.py : the parts of the covers cut out of the pictures of the sites -> cov/*.png (once), and the phone in the hand with a screen: coverart.py phone SCREEN OUT"""
import cv2,numpy as np,sys,os
R='/home/user/'
def sm(a,b,x): k=np.clip((x-a)/(b-a),0,1);return k*k*(3-2*k)
if sys.argv[1]=='phone':
    T=np.load('T.npy').astype('f4');c=T.mean(0);TB=((T-c)*[1.022,1.012]+c).astype('f4');K=1.5
    m=cv2.imread('ha/300.png',-1).astype('f4')/255;m[...,:3]*=m[...,3:];m=cv2.resize(m,None,fx=K,fy=K,interpolation=cv2.INTER_CUBIC).clip(0,1)
    s=cv2.imread(sys.argv[2]).astype('f4')/255;u=int(float(sys.argv[4] if len(sys.argv)>4 else 0)*len(s));s=np.roll(s,-u,0);s[len(s)-u:]=s[len(s)-u-1:len(s)-u];h,w=s.shape[:2]
    if len(sys.argv)>5:  # S2: the hall without the couple in the upper part: they step out of the screen themselves
        b=cv2.imread(R+'s2/public/media/hall/hall.webp').astype('f4')/255;q=h/b.shape[0];b=cv2.resize(b,None,fx=q,fy=q,interpolation=cv2.INTER_CUBIC);x=(b.shape[1]-w)//2;b=np.roll(b,-u,0)[:,x:x+w]*.8;k=sm(.27,.40,np.mgrid[0:h,0:w][0]/h)[...,None].astype('f4');s=b*(1-k)+s*k
    H=cv2.getPerspectiveTransform(np.array([[0,0],[w,0],[w,h],[0,h]],'f4'),TB*K)
    o=(m.shape[1],m.shape[0]);l=cv2.warpPerspective(s,H,o,flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE).clip(0,1);k=cv2.warpPerspective(np.ones((h,w),'f4'),H,o)[...,None]
    a=m[...,3:];rgb=l*k*(1-a)+m[...,:3];al=k*(1-a)+a;cv2.imwrite(sys.argv[3],(np.dstack([rgb/np.maximum(al,1e-3),al]).clip(0,1)*255).astype('u1'))
else:
    os.makedirs('cov',exist_ok=True)
    q=cv2.imread(R+'s1/public/media/s1/scene-rings-720.webp');h,w=q.shape[:2];y=np.mgrid[0:h,0:w][0]
    a=np.zeros((h,w),'f4');cv2.fillPoly(a,[np.array([[256,886],[466,886],[474,1100],[250,1100]])],1);a=np.maximum(cv2.GaussianBlur(a,(0,0),2),sm(965,1030,y).astype('f4'))
    cv2.imwrite('cov/box.png',np.dstack([q,(a*255).astype('u1')])[880:])
    c=cv2.imread(R+'s2/public/media/hall/couple.webp');cv2.imwrite('cov/couple.png',np.dstack([c[:1280],cv2.GaussianBlur(c[1280:,:,0],(0,0),.7)]))
