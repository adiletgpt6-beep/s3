# hands.py : every frame of the stock clip -> hands and phone without the green, always standing in the same place (ha/NNN.png, BGRA)
import numpy as np,cv2,json,sys
from multiprocessing import Pool
cv2.setNumThreads(1)
from scipy.ndimage import median_filter,gaussian_filter1d
W,H=1200,2040   # a little larger than the reel: room for the living camera
P=np.load('P.npy').reshape(-1,4,2)
top=(P[:,0]+P[:,1])/2;off=P-top[:,None]
off=gaussian_filter1d(median_filter(off,size=(25,1,1),mode='nearest'),5,axis=0,mode='nearest')
top=gaussian_filter1d(top,.6,axis=0,mode='nearest');P=off+top[:,None]
C=P.mean(1);ref=P[59]-C[59]
S,A=1.62,np.radians(-8.5);R=S*np.array([[np.cos(A),-np.sin(A)],[np.sin(A),np.cos(A)]])
T=(R@ref.T).T+[W/2+10,1130];np.save('T.npy',T)
def one(i):
    im=cv2.imread('fa/%03d.png'%(i+1));M=cv2.getPerspectiveTransform(P[i].astype('f4'),T.astype('f4'))
    im=cv2.warpPerspective(im,M,(W,H),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE).astype('f4')
    k=cv2.warpPerspective(np.ones((1080,1920),'f4'),M,(W,H))
    b,g,r=cv2.split(im);key=g-np.maximum(r,b)
    # inside of the phone the green is brighter than behind it
    ins=np.zeros((H,W),'f4');q=(T-T.mean(0))*[1.03,1.015]+T.mean(0);cv2.fillPoly(ins,[(q*16).astype('i4')],1.,cv2.LINE_AA,4);ins=cv2.GaussianBlur(ins,(0,0),3)
    full=(70*(1-ins)+118*ins)
    a=1-np.clip((key-8)/(full*.80-8),0,1);a=a*a*(3-2*a)*.5+a*.5
    a=np.where(a>.97,1,np.where(a<.05,0,a));
    a=cv2.GaussianBlur(a,(0,0),1.7);a=np.clip((a-.50)/.42,0,1)   # the edge steps a pixel inside: no dark line
    lim=np.where(r>b+12,np.maximum(b,(r*.55+b*.45)),np.maximum(r,b));g2=np.minimum(g,lim)
    # colour of the edge comes from the inside of the hand, not from the green behind it
    so=cv2.erode((a>.985).astype('u1'),np.ones((5,5),'u1')).astype('f4');c=cv2.merge([b,g2,r]);n=cv2.GaussianBlur(so,(0,0),3.2);f=cv2.GaussianBlur(c*so[...,None],(0,0),3.2)/np.maximum(n,1e-4)[...,None]
    u=np.where(n>.004,1-cv2.GaussianBlur(so,(0,0),1.2),0)[...,None];c=c*(1-u)+f*u
    out=np.dstack([c,a*255*(k>.5)])
    cv2.imwrite('ha/%03d.png'%(i+1),np.clip(out,0,255).astype('u1'),[cv2.IMWRITE_PNG_COMPRESSION,1])
if __name__=='__main__':
    import os;os.makedirs('ha',exist_ok=True)
    r=eval(sys.argv[1])
    with Pool(4) as p:p.map(one,r)
    print(T.round())
