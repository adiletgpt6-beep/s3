"""Sound of the ad: one loop of the invitation's song + synthesised effects on the events of the picture.  sound.py out.wav [fx|mix]"""
import os as _os; AD = _os.environ.get('AD') or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import sys, math, numpy as np
from scipy.signal import fftconvolve, butter, sosfilt
SR=48000; DUR=759/30; BAR=2.409; B0=2.1; beat=lambda n:B0+n*BAR; R=np.random.default_rng(11); N=int((DUR+3)*SR); tt=lambda d:np.arange(int(d*SR))/SR
dry=np.zeros((N,2)); wet=np.zeros((N,2))
def put(s,t,g=1.,pan=0.,rv=.3):
    """mono or stereo sound at second t; pan -1..1 (number or curve)"""
    if s.ndim==1: p=np.broadcast_to(np.asarray(pan,float),s.shape); s=np.stack([s*np.sqrt((1-p)/2),s*np.sqrt((1+p)/2)],1)*1.414
    o=int(t*SR)
    if o<0: s=s[-o:]; o=0
    s=s[:N-o]*g; dry[o:o+len(s)]+=s; wet[o:o+len(s)]+=s*rv
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def hp(x,f,o=2): return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x)
def sweep(d,f,w=.55):
    """noise whose band follows f(k), k = 0..1; w = width in octaves"""
    n=int(d*SR)+2048; x=R.standard_normal(n); H=512; W=np.hanning(2048); y=np.zeros(n+2048); F=np.fft.rfftfreq(2048,1/SR); lf=np.log2(np.maximum(F,20))
    for i in range(0,n-2048+H,H): c=math.log2(f(min(1,i/(d*SR)))); X=np.fft.rfft(x[i:i+2048]*W[:len(x[i:i+2048])],2048)*np.exp(-((lf-c)/w)**2); y[i:i+2048]+=np.fft.irfft(X,2048)*W
    y=y[1024:1024+int(d*SR)]; return y/(np.sqrt((y**2).mean())+1e-9)*.2
def whoosh(t,d=.7,lo=250,hi=2600,g=.5,peak=.6,a=-.6,b=.6,w=.7):
    """t = the loudest moment"""
    k=tt(d)/d; env=np.where(k<peak,(k/peak)**2.2,np.maximum(0,1-(k-peak)/(1-peak))**1.6); s=sweep(d,lambda x:lo*(hi/lo)**(math.sin(min(1,x/peak)*math.pi/2) if x<peak else 1-.55*(x-peak)/(1-peak)),w); put(s*env,t-d*peak,g,np.linspace(a,b,len(s)),.35)
def boom(t,g=.6,f0=96,f1=43,d=1.1,click=.35):
    x=tt(d); f=f1+(f0-f1)*np.exp(-x/.06); s=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-x/(d*.30))*np.minimum(1,x/.002); s=np.tanh(s*1.5)*.72; s+=lp(R.standard_normal(len(x)),700)*np.exp(-x/.045)*click*3; put(s,t,g,0,.18)
def bell(f,d=1.4,tau=.5,br=.35):
    x=tt(d); s=sum(a*np.sin(2*np.pi*f*m*x+p)*np.exp(-x/(tau/m**.7)) for m,a,p in ((1,1,0),(2.0,.42,1),(2.99,.22*br/.35,2),(4.21,.12*br/.35,.5),(5.4,.06*br/.35,1.5))); return s*np.minimum(1,x/.0015)*.5
