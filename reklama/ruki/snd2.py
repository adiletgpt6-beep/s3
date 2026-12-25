import numpy as np,sys
V=sys.argv[1] if len(sys.argv)>1 else '';TOT=759 if V=='night' else 933 if V=='day' else 831
exec(open('snd.py').read().split("for a in(1.0")[0].replace("D=26.4","D=TOT/30"))
KY=V=='day' and len(sys.argv)>2      # snd2.py day SONG.f32 : another song (48 kHz stereo, already cut and fitted to the bars)
if KY:
    s=np.fromfile(sys.argv[2],'f4').reshape(-1,2).astype('f8');s=np.r_[s,np.zeros((N,2))][:N];s*=.150/np.sqrt((s**2).mean())
fxa=np.fromfile('../ad/snd/fx.f32','f4').reshape(-1,2).astype('f8')
def part(a,b,sh=0,g=1):
    i,j=int(a*R),min(int(b*R),len(fxa));x=fxa[i:j].copy();k=int(.12*R);x[:k]*=np.linspace(0,1,k)[:,None];x[-k:]*=np.linspace(1,0,k)[:,None];o=i+int(sh*R);x=x[:N-o];fx[o:o+len(x)]+=x*g
if V=='night':
    part(3.7,6.95);part(9.0,13.1,1.2);part(20.9,25.3);T=(1.02,18.665,19.735);W_=(8.27,14.745,16.845)
else: part(3.7,13.3);part(20.9,25.3,2.4);T=(1.02,21.17,22.24);W_=(14.75,17.25,19.35)+((6.9,9.3) if V=='day' else ())
for a in T: put(a,tap(),.5)
for a in W_: put(a,swipe(),.17)
for i,f in enumerate((1174.7,1480,1760,2349.3)): put(2.1+i*.07,bell(f,2.2),.03,(-1)**i*.6)
for i,f in enumerate((1174.7,1760,2349.3)): put(T[2]+.16+i*.11,bell(f,1.8),.035)
if V=='day':
    for q in(6.93,9.33,12.93,24.2):
        for i,f in enumerate((1760,2349.3,2960)): put(q+i*.06,bell(f,1.6),.02,(-1)**i*.6)
if V=='day':
    put(26.6,swipe(),.16)
    for i,f in enumerate((1174.7,1480,1760,2349.3,2960)): put(27.25+i*.07,bell(f,2.2),.032,(-1)**i*.6)
n=int(1.2*R);u=np.arange(n)/n;put(3.3,lp(rng.normal(0,1,n),1800)*u**3,.16)   # the dive
m=s*.86*np.minimum(1,t/.12)[:,None]+fx;m*=np.clip((D-t)/.9,0,1)[:,None]**1.2
q=.80;m=np.where(abs(m)>q,np.sign(m)*(q+(.93-q)*(1-np.exp(-(abs(m)-q)/(.93-q)))),m)
print('fx rms',np.sqrt((fx**2).mean()),'song',np.sqrt((s**2).mean()),'pk',abs(m).max());m.astype('f4').tofile('mix2%s%s.f32'%(V,'_ky' if KY else ''))
