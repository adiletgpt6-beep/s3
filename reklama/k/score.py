"""An own piece of music for the ad (nobody else's rights): piano, strings, harp, soft drums; the same bars as the song of the invitation.  score.py out.f32"""
import sys, math, numpy as np
from scipy.signal import fftconvolve, butter, sosfilt
SR=48000; DUR=759/30; BAR=2.409; Q=BAR/4; B0=2.1; L=int(DUR*SR); N=L+int(4*SR); R=np.random.default_rng(5); buf={k:np.zeros((N,2)) for k in ('piano','str','harp','bass','drum','air')}
NOTE={'C':0,'C#':1,'D':2,'D#':3,'E':4,'F':5,'F#':6,'G':7,'G#':8,'A':9,'A#':10,'B':11}
hz=lambda s:440*2**((NOTE[s[:-1]]+12*(int(s[-1])+1)-69)/12)
def lp(x,f,o=2,ax=0): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x,axis=ax)
def hp(x,f,o=2,ax=0): return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x,axis=ax)
def put(k,s,t,g=1.,pan=0.):
    if s.ndim==1: s=np.stack([s*math.sqrt((1-pan)/2),s*math.sqrt((1+pan)/2)],1)*1.414
    o=int(round(t*SR))
    if o<0: s=s[-o:]; o=0
    buf[k][o:o+len(s)]+=s[:N-o]*g
def piano(f,d,v):
    """felt piano: stretched partials, three strings a hair apart, a soft hammer"""
    T=min(6.,1.2+d+2.2*(220/f)**.5); x=np.arange(int(T*SR))/SR; o=np.zeros((len(x),2)); Bk=.00012*(f/220)**1.1; n=int(min(22,9000/f)); br=.55+.9*v
    for i in range(1,n+1):
        fi=f*i*math.sqrt(1+Bk*i*i)
        if fi>12000: break
        a=i**(-1.35/br**.6)*math.exp(-fi/(2600*br))*(1 if i%8 else .3); tau=(2.6*(220/f)**.45)/(1+.32*i**.9)
        for j,dt in enumerate((-.00035,.0001,.00045)): p=R.uniform(0,6.28); s=a*np.sin(2*np.pi*fi*(1+dt)*x+p)*(.72*np.exp(-x/tau)+.28*np.exp(-x/(tau*3.4))); o[:,0]+=s*(1.1-.25*j); o[:,1]+=s*(.6+.25*j)
    at=.0022+.004*(1-v); o*=np.minimum(1,x/at)[:,None]; k=np.minimum(1,np.maximum(0,(d+.35-x)/.35))**1.2 if d<T-.4 else np.ones(len(x)); o*=(.06+.94*k)[:,None]; th=lp(R.standard_normal(len(x)),380)*np.exp(-x/.018)*.9; o+=th[:,None]*.5; return o*v*.14
def strings(f,d,v,bright=1.):
    """a section: seven bows per note"""
    x=np.arange(int((d+.9)*SR))/SR; o=np.zeros((len(x),2)); n=int(min(26,7000/f))
    for j in range(6):
        dt=R.normal(0,.0028); ph=R.uniform(0,6.28); vr=R.uniform(4.6,5.8); w=2*np.pi*np.cumsum(f*(1+dt+.0032*np.sin(2*np.pi*vr*x+ph)*np.minimum(1,x/.6)))/SR; s=np.zeros(len(x)); q=R.uniform(0,6.28,n)
        for i in range(1,n+1): s+=np.sin(i*w+q[i-1])*i**-1.0*math.exp(-f*i/(2100*bright))
        p=R.uniform(-.8,.8); o+=np.stack([s*math.sqrt((1-p)/2),s*math.sqrt((1+p)/2)],1)
    e=np.minimum(1,x/.42)**1.4*np.where(x<d,1,np.exp(-(x-d)/.24))*(.82+.18*np.sin(np.pi*np.minimum(1,x/d))); return o*e[:,None]*v*.034
