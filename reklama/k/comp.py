"""The montage: plate + screens of the invitation + gold dust + light + grade + captions.
comp.py still out.jpg lang W plates frames...      |   comp.py seg out.mp4 lang W plates f0 f1"""
import os as _os; AD = _os.environ.get('AD') or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import sys, os, json, math, glob, subprocess
sys.path.insert(0, AD+'/k')
import numpy as np, cv2, OpenEXR
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from texts import *
cv2.setNumThreads(1)
S = AD+'/'; FPS = 30; BAR = 2.409; B0 = 2.1; beat = lambda n: B0+n*BAR
SHOTS = {'A': (0, 134), 'C': (135, 207), 'D': (208, 279), 'E': (280, 387), 'F': (388, 496), 'G': (497, 568), 'H': (569, 640), 'I': (641, 758)}
SW, SH = .76-.046, 1.62-.046
clamp = lambda x: min(1., max(0., x))
def ss(a, b, x): t = clamp((x-a)/(b-a)); return t*t*(3-2*t)
def eo(a, b, x, p=3): return 1-(1-clamp((x-a)/(b-a)))**p
def back(a, b, x, s=1.7): t = clamp((x-a)/(b-a))-1; return 0. if x <= a else 1+t*t*((s+1)*t+s)
def shot_of(n): return next(k for k, (a, b) in SHOTS.items() if a <= n <= b)

