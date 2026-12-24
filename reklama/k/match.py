"""the own piece gets the tonal balance of the song (soft, at most +-7 dB), then the loudness; own.f32 -> own2.f32"""
import os as _os; AD = _os.environ.get('AD') or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import numpy as np
SR=48000; S=AD+'/snd/'; L=int(25.3*SR); a=np.fromfile(S+'song.f32',np.float32).reshape(-1,2)[:L].astype(float); b=np.fromfile(S+'own.f32',np.float32).reshape(-1,2)[:L].astype(float)
C=31.5*2**(np.arange(0,28)/3)
def bands(x):
    X=np.abs(np.fft.rfft(x.mean(1)))**2; F=np.fft.rfftfreq(len(x),1/SR); return np.array([10*np.log10(X[(F>=c/2**(1/6))&(F<c*2**(1/6))].sum()+1e-9) for c in C])
A,B=bands(a),bands(b); A-=10*np.log10((10**(A/10)).sum()); B-=10*np.log10((10**(B/10)).sum()); d=np.convolve(np.pad(A-B,2,'edge'),np.ones(5)/5,'valid'); d=np.clip(d,-7,8)
print('song',np.round(A[::3],0)); print('own ',np.round(B[::3],0)); print('eq  ',np.round(d[::3],1))
F=np.fft.rfftfreq(L,1/SR); g=10**(np.interp(np.log2(np.maximum(F,10)),np.log2(C),d)/20); y=np.stack([np.fft.irfft(np.fft.rfft(b[:,c])*g,L) for c in (0,1)],1); y*=np.sqrt((a**2).mean())/np.sqrt((y**2).mean())*.98; y=np.tanh(y*1.15)/1.15; print('peak',np.abs(y).max()); y.astype(np.float32).tofile(S+'own2.f32')
