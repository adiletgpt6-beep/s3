# cutat.py SONG.f32 OUT.f32 FROM LENGTH : an exact cut that repeats; its last 20 ms melt into what stands before FROM
import numpy as np,sys
R=48000;st=np.fromfile(sys.argv[1],'f4').reshape(-1,2);T0,L=map(float,sys.argv[3:5]);i=int(T0*R);s=st[i:i+int(round(L*R))].copy();n=960;u=np.linspace(0,1,n)[:,None]
s[-n:]=s[-n:]*(1-u)+st[i-n:i]*u;s.tofile(sys.argv[2]);A=lambda z:[round(float(np.sqrt((z[j:j+4800]**2).mean())),2) for j in range(0,len(z)-4799,4800)];m=s.mean(1);print('seam',A(np.r_[m[-48000:],m[:72000]]))