SC=[554.37,659.26,739.99,880.0,987.77]                                 # C# E F# A B : fits every chord of the song
note=lambda i:SC[i%5]*2**(i//5)
def sparkle(t,d=1.2,n=22,g=.12,lo=7,hi=17,fall=False):
    for i in range(n): k=(i/n)**1.25; q=R.integers(lo,hi) if not fall else hi-int((hi-lo)*k); put(bell(note(int(q)),.7,.16,.2),t+k*d+R.uniform(0,.03),g*(1-k)**.7*R.uniform(.5,1),R.uniform(-.8,.8),.5)
def air(t,d,g):
    """glittering dust"""
    x=tt(d); s=hp(R.standard_normal(len(x)),6500)*(.4+.6*np.clip(lp(R.standard_normal(len(x)),18)*14,0,1)); put(s*np.exp(-x/(d*.35))*np.minimum(1,x/.01)*.10,t,g,0,.5)
def riser(t,d=.9,g=.4):
    k=tt(d)/d; s=sweep(d,lambda x:500*(14)**(x**1.3),.8)*k**2.2; tone=sum(np.sin(2*np.pi*np.cumsum(f*(1+.0*k))/SR+p)*k**2.4 for f,p in ((554.37,0),(739.99,1),(1108.7,2),(1479.98,.5)))*.05; put(s+tone,t-d,g,.3*np.sin(np.linspace(0,9,len(k))),.35)
def tap(t,g=.5):
    x=tt(.09); s=.6*np.sin(2*np.pi*1900*x)*np.exp(-x/.009)+.7*np.sin(2*np.pi*620*x)*np.exp(-x/.020); s[:120]+=R.standard_normal(120)*.25*np.exp(-np.arange(120)/36); put(s,t,g,0,.2)
def ding(t,g=.3,a=3,b=5): put(bell(note(a+5),1.3,.42,.3),t,g); put(bell(note(b+5),1.4,.5,.3),t+.11,g*.9)
def flutter(t,d,g,a,b,rate=8.5):
    x=tt(d); k=x/d; f=np.cumsum(rate*(1+.15*np.sin(3*x)))/SR; am=np.maximum(0,np.sin(2*np.pi*f))**2.2; s=sweep(d,lambda q:520+500*q,.8)*am*np.sin(np.pi*np.minimum(1,k*1.0))**.5; put(s,t,g,np.linspace(a,b,len(x)),.3)
def crackle(t,g=.2,pan=0.):
    x=tt(.5); put(lp(R.standard_normal(len(x)),420)*np.exp(-x/.09)*1.6,t,g,pan,.7); 
    for i in range(34): u=R.random()**1.6; q=tt(.012); put(hp(R.standard_normal(len(q)),3500)*np.exp(-q/.0022),t+.08+u*.85,g*.55*(1-u)**.8*R.uniform(.3,1),pan+R.uniform(-.35,.35),.6)
def pad(t,d,notes,g):
    x=tt(d); e=np.minimum(1,x/(d*.45))*np.minimum(1,(d-x)/(d*.4)); s=np.zeros((len(x),2))
    for f in notes:
        for dt in (-.0035,0,.004): p=R.uniform(0,6,2); s+=np.stack([np.sin(2*np.pi*f*(1+dt)*x+p[0])+.35*np.sin(4*np.pi*f*(1+dt)*x+p[1]),np.sin(2*np.pi*f*(1-dt)*x+p[1])+.35*np.sin(4*np.pi*f*(1-dt)*x+p[0])],1)
    put(s*e[:,None]*.05,t,g,0,.6)
# ---- A: the phone falls, a message, a touch, the world grows
whoosh(.36,.75,160,1500,.50,.80,.5,-.1); boom(.40,.42,82,46,.8,.5); sparkle(.44,.5,7,.07); ding(.47,.20)
tap(1.40,.55); whoosh(1.66,.45,500,3400,.26,.6,-.3,.3); riser(2.09,.80,.42)
boom(B0,.80,110,40,1.5,.5); air(B0,2.2,.9); sparkle(B0+.05,1.9,34,.13); whoosh(B0+.22,.95,180,2100,.42,.35,-.5,.5); pad(B0,2.3,(277.18,369.99,554.37),.5)
for i in range(9): put(bell(note(5+i),.8,.18,.2),B0+.55+i*.115,.075,-.6+.15*i,.5)       # the lamps along the road
whoosh(beat(1)-.04,.55,300,3000,.36,.85,-.4,.4)
# ---- C: golden letters
t0=beat(1); boom(t0,.42,90,44,1.0,.3); air(t0,1.6,.6)
for i in range(13): put(bell(note(6+(i*2)%9),.9,.24,.35),t0+.46+i*.055,.10,-.7+.11*i,.45)
ding(t0+1.12,.13,5,7); whoosh(t0+1.30,.95,2600,8200,.13,.5,-.7,.7,.5)
for i in range(10): put(bell(note(9+i),.9,.26,.25),t0+.92+i*.075,.075,-.65+.145*i,.5)      # the band of light runs over the letters
whoosh(beat(2)-.05,.62,280,3200,.42,.86,.4,-.4)
# ---- D: the emerald
t0=beat(2); boom(t0,.50,96,42,1.1,.3); sparkle(t0,1.1,26,.13,10,19); air(t0,1.8,.8); whoosh(t0+.22,.8,240,1800,.24,.4,.6,-.6)
for i in (1,2,3): whoosh(t0+i*.602,.26,900,4200,.13,.55,-.3,.3); put(bell(note(8+i),.9,.3,.3),t0+i*.602,.09,.2,.5)
whoosh(beat(3)-.05,.60,300,3600,.44,.86,-.4,.4)
# ---- E: the flight to the gate
t0=beat(3); boom(t0,.50,88,40,1.2,.25); whoosh(t0+.62,2.1,150,900,.40,.34,-.7,.6,1.0); air(t0,2.0,.5)
for i in range(10): put(bell(note(4+i),.8,.2,.2),t0+.20+i*.15,.07,.7-.14*i,.5)
pad(t0+1.7,1.95,(220.0,277.18,440.0,659.26),.75); whoosh(t0+2.35,1.1,110,420,.42,.55,-.2,.2,.9); sparkle(t0+2.55,.9,16,.10,8,16); riser(beat(4.5)-.02,.75,.40)
# ---- F: the pages
t0=beat(4.5); boom(t0,.62,104,41,1.3,.4); air(t0,1.8,.8); sparkle(t0,1.0,18,.11)
for u,p in ((t0+.98,.5),(t0+2.18,-.5)): whoosh(u+.27,.62,260,3000,.42,.52,p,-p); boom(u+.50,.20,84,50,.5,.2); sparkle(u+.42,.5,9,.09,9,16)
whoosh(beat(6)-.04,.5,300,3000,.34,.86,-.4,.4)
# ---- G: the answer flies off
t0=beat(6); boom(t0,.40,90,43,1.0,.3); tap(t0+.80,.60); whoosh(t0+1.16,.62,260,3400,.46,.62,-.1,.25); boom(t0+1.30,.34,100,48,.8,.35); sparkle(t0+1.30,1.0,26,.14,9,18); air(t0+1.30,1.4,.9); flutter(t0+1.36,1.0,.50,-.1,.5); flutter(t0+1.40,.9,.30,-.2,-.8,9.6); whoosh(beat(7)-.04,.5,320,2600,.34,.86,.5,-.5)
# ---- H: six languages
t0=beat(7); boom(t0,.42,92,43,1.0,.3)
for i in range(6): put(bell(note(5+[0,2,3,5,7,8][i]),1.1,.32,.3),t0+.30+i*.075,.16,-.6+.24*i,.4); whoosh(t0+.32+i*.05,.34,700,3400,.09,.5,-.6+.24*i,-.5+.24*i)
air(t0+.2,1.5,.6); riser(beat(8)-.02,.62,.34)
# ---- I: lanterns, the order
t0=beat(8); boom(t0,.78,112,39,1.6,.45); air(t0,2.4,.9); sparkle(t0,1.4,24,.12); pad(t0,3.6,(277.18,440.0,554.37,659.26),.55)
for dt,p in ((.60,-.5),(1.20,.5),(1.81,-.6),(2.41,.6),(2.70,-.4)): crackle(t0+dt,.15,p)
ding(t0+1.18,.17,3,5); whoosh(DUR-.06,.70,240,2600,.40,.9,-.3,.3)
def hall(x):
    n=int(1.9*SR); e=np.exp(-np.arange(n)/SR/.42); out=[]
    for c in range(2): ir=hp(lp(R.standard_normal(n),5200,1),180)*e; ir[:int(.012*SR)]=0; ir/=np.sqrt((ir**2).sum()); out.append(fftconvolve(x[:,c],ir)[:len(x)])
    return np.stack(out,1)
fx=dry+hall(wet)*.9; L=int(DUR*SR); tail=fx[L:].copy(); fx=fx[:L]; fx[:len(tail)]+=tail*.6      # what rings on goes into the start: the loop has no seam
song=np.fromfile(AD+'/snd/'+('own2.f32' if len(sys.argv)>2 and sys.argv[2]=='own' else 'song.f32'),np.float32).reshape(-1,2).astype(float)[:L]
def limit(x,c=.80):
    """look-ahead limiter"""
    p=np.abs(x).max(1); w=int(.004*SR); from_=np.lib.stride_tricks.sliding_window_view(np.pad(p,(w,w)),2*w+1).max(1); g=np.minimum(1,c/np.maximum(from_,1e-9)); k=np.hanning(2*w+1); k/=k.sum(); g=np.convolve(np.pad(g,(w,w),'edge'),k,'valid'); r=np.empty_like(g); a=0.; rel=math.exp(-1/(.12*SR)); d=1-g
    for i in range(len(d)): a=max(d[i],a*rel); r[i]=a
    return x*(1-r)[:,None]
m=sys.argv[2] if len(sys.argv)>2 else 'mix'; y=fx if m=='fx' else song*.86+fx*.80; y=limit(y); e=int(.004*SR); y[:e]*=np.linspace(0,1,e)[:,None]; y[-e:]*=np.linspace(1,0,e)[:,None]
y.astype(np.float32).tofile(sys.argv[1]+'.f32'); rms=lambda q:20*np.log10(np.sqrt((q**2).mean())+1e-9); print('fx rms %.1f song %.1f mix %.1f peak %.2f'%(rms(fx),rms(song),rms(y),np.abs(y).max()))
