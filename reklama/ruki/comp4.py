# V=night|day comp3.py OUT.mkv from to | still x N,N : two more versions of comp2.py. night: a dark hall, lanterns, two dives. day: a light hall, the camera never leaves the phone, the 3D scenes stand on its screen
# (comp2) OUT.mkv from to | still x N,N : version 2. The hands of version 1 in the emerald hall of the 3D ad; light and petals leave the phone; the camera dives into the 3D scenes and comes back
import numpy as np,cv2,sys,os,glob,subprocess
V=os.environ['V'];DAY=V=='day';L=os.environ.get('L','ky')   # L: language (day only)
import comp as C
from comp import hand,ease,n1,place,status,W,H,CAP,xx,yy
FPS=30;SH=72;BAR=2.409           # SH: the hands got one more bar of music than in the 3D ad
PRE='../ad/ps/pre1080-%04d%s.npy'
S=[C.S[0],
   [(12.0,40),(14.75,71),(15.9,108),(17.25,134),(18.3,162),(19.35,182),(20.4,218),(20.55,222)],
   [(20.4,170),(20.73,182),(21.13,194),(21.27,194.4),(21.63,183),(21.88,180)],
   [(21.72,242),(21.87,247),(22.16,252.4),(22.31,252.6),(22.65,246),(23.15,238),(23.65,248),(24.4,262)]]
def pick(s,t):
    x=np.interp(t,[p[0] for p in s],[p[1] for p in s]);i=int(x);f=x-i;A,B=hand(i),hand(i+1)
    if f<.02: return A
    # two neighbours are mixed only when the finger stands: a moving one would be seen double
    d=(np.abs(A[::8,::8,3]-B[::8,::8,3])>.5).mean();return A*(1-f)+B*f if d<.0022 else (A if f<.5 else B)
C.pick=pick
if DAY: S=[C.S[0][:-1]+[(4.4,296)],
   [(4.3,40),(6.88,71),(8.4,108),(9.3,134),(10.3,164),(10.75,170)],
   [(10.5,322),(12.9,333)],[(12.7,55),(13.6,50),(14.75,71),(15.9,108),(17.25,134),(18.3,162),(19.35,182),(20.4,218),(20.55,222)]]+S[2:3]+[S[3]]
S[-1]=S[-1][:-2]+[(23.25,237)];S+=[[(23.05,316),(27.9,334)]]
C.S=S
# (what, first second, page second or frame of the 3D ad); the hands and the pages live in page time
TL=[('p',0,0)] if DAY else [('p',0,0),('3',135/30,135),('p',208/30,13.4),('3',316/30,280),('p',424/30,16.65),('3',641/30,641),('e',759/30,0)]
TOT=933 if DAY else 759      # day: 3.4 s more for the end card
def back(n):
    b=cv2.resize(cv2.imread('p_%s.png'%V),(1296,2304),interpolation=cv2.INTER_CUBIC).astype('f4')/255
    b=np.clip(b,0,1)**1.12;r=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17)).astype('f4');b=cv2.filter2D(b**2.6,-1,r/r.sum())**(1/2.6)
    b=b*np.array([1.10,1.02,.97],'f4') if DAY else b*np.array([1.0,.93,.96],'f4');hot=np.clip(b.min(2)-.52,0,1);return b+cv2.GaussianBlur(hot,(0,0),50)[...,None]*np.array([.35,.6,.8],'f4')*(.25 if DAY else 1.0)
BG=back(0)
FL=[(242,975),(595,900),(688,958)] if DAY else [(242,975),(595,900),(688,958),(382,920),(474,930),(286,990),(550,1045)]   # candle flames on the 810-wide plate
sh=cv2.imread('petals.png',-1).astype('f4')/255
def cut():
    n,l,s,_=cv2.connectedComponentsWithStats((sh[...,3]>.3).astype('u1'));o=[]
    for i in range(1,n):
        x,y,w,h,a=s[i]
        if a<900: continue
        q=sh[y:y+h,x:x+w].copy();q[...,3]*=(l[y:y+h,x:x+w]==i)|(q[...,3]<.3);z=150/max(w,h);q[...,:3]*=q[...,3:];o.append(cv2.resize(q,None,fx=z,fy=z,interpolation=cv2.INTER_AREA))
    return o
