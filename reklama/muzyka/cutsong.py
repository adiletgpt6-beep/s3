# cutsong.py SONG.f32 OUT.f32 ABOUT LAG LUFS : cuts one round; its first sample is the attack nearest to ABOUT; loudness to -12.2
import numpy as np,sys
R=48000;st=np.fromfile(sys.argv[1],'f4').reshape(-1,2);x=st.mean(1);a,L,lu=map(float,sys.argv[3:6]);i=int((a-.12)*R)
k=np.abs(x[i:i+int(.26*R)]);k=np.array([np.sqrt((k[j*48:(j+2)*48]**2).mean()) for j in range(255)]);d=np.array([k[j:j+8].mean()-k[max(0,j-12):j].mean() if j>11 else 0 for j in range(245)]);on=int(d.argmax());T0=a-.12+on/1000-.004
s=st[int(T0*R):int(T0*R)+int(round(L*R))].copy();n=144;s[:n]*=np.linspace(0,1,n)[:,None];s[-n:]*=np.linspace(1,0,n)[:,None];(s*10**((-12.2-lu)/20)).astype('f4').tofile(sys.argv[2])
print('from',round(T0,3),'to',round(T0+L,3),'jump',round(float(d[on]),2));g=lambda z:[round(float(np.sqrt((z[j:j+2400]**2).mean())),2) for j in range(0,len(z)-2399,2400)];m=s.mean(1);q=int((T0+L-.6)*R);print('loop',g(np.r_[m[-28800:],m[:28800]]));print('song',g(x[q:q+57600]))
