import json,numpy as np,cv2
from multiprocessing import Pool
Q=np.load('q.npy');T=json.load(open('trk.json'))
def one(i):
    im=cv2.imread('fa/%03d.png'%i).astype('i4');q=cv2.transform(Q[None].astype('f4'),np.array(T[str(i)][1]))[0]
    return q
def W(i):
    # ECC works in the crop: move the warp to the whole picture
    w=np.array(T[str(i)][1]);o=np.array([640,60.]);A=w[:,:2];return np.c_[A,w[:,2]+o-A@o]
def tip(i):
    im=cv2.imread('fa/%03d.png'%i);q=cv2.transform(Q[None].astype('f8'),W(i))[0].astype('f4')
    H=cv2.getPerspectiveTransform(q,np.array([[0,0],[216,0],[216,476],[0,476]],'f4'));c=cv2.warpPerspective(im,H,(216,476)).astype('i4')
    k=((c[...,2]-c[...,1])>12).astype('u1');k=cv2.morphologyEx(k,cv2.MORPH_OPEN,np.ones((9,9)));y=np.flatnonzero(k[60:].sum(1)>8)
    if not len(y): return -1,-1
    y0=60+y[0];return round(float(np.flatnonzero(k[y0]).mean()/216),2),round(y0/476,2)
if __name__=='__main__':
    with Pool(4) as p: t=p.map(tip,range(1,358))
    json.dump(t,open('tip.json','w'));print(' '.join(f'{i+1}:{a},{b}' for i,(a,b) in list(enumerate(t))[::3]))
    P=np.array([cv2.transform(Q[None].astype('f8'),W(i))[0].ravel() for i in range(1,358)]);np.save('P.npy',P)
    j=np.abs(P[2:]-2*P[1:-1]+P[:-2]).max(1);print('cc',min(v[0] for v in T.values()),'jerk max',j.max(),'at',np.argsort(-j)[:8]+2,'med',np.median(j));print(P[::60].round(0))
