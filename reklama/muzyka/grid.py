# grid.py SONG.f32 A B BEAT : the beat inside A..B, the bar lines, and how loud the voice is on every line (a quiet line is a good place for a cut)
import numpy as np,sys,cv2
from scipy.signal import butter,sosfilt
R=48000;st=np.fromfile(sys.argv[1],'f4').reshape(-1,2);x=st.mean(1);A,B,b0=map(float,sys.argv[2:5]);h=240
def env(lo,hi): y=sosfilt(butter(4,[lo,hi],'band',fs=R,output='sos'),x);return np.sqrt((y[:len(y)//h*h].reshape(-1,h)**2).mean(1))
k,m,z=env(35,120),env(400,3000),env(5000,14000);d=lambda e:np.maximum(e[2:]-e[:-2],0);o=d(k)/d(k).max()+d(z)/d(z).max()+d(m)/d(m).max()
f=lambda T,p,A=A,B=B:np.mean([o[int((p+i*T)*200)-1:int((p+i*T)*200)+3].max() for i in range(int((B-p)/T))])
T,p=max(((f(T,p),T,p) for T in np.arange(b0*.985,b0*1.015,.0001) for p in A+np.arange(0,T,.02)))[1:];T,p=max(((f(t,q),t,q) for t in np.arange(T-.0004,T+.0004,.00002) for q in np.arange(p-.03,p+.03,.005)))[1:]
print('beat',round(T,5),'bpm',round(60/T,2),'phase',round(p,3),'bar',round(4*T,4))
for q in range(4): print('downbeat?',q,round(float(f(4*T,p+q*T)),3),'bass',round(float(np.mean([d(k)[int((p+(q+4*i)*T)*200)-1:int((p+(q+4*i)*T)*200)+4].max() for i in range(int((B-p)/4/T)-1)])),4))
for q in range(4): print(q,[(round(p+(q+4*i)*T,2),round(float(m[int((p+(q+4*i)*T-.1)*200):int((p+(q+4*i)*T)*200)-2].mean()*100))) for i in range(int((B-p)/4/T)+1)])
