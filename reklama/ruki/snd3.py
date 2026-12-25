# snd3.py SONG.f32 : the Kyrgyz light version. Silence, the tap, the sound of the opening, and only then (4.5 s) the song (F minor: the bells are tuned to it)
import sys,re
src=open('snd2.py').read().split("n=int(1.2*R)")[0];sys.argv=['snd2.py','day',sys.argv[1]]
src=re.sub(r"for i,f in enumerate\(\(1174\.7,1480,1760,2349\.3\)\): put\(2\.1.*\n","",src)
for a,b in(('1174.7','1396.9'),('1480','1661.2'),('1760','2093'),('2349.3','2793.8'),('2960','3322.4')): src=src.replace(a,b)
src=src.replace("part(3.7,13.3)","part(4.5,13.3)")
exec(src)
T0=4.5;U=1.02
s*=(np.clip((t-T0+.012)/.012,0,1))[:,None]
op=np.zeros((N,2));_f=fx;fx=op            # the opening goes to its own track
def F_(m): return 440*2**((m-69)/12)
pent=[56,60,63,65,68,70,72,75,77,80,82,84,87,89,92,94,96,99,101,104]          # Ab Bb C Eb F
put(U,tap(),.75)
for i,m in enumerate((84,92,96)): put(U+.07+i*.045,bell(F_(m),2.6),.075,(-1)**i*.5)     # the medallion lights up
def silk(d,lo,hi,p):
    n=int(d*R);u=np.arange(n)/n;x=rng.normal(0,1,n);return (lp(x,hi)-lp(x,lo))*np.sin(np.pi*u**p)**2*(1+.35*np.sin(2*np.pi*9*u+3*u*u))
put(1.35,silk(.75,350,3000,.8),.22,-.3);put(1.75,silk(.85,500,4200,.7),.26,.35)          # the flaps and the doors of the envelope
def boom():
    n=int(1.6*R);u=np.arange(n)/R;f=F_(41)*(1+.6*np.exp(-u*16));return np.sin(2*np.pi*np.cumsum(f)/R)*np.exp(-u*2.6)*np.minimum(1,u*300)
put(2.0,boom(),.26)
for i,m in enumerate(pent[4:]): put(2.0+.085*i+.0012*i*i,bell(F_(m),2.4),.085*(1-.028*i),.8*np.sin(i*.9))      # light and petals: a harp upward
g=np.random.default_rng(8)
for a in np.sort(g.uniform(2.2,4.35,34)): put(a,bell(F_(int(g.choice(pent[10:]))+12*int(g.random()<.35)),1.1),.016+.012*g.random(),g.uniform(-.9,.9))   # sparks
n=int(2.75*R);u=np.arange(n)/R;env=np.clip(u/2.2,0,1)**1.5*np.clip((2.75-u)/.32,0,1)
for ch,det in((0,1.0017),(1,.9983)):      # a warm chord grows under it
    y=sum(a*np.sin(2*np.pi*F_(m)*h*det*u+h*m)/h**1.7 for m,a in((44,1),(51,.8),(56,.8),(60,.7),(63,.7),(68,.5)) for h in(1,2,3,4))
    i=int(1.95*R);op[i:i+n,ch]+=y*env*.105
n=int(1.15*R);u=np.arange(n)/n;x=rng.normal(0,1,n);x=lp(x,6500)-lp(x,900);put(T0-1.15,x*u**2.6*np.clip((1-u)/.03,0,1),.34)      # the breath before the beat
# a hall around the opening
k=int(1.9*R);u=np.arange(k)/R;L=2**int(np.ceil(np.log2(N+k)));wet=np.zeros((N,2))
for c in(0,1):
    ir=lp(rng.normal(0,1,k),5200)*np.exp(-u*3.4)*np.minimum(1,u/.012);ir/=np.sqrt((ir**2).sum());wet[:,c]=np.fft.irfft(np.fft.rfft(op[:,c],L)*np.fft.rfft(ir,L),L)[:N]
op=op+.38*wet;op*=(1-.75*np.clip((t-T0)/.35,0,1))[:,None];op[:int(U*R)]=0
op*=.62/abs(op).max();fx=_f;fx[:int(4.45*R)]=0
m=(s*.86+fx)*1.0;m*=np.clip((D-t)/.9,0,1)[:,None]**1.2;m[:int((T0-.02)*R)]=0
i=int(T0*R);G=10**((-14.2+0)/20)
# loudness of the song part is set by ffmpeg's measure passed as GAIN (dB)
import os
m*=10**(float(os.environ.get('GAIN','0'))/20);m+=op
q=.72;m=np.where(abs(m)>q,np.sign(m)*(q+(.86-q)*(1-np.exp(-(abs(m)-q)/(.86-q)))),m)
m.astype('f4').tofile('mix3ky.f32')
r=lambda a,b:round(float(20*np.log10(np.sqrt((m[int(a*R):int(b*R)]**2).mean())+1e-9)),1)
print('dB',[(a,r(a,a+.25)) for a in np.arange(0,7,.25)])