PT=cut();rng=np.random.default_rng(5)
def petal(out,k,x,y,z,a,f,al,blur=0):
    q=PT[k%len(PT)];h,w=q.shape[:2];r=int(max(w,h)*z*.75+blur*2+3);X,Y=int(x),int(y)
    if X+r<0 or Y+r<0 or X-r>=1080 or Y-r>=1920 or z<.02: return
    M=cv2.getRotationMatrix2D((w/2,h/2),a,z);M=np.diag([1,1]).astype('f8')@M;M[0]*=1;c=np.array([[max(.18,abs(f)),0],[0,1.]]);M=np.c_[c@(M[:,:2]),c@(M[:,2]-[w/2,h/2])+[r+x-X,r+y-Y]]
    p=cv2.warpAffine(q,M,(2*r,2*r),flags=cv2.INTER_AREA if z<.5 else cv2.INTER_LINEAR)
    if blur>.6: p=cv2.GaussianBlur(p,(0,0),blur)
    x0,x1,y0,y1=max(0,X-r),min(1080,X+r),max(0,Y-r),min(1920,Y+r);p=p[y0-Y+r:y1-Y+r,x0-X+r:x1-X+r]*al;out[y0:y1,x0:x1]=out[y0:y1,x0:x1]*(1-p[...,3:])+p[...,:3]
FALL=np.c_[rng.uniform(0,1080,26),rng.uniform(0,2300,26),rng.uniform(.14,.36,26),rng.uniform(70,150,26),rng.uniform(0,6.28,26),rng.uniform(-70,70,26)]
def falling(out,t,near):
    for i,(X,Y,z,v,p,w) in enumerate(FALL):
        if (i%6==0)!=near: continue
        if near: z*=2.1;v*=1.6
        y=(Y+v*t)%2300-190;x=X+60*np.sin(t*.8+p);petal(out,i,x,y,z,w*t+p*57,np.cos(t*1.7+p),.55 if near else .8,7 if near else 1.5)
BU=np.c_[rng.uniform(0,6.28,85),rng.uniform(.35,1,85),rng.uniform(.18,.75,85),rng.uniform(0,6.28,85),rng.uniform(-200,200,85),rng.uniform(0,.9,85)]
def burst(out,t,t0,c,g=1,num=85):
    # petals fly out of the screen into the room, toward the viewer
    for i,(a,s,z,p,w,d) in enumerate(BU[:num]):
        u=t-t0-d
        if u<=0 or u>2.6: continue
        r=(1-np.exp(-u*2.3))*980*s*g;x=c[0]+np.cos(a)*r;y=c[1]+np.sin(a)*r*1.15-60*u+170*u*u;q=z*(.25+.95*min(1,u*1.3));petal(out,i,x,y,q,w*u+p*57,np.cos(u*4+p),min(1,u*9)*np.clip((2.6-u)/.5,0,1),max(0,(q-.62)*14))
LAMP=cv2.imread('lamp.png',-1).astype('f4')/255;LAMP[260:]=0;LAMP[...,:3]*=LAMP[...,3:]*np.array([.72,.92,1.06],'f4')
def lamp(out,x,y,h,blur,al,a=0.):
    r=int(h*.8+blur*2+3);X,Y=int(x),int(y)
    if X+r<0 or X-r>1079 or Y+r<0 or Y-r>1919 or al<.01: return
    z=h/235.;M=cv2.getRotationMatrix2D((128,160),a,z);M[0,2]+=r-128+x-X;M[1,2]+=r-160+y-Y;p=cv2.warpAffine(LAMP,M,(2*r,2*r),flags=cv2.INTER_AREA)
    if blur>.6: p=cv2.GaussianBlur(p,(0,0),blur)
    x0,x1,y0,y1=max(0,X-r),min(1080,X+r),max(0,Y-r),min(1920,Y+r);p=p[y0-Y+r:y1-Y+r,x0-X+r:x1-X+r]*al;out[y0:y1,x0:x1]=out[y0:y1,x0:x1]*(1-p[...,3:])+p[...,:3]
    R=int(h*2.2);x0,x1,y0,y1=max(0,X-R),min(1080,X+R),max(0,Y-R),min(1920,Y+R)
    if x1>x0 and y1>y0: gy,gx=np.mgrid[y0:y1:1,x0:x1:1].astype('f4');g=np.exp(-((gx-x)**2+(gy-y)**2)/(h*.85)**2)*.26*al;out[y0:y1,x0:x1]+=g[...,None]*np.array([.22,.60,1.],'f4')
