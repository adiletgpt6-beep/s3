import numpy as np,cv2,sys,json
from multiprocessing import Pool
cv2.setNumThreads(1)
N=357;REF=60;X0,X1,Y0,Y1=640,1260,60,840
def rd(i): return cv2.imread('fa/%03d.png'%i)
def key(im):
    b,g,r=[im[...,k].astype('f4') for k in range(3)]
    return np.clip(g-np.maximum(r,b),0,160)
def feat(im):
    c=im[Y0:Y1,X0:X1];return cv2.GaussianBlur(key(c)*.8+cv2.cvtColor(c,cv2.COLOR_BGR2GRAY)*.4,(0,0),1.2)
def scr(im):
    b,g,r=[cv2.GaussianBlur(im,(0,0),.8)[...,k].astype('f4') for k in range(3)];return ((g-b)>105)&(r<95)
def fit(p,ax):
    p=np.array(p,float);a,b=(p[:,1],p[:,0]) if ax else (p[:,0],p[:,1])
    for _ in range(6):
        k=np.polyfit(a,b,1);d=abs(np.polyval(k,a)-b);m=d<max(1.0,2*np.median(d));a,b=a[m],b[m]
    return k,len(a),d.max()
def quad(im,dbg=False):
    m=scr(im);L,R,T,B=[],[],[],[]
    for y in range(230,640,3):
        x=np.flatnonzero(m[y,600:1300])
        if len(x)>150: L.append((600+x[0]-.5,y))
    for y in range(230,600,3):
        x=np.flatnonzero(m[y,600:1300])
        if len(x)>150: R.append((600+x[-1]+.5,y))
    for x in list(range(905,940,1))+list(range(1112,1140,1)):
        y=np.flatnonzero(m[60:400,x]);
        if len(y): T.append((x,60+y[0]-.5))
    for x in range(765,815):
        y=np.flatnonzero(m[600:850,x]);
        if len(y): B.append((x,600+y[-1]+.5))
    r=[fit(L,1),fit(R,1),fit(T,0),fit(B,0)]
    if dbg: print(r)
    def X(v,h): # x=v0*y+v1 ; y=h0*x+h1
        y=(h[0]*v[1]+h[1])/(1-h[0]*v[0]);return [v[0]*y+v[1],y]
    l,rr,t,b=[q[0] for q in r];return np.array([X(l,t),X(rr,t),X(rr,b),X(l,b)])
def run(rg):
    ref=feat(rd(REF));Q=np.load('q.npy');ms=np.zeros(ref.shape,'u1');c=Q.mean(0);P=(Q-c)*[1.16,1.1]+c-[X0,Y0]
    P=np.array([P[0],P[1],P[1]+.70*(P[2]-P[1]),P[0]+.80*(P[3]-P[0])]);
    W=np.eye(2,3,dtype='f4');out={}
    for i in rg:
        if i<1 or i>N: continue
        f=feat(rd(i))
        ms=np.zeros(ref.shape,'u1');cv2.fillPoly(ms,[cv2.transform(P[None].astype('f4'),W)[0].astype('i4')],255)
        c=rd(i)[Y0:Y1,X0:X1].astype('i4');sk=((c[...,2]-np.maximum(c[...,1],c[...,0]))>14).astype('u1');sk=cv2.dilate(cv2.morphologyEx(sk,cv2.MORPH_OPEN,np.ones((5,5))),np.ones((21,21)));ms[sk>0]=0
        try: cc,W=cv2.findTransformECC(ref,f,W,cv2.MOTION_AFFINE,(3,40,1e-4),ms,5)
        except cv2.error as e: cc=-1
        out[i]=(float(cc),W.copy().tolist())
    return out
if __name__=='__main__':
    im=rd(REF);q=quad(im,True);print(q);np.save('q.npy',q)
    ch=[range(REF,0,-1),range(REF,160),range(160,260),range(260,358)]
    ch=[range(REF,0,-1),range(REF,170),range(REF,170)][:2]+[list(range(REF,170,10))+list(range(170,264)),list(range(REF,264,10))+list(range(264,358))]
    o={}
    with Pool(4) as p:
        for r in p.map(run,ch): 
            for k,v in r.items():
                if k not in o or v[0]>o[k][0]: o[k]=v
    json.dump(o,open('trk.json','w'));cc=[o[i][0] for i in range(1,N+1)];print('cc min',min(cc),np.argsort(cc)[:8]+1,'n',len(o))
