"""mix6.py s1ky : the sound of the calm film (the pushes of the finger are at Q1, 14.35, 19.38) from the ready song5_/song4_ parts -> mix6<key>.f32"""
import sys,json,subprocess,os,numpy as np
q=sys.argv[1];s,l=q[:2],q[2:];Q1={'s1':8.4,'s2':7.6,'s3':9.33}[s];w=lambda k:(k+6)%12-6
if s=='s3': o,x=dict(ky=(-2,-3),ru=(-3,3),kk=(-3,3),uz=(-2,-1),tr=(-3,3),en=(0,1))[l];song='ky4.f32' if l=='ky' else f'song4_{l}.f32';fx='fx_sh.f32' if l=='ky' else f'fx_{l}.f32';old=f'mix4{l}.f32'
else: m=json.load(open('songs.json'))[q]['major'];o,x=w(m-8),w(m-2);song=f'song5_{q}.f32';fx=f'fx5_{q}.f32';old=f'mix5{q}.f32'
D=f'sn_{q}';os.makedirs(D,exist_ok=True);src=open('snd2.py').read()
for a,b in(("W_=(14.75,17.25,19.35)+((6.9,9.3) if V=='day' else ())",f"W_=({Q1-.03},14.32,19.35)"),("for q in(6.93,9.33,12.93,24.2)",f"for q in({Q1},14.35,24.2)")): assert a in src;src=src.replace(a,b)
open(D+'/snd2.py','w').write(src);t=open('snd3.py').read();assert "part(4.5,13.3)" in t;open(D+'/snd3.py','w').write(t.replace("part(4.5,13.3)","part(4.5,6.5)").replace("open('snd2.py')",f"open('{D}/snd2.py')"))
t=open('snd4.py').read().replace("open('snd3.py')",f"open('{D}/snd3.py')");open(D+'/snd4.py','w').write(t)
subprocess.run([sys.executable,D+'/snd4.py',song,f'mix6{q}.f32'],check=True,env=dict(os.environ,OPEN=str(o),FXS=str(x),FXF=fx,GAIN='0'),stdout=subprocess.DEVNULL)
R=48000;a,b=(np.fromfile(f,'f4').reshape(-1,2) for f in(f'mix6{q}.f32',old));d=lambda y:round(float(20*np.log10(np.sqrt((y**2).mean())+1e-9)),1);print(q,len(a)/R,'silence',abs(a[:R]).max(),'opening as before',d(a[:4*R]-b[:4*R]),'rest differs',d(a[7*R:]-b[7*R:]),'level',d(a[7*R:]))