def harp(f,v):
    """plucked string (Karplus-Strong)"""
    n=int(SR/f); m=int(1.5*SR); y=np.zeros(m); b=lp(R.uniform(-1,1,n),5200,1); b-=b.mean(); y[:n]=b; g=.9965 if f<700 else .994
    i=n
    while i<m: k=min(n-1,m-i); s=y[i-n:i-n+k]; s2=y[i-n+1:i-n+1+k] if i-n+1+k<=i else np.append(y[i-n+1:i],y[i-n])[:k]; y[i:i+k]=g*(.5*s+.5*s2); i+=k
    return y*v*.30*np.minimum(1,np.arange(m)/40)
def sub(f,d,v): x=np.arange(int((d+.3)*SR))/SR; s=np.sin(2*np.pi*f*x)+.25*np.sin(4*np.pi*f*x)+.08*np.sin(6*np.pi*f*x); return np.tanh(s*1.1)*np.minimum(1,x/.03)*np.where(x<d,1,np.exp(-(x-d)/.09))*v*.22
def drum(f0,f1,d,v,nz=.4): x=np.arange(int(d*3*SR))/SR; f=f1+(f0-f1)*np.exp(-x/.035); return (np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-x/d)+lp(R.standard_normal(len(x)),900)*np.exp(-x/.03)*nz*2)*v*.5
def shaker(v): x=np.arange(int(.11*SR))/SR; return hp(R.standard_normal(len(x)),6200)*np.exp(-((x-.028)/.022)**2)*v*.05
# chord of each bar: bass, left hand, strings
C={'A':('A1',['A2','E3','A3','C#4','E4','C#4','A3','E3'],['A3','C#4','E4','A4']),'E':('G#1',['G#2','E3','B3','E4','G#4','E4','B3','E3'],['G#3','B3','E4','G#4']),'F':('F#1',['F#2','C#3','F#3','A3','C#4','A3','F#3','C#3'],['A3','C#4','F#4','A4']),'D':('D2',['D3','A3','D4','F#4','A4','F#4','D4','A3'],['A3','D4','F#4','A4']),'E2':('E1',['E2','B2','E3','G#3','B3','G#3','E3','B2'],['G#3','B3','E4','B4'])}
SEQ={-1:'E2',0:'A',1:'E',2:'F',3:'D',4:'A',5:'E',6:'F',7:'D',8:'A',9:'E2'}
MEL={-1:[(1,'B4',.45),(2,'C#5',.5),(3,'E5',.6),(3.5,'G#5',.6)],0:[(0,'A5',.95),(1.5,'E5',.6),(2,'C#5',.62),(3,'B4',.55)],1:[(0,'B4',.7),(1,'E5',.65),(2,'G#5',.75),(3,'F#5',.6)],2:[(0,'A5',.85),(1.5,'G#5',.6),(2,'F#5',.65),(3,'E5',.6)],3:[(0,'F#5',.8),(1.5,'E5',.6),(2,'D5',.62),(3,'E5',.6)],4:[(0,'C#6',.9),(1,'B5',.62),(2,'A5',.7),(3,'E5',.6)],5:[(0,'B5',.85),(1.5,'A5',.6),(2,'G#5',.66),(3,'E5',.6)],6:[(0,'C#6',.9),(1.5,'B5',.62),(2,'A5',.7),(3,'G#5',.62)],7:[(0,'A5',.85),(1,'F#5',.6),(2,'A5',.7),(3,'B5',.72)],8:[(0,'C#6',1.),(1,'E6',.75),(2,'C#6',.7),(3,'A5',.62)],9:[(0,'B5',.8),(1,'G#5',.6),(2,'F#5',.55),(3,'E5',.5)]}
for n,c in SEQ.items():
    t=B0+n*BAR; b,lh,st=C[c]; big=n>=0; hum=lambda:R.normal(0,.004)
    for i,s in enumerate(lh): 
        if n>=0 or i>=1: put('piano',piano(hz(s),Q*.5*(3 if i==0 else 1.6),(.42 if i%2 else .5)*(1.05 if n in (0,2,4,6,8) else .92)*(1 if big else .62)),t+i*Q/2+hum())
    for q,s,v in MEL[n]:
        put('piano',piano(hz(s),Q*1.5,v),t+q*Q+hum())
        if n in (0,4,6,8) and q==0: put('piano',piano(hz(s)/2,Q*2,v*.6),t+q*Q+hum())
    g=[.30,.62,.66,.72,.85,.95,.95,1.0,1.05,1.12,.75][n+1]
    for s in st: put('str',strings(hz(s),BAR*.98,g,1.+.25*(n>=4)),t-.06)
    if n>=4:
        for (q,s,v),nx in zip(MEL[n],[m[0] for m in MEL[n][1:]]+[4]): put('str',strings(hz(s),(nx-q)*Q*.96,.62*v*(1.1 if n==8 else 1),1.5),t+q*Q-.05)
    put('bass',sub(hz(b)*(2 if hz(b)<45 else 1),BAR*.93,(.35 if not big else .62+.05*min(n,8))),t)
    if n in (0,2,4,6,8):
        up=['A3','C#4','E4','A4','C#5','E5','A5','C#6','E6','A6','C#7'] if c=='A' else ['F#3','A3','C#4','F#4','A4','C#5','F#5','A5','C#6','F#6','A6']
        for i,s in enumerate(up): put('harp',harp(hz(s),.55+.03*i),t+i*.042,.9,-.6+.12*i)
    elif n>0:
        for i in range(8): s=st[(i*3)%4]; put('harp',harp(hz(s)*2,.34),t+i*Q/2,.8,(-1)**i*.45)
    if n>=0:
        put('drum',drum(92,44,.42,.95 if n in (0,4,8) else .72),t)
        if n>=2:
            put('drum',drum(78,46,.20,.42,.2),t+2*Q); put('drum',drum(78,46,.16,.26,.2),t+1.5*Q) if n%2 else None
            for i in range(8): put('drum',shaker(.9 if i%2 else .5),t+i*Q/2,1,(-1)**i*.35)
        if n in (3,5,7): 
            for i,(q,v) in enumerate(((3,.30),(3.25,.32),(3.5,.40),(3.75,.52))): put('drum',drum(120-8*i,62-3*i,.18,v,.3),t+q*Q,1,-.3+.2*i)