rl=np.random.default_rng(12);LB=sorted(np.c_[rl.uniform(60,1020,26),rl.uniform(0,1900,26),rl.uniform(34,96,26),rl.uniform(0,6.28,26),rl.uniform(26,48,26)].tolist(),key=lambda q:q[2])
def lanterns(out,t):
    for x,y,h,p,v in LB: lamp(out,x+22*np.sin(t*.6+p),(y-v*(h/60)*t)%2100-90,h,2.2+abs(h-70)*.05,.85+.1*np.sin(t*3+p),5*np.sin(t*.9+p))
LO=np.c_[rl.uniform(-1,1,22),rl.uniform(0,2.6,22),rl.uniform(70,170,22),rl.uniform(0,6.28,22),rl.uniform(.8,1.3,22)]
def takeoff(out,t,t0,c):
    # lanterns leave the screen and rise into the room
    for a,d,h,p,v in LO:
        u=t-t0-d
        if u>0: k=1-np.exp(-u*1.1);lamp(out,c[0]+a*470*k+18*np.sin(u*1.3+p),c[1]+170-60*u-v*105*u*u*.9,h*(.22+.78*min(1,u/1.5)),max(0,(h-140)*.10),min(1,u*3),6*np.sin(u*1.4+p))
def beams(t,c,g,s=1.):
    x,y=xx*4-c[0],yy*4-c[1];an=np.arctan2(y,x);r=np.hypot(x,y);b=0
    for f,p,sp in((7,.3,.35),(11,1.7,-.5),(17,4.1,.3),(27,2.2,-.25)): b=b+np.sin(an*f+p+sp*t*2)
    b=np.clip(b/4+.30,0,1)**1.8;q=(b*np.exp(-r/(620*s))*1.5+1.1*np.exp(-(r/(330*s))**2))*g;return cv2.resize(q.astype('f4'),(1080,1920),interpolation=cv2.INTER_LINEAR)[...,None]
def light(o,b):
    # warm light laid over the picture: on the green it stays gold
    b=np.maximum(b,0);m=1-np.exp(-b*1.1);w=np.array([.50,.80,1.],'f4')+np.array([.42,.18,.06],'f4')*np.clip(b-.5,0,1);return o*(1-.72*m)+w*m*1.02
def flash(o,k):
    o=o*(1+2.2*k)+np.array([.62,.80,.92],'f4')*k**1.6;return np.where(o>.8,.8+.2*(1-np.exp(-(o-.8)/.2)),o)
def zoomblur(a,k,c):
    w,h=540,960;q=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA);o=q;cx,cy=c[0]/2,c[1]/2
    for i in range(6): z=1+k*.5**(i+1);o=(o+cv2.warpAffine(o,np.float32([[z,0,cx*(1-z)],[0,z,cy*(1-z)]]),(w,h),borderMode=cv2.BORDER_REPLICATE))*.5
    m=min(1,k*7);return a*(1-m)+cv2.resize(o,(1080,1920))*m
CS=C.T.mean(0)                       # middle of the screen on the hands picture
def camera(t,a,b):
    if DAY:
        z=1.02+.07*ease(1.2,3.9,t)+.035*ease(4.4,6.0,t)-.03*ease(12.4,13.6,t)+.03*ease(23.6,25.5,t)
        for q in(4.5,6.95,9.35,12.95,23.8): z+=.030*np.exp(-max(0,t-q)/.35)*(t>=q)*min(1,(t-q)/.07)   # a breath when a new scene appears
    else:
        z=1.02+.07*ease(1.2,3.9,t) if a==0 else 1.09+.035*np.sin((t-a)*.45)
        if a: z*=1+1.25*(1-np.clip((t-a)/.75,0,1))**3
        z*=1+1.5*np.clip((t-b+.55)/.55,0,1)**2.6
    p=sum(np.exp(-((t-q)/.09)**2) for q in(1.02,21.17,22.24));m=1 if z<1.2 else 1/z
    return 13*n1(t,.3)*m,(11*n1(t,1.7)-6*p)*m+(30*ease(4.4,5.2,t) if DAY else 30*(a>0)),.55*n1(t*.8,4.1),z
