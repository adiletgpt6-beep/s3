"""steady.py in_dir out_dir f0 f1 [variant] : quiets what the denoiser leaves "boiling" from frame to frame.
Neighbours are moved onto the frame along the motion (optical flow) and averaged in only where they agree."""
import sys, os, numpy as np, cv2, OpenEXR
cv2.setNumThreads(1)
SHOTS = {'A': (0, 134), 'C': (135, 207), 'D': (208, 279), 'E': (280, 387), 'F': (388, 496), 'G': (497, 568), 'H': (569, 640), 'I': (641, 758)}
def shot(n): return next(v for v in SHOTS.values() if v[0] <= n <= v[1])
def read(p):
    with OpenEXR.File(p) as e:
        a = m = None
        for q in e.parts:
            for k, c in q.channels.items():
                x = c.pixels
                if 'Combined' in k or k == 'RGB': a = np.minimum(np.maximum(np.nan_to_num(x[..., :3].astype(np.float32), nan=0, posinf=50), 0), 60)
                elif x.ndim == 2 and ('.scr' in k or k == 'M'): m = (x.astype(np.float32), None if m is None else m[1])
                elif x.ndim == 2 and ('.gld' in k or k == 'Ltr'): m = (None if m is None else m[0], x.astype(np.float32))
        return a, m
tone = lambda a: (np.clip(a/(1+a), 0, 1)**.5)
class Steady:
    def __init__(s, d, v=''): s.d, s.v, s.c = d, v, {}; s.fl = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)
    def path(s, n):
        p = f'{s.d}/{n:04d}.exr'; return p if os.path.exists(p) else f'{s.d}/{n:04d}{s.v}.exr'
    def get(s, n):
        if n not in s.c:
            a, m = read(s.path(n)); t = tone(a); g = cv2.GaussianBlur((t@np.array([.3, .59, .11], np.float32)*255).clip(0, 255).astype(np.uint8), (0, 0), 1.0); s.c[n] = (a, m, t, g)
            for k in [k for k in s.c if k < n-3]: del s.c[k]
        return s.c[n]
    def frame(s, n, r=2, sg=.055):
        f0, f1 = shot(n); a, m, t, g = s.get(n); H, W = g.shape; X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)); A, Wt = t.copy(), np.ones((H, W), np.float32); T = cv2.GaussianBlur(t, (0, 0), 1.2)
        for k in range(-r, r+1):
            if k == 0 or not f0 <= n+k <= f1 or not os.path.exists(s.path(n+k)): continue
            _, _, t2, g2 = s.get(n+k); f = s.fl.calc(g, g2, None); w2 = cv2.remap(t2, X+f[..., 0], Y+f[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(-9, -9, -9))
            d = np.abs(cv2.GaussianBlur(w2, (0, 0), 1.2)-T).max(-1); w = np.exp(-(d/sg)**2)*(.9 if abs(k) == 1 else .6)/(1+(np.hypot(f[..., 0], f[..., 1])/(W*.05))**2); w[d > .16] = 0; A += np.clip(w2, 0, 1)*w[..., None]; Wt += w
        t = np.clip(A/Wt[..., None], 0, .9985); q = t*t; return q/(1-q), m, Wt
def write(p, a, m):
    h = {'compression': OpenEXR.ZIP_COMPRESSION, 'type': OpenEXR.scanlineimage}; c = {'RGB': a.astype(np.float16)}
    if m and m[0] is not None: c['M'] = m[0].astype(np.float16)
    if m and m[1] is not None and m[1].max() > .02: c['Ltr'] = m[1].astype(np.float16)
    with OpenEXR.File(h, c) as e: e.write(p)
if __name__ == '__main__':
    i, o, f0, f1 = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); v = sys.argv[5] if len(sys.argv) > 5 else ''; os.makedirs(o, exist_ok=True); s = Steady(i, v)
    for n in range(f0, f1+1):
        p = f'{o}/{n:04d}{v}.exr'
        if not os.path.exists(p): a, m, _ = s.frame(n); write(p+'.tmp', a, m); os.rename(p+'.tmp', p)