def hall(x,T,cut,wet):
    n=int(T*2.4*SR); e=np.exp(-np.arange(n)/SR/(T/2.6)); o=[]
    for c in range(2): ir=hp(lp(R.standard_normal(n),cut,1),160)*e; ir[:int(.018*SR)]*=np.linspace(0,1,int(.018*SR)); ir/=np.sqrt((ir**2).sum()); o.append(fftconvolve(x[:,c],ir)[:N])
    return np.stack(o,1)*wet
mix=buf['piano']*1.05+buf['str']*.95+buf['harp']*.55+buf['bass']*.75+buf['drum']*.62+hall(buf['piano']*.9+buf['str']*.9+buf['harp']*.9+hp(buf['drum'],140,2)*.35,2.3,4600,.30)
o=mix[:L].copy(); tl=mix[L:]; o[:len(tl)]+=tl[:L]; o=hp(o,28)                                                       # what rings on goes to the start: endless loop
o/=np.abs(o).max(); o=np.tanh(o*1.9)/np.tanh(1.9); o*=.10/np.sqrt((o**2).mean())*1.55; o.astype(np.float32).tofile(sys.argv[1])
h=SR//2; m=o.mean(1); F=np.fft.rfftfreq(SR,1/SR); print('peak %.2f'%np.abs(o).max(),'rms',' '.join('%.0f'%(20*np.log10(np.sqrt((m[i:i+h]**2).mean())+1e-9)) for i in range(0,len(m)-h,h)))
for s in range(0,25,4): X=np.abs(np.fft.rfft(m[s*SR:(s+1)*SR]))**2; t=X.sum(); print(s,'low %.2f mid %.2f high %.3f'%(X[F<200].sum()/t,X[(F>=200)&(F<2000)].sum()/t,X[F>=2000].sum()/t),end=' | ')
