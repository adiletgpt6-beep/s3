"""four moments of the invitation's own film, cut to the beat, for the inside of the stone"""
import os as _os; AD = _os.environ.get('AD') or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import subprocess, numpy as np, cv2, math
S=AD+'/'; V=_os.environ.get('FILM') or _os.path.dirname(AD)+'/public/media/film-ultra.mp4'; W,H=720,1014; N=18; SP=1.6
CUT=[(5.55,.50,.40,1.10),(13.35,.44,.58,1.30),(32.45,.44,.47,1.18),(47.05,.44,.66,1.36)]   # start second, middle of interest (x, y of the crop), zoom
k=0
for j,(t0,cx,cy,z0) in enumerate(CUT):
    n=int((N+2)*SP*24/30)+4; raw=subprocess.run(['ffmpeg','-v','error','-ss',str(t0),'-i',V,'-frames:v',str(n),'-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout; F=np.frombuffer(raw,np.uint8).reshape(-1,1280,720,3).astype(np.float32)/255
    for i in range(N):
        x=i*SP*24/30; a=int(x); f=x-a; q=F[a]*(1-f)+F[a+1]*f; q=q[133:133+H]; z=z0*(1+.07*i/N); w,h=W/z,H/z; x0=min(max(cx*W-w/2,0),W-w); y0=min(max(cy*H-h/2,0),H-h); q=cv2.warpAffine(q,np.float32([[z,0,-x0*z],[0,z,-y0*z]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        q=np.clip(q,0,1)**.86; g=math.exp(-i/1.6) if j else .5*math.exp(-i/2.); yy,xx=np.mgrid[:H,:W].astype(np.float32); d=np.exp(-(((xx/W-(.15+.25*j))/.55)**2+((yy/H-.4)/.8)**2)); leak=np.array([.45,.78,1.])*d[...,None]*g*1.1; q=1-(1-q)*(1-np.clip(leak,0,.96)); cv2.imwrite(S+f'tex/film/{k:03d}.png',(np.clip(q,0,1)*255+.5).astype(np.uint8)); k+=1
print(k)
R=[cv2.resize(cv2.imread(S+f'tex/film/{i:03d}.png'),(213,300)) for i in range(0,72,6)]; cv2.imwrite(S+'t/mini.jpg',np.hstack(R),[1,90])