class Comp:
    def __init__(s, lang, W, plates, meta='m'):
        s.lang, s.W, s.H, s.k, s.pl = lang, W, W*16//9, W/1080, plates; s.M = {}; s.cache = {}; s.var = 'lat' if lang in ('uz', 'tr', 'en') else 'cyr'
        for k in SHOTS: s.M[k] = {int(a): b for a, b in json.load(open(S+f'{meta}/meta_{k}.json')).items()}
        yy, xx = np.mgrid[:s.H, :s.W].astype(np.float32); s.xx, s.yy = xx, yy; r = np.hypot((xx/s.W-.5)*1.05, (yy/s.H-.5)*1.0); s.vig = np.clip((r-.30)/.45, 0, 1)[..., None]**1.6; s.ruf = np.random.default_rng(5)
    # ---- plate
    def plate(s, n):
        p = f'{s.pl}/{n:04d}.exr'
        if not os.path.exists(p): p = f'{s.pl}/{n:04d}{s.var}.exr'
        with OpenEXR.File(p) as e:
            m = g = None
            for q in e.parts:
                for k, c in q.channels.items():
                    if 'Combined' in k or k == 'RGB': a = c.pixels[..., :3].astype(np.float32)
                    if '.scr' in k or k == 'M': m = c.pixels.astype(np.float32)
                    if '.gld' in k or k == 'Ltr': g = c.pixels.astype(np.float32)
        a = np.maximum(np.nan_to_num(a, nan=0, posinf=50), 0); a = np.minimum(a, 60)
        if a.shape[1] != s.W: a = np.expm1(np.maximum(cv2.resize(np.log1p(a), (s.W, s.H), interpolation=cv2.INTER_CUBIC), 0)); m = np.clip(cv2.resize(m, (s.W, s.H), interpolation=cv2.INTER_LINEAR), 0, 1)
        s.g = None if g is None or g.max() < .02 else np.clip(g if g.shape == (s.H, s.W) else cv2.resize(g, (s.W, s.H), interpolation=cv2.INTER_LINEAR), 0, 1)
        if s.g is not None: s.g = s.calm(s.g)
        return a, s.calm(np.clip(m, 0, 1))
    def calm(s, m):
        """the mask is not denoised: where movement or depth of field spreads an edge into grain, smooth it; sharp edges stay"""
        if m.max() < .01: return m
        k = s.W/720; m = m.astype(np.float32); h = np.abs(m-cv2.medianBlur(m, 5)); b = int(8*k)*2+1; w = np.clip((cv2.blur(h, (b, b))-.004)/.012, 0, 1); w = np.clip(cv2.GaussianBlur(w, (0, 0), 5*k)*1.5, 0, 1); m = cv2.GaussianBlur(m, (0, 0), .8*k)
        return m*(1-w)+cv2.GaussianBlur(m, (0, 0), 5*k)*w if w.max() > .02 else m
    # ---- camera
    def cam(s, n): sh = shot_of(n); return s.M[sh].get(n) or s.M[sh][min(s.M[sh], key=lambda q: abs(q-n))]
    def proj(s, c, P):
        """world points (k,3) -> pixels (k,2), depth"""
        M = np.array(c['cam']); P = (np.asarray(P, float)-M[:3, 3])@M[:3, :3]; d = np.maximum(-P[:, 2], 1e-6); f = c['lens']/24*s.W; return np.stack([s.W/2+P[:, 0]/d*f, s.H/2-P[:, 1]/d*f], 1), -P[:, 2]
    def unproj(s, c, x, y, d):
        """the world point that is seen at pixel x, y at distance d"""
        M = np.array(c['cam']); f = c['lens']/24*s.W; return M[:3, 3]+M[:3, :3]@np.array([(x-s.W/2)/f*d, (s.H/2-y)/f*d, -d])
    def corners(s, n, i):
        c = s.cam(n); m = np.array(c['phones'][i]); q = np.array([(-SW/2, SH/2, .0008, 1), (SW/2, SH/2, .0008, 1), (SW/2, -SH/2, .0008, 1), (-SW/2, -SH/2, .0008, 1)])@m.T; p, d = s.proj(c, q[:, :3]); nrm = m[:3, 2]; face = float(nrm@(np.array(c['cam'])[:3, 3]-m[:3, 3])); return p, face, float(d.mean()), d.min() > 0
    def names3d(s, a, n):
        if shot_of(n) != 'C' or s.g is None: return a
        t = n/FPS-beat(1); k = ss(.10, .75, t)*(1-ss(2.05, 2.35, t)); g = s.g[..., None]; e = np.exp(-((s.xx/s.W-.5)/.50)**4-((s.yy/s.H-.415)/.20)**4)[..., None]; a = a*(1-.52*k*e*(1-g)); y = a@np.array([.3, .59, .11], np.float32); f = np.clip(y/.42, 0, 9)**.38; a = a*(1+g*k*(f[..., None]*1.18*np.array([1.05, .955, .76], np.float32)-1)); return a
    # ---- pictures of the invitation
    def jpg(s, p):
        if p not in s.cache:
            if len(s.cache) > 90: s.cache.pop(next(iter(s.cache)))
            a = cv2.imread(p, cv2.IMREAD_UNCHANGED); s.cache[p] = a
        return s.cache[p]
    def film(s, t, lang=None):
        """picture of the site's own film nearest to second t"""
        l = lang or s.lang
        if ('L', l) not in s.cache: s.cache[('L', l)] = np.array(sorted(int(os.path.basename(f)[:-4]) for f in glob.glob(S+f'scr/{l}/[0-9]*.jpg')))
        F = s.cache[('L', l)]; k = int(F[np.abs(F-t*30).argmin()]); return s.jpg(S+f'scr/{l}/{k:04d}.jpg')
    def screen(s, n, i):
        """what phone i shows at frame n -> uint8 BGR 864x1904, gain"""
        t = n/FPS; sh = shot_of(n); l = s.lang
        if sh == 'A':
            bg = s.jpg(S+f'ui/bg_{l}.png')[..., :3]; ms = s.jpg(S+f'ui/msg_{l}.png'); o = bg.copy(); a = 1+.075*math.exp(-6.5*max(0, t-.43))*math.sin(19*(t-.43))*(t > .43); press = math.exp(-((t-1.40)/.05)**2)
            if a > 0:
                z = a*(1-.035*press); cx, cy = 36, 428+1190; A = np.float32([[z, 0, cx*(1-z)], [0, z, cy*(1-z)]]); q = cv2.warpAffine(ms, A, (864, 1904), flags=cv2.INTER_AREA if z < 1 else cv2.INTER_LINEAR); al = q[..., 3:].astype(np.float32)/255*min(1, a*1.5); o = (o*(1-al)+q[..., :3]*al).astype(np.uint8)
            x = clamp((t-1.38)/.42)
            if x > 0:
                ov = o.copy(); cv2.circle(ov, (432, 860), int(40+230*x), (120, 205, 245), -1, cv2.LINE_AA); o = cv2.addWeighted(ov, .45*(1-x), o, 1-.45*(1-x), 0); ov = o.copy()
                for q in (0, .22): cv2.circle(ov, (432, 860), int(50+420*eo(0, 1, x-q, 2)), (190, 235, 255), 14, cv2.LINE_AA) if x > q else None
                o = cv2.addWeighted(ov, .8*(1-x), o, 1-.8*(1-x), 0)
            u = ss(1.50, 1.74, t)
            if u > 0:
                f = s.film(.2+3.5*clamp((t-1.62)/.50)**1.25); x0, y0, x1, y1 = [int(v) for v in np.array([54, 446, 796, 1306])*(1-u)+np.array([0, 0, 864, 1904])*u]; w, h = x1-x0, y1-y0; z = max(w/864, h/1904); g = cv2.resize(f, (max(w, int(864*z+.5)), max(h, int(1904*z+.5))), interpolation=cv2.INTER_AREA); dx, dy = (g.shape[1]-w)//2, (g.shape[0]-h)//2; o = (o*(1-.8*u)).astype(np.uint8); o[y0:y1, x0:x1] = g[dy:dy+h, dx:dx+w]
            return o, 1.05+.5*ss(1.9, 2.1, t)
        if sh == 'C': return s.film(3.8), 1.5*math.exp(-1.1*(t-beat(1)))+.45
        if sh == 'F':
            t0 = beat(4.5); a, b = t0+.98+.24, t0+2.18+.24
            return (s.film(33.3+(t-t0)*.9) if t < a else s.film(37.4+(t-a)*1.9) if t < b else s.film(52.7+(t-b)*1.1)), 1.12
        if sh == 'G':
            t0 = beat(6); tt = t0+.80; f = s.film(69.4+(t-t0)*1.9 if t < tt else 71.7+min(.49, (t-tt)*.8)).copy(); x = clamp((t-tt+.10)/.40)
            if 0 < x < 1: ov = f.copy(); cv2.circle(ov, (432, 1490), int(30+210*x), (120, 205, 245), -1, cv2.LINE_AA); f = cv2.addWeighted(ov, .45*(1-x), f, 1-.45*(1-x), 0)
            return f, 1.08
        if sh == 'H': return s.film(21.5+(t-beat(7))*.9, LANGS[i]), 1.10
        return None, 1
    def put_screens(s, a, m, n):
        sh = shot_of(n); lo, hi = SHOTS[sh]; ph = s.cam(n)['phones']
        if not ph or m.max() < .01: return a
        a *= (1-(.84 if sh in 'AH' else .74)*m)[..., None]; L = []; pic_ = np.zeros_like(a)
        for i in range(len(ph)):
            p, face, d, ok = s.corners(n, i)
            if face > 0 and ok: L.append((d, i, p))
        for d, i, p in sorted(L, reverse=True):
            src, g = s.screen(n, i)
            if src is None: continue
            x0, y0 = np.floor(p.min(0)-3).astype(int); x1, y1 = np.ceil(p.max(0)+3).astype(int); x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, s.W), min(y1, s.H)
            if x1 <= x0 or y1 <= y0: continue
            wd = max(np.hypot(*(p[1]-p[0])), np.hypot(*(p[2]-p[3]))); z = min(1, wd*1.25/864)
            if z < .97: src = cv2.resize(src, None, fx=z, fy=z, interpolation=cv2.INTER_AREA)
            h, w = src.shape[:2]; q = np.float32([(0, 0), (w, 0), (w, h), (0, h)]); acc = 0; al = 0; near = [k for k in (n-1, n+1) if lo <= k <= hi]; v = max(np.abs(s.corners(k, i)[0]-p).max() for k in near) if near else 0; N = 1 if v < 4*s.k else min(25, max(3, int(math.ceil(v*.45/(1.7*max(1, s.k))))))
            for j in range(N):
                e = ((j+.5)/N-.5)*.45; pk = s.corners(n+(1 if e > 0 else -1), i)[0] if N > 1 and lo <= n+(1 if e > 0 else -1) <= hi else p; c = p+(pk-p)*abs(e); H = cv2.getPerspectiveTransform(q, np.float32(c-[x0, y0])); acc = acc+cv2.warpPerspective(src, H, (x1-x0, y1-y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); al = al+cv2.warpPerspective(np.full((h, w), 255, np.uint8), H, (x1-x0, y1-y0), flags=cv2.INTER_LINEAR).astype(np.float32)
            pic = (acc/N/255)[..., ::-1]; r = np.clip(al/N/255*1.02, 0, 1)[..., None]; q = pic_[y0:y1, x0:x1]; q *= 1-r; q += s.inv(pic)*g*r      # the nearer phone covers the farther one
        a += pic_*m[..., None]; return a
    @staticmethod
    def inv(y):
        """display value -> light, so that the grade gives the page back as it is"""
        y = np.clip(y, 0, .985)**2.2; a, b, c, d, e = 2.51, .03, 2.43, .59, .14; A = a-y*c; B = b-y*d; return np.maximum((-B+np.sqrt(np.maximum(B*B+4*A*y*e, 0)))/(2*A), 0)
    # ---- light and dust
    def splat(s, L, x, y, r, c):
        """soft disc of light (bokeh)"""
        r = min(r, 24*s.k); R = int(r+2); xi, yi = int(x), int(y)
        if xi < -R or yi < -R or xi >= s.W+R or yi >= s.H+R: return
        x0, x1, y0, y1 = max(0, xi-R), min(s.W, xi+R+1), max(0, yi-R), min(s.H, yi+R+1)
        if x1 <= x0 or y1 <= y0: return
        d = np.hypot(s.xx[y0:y1, x0:x1]-x, s.yy[y0:y1, x0:x1]-y); q = np.clip(1-(d/r)**3.5, 0, 1)**.9*(.8+.2*(d/r)**2) if r > 2.6*s.k+.6 else np.exp(-(d/max(.55, r*.72))**2); L[y0:y1, x0:x1] += q[..., None]*c
    def star(s, L, x, y, z, c):
        """a glint: small core with four thin rays"""
        z = max(3., z); q = int(round(z*2)); 
        if ('st', q) not in s.cache: u = np.arange(-q, q+1, dtype=np.float32); X, Y = np.meshgrid(u, u); t = max(.55, z*.055); e = np.clip(1-np.abs(u)/(q+.5), 0, 1)**2; s.cache[('st', q)] = np.exp(-(X*X+Y*Y)/(z*.16)**2)+.75*(np.exp(-np.abs(X)/(z*.55))*np.exp(-(Y/t)**2)*e[None]+np.exp(-np.abs(Y)/(z*.62))*np.exp(-(X/t)**2)*e[:, None])+.10*np.exp(-(X*X+Y*Y)/(z*.7)**2)
        k = s.cache[('st', q)]; A = np.float32([[1, 0, x-math.floor(x)], [0, 1, y-math.floor(y)]]); k = cv2.warpAffine(k, A, (2*q+2, 2*q+2)); xi, yi = math.floor(x)-q, math.floor(y)-q; x0, y0, x1, y1 = max(0, xi), max(0, yi), min(s.W, xi+2*q+2), min(s.H, yi+2*q+2)
        if x1 > x0 and y1 > y0: L[y0:y1, x0:x1] += k[y0-yi:y1-yi, x0-xi:x1-xi][..., None]*c
    def dust(s, a, n, m=None):
        t = n/FPS; sh = shot_of(n); c = s.cam(n); P, B, Z = [], [], []; R = np.random.default_rng
        def cloud(seed, k, box, sp=.05, b=1., size=.0032):
            r = R(seed); p = np.stack([r.uniform(*q, k) for q in box], 1); w = r.uniform(.5, 1.6, (k, 3)); f = r.uniform(0, 6.28, (k, 3)); q = p+sp*np.sin(w*t+f); tw = (.5+.5*np.sin(r.uniform(2, 7, k)*t+r.uniform(0, 6.28, k)))**5; P.append(q); B.append(b*(.12+tw)); Z.append(np.full(k, size)*r.uniform(.6, 1.5, k))
        def boom(seed, k, o, t0, up, out, g=.9, drag=1.8, life=1.5, b=3., size=.0036, sphere=False):
            x = t-t0
            if x <= 0 or x > life*1.6: return
            r = R(seed); d = r.normal(size=(k, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; v = d*out*r.uniform(.35, 1, (k, 1))
            if sphere: v = d*out*r.uniform(.86, 1.0, (k, 1))
            v[:, 2] = v[:, 2]*(1 if sphere else .5)+up*r.uniform(.3, 1.1, k); lf = life*r.uniform(.5, 1.25, k)
            for j in range(3 if x < .5 else 1): y = max(0, x-j*.014); e = (1-math.exp(-drag*y))/drag; q = np.array(o)+v*e; q[:, 2] -= g*.5*y*y*.55; P.append(q); tw = .55+.45*np.sin(r.uniform(9, 24, k)*t+r.uniform(0, 6.28, k)); B.append(b*np.clip(1-y/lf, 0, 1)**1.3*tw/(1+j*.6)); Z.append(np.full(k, size)*r.uniform(.6, 1.6, k))
        if sh == 'A': cloud(1, 70, ((-1, 1), (-1.6, 1.4), (.1, 1.6)), b=.9); boom(2, 420, (0, .1, .05), B0-.03, 2.1, 1.5, b=5); boom(3, 160, (0, -.2, .1), B0+.45, 1.3, .9, b=3)
        if sh == 'C': t0 = beat(1); cloud(4, 150, ((-1.3, 1.3), (-1.4, 1.5), (.2, 2.6)), b=1.5); boom(5, 260, (0, 0, .2), t0-.05, 2.6, 1.0, b=4, life=1.7); boom(6, 170, (0, -.05, 1.2), t0+.98, .35, 1.7, g=.35, b=3.4)
        if sh == 'D': cloud(7, 130, ((-1.2, 1.2), (-1.3, 1.2), (.3, 2.2)), b=1.6); s.gems(t, P, B, Z)
        if sh == 'E': cloud(9, 170, ((-.42, .42), (-.85, .85), (.03, .34)), .012, 2.2, .0011)
        if sh == 'F':
            t0 = beat(4.5); cloud(10, 130, ((-1, 1), (-1.2, 1.), (.1, 2.5)), b=1.4)
            for q, u in enumerate((t0+.98, t0+2.18)): boom(11+q, 210, (0, -.05, 1.13), u+.10, .4, 1.9, g=.4, b=3.6)
        if sh == 'G': t0 = beat(6); cloud(13, 110, ((-1, 1), (-1.2, 1.), (.1, 2.5)), b=1.4); boom(14, 330, (0, -.68, 1.48), t0+.80+.48, .7, 1.7, g=.6, b=4.4); boom(15, 90, (0, -.15, .55), t0+.80, .8, .8, b=3)
        if sh == 'H': t0 = beat(7); cloud(16, 120, ((-1.1, 1.1), (-1., 1.), (.1, 2.6)), b=1.4); boom(17, 330, (0, -.35, 1.1), t0+.10, .3, 2.6, g=.4, b=4)
        if sh == 'I':
            t0 = beat(8); cloud(18, 170, ((-1., 1.), (-1., 1.2), (.05, 1.7)), b=1.8); boom(19, 240, (0, 0, .1), t0-.03, 1.7, 1.1, b=3.5)
            for q, (dt, px, py, o) in enumerate(((.60, 185, 345, .95), (1.20, 895, 300, 1.05), (1.81, 235, 200, .85), (2.41, 865, 405, .95), (2.70, 150, 300, .80))): boom(20+q, 170, s.unproj(s.cam(int((t0+dt)*FPS)+4), px*s.k, py*s.k, 3.1), t0+dt, .02, o, g=.22, drag=2.4, life=1.05, b=2.9*clamp(.12+(t-t0-dt)/.20), size=.0036, sphere=True)
        s.gem = None if sh != 'D' else s.gem
        if not P: return a
        P, B, Z = np.concatenate(P), np.concatenate(B), np.concatenate(Z); xy, d = s.proj(c, P); L = np.zeros_like(a); f = c['lens']/1000; F = max(.02, c['focus']); N = c['fstop']; gold = np.array([1., .66, .28], np.float32)
        ok = (d > .02) & (B > .02); coc = np.abs(f*f/(N*np.maximum(F-f, .01))*(d-F)/np.maximum(d, 1e-3))/.024*s.W/2; rr = np.maximum(Z/np.maximum(d, 1e-3)*c['lens']/24*s.W, .75*s.k)
        for (x, y), b, r0, cc in zip(xy[ok], B[ok], rr[ok], coc[ok]): r = math.hypot(r0, min(cc, 40*s.k)); s.splat(L, x, y, r, gold*float(b*min(1.6, (r0/r)**1.55*1.6))); s.star(L, x, y, (5+4.2*min(b, 4.5))*s.k, gold*float(min(2.2, b*.62))) if b > 1.35 and r < 2.6*s.k+.8 else None
        if s.gem:
            xy, d = s.proj(c, s.gem[0])
            for (x, y), b in zip(xy, s.gem[1]):
                if b > .5: s.star(L, x, y, (16+9*b)*s.k, np.array([1., .93, .80], np.float32)*float(b*.75))
        if m is None or sh not in 'FGH' or m.max() < .05: return a+L
        q = cv2.morphologyEx(cv2.resize(m, (s.W//4, s.H//4), interpolation=cv2.INTER_AREA), cv2.MORPH_CLOSE, np.ones((int(17*s.k)|1, int(47*s.k)|1), np.uint8)); q = np.maximum(m, cv2.resize(q, (s.W, s.H), interpolation=cv2.INTER_LINEAR))      # the camera island belongs to the screen
        return a+L*(1-(.95 if sh == 'F' else .85)*q[..., None])
    def gems(s, t, P, B, Z):
        """the stones of the halo flash one after another"""
        t0 = beat(2); mix = lambda a, b, u: a+(b-a)*u; rx, rz = mix(.25, -.06, eo(t0, t0+1.3, t)), mix(1.35, .30, eo(t0-.1, t0+1.25, t, 3))-.16*(t-t0); r = np.random.default_rng(33); k = 40; q = r.uniform(0, 1, k); w, h, c = .455, .60, .16; V = np.array([(-w+c, h), (w-c, h), (w, h-c), (w, -h+c), (w-c, -h), (-w+c, -h), (-w, -h+c), (-w, h-c)]); E = np.roll(V, -1, 0)-V; l = np.linalg.norm(E, axis=1); u = q*l.sum(); a = np.concatenate([[0], np.cumsum(l)]); i = np.searchsorted(a, u, 'right')-1; p = V[i]+E[i]*((u-a[i])/l[i])[:, None]; p = np.stack([p[:, 0], np.full(k, -.07), p[:, 1]], 1)*1.15
        cx, sx, cz, sz = math.cos(rx), math.sin(rx), math.cos(rz), math.sin(rz); M = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])@np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]); p = p@M.T+[0, 0, 1.15+.02*math.sin(2.2*t)]; per = r.uniform(.55, 1.1, k); ph = r.uniform(0, 1, k); f = ((t/per+ph) % 1-.5)/.07; P.append(p); B.append(5.2*np.exp(-f*f)*r.uniform(.5, 1, k)); Z.append(np.full(k, .0016)); s.gem = (p, B[-1])
    def bloom(s, a, k=1., m=None):
        q = cv2.resize(a if m is None else a*(1-.80*m)[..., None], (s.W//4, s.H//4), interpolation=cv2.INTER_AREA); br = np.maximum(q-.80, 0); br = br/(1+.30*br); o = 0
        for sg, w in ((2.2, .20), (7, .16), (22, .13), (60, .08)): o = o+w*cv2.GaussianBlur(br, (0, 0), sg*s.k*1.0)
        h = cv2.resize(a if m is None else a*(1-.9*m)[..., None], (s.W//2, s.H//2), interpolation=cv2.INTER_AREA); h = np.minimum(np.maximum(h-3.2, 0), 7); h = .45*h+.55*h.mean(-1, keepdims=True); st = 0
        if h.max() > .2:
            for ln, w in ((7, .16), (30, .055)): e = np.exp(-np.abs(np.arange(-int(ln*4*s.k), int(ln*4*s.k)+1))/(ln*s.k)).astype(np.float32); e /= e.sum()**.55; o1 = np.ones(1, np.float32); st = st+w*(cv2.sepFilter2D(h, -1, e, o1)+cv2.sepFilter2D(h, -1, o1, e))
            a = a+cv2.resize(st, (s.W, s.H), interpolation=cv2.INTER_LINEAR)*np.array([1., .95, .82], np.float32)*s.STAR
        return a+cv2.resize(o, (s.W, s.H), interpolation=cv2.INTER_LINEAR)*np.array([1.12, .94, .70], np.float32)*k
    STAR = .62
    def rays(s, a, n, c, g, col=(1., .74, .40)):
        """a burst of beams from point c (pixels)"""
        w, h = s.W//4, s.H//4; yy, xx = np.mgrid[:h, :w]; dx, dy = xx-c[0]/4, yy-c[1]/4; an = np.arctan2(dy, dx); r = np.hypot(dx, dy)/w; t = n/FPS; b = 0
        for i, (f, p, sp) in enumerate(((7, .3, .5), (11, 1.7, -.7), (17, 4.1, .4), (29, 2.2, -.3))): b = b+np.sin(an*f+p+sp*t*3)
        b = np.clip(b/4+.28, 0, 1)**2.0; q = (b*np.exp(-r*1.5)*1.6+1.5*np.exp(-(r/.30)**2))*g; return a+cv2.resize(q.astype(np.float32), (s.W, s.H), interpolation=cv2.INTER_LINEAR)[..., None]*np.array(col, np.float32)
    def zoomblur(s, a, k, c=None):
        """rush: the picture is smeared from the middle"""
        w, h = s.W//2, s.H//2; q = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA); cx, cy = c or (w/2, h*.5); o = q
        for i in range(6): z = 1+k*.5**(i+1); o = (o+cv2.warpAffine(o, np.float32([[z, 0, cx*(1-z)], [0, z, cy*(1-z)]]), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE))*.5      # every pass doubles the number of pictures: 64, no stripes
        m = min(1, k*7); return a*(1-m)+cv2.resize(o, (s.W, s.H), interpolation=cv2.INTER_LINEAR)*m
    def light(s, a, n):
        t = n/FPS; sh = shot_of(n)
        if sh == 'A':
            c, _ = s.proj(s.cam(n), [(0, 0, .02)]); g = .9*ss(1.70, 2.08, t)*(t < B0)+2.7*math.exp(-max(0, t-B0)/.115)*(t >= B0-.001)
            if g > .02: a = s.rays(a, n, c[0], g)
        if sh == 'C':
            c, _ = s.proj(s.cam(n), [(0, 0, .02)]); g = 1.5*math.exp(-(t-beat(1))/.45); a = s.rays(a, n, c[0], g) if g > .02 else a
        if sh == 'G':
            c, _ = s.proj(s.cam(n), [(0, -.68, 1.48)]); g = 1.15*math.exp(-((t-beat(6)-1.30)/.10)**2)+.48*math.exp(-max(0, t-beat(6)-1.30)/.3)*(t > beat(6)+1.30); a = s.rays(a, n, c[0], g) if g > .02 else a
        for i, (k, z) in enumerate((('C', .10), ('D', .16), ('E', .16), ('F', .12), ('G', .12), ('H', .14), ('I', .14))):
            f = SHOTS[k][0]; d = n-f
            if -4 <= d <= 5: q = z*(max(0, 1+d/4.) if d < 0 else (1-d/6.))**1.5; a = s.zoomblur(a, q)
            w = {'F': 2.4, 'I': .9}.get(k, .40)
            if 0 <= d < 14: a = a*(1+w*math.exp(-d/3.2))+np.array([1., .80, .50], np.float32)*(.30*w*math.exp(-d/2.6))
            if k == 'F' and -9 <= d < 0: a = a*(1+.35*(9+d)/9)+np.array([1., .82, .52], np.float32)*(.9*((9+d)/9)**3)
        return a
    EXPO = dict(A=.94, C=.96, D=.98, E=1.10, F=.94, G=.94, H=.92, I=1.16)
    def grade(s, a, n):
        a = a*s.EXPO[shot_of(n)]; M = np.array([[1.03, -.015, -.015], [-.035, .955, .015], [-.01, .05, .985]], np.float32); a = np.maximum(a@M.T, 0); dk = np.array([.010, .052, .038], np.float32); a = a*(1-.42*s.vig)+dk*.42*s.vig
        a = a*(2.51*a+.03)/(a*(2.43*a+.59)+.14); y = np.clip(a, 0, 1)**(1/2.2); y = y+.055*np.sin((y-.5)*2*math.pi)*-.5*-1*(y*(1-y)*4)*.0+(.10*(y-.5)*(1-(2*y-1)**2)); return np.clip(y, 0, 1)
    # ---- captions
    def cap(s, txt, size, align='c', font='CormorantGaramond_700Bold.ttf', maxw=850, lead=1.0, gold=True):
        """caption as a list of words: (RGBA sprite, x, y) on a 1080-wide sheet; the size gives way to the safe width"""
        key = ('cap', txt, size, font)
        if key in s.cache: return s.cache[key]
        lines = txt.split('|'); clean = [l.replace('*', '') for l in lines]
        while True:
            f = ImageFont.truetype(S+'tex/f/'+font, int(size*2)); w = max(f.getlength(l) for l in clean)/2
            if w <= maxw or size < 40: break
            size *= .97
        lh = size*lead*1.02; out = []; g = False
        for i, l in enumerate(lines):
            W = f.getlength(clean[i])/2; x = (1080-W)/2; words = l.split(' ')
            for w_ in words:
                a = w_.startswith('*') or g; g = a and not w_.endswith('*'); w0 = w_.replace('*', '')
                wl = f.getlength(w0)/2; out.append((s.word(w0, f, a and gold, size), x, i*lh, a)); x += wl+f.getlength(' ')/2
        s.cache[key] = (out, len(lines)*lh, size); return s.cache[key]
    def word(s, w, f, gold, size):
        """letters with an even gradient, a thin light edge and a soft dark halo; drawn at double size"""
        pad = int(size*.9); b = f.getbbox(w); W, H = int(b[2]+2*pad), int(size*2*1.35+2*pad); m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).text((pad, pad), w, font=f, fill=255); a = np.asarray(m, np.float32)/255
        y = np.linspace(0, 1, H)[:, None]*(H/(size*2)); y = (y-pad/(size*2))
        if gold: st = [(.18, (255, 246, 212)), (.46, (253, 224, 150)), (.63, (238, 192, 104)), (.80, (255, 234, 172)), (1.05, (242, 200, 116))]
        else: st = [(.15, (255, 252, 243)), (.7, (250, 242, 222)), (1.05, (238, 226, 196))]
        c = np.stack([np.interp(y[:, 0], [q[0] for q in st], [q[1][i] for q in st]) for i in range(3)], 1)[:, None, :]/255*np.ones((1, W, 1))
        up = np.clip(a-np.roll(a, 2, 0), 0, 1)[..., None]; c = np.clip(c+up*.35, 0, 1); sh = np.clip(cv2.GaussianBlur(a, (0, 0), size*.09)*1.0+cv2.GaussianBlur(a, (0, 0), size*.30)*1.0, 0, 1)*.74; al = a+sh*(1-a); col = (c*a[..., None]+np.array([.006, .060, .040])*(sh*(1-a))[..., None])/np.maximum(al, 1e-4)[..., None]
        z = s.k/2; o = np.dstack([col*al[..., None], al]).astype(np.float32); o = cv2.resize(o, None, fx=z, fy=z, interpolation=cv2.INTER_AREA); return o, pad/2
    def blend(s, img, spr, x, y, al=1., z=1., blur=0., add=0.):
        """sprite (premultiplied) with its top left at x, y in pixels; scaled around its middle"""
        h, w = spr.shape[:2]
        if blur > .3: spr = cv2.GaussianBlur(spr, (0, 0), blur)
        A = np.float32([[z, 0, x-math.floor(x)+w/2*(1-z)+2], [0, z, y-math.floor(y)+h/2*(1-z)+2]]); sw, sh = int(w*max(1, z)+6), int(h*max(1, z)+6); q = cv2.warpAffine(spr, A, (sw, sh), flags=cv2.INTER_LINEAR); xi, yi = math.floor(x)-2, math.floor(y)-2; x0, y0, x1, y1 = max(0, xi), max(0, yi), min(s.W, xi+sw), min(s.H, yi+sh)
        if x1 <= x0 or y1 <= y0: return
        q = q[y0-yi:y1-yi, x0-xi:x1-xi]*al; r = img[y0:y1, x0:x1]; r *= 1-q[..., 3:]; r += q[..., :3]*(1+add)
    def say(s, img, txt, size, y, t, a, b, inn=.34, out=.20, step=.07, first=False, lead=1.0, maxw=850, font='CormorantGaramond_700Bold.ttf'):
        """words rise one after another at a, all leave before b"""
        if t < a-.01 or t > b: return
        W, h, sz = s.cap(txt, size, maxw=maxw, lead=lead, font=font); go = ss(b-out, b, t)
        for i, ((sp, pad), x, yy, au) in enumerate(W):
            u = 1. if first else eo(a+i*step, a+i*step+inn, t, 3); al = (1. if first else ss(a+i*step, a+i*step+inn*.7, t))*(1-go)
            if al <= .003: continue
            gl = math.exp(-((t-(a+i*step+inn+.10))/.09)**2)*.55 if au else 0
            s.blend(img, sp, (x-pad)*s.k, (y+yy-pad+(1-u)*46-go*26)*s.k, al, 1+.16*(1-u)+.05*go, (1-u)*9*s.k+go*6*s.k, gl)
    def pill(s, w):
        """the name of a language on a small emerald plate with a gold edge"""
        if ('pill', w) in s.cache: return s.cache[('pill', w)]
        f = ImageFont.truetype(S+'tex/f/CormorantGaramond_700Bold.ttf', 84); b = f.getbbox(w); W, H = int(b[2]-b[0])+84, 104; im = Image.new('RGBA', (W+40, H+40), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((20, 24, 20+W, 24+H), 52, fill=(2, 26, 18, 150)); im = im.filter(ImageFilter.GaussianBlur(8)); d = ImageDraw.Draw(im); d.rounded_rectangle((20, 20, 20+W, 20+H), 52, fill=(8, 54, 40, 255), outline=(236, 196, 116, 255), width=4); d.text((20+42-b[0], 14), w, font=f, fill=(255, 236, 190, 255))
        a = np.asarray(im, np.float32)/255; a = np.dstack([a[..., :3]*a[..., 3:], a[..., 3]]); s.cache[('pill', w)] = cv2.resize(a, None, fx=s.k/2, fy=s.k/2, interpolation=cv2.INTER_AREA); return s.cache[('pill', w)]
    def shade(s, img, y0, y1, k, lamps=False):
        """emerald breath behind the words; lamps: the lanterns behind it get dimmer but stay warm"""
        if k <= .003: return
        a, b = int(y0*s.k), int(y1*s.k); y = np.linspace(-1, 1, b-a)[:, None]; g = np.exp(-(y/.62)**4)*k; x = np.linspace(-1, 1, s.W)[None]; g = (g*np.exp(-(x/1.05)**6))[..., None].astype(np.float32); r = img[a:b]; w = np.clip(np.maximum((r[..., :1]-r[..., 2:]-.02)/.09, (r.min(-1, keepdims=True)-.70)/.15), 0, 1) if lamps else 0; r *= 1-g*(np.array([1.0165, .856, 1.07], np.float32)*(1-w)+np.array([.74, .92, 1.14], np.float32)*w); r += np.array([.010, .070, .046], np.float32)*g*(1-w)
    def words(s, img, n):
        t = n/FPS; T_ = T[s.lang]; Y = 262; b = beat
        env = lambda a, c, i=.25, o=.22: ss(a, a+i, t)*(1-ss(c-o, c, t))
        s.shade(img, 120, 610, .56*max(1. if t < 1.9 else 1-ss(1.9, 2.05, t), env(2.12, 4.42), env(b(1)+.15, b(2)-.12)*.7, env(b(2)+.2, b(3)-.1), env(b(3)+.15, b(3)+2.9), env(b(4.5)+.25, b(6)-.12), env(b(6)+.15, b(7)-.1), env(b(7)+.15, b(8)-.1)))
        s.say(img, T_['h1'], 118, Y, t, -9, 2.06, first=True, out=.16); s.say(img, T_['h2'], 118, Y, t, 2.16, 4.40)
        s.say(img, T_['names'], 86, Y-20, t, b(1)+.20, b(2)-.12); s.say(img, T_['film'], 108, Y-10, t, b(2)+.22, b(3)-.12); s.say(img, T_['map'], 96, Y, t, b(3)+.20, b(3)+2.95)
        s.say(img, T_['pages'], 92, Y-28, t, b(4.5)+.25, b(6)-.12); s.say(img, T_['rsvp'], 92, Y-28, t, b(6)+.16, b(7)-.10); s.say(img, T_['langs'], 138, Y-20, t, b(7)+.16, b(8)-.10)
        if shot_of(n) == 'H':
            for i in range(6):
                a = b(7)+.62+i*.05; u = ss(a, a+.25, t)*(1-ss(b(8)-.34, b(8)-.20, t))
                if u <= 0: continue
                p, _, _, _ = s.corners(n, i); c = (p[2]+p[3])/2; q = s.pill(OWN[i]); s.blend(img, q, c[0]-q.shape[1]/2, c[1]+(8+18*(1-u))*s.k-0, u)
        t0 = b(8)
        if t > t0+.2:
            s.shade(img, 120, 1010, .50*ss(t0+.25, t0+.7, t), True); L = s.cache.get('logo')
            if L is None: q = cv2.imread(S+'ui/logo.png', -1).astype(np.float32)/255; q = np.dstack([q[..., 2::-1]*q[..., 3:], q[..., 3]]); z = 330/q.shape[1]*s.k; L = s.cache['logo'] = cv2.copyMakeBorder(cv2.resize(q, None, fx=z, fy=z, interpolation=cv2.INTER_AREA), 8, 8, 8, 8, cv2.BORDER_CONSTANT)
            u = back(t0+.30, t0+.72, t, 1.6); s.blend(img, L, s.W/2-L.shape[1]/2, 212*s.k, ss(t0+.30, t0+.5, t), .6+.4*u)
            s.say(img, T_['cta'], 104, 470, t, t0+.62, 99, step=.06, lead=.98); B = s.cache.get('wa')
            if B is None: q = cv2.imread(S+f'ui/wa_{s.lang}.png', -1).astype(np.float32)/255; q = np.dstack([q[..., 2::-1]*q[..., 3:], q[..., 3]]); B = s.cache['wa'] = cv2.resize(q, (s.W, int(260*s.k)), interpolation=cv2.INTER_AREA)
            u = back(t0+1.10, t0+1.50, t, 1.8); pu = .018*max(0, math.sin((t-t0-1.8)*math.tau/(BAR/2)))**2*(t > t0+1.8); s.blend(img, B, 0, 705*s.k, ss(t0+1.10, t0+1.28, t), (.7+.3*u)*(1+pu))
    def pre(s, n):
        """everything under the words. Where no page of one language is on the screen it is the same for all six (the names: for each alphabet): with PRE=1 it is counted once and kept beside the plates"""
        sh = shot_of(n); p = f'{s.pl}/pre{s.W}-{n:04d}{s.var if sh == "C" else ""}.npy' if os.environ.get('PRE') and (sh in 'CDEHI' or (sh == 'A' and n >= 70)) else None
        if p and os.path.exists(p): return np.load(p).astype(np.float32)/65535
        a, m = s.plate(n); a = s.names3d(a, n); a = s.put_screens(a, m, n); a = s.dust(a, n, m); a = s.light(a, n); a = s.bloom(a, 1., m if sh in 'FGH' or (sh == 'A' and n < 60) else None); y = s.grade(a, n).astype(np.float32)
        if p: q = p[:-4]+f'.{os.getpid()}.npy'; np.save(q, (y*65535+.5).astype(np.uint16)); os.replace(q, p)
        return y
    def frame(s, n, words=True):
        y = s.pre(n)
        if words: s.words(y, n)
        g = np.random.default_rng(n).normal(0, .0075, (s.H, s.W, 1)).astype(np.float32); return (np.clip(y+g, 0, 1)*255+.5).astype(np.uint8)
if __name__ == '__main__':
    k, out, lang, W, pl = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5]; C = Comp(lang, W, pl)
    if k == 'still':
        R = [C.frame(int(f))[..., ::-1] for f in sys.argv[6:]]; H = int(os.environ.get('CELL', R[0].shape[0])); R = [cv2.resize(r, (r.shape[1]*H//r.shape[0], H), interpolation=cv2.INTER_AREA) for r in R]; c = int(os.environ.get('COLS', len(R)))
        while len(R) % c: R.append(np.zeros_like(R[0]))
        cv2.imwrite(out, np.vstack([np.hstack(R[i:i+c]) for i in range(0, len(R), c)]), [1, 93])
    if k == 'seg':
        f0, f1 = int(sys.argv[6]), int(sys.argv[7]); q = os.environ.get('CRF', '12'); ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{C.H}', '-r', '30', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', q, '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv', '-threads', '2', '-r', '30', out], stdin=subprocess.PIPE)
        for f in range(f0, f1+1): ff.stdin.write(C.frame(f).tobytes())
        ff.stdin.close(); print('SEG', f0, f1, ff.wait(), flush=True)
