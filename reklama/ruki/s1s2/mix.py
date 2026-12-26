"""mix.py s1ky FFMPEG : silence, the tap, the sound of the opening in the key of the song, the chorus from 4.5 s -> mix5<key>.f32 (snd4.py)"""
import sys,json,subprocess,os,numpy as np
q=sys.argv[1];F=sys.argv[2];R=48000;o=json.load(open('songs.json'))[q];s,l=q[:2],q[2:]
CH=dict(s1ky=39.68,s1ru=32.665,s1kk=33.636,s1uz=34.688,s1tr=49.773,s1en=34.913)      # choruses of S1; its songs are loops without a seam
t0=CH.get(q,o['t0']);w=lambda k:(k+6)%12-6
f='/home/user/s1/public/audio/%s-1-96.m4a'%l if s=='s1' else '/home/user/s2/public/media/%s-1-long.mp3'%l
x=np.frombuffer(subprocess.run([F,'-loglevel','error','-i',f,'-f','f32le','-ar','48000','-ac','2','-'],capture_output=True,check=True).stdout,'f4').reshape(-1,2)
x=np.r_[x,x][int(t0*R):int((t0+29)*R)];r=subprocess.run([F,'-loglevel','error','-f','f32le','-ar','48000','-ac','2','-i','-']+(['-af','rubberband=tempo=%.5f'%o['tempo']] if o['tempo']!=1 else [])+['-f','f32le','-'],input=x.astype('f4').tobytes(),capture_output=True,check=True).stdout
y=np.frombuffer(r,'f4').reshape(-1,2).copy();k=int(.004*R);y[:k]*=np.linspace(0,1,k)[:,None];np.r_[np.zeros((int(4.47*R),2),'f4'),y].astype('f4').tofile('song5_%s.f32'%q)
X=w(o['major']-2);subprocess.run([F,'-loglevel','error','-y','-f','f32le','-ar','48000','-ac','2','-i','../ad/snd/fx.f32','-af','rubberband=pitch=%.6f'%(2**(X/12)),'-f','f32le','fx5_%s.f32'%q],check=True)
subprocess.run([sys.executable,'snd4.py','song5_%s.f32'%q,'mix5%s.f32'%q],check=True,env=dict(os.environ,OPEN=str(w(o['major']-8)),FXS=str(X),FXF='fx5_%s.f32'%q,GAIN='0'),stdout=open('snd5_%s.log'%q,'w'))
m=np.fromfile('mix5%s.f32'%q,'f4').reshape(-1,2);d=lambda a,b:round(float(20*np.log10(np.sqrt((m[int(a*R):int(b*R)]**2).mean())+1e-9)))
print(q,'sec',len(m)/R,'silence',float(abs(m[:R]).max()),'dB',[d(a,a+2) for a in range(0,31,2)],'pk',round(float(abs(m).max()),2))
