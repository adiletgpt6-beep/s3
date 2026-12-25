# loop.py SONG.f32 START LAG : around these seconds, the exact round of a song (48 kHz stereo) that repeats without a seam, its bar and its key
import numpy as np,sys
from scipy.signal import butter,sosfilt,correlate
R=48000;x=np.fromfile(sys.argv[1],'f4').reshape(-1,2).mean(1);S0,G=float(sys.argv[2]),float(sys.argv[3]);lags=[]
for a in np.arange(S0+2,S0+G-8,7):
    s=x[int(a*R):int((a+6)*R)];z=x[int((a+G-4)*R):int((a+G+10)*R)];c=correlate(z,s,'valid',method='fft');en=np.r_[0,(z.astype('f8')**2).cumsum()];r=c/np.sqrt(en[len(s):]-en[:-len(s)])[:len(c)]/np.sqrt((s**2).sum());k=int(r.argmax());lags.append((round(G-4+k/R,4),round(float(r[k]),2)));print('at',round(a,1),lags[-1])
L=float(np.median([l for l,r in lags if r>.3] or [G]));print('lag',L)
h=480;b=sosfilt(butter(4,[35,120],'band',fs=R,output='sos'),x);E=np.sqrt((b[:len(b)//h*h].reshape(-1,h)**2).mean(1));A=np.sqrt((x[:len(x)//h*h].reshape(-1,h)**2).mean(1));o=np.maximum(np.diff(E,prepend=0),0)+.5*np.maximum(np.diff(A,prepend=0),0);i=int(S0*100);o=o[i:i+int(L*100)]
f=lambda p,T:np.mean([o[max(0,int((p+k*T)*100)-1):int((p+k*T)*100)+3].max() for k in range(int((L-1)/T))])
for n in range(int(L/2.9),int(L/1.6)+1):
    T=L/n;q=max((float(f(p,T)),round(float(p),2)) for p in np.arange(0,T,.01));print('bars',n,'bar',round(T,4),'best',round(q[0],4),'at',round(S0+q[1],2))
for c in(S0-1,S0+L-1): print('rms/20ms from',round(c,2),[round(float(v),2) for v in A[int(c*100):int(c*100)+240:4]])
def key(a,b):
    y=x[int(a*R):int(b*R)];F=np.abs(np.fft.rfft(y*np.hanning(len(y))));f=np.fft.rfftfreq(len(y),1/R);m=(f>110)&(f<1500);p=12*np.log2(f[m]/440)+9;c=np.array([(F[m]**1.2*np.exp(-((((p-q+6)%12)-6)/.25)**2)).sum() for q in range(12)]);NN='C C# D Eb E F F# G Ab A Bb B'.split()
    M=[6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88];m=[6.33,2.68,3.52,5.38,2.6,3.53,2.54,4.75,3.98,2.69,3.34,3.17]
    print('key',round(a),round(b),sorted([(round(float(np.corrcoef(c,np.roll(v,q))[0,1]),2),NN[q]+z) for q in range(12) for v,z in((M,''),(m,'m'))])[::-1][:3],{n:round(float(v/c.max()),2) for n,v in zip(NN,c)})
key(S0,S0+15);key(S0,S0+L)
