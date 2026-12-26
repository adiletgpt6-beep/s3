"""song.py : for each site and language the best place of the song, its tempo against the cuts (2.409 s) and its key -> songs.json"""
import numpy as np,subprocess,json,sys
R=48000;CUT=2.409
S1=dict(ky=(.97,.96775),ru=(.9,.88235),kk=(.909,.90909),uz=(.9375,.9375),tr=(.682,1.36364),en=(.85,.9462))
S2=dict(ky=(75.34,240/134/4),ru=(74.12,.5),kk=(78.3,240/132/4),uz=(74.6,240/87/4),tr=(74.44,1.6/4),en=(76.85,1.605/4))
def load(f): return np.frombuffer(subprocess.run([sys.argv[1],'-loglevel','error','-i',f,'-f','f32le','-ar','48000','-ac','2','-'],capture_output=True,check=True).stdout,'f4').reshape(-1,2)
MA=np.array([6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88]);MI=np.array([6.33,2.68,3.52,5.38,2.60,3.53,2.54,4.75,3.98,2.69,3.34,3.17])
def key(x):
    m=x.mean(1)[::4];n=8192;w=np.hanning(n);c=np.zeros(12);f=np.fft.rfftfreq(n,4/R);b=(f>80)&(f<1500);pc=np.round(12*np.log2(f[b]/440)+69).astype(int)%12
    for i in range(0,len(m)-n,n//2): a=np.abs(np.fft.rfft(m[i:i+n]*w))[b];np.add.at(c,pc,a/ (a.max()+1e-9))
    r=[(np.corrcoef(np.roll(q,k),c)[0,1],k if j==0 else (k+3)%12,'Mm'[j]) for j,q in enumerate((MA,MI)) for k in range(12)];r.sort(reverse=True);return r[0],r[1]
o={}
for s in('s1','s2'):
    for l in('ky','ru','kk','uz','tr','en'):
        x=load('/home/user/s1/public/audio/%s-1-96.m4a'%l if s=='s1' else '/home/user/s2/public/media/%s-1-long.mp3'%l);D=len(x)/R;m=x.mean(1)
        e=np.array([np.sqrt((m[int(t*R):int((t+4)*R)]**2).mean()) for t in np.arange(0,D-4,1)])
        if s=='s2': t0,beat=S2[l]
        else:
            first,step=S1[l];beat=step/2;c=[first+k*step*2 for k in range(int((D-28-first)/step/2)+1)]
            # a bar where the song grows: loud after it, quieter before it
            lv=lambda a,b:np.sqrt((m[int(max(0,a)*R):int(b*R)]**2).mean()+1e-9)
            c=[(lv(t,t+24)/m.std()+.5*lv(t,t+4)/lv(t-4,t) if t>5 else 0,t) for t in c];c.sort(reverse=True);t0=c[0][1];print('   ',[(round(a,2),round(t,1)) for a,t in c[:5]])
        n=round(CUT/beat*2)/2;tempo=n*beat/CUT;k=key(x[int(t0*R):int((t0+27)*R)])
        if abs(tempo-1)>.037: tempo=1.
        o[s+l]=dict(t0=round(float(t0),3),tempo=round(float(tempo),4),major=int(k[0][1]),D=round(D,1));print(s,l,o[s+l],'beats',n,[(round(float(a),2),b,c) for a,b,c in k],[int(100*v/e.max()) for v in e[::4]])
json.dump(o,open('songs.json','w'))
