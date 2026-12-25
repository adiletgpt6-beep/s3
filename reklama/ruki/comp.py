# comp.py OUT.mkv from to [step] : the invitation in the hand, frame by frame (30 per second)
import numpy as np,cv2,sys,os,subprocess
cv2.setNumThreads(1);FPS=30;END=26.4;W,H=1200,2040
T=np.load('T.npy').astype('f4');c=T.mean(0);TB=((T-c)*[1.022,1.012]+c).astype('f4')
# which frame of the stock clip stands at which second (time, frame); a new list = a soft change of hand
S=[[(0,322),(.55,335),(1.0,351),(1.14,351.4),(1.6,335),(4.6,293)],
   [(4.5,46),(7.7,71),(8.93,108),(9.87,134),(10.8,162),(11.47,182),(12.73,220),(14.2,248),(15.4,284),(16.0,290)],
   [(15.8,54),(16.7,71),(17.93,108),(18.87,134),(19.8,162),(20.3,182),(20.7,194),(20.84,194.4),(21.2,183),(21.45,180)],
   [(21.3,240),(21.6,247),(21.9,252.4),(22.05,252.6),(22.4,246),(22.9,238),(23.4,248),(24.6,284),(26.6,318)]]
FADE=.16
cache={}
def hand(i):
    i=int(np.clip(i,1,357))
    if i not in cache:
        if len(cache)>5: cache.pop(next(iter(cache)))
        m=cv2.imread('ha/%03d.png'%i,-1).astype('f4')/255;m[...,:3]*=m[...,3:];cache[i]=m
    return cache[i]
def pick(s,t):
    x=np.interp(t,[p[0] for p in s],[p[1] for p in s]);d=abs(np.interp(t+.02,[p[0] for p in s],[p[1] for p in s])-x)/.02/FPS
    if d>.55: return hand(round(x))
    f=x-int(x);return hand(int(x)) if f<.02 else hand(int(x))*(1-f)+hand(int(x)+1)*f
def hands(t):
    for n,s in enumerate(S):
        if t<=s[-1][0]:
            m=pick(s,t)
            if n+1<len(S) and t>S[n+1][0][0]:
                k=np.clip((t-S[n+1][0][0])/(s[-1][0]-S[n+1][0][0]),0,1);k=k*k*(3-2*k);m=m*(1-k)+pick(S[n+1],t)*k
            return m
    return pick(S[-1],t)
def n1(t,s): return (np.sin(t*1.13+s)+.6*np.sin(t*1.93+s*2.1)+.35*np.sin(t*3.1+s*3.7))/1.95
def ease(a,b,t): k=np.clip((t-a)/(b-a),0,1);return k*k*(3-2*k)
def camera(t):
    z=1.035+.05*ease(1.2,4.6,t)-.045*ease(5.4,8.0,t)+.02*ease(9,25,t)
    return 13*n1(t,.3),11*n1(t,1.7)-6*np.exp(-((t-1.02)/.09)**2),.5*n1(t*.8,4.1),z
def place(x,y,r,z,ox,oy):
    M=cv2.getRotationMatrix2D((W/2,H/2),r,z);M[0,2]+=x-ox;M[1,2]+=y-oy;return M
def background():
    b=cv2.resize(cv2.imread('bg/B.png'),(1296,2304),interpolation=cv2.INTER_CUBIC).astype('f4')/255
    b=np.clip(b,0,1);r=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(31,31)).astype('f4');b=cv2.filter2D(b**2.6,-1,r/r.sum())**(1/2.6)
    h,w=b.shape[:2];y,x=np.mgrid[0:h,0:w].astype('f4');sun=np.exp(-(((x-880)/520)**2+((y-820)/900)**2))
    b=b*np.array([.86,.96,1.05],'f4')*(0.80+.50*sun[...,None]);b+=cv2.GaussianBlur(np.clip(b-.66,0,2),(0,0),70)*np.array([.70,.88,1.0],'f4')*.7
    return b
BG=background();yy,xx=np.mgrid[0:480,0:270].astype('f4')
rng=np.random.default_rng(7);DUST=np.c_[rng.uniform(0,1080,46),rng.uniform(0,1920,46),rng.uniform(4,17,46),rng.uniform(.05,.24,46),rng.uniform(0,6.28,46),rng.uniform(-16,-5,46)]
CAP=cv2.imread('cap.png',-1).astype('f4')/255
def rays(t):
    a=np.radians(24);u=xx*np.cos(a)+yy*np.sin(a);v=0
    for f,s,sp in((.035,1,.35),(.061,2.2,-.27),(.1,4,.2)): v=v+np.sin(u*f*2+s+t*sp)
    v=np.clip(v/3+.12,0,1)*np.exp(-(((xx-235)/190)**2+((yy-40)/330)**2));return cv2.resize(v,(1080,1920),interpolation=cv2.INTER_CUBIC)[...,None]
