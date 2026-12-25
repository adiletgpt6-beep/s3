import numpy as np,cv2
from scipy.signal import butter,sosfilt,find_peaks
R=48000;st=np.fromfile('mb.f32','f4').reshape(-1,2);x=st.mean(1);D=len(x)/R
def env(y,h=480): m=len(y)//h;return np.sqrt((y[:m*h].reshape(m,h)**2).mean(1))
bp=lambda y,a,b:sosfilt(butter(4,[a,b],'band',fs=R,output='sos'),y)
side=(st[:,0]-st[:,1])/2
B={'all':env(x),'bass':env(bp(x,35,120)),'voc':env(bp(x,300,3400)),'hi':env(bp(x,6000,15000)),'side':env(side)}
print('5 s blocks');
for k in range(int(D/5)): print('%3d'%(k*5),' '.join('%s %.3f'%(n,e[k*500:(k+1)*500].mean()) for n,e in B.items()))
H=1024;w=np.hanning(4096);n=(len(x)-4096)//H;S=np.abs(np.array([np.fft.rfft(x[i*H:i*H+4096]*w)[:1400] for i in range(n)],'f4'))
L=np.log1p(20*S);fl=np.maximum(np.diff(L,axis=0),0).sum(1);fl=np.maximum(fl-np.convolve(fl,np.ones(43)/43,'same'),0);fr=R/H
ac=np.correlate(fl,fl,'full')[len(fl)-1:];p=[k for k in find_peaks(ac)[0] if 12<k<240];print('periods s',sorted([(round(float(ac[k]/ac[0]),3),round(k/fr,3)) for k in p])[::-1][:10])
f=np.fft.rfftfreq(4096,1/R)[:1400];m=(f>100)&(f<2500);pc=(np.round(12*np.log2(f[m]/440))%12).astype(int);C=np.zeros((n,12))
for q in range(12): C[:,q]=(S[:,m][:,pc==q]**2).sum(1)
g=int(fr);C=C[:n//g*g].reshape(-1,g,12).mean(1);C=np.sqrt(C);C/=np.linalg.norm(C,axis=1,keepdims=True)+1e-9
T=len(C);E=np.stack([np.concatenate([C[min(T-1,i+j)] for j in range(8)]) for i in range(T)]);M=E@E.T/8
im=cv2.resize((np.clip((M-.6)/.4,0,1)*255).astype('u1'),(900,900),interpolation=0)
for s in range(0,T,20): q=int(s*900/T);cv2.putText(im,str(s),(q,12),0,.4,255,1);cv2.putText(im,str(s),(0,q+12),0,.4,255,1)
sp=20*np.log10(S[::8,:700].T[::-1]+1e-3);sp=cv2.resize((np.clip((sp+30)/70,0,1)*255).astype('u1'),(1500,420))
for s in range(0,int(D),10): cv2.putText(sp,str(s),(int(s*1500/D),12),0,.4,255,1)
cv2.imwrite('sim.png',im);cv2.imwrite('spec.png',sp);print(T)
