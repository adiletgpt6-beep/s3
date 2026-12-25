import numpy as np
R=48000;D=26.4;N=int(R*D);t=np.arange(N)/R
s=np.fromfile('../ad/snd/song.f32','f4').reshape(-1,2)[:N].astype('f8').copy()
rng=np.random.default_rng(3);fx=np.zeros((N,2))
def put(at,x,g,pan=0):
    i=int(at*R);x=x[:N-i];fx[i:i+len(x),0]+=x*g*(1-pan*.5);fx[i:i+len(x),1]+=x*g*(1+pan*.5)
def lp(x,f):
    F=np.fft.rfft(x);q=np.fft.rfftfreq(len(x),1/R);return np.fft.irfft(F/(1+(q/f)**4),len(x))
def tap():
    n=int(.09*R);u=np.arange(n)/R;return np.sin(2*np.pi*190*u)*np.exp(-u*75)+.35*lp(rng.normal(0,1,n),3200)*np.exp(-u*160)
def swipe():
    n=int(.42*R);u=np.arange(n)/n;x=rng.normal(0,1,n);return (lp(x,2600)-lp(x,500))*np.sin(np.pi*u**.6)**2
def bell(f,d):
    n=int(d*R);u=np.arange(n)/R;return sum(a*np.sin(2*np.pi*f*k*u)*np.exp(-u*b) for k,a,b in((1,1,2.6),(2.01,.45,4),(3.98,.22,7)))*np.minimum(1,u*400)
for a in(1.0,20.7,21.92): put(a,tap(),.5)
for a in(7.7,9.9,11.5,14.2,16.7,18.9,23.4): put(a,swipe(),.16)
for i,f in enumerate((1174.7,1480,1760,2349.3)): put(2.1+i*.07,bell(f,2.2),.028,(-1)**i*.6)
for i,f in enumerate((1174.7,1760)): put(22.1+i*.12,bell(f,1.6),.035)
m=s*.86*np.minimum(1,t/.12)[:,None]+fx
m*=np.clip((D-t)/1.5,0,1)[:,None]**1.3
print('song rms',np.sqrt((s**2).mean()),'peak',abs(m).max(),'fx',abs(fx).max());m*=min(1,.89/abs(m).max());m.astype('f4').tofile('mix.f32')
