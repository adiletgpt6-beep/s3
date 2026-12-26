# chime.py : the sound of the opening envelope for the site (press 0 s, light .82 s, the page 4.62 s) -> chime-kk.f32
import numpy as np
T0=4.62;U=0.0;TOT=0;
exec(open('snd.py').read().split('for a in(1.0')[0].replace('D=26.4','D=6.6'))
op=np.zeros((N,2));_f=fx;fx=op            # the opening goes to its own track
def F_(m): return 440*2**((m-3-69)/12)      # three semitones down: F major, the key of the Kazakh song
pent=[56,60,63,65,68,70,72,75,77,80,82,84,87,89,92,94,96,99,101,104]          # Ab Bb C Eb F
put(U,tap(),.75)
for i,m in enumerate((84,92,96)): put(U+.07+i*.045,bell(F_(m),2.6),.075,(-1)**i*.5)     # the medallion lights up
def silk(d,lo,hi,p):
    n=int(d*R);u=np.arange(n)/n;x=rng.normal(0,1,n);return (lp(x,hi)-lp(x,lo))*np.sin(np.pi*u**p)**2*(1+.35*np.sin(2*np.pi*9*u+3*u*u))
put(.35,silk(.75,350,3000,.8),.22,-.3);put(.72,silk(.85,500,4200,.7),.26,.35)          # the flaps and the doors of the envelope
def boom():
    n=int(1.6*R);u=np.arange(n)/R;f=F_(41)*(1+.6*np.exp(-u*16));return np.sin(2*np.pi*np.cumsum(f)/R)*np.exp(-u*2.6)*np.minimum(1,u*300)
put(.82,boom(),.26)
for i,m in enumerate(pent[4:]): put(.84+.085*i+.0012*i*i,bell(F_(m),2.4),.085*(1-.028*i),.8*np.sin(i*.9))      # light and petals: a harp upward
g=np.random.default_rng(8)
for a in np.sort(g.uniform(1.0,4.5,40)): put(a,bell(F_(int(g.choice(pent[10:]))+12*int(g.random()<.35)),1.1),.016+.012*g.random(),g.uniform(-.9,.9))   # sparks
n=int(4.0*R);u=np.arange(n)/R;env=np.clip(u/3.3,0,1)**1.5*np.clip((4.0-u)/.45,0,1)
for ch,det in((0,1.0017),(1,.9983)):      # a warm chord grows under it
    y=sum(a*np.sin(2*np.pi*F_(m)*h*det*u+h*m)/h**1.7 for m,a in((44,1),(51,.8),(56,.8),(60,.7),(63,.7),(68,.5)) for h in(1,2,3,4))
    i=int(.8*R);op[i:i+n,ch]+=y*env*.105
n=int(1.15*R);u=np.arange(n)/n;x=rng.normal(0,1,n);x=lp(x,6500)-lp(x,900);put(T0-1.15,x*u**2.6*np.clip((1-u)/.03,0,1),.34)      # the breath before the beat
# a hall around the opening
k=int(1.9*R);u=np.arange(k)/R;L=2**int(np.ceil(np.log2(N+k)));wet=np.zeros((N,2))
for c in(0,1):
    ir=lp(rng.normal(0,1,k),5200)*np.exp(-u*3.4)*np.minimum(1,u/.012);ir/=np.sqrt((ir**2).sum());wet[:,c]=np.fft.irfft(np.fft.rfft(op[:,c],L)*np.fft.rfft(ir,L),L)[:N]
op=op+.38*wet;op*=(np.clip((D-t)/1.7,0,1)**1.3)[:,None];
op*=.72/abs(op).max();op.astype('f4').tofile('chime-kk.f32')
print([round(float(20*np.log10(np.sqrt((op[int(a*R):int((a+.4)*R)]**2).mean())+1e-9)),1) for a in np.arange(0,6.4,.4)])
