"""dngsong.py SONG.f32 : the Dungan song of the client for the Dungan S2 film: its chorus (53.5 s, a short stop before it) from 4.5 s"""
import numpy as np,json,subprocess,sys
R=48000;x=np.fromfile(sys.argv[1],'f4').reshape(-1,2);y=x[int(53.50*R):int((53.5+29)*R)].copy();k=int(.004*R);y[:k]*=np.linspace(0,1,k)[:,None]
r=lambda a:np.sqrt((a**2).mean());old=np.fromfile('song5_s2ky.f32','f4').reshape(-1,2)[5*R:28*R];g=r(old)/r(y[:23*R]);print('gain',g);y*=g
np.r_[np.zeros((int(4.47*R),2),'f4'),y].astype('f4').tofile('song5_s2dng.f32')
o=json.load(open('songs.json'));o['s2dng']=dict(t0=53.5,tempo=1.0,major=4,D=240.0);json.dump(o,open('songs.json','w'))
subprocess.run(['/usr/bin/ffmpeg','-nostdin','-loglevel','error','-y','-f','f32le','-ar','48000','-ac','2','-i','../ad/snd/fx.f32','-af','rubberband=pitch=%.6f'%(2**(2/12)),'-f','f32le','fx5_s2dng.f32'],check=True)