def ad3(n,crop=False):
    q=(np.load(PRE%(n,('cyr' if L in('ky','ru','kk') else 'lat') if 135<=n<=207 else '')).astype('f4')/65535)[...,::-1]
    return q[:,104:976].copy() if crop else q.copy()
def page(t,n):
    # what is on the screen
    if DAY and 135<=n<388: s=ad3(n,True)
    elif DAY and n>=713: s=ad3(min(748,n-SH),True)
    else: return cv2.imread((('scr2' if n<140 else 'scr3') if L=='ky' else 'scr_'+L)+'/%04d.jpg'%n)
    return np.ascontiguousarray((np.clip(s,0,1)*255).astype('u1'))
def scene(t,o,a_,b_):
    n=int(round(t*FPS));x,y,r,z=camera(t,a_,b_);zb=1+(z-1)*.35
    Mb=cv2.getRotationMatrix2D((648,1152),r*.45,zb);Mb[0,2]+=x*.45-108;Mb[1,2]+=y*.45-192
    out=cv2.warpAffine(BG,Mb,(1080,1920),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    for i,(fx,fy) in enumerate(FL):
        q=Mb@[fx*1.6,fy*1.6,1];f=.30+.10*n1(t*5,i*2.3);out+=cv2.resize(np.exp(-(((xx*4-q[0])/120)**2+((yy*4-q[1])/150)**2)).astype('f4')*f,(1080,1920))[...,None]*np.array([.32,.68,1.],'f4')
    if not DAY: lanterns(out,o)
    falling(out,o,False)
    # the camera turns around the middle of the picture, dives go to the middle of the screen
    M=place(x,y,r,z,60,62);u=min(1,max(0,(z-1.15)/.8));c=M@[CS[0],CS[1],1];M[0,2]+=(540-c[0])*u;M[1,2]+=(960-c[1])*u;c=M@[CS[0],CS[1],1]
    s=page(t,n);status(s);s=s.astype('f4')/255;h,w=s.shape[:2]
    P=np.vstack([M,[0,0,1]])@cv2.getPerspectiveTransform(np.array([[0,0],[w,0],[w,h],[0,h]],'f4'),C.TB)
    sl=cv2.warpPerspective(s,P,(1080,1920),flags=cv2.INTER_AREA if z<1.2 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);k=cv2.warpPerspective(np.ones((h,w),'f4'),P,(1080,1920))[...,None]
    m=np.clip(cv2.warpAffine(C.hands(t),M,(1080,1920),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),0,1);a=m[...,3:];skin=np.clip((m[...,2:3]-m[...,:1])*6-.25,0,1)
    q=cv2.resize(sl*k,(270,480),interpolation=cv2.INTER_AREA);glow=cv2.resize(cv2.GaussianBlur(q,(0,0),26)+.6*cv2.GaussianBlur(q,(0,0),9),(1080,1920))
    B=0
    if t<6: B=(.7*np.exp(-((t-1.07)/.16)**2)+.95*ease(1.95,2.6,t)*(1+.12*n1(t*3,1))+.9*ease(3.7,4.5,t))*(np.exp(-max(0,t-4.5)/.4) if DAY else 1)
    if DAY: B+=sum(.9*np.exp(-max(0,t-q)/.38)*(t>=q) for q in(6.93,9.33,12.93))+1.1*np.exp(-max(0,t-23.77)/.6)*(t>23.75)
    B+=1.3*np.exp(-max(0,t-22.34)/.45)*(t>22.3)
    if B>.02: bm=beams(t,c,B,1+.5*ease(2,4.4,t));out=light(out,bm*(.8 if DAY else .95))
    out=out+glow*.30*np.array([.9,1.,1.],'f4')
    # a soft shadow of the phone and the hand lifts them from the hall
    hs=cv2.GaussianBlur(cv2.resize(np.maximum(m[...,3],k[...,0]),(270,480),interpolation=cv2.INTER_AREA),(0,0),13);out=out*(1-.38*cv2.resize(cv2.warpAffine(hs,np.float32([[1,0,5],[0,1,9]]),(270,480)),(1080,1920))[...,None])
    sd=cv2.GaussianBlur(cv2.resize(m[...,3]*skin[...,0],(270,480),interpolation=cv2.INTER_AREA),(0,0),4.5);sd=cv2.resize(cv2.warpAffine(sd,np.float32([[1,0,-4],[0,1,5]]),(270,480)),(1080,1920))[...,None]
    glass=np.clip(1-abs(((np.arange(1080)[None,:]+np.arange(1920)[:,None]*.45)-(1130+x*3))/150),0,1).astype('f4')[...,None]*.04
    out=out*(1-k)+(sl*1.05*(1-.42*sd)+glass)*k
    # skin: calmer red, warm candle light, a thin golden rim from the hall behind
    hd=m[...,:3];g=hd.mean(2,keepdims=True);hd=hd*(1-.14*skin)+g*.14*skin;hd=hd*(1+skin*(np.array([.88,.97,.99],'f4')-1))
    e=np.clip(m[...,3]-cv2.warpAffine(m[...,3],np.float32([[1,0,-7],[0,1,9]]),(1080,1920)),0,1);e=cv2.GaussianBlur(e,(0,0),3.5)[...,None]
    hd=hd*(1+.18*np.minimum(g*0+glow.mean(2,keepdims=True),1.1)*skin)+glow*.04*a+e*a*np.array([.26,.42,.5],'f4')*.55
    out=out*(1-a)+hd
    if B>.02: out=light(out,bm*.42*(1-.6*k)*(1-.5*a))
    burst(out,t,2.0,c);burst(out,t,22.35,c,1.1,60)
    if DAY: burst(out,t,6.9,c,1.,34);burst(out,t,9.3,c,1.,34);burst(out,t,12.9,c,1.,30);takeoff(out,t,24.1,c);burst(out,t,25.6,c,1.2,85)
    falling(out,o,True)
    v=1-(.16 if DAY else .30)*np.clip(((xx-135)/190)**2+((yy-250)/330)**2-.30,0,1.2);out*=cv2.resize(v,(1080,1920))[...,None]
    hot=cv2.resize(np.clip(out-(1.0 if DAY else .86),0,1.2),(270,480),interpolation=cv2.INTER_AREA);out+=cv2.resize(cv2.GaussianBlur(hot,(0,0),9)+cv2.GaussianBlur(hot,(0,0),24),(1080,1920))*np.array([.75,.9,1.],'f4')*.30
    out=np.where(out>.82,.82+.18*(1-np.exp(-(out-.82)/.18)),out);out=np.clip(out,0,1);out=out+.13*(out-.5)*(1-abs(2*out-1))
    W_=np.array([.88,.97,1.],'f4')
    if not DAY:
        if a_: d=1-np.clip((t-a_)/.55,0,1);out=zoomblur(out,.2*d*d,c) if d>.03 else out;out=flash(out,d**2)
        d=np.clip((t-b_+.5)/.5,0,1)**2;out=zoomblur(out,.22*d,c) if d>.03 else out;out=flash(out,np.clip((t-b_+.28)/.28,0,1)**1.6)
    return np.clip(out,0,1)
_y=np.linspace(-1,1,430)[:,None];SHADE=(np.exp(-(_y/.72)**4)*np.exp(-(np.linspace(-1,1,1080)[None]/1.0)**6)*.42)[...,None].astype('f4')
if DAY: EC=[(cv2.imread('end/%s_%s.png'%(L,k),-1).astype('f4')/255,y) for k,y in(('logo',560),('cta',860),('wa',1160))]
TE=26.55                             # the end card: the room goes soft, logo, the call and WhatsApp stand in front
def pop(out,q,y,u,z):
    if u<=0: return
    h,w=q.shape[:2];q=np.dstack([q[...,:3]*q[...,3:],q[...,3]]);M=np.float32([[z,0,540-w/2*z],[0,z,60+h/2-h/2*z+30*(1-u)]]);p=cv2.warpAffine(q,M,(1080,h+120),flags=cv2.INTER_AREA if z<1 else cv2.INTER_LINEAR)*u
    a=y-h//2-60;out[a:a+h+120]=out[a:a+h+120]*(1-p[...,3:])+p[...,:3]
def endcard(out,t):
    k=ease(TE,TE+.55,t);q=cv2.resize(out,(270,480),interpolation=cv2.INTER_AREA);q=cv2.resize(cv2.GaussianBlur(q,(0,0),1.+6*k),(1080,1920),interpolation=cv2.INTER_CUBIC);m=min(1,k*2.5);out=out*(1-m)+q*m
    veil=np.exp(-((np.arange(1920)-870)/620.)**4)[:,None,None].astype('f4');out=out+(np.array([.90,.96,.985],'f4')-out)*(.50+.30*veil)*k
    burst(out,t,TE+.25,(540,900),1.25,60);falling(out,t+3,False)
    return out
def card(out,t):
    for i,(q,y) in enumerate(EC):
        a=TE+.35+.22*i;u=np.clip((t-a)/.45,0,1);v=u-1;b=1+v*v*(2.7*v+1.7);z=.72+.28*b
        if i==2: z*=1+.028*max(0,np.sin((t-a-.75)*2*np.pi/(BAR/2)))**2*(t>a+.75)
        pop(out,q,y,min(1,u*2.2),z)
    return out
CP=cv2.imread(('capd.png' if L=='ky' else 'cap_%s.png'%L) if DAY else 'cap.png',-1).astype('f4')/255
if DAY:      # the caption is a little smaller, the order line with the WhatsApp number stands under it from the first to the last second
    def _pm(q): return np.dstack([q[...,:3]*q[...,3:],q[...,3]])
    _h=int(round(CP.shape[0]*.84));_w=int(round(1080*.84));_q=cv2.resize(_pm(CP),(_w,_h),interpolation=cv2.INTER_AREA);CP=np.zeros((_h,1080,4),'f4');CP[:,(1080-_w)//2:(1080-_w)//2+_w]=_q
    YC,YP=118,386;PL=_pm(cv2.imread('pill_%s.png'%L,-1).astype('f4')/255)
def frame(n):
    # day: where the 3D scenes and the end card stand, the picture is the same in every language: kept in cf/ without words
    c=DAY and (135<=n<388 or n>=713) and 'cf/%04d%s.npy'%(n,('c' if L in('ky','ru','kk') else 'l') if n<208 else '')
    if c and os.path.exists(c): out=np.load(c).astype('f4')/65535
    else:
        out=room(n)
        if c: np.save(c+'.%d.npy'%os.getpid(),(np.clip(out,0,1)*65535+.5).astype('u2'));os.replace(c+'.%d.npy'%os.getpid(),c)
    t=n/FPS;ck=1.
    if DAY and t>TE: card(out,t);ck=1-ease(TE+.05,TE+.35,t)
    out+=np.random.default_rng(n).normal(0,.0075,(1920,1080,1)).astype('f4')
    Y=YC;out[Y:Y+CP.shape[0]]=out[Y:Y+CP.shape[0]]*(1-CP[...,3:]*ck)+CP[...,:3]*ck
    pk=1-ease(TE+.85,TE+1.15,t);Y=YP-55;out[Y:Y+110]=out[Y:Y+110]*(1-PL[...,3:]*pk)+PL[...,:3]*pk     # the big button of the end card takes over
    return (np.clip(out,0,1)*255+.5).astype('u1')
def room(n):
    t=n/FPS;i=max(j for j,q in enumerate(TL) if q[1]<=t+1e-6);k,a,p=TL[i]
    if k=='p': e=99 if DAY else p+TL[i+1][1]-a;out=scene(p+t-a,t,p,e)
    else: out=ad3(p+n-int(round(a*FPS)))
    if not DAY: out[70:500]*=1-SHADE*np.array([.85,.72,.92],'f4')
    else: out[70:500]+=(np.array([.86,.94,.98],'f4')-out[70:500])*SHADE*.8
    return endcard(out,t) if DAY and t>TE else out
if __name__=='__main__':
    o=sys.argv[1]
    if o=='still':
        for n in map(int,sys.argv[3].split(',')): cv2.imwrite((V if L=='ky' else L)+'%04d.jpg'%n,frame(n),[1,93])
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3]);f=subprocess.Popen(['../opt/v/ff9','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','ultrafast','-qp','6','-threads','1',o],stdin=subprocess.PIPE)
        for n in range(a,b): f.stdin.write(frame(n).tobytes())
        f.stdin.close();sys.exit(f.wait())