def status(s):
    h,w=s.shape[:2];k=w/648;col=(250,252,255)
    cv2.putText(s,'14:08',(int(62*k),int(41*k)),cv2.FONT_HERSHEY_DUPLEX,.74*k,col,max(1,round(1.4*k)),cv2.LINE_AA)
    x,y=int(540*k),int(23*k)
    for i in range(4): cv2.rectangle(s,(x+int(i*7*k),y+int((12-4*i)*k)),(x+int((i*7+4)*k),y+int(18*k)),col,-1,cv2.LINE_AA)
    x+=int(38*k);cv2.rectangle(s,(x,y),(x+int(32*k),y+int(17*k)),col,max(1,round(1.6*k)),cv2.LINE_AA);cv2.rectangle(s,(x+int(4*k),y+int(4*k)),(x+int(24*k),y+int(13*k)),col,-1)
WARM=np.array([.93,.97,1.02],'f4')
def frame(n):
    t=n/FPS;x,y,r,z=camera(t)
    Mb=cv2.getRotationMatrix2D((648,1152),r*.45,1.0+(z-1)*.35);Mb[0,2]+=x*.45-108;Mb[1,2]+=y*.45-192
    out=cv2.warpAffine(BG,Mb,(1080,1920),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    s=cv2.imread('scr/%04d.jpg'%n);status(s);s=s.astype('f4')/255;h,w=s.shape[:2]
    M=place(x,y,r,z,60,62);M3=np.vstack([M,[0,0,1]]);P=(M3@cv2.getPerspectiveTransform(np.array([[0,0],[w,0],[w,h],[0,h]],'f4'),TB))
    sl=cv2.warpPerspective(s,P,(1080,1920),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE);k=cv2.warpPerspective(np.ones((h,w),'f4'),P,(1080,1920))[...,None]
    m=cv2.warpAffine(hands(t),M,(1080,1920),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);m=np.clip(m,0,1);a=m[...,3:]
    skin=np.clip((m[...,2:3]-m[...,0:1])*6-.25,0,1)
    # light: the room behind, the glow of the screen on the fingers and in the air
    q=cv2.resize(sl*k,(270,480),interpolation=cv2.INTER_AREA);glow=cv2.resize(cv2.GaussianBlur(q,(0,0),26)+.6*cv2.GaussianBlur(q,(0,0),9),(1080,1920),interpolation=cv2.INTER_LINEAR)
    out=out*(1+.03*n1(t*1.4,2))+rays(t)*np.array([.50,.68,.80],'f4')*.24+glow*.22
    sh=cv2.GaussianBlur(cv2.resize(m[...,3]*skin[...,0],(270,480),interpolation=cv2.INTER_AREA),(0,0),4.5);sh=cv2.resize(cv2.warpAffine(sh,np.float32([[1,0,-4],[0,1,5]]),(270,480)),(1080,1920))[...,None]
    glass=np.clip(1-abs(((np.arange(1080)[None,:]+np.arange(1920)[:,None]*.45)-(1130+x*3))/150),0,1).astype('f4')[...,None]*.045
    scn=sl*1.04*(1-.42*sh)+glass
    out=out*(1-k)+scn*k
    hd=m[...,:3]*WARM;hd=hd*(1+skin*np.array([.10,-.015,.02],'f4'))*(1+.16*np.minimum(glow.mean(2,keepdims=True),1.1)*skin)+glow*.035*a
    out=out*(1-a)+hd
    for X,Y,R,A,p,v in DUST:
        px=(X+26*np.sin(t*.5+p)+x*1.3)%1080;py=(Y+v*t+y*1.3)%1920;al=A*(.6+.4*np.sin(t*1.7+p*3));R=int(R)
        x0,x1,y0,y1=int(max(0,px-R-2)),int(min(1080,px+R+3)),int(max(0,py-R-2)),int(min(1920,py+R+3))
        if x1>x0 and y1>y0:
            gy,gx=np.mgrid[y0:y1,x0:x1];d=np.clip(R-np.hypot(gx-px,gy-py),0,1.6)/1.6;out[y0:y1,x0:x1]+=(d*al*.55)[...,None]*np.array([.55,.82,1.],'f4')
    # picture of a phone camera: soft shoulder, a little contrast, vignette, grain
    out=np.where(out>.82,.82+.18*(1-np.exp(-(out-.82)/.18)),out);out=np.clip(out,0,1);out=out+.10*(out-.5)*(1-abs(2*out-1))
    v=1-.16*np.clip(((xx-135)/190)**2+((yy-240)/330)**2-.35,0,1.2);out*=cv2.resize(v,(1080,1920))[...,None]
    g=np.random.default_rng(n).normal(0,.0085,(1920,1080,1)).astype('f4');out+=g
    ca=CAP[...,3:];Y0=140;out[Y0:Y0+CAP.shape[0]]=out[Y0:Y0+CAP.shape[0]]*(1-ca)+CAP[...,:3]*ca
    return (np.clip(out,0,1)*255+.5).astype('u1')
if __name__=='__main__':
    o,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
    if o=='still':
        for n in map(int,sys.argv[4].split(',')): cv2.imwrite('st%04d.png'%n,frame(n))
    else:
        f=subprocess.Popen(['../opt/v/ff9','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','ultrafast','-qp','6','-threads','2',o],stdin=subprocess.PIPE)
        for n in range(a,b): f.stdin.write(frame(n).tobytes())
        f.stdin.close();sys.exit(f.wait())
