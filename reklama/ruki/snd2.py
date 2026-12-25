import numpy as np
exec(open('snd.py').read().split("for a in(1.0")[0].replace("D=26.4","D=831/30"))
fxa=np.fromfile('../ad/snd/fx.f32','f4').reshape(-1,2).astype('f8')
def part(a,b,sh=0,g=1):
    i,j=int(a*R),min(int(b*R),len(fxa));x=fxa[i:j].copy();k=int(.12*R);x[:k]*=np.linspace(0,1,k)[:,None];x[-k:]*=np.linspace(1,0,k)[:,None];o=i+int(sh*R);x=x[:N-o];fx[o:o+len(x)]+=x*g
part(3.7,13.3);part(20.9,25.3,2.4)
for a in(1.02,21.17,22.24): put(a,tap(),.5)
for a in(14.75,17.25,19.35): put(a,swipe(),.17)
for i,f in enumerate((1174.7,1480,1760,2349.3)): put(2.1+i*.07,bell(f,2.2),.03,(-1)**i*.6)
for i,f in enumerate((1174.7,1760,2349.3)): put(22.4+i*.11,bell(f,1.8),.035)
n=int(1.2*R);u=np.arange(n)/n;put(3.3,lp(rng.normal(0,1,n),1800)*u**3,.16)   # the dive
m=s*.86*np.minimum(1,t/.12)[:,None]+fx;m*=np.clip((D-t)/.9,0,1)[:,None]**1.2
q=.80;m=np.where(abs(m)>q,np.sign(m)*(q+(.93-q)*(1-np.exp(-(abs(m)-q)/(.93-q)))),m)
print('fx rms',np.sqrt((fx**2).mean()),'song',np.sqrt((s**2).mean()),'pk',abs(m).max());m.astype('f4').tofile('mix2.f32')
