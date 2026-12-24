"""a garden rose: every petal lies on its own cup around the axis, the lips roll outwards"""
from kit import *
def petal3(k, n, seed, op=1., nz_=None):
    r = random.Random(seed); p1, p2, p3 = (r.uniform(0, 6) for _ in range(3)); nv = nz_ or n
    phi = math.radians(-13+88*k**1.45*op)+r.uniform(-.05, .05); L = .33+.17*k+r.uniform(-.015, .015); hw = .105+.185*k**.8; r0 = .012+.075*k; z0 = .10*(1-k)**1.2-.05*k; lip = math.radians(18+92*k**.7)*r.uniform(.75, 1.2); Rc0 = .045+.30*k**1.1; skew = r.uniform(-.12, .12)
    V, U, F = [], [], []; m = 26
    for j in range(nv+1):
        for i in range(n+1):
            u = i/n*2-1; v = j/nv*(1-.15*u**4-.05*u*u+.022*math.sin(2.6*u+p3)); ds = v*L/m; rr, zz = r0, z0
            for q in range(m):
                t = v*(q+.5)/m; e = max(0, t-.60)/.40; tl = phi*(.45+.55*t)+lip*e**1.7*(1+.55*abs(u)**2.2)-math.radians(9)*(1-t)*(k > .3); rr += math.sin(tl)*ds; zz += math.cos(tl)*ds
            wd = (.30+.70*math.sin(min(1, v*1.22)*pi/2)**.9)*(1-.20*max(0, (v-.78)/.22)**2); s = (u+skew*v)*hw*wd; Rc = Rc0+.55*max(0, rr); a = s/Rc
            x = Rc*math.sin(a); y = rr-Rc*(1-math.cos(a)); rf = (.006+.020*k)*v**3; y += rf*(math.sin(3.1*u+p1)+.55*math.sin(6.5*u+p2)); zz += rf*.7*math.sin(4.4*u+p2)
            V.append((x, y, zz)); U.append((u*.5+.5, v))
    for j in range(nv):
        for i in range(n): a = j*(n+1)+i; F.append((a, a+1, a+n+2, a+n+1))
    return V, F, U
def rose(name, mats, petals=34, n=12, open_=1., seed=0):
    R = random.Random(seed); V, F, M, U = [], [], [], []
    for i in range(petals):
        k = (i+.5)/petals; pv, pf, pu = petal3(k, n, seed*131+i, open_); m = Matrix.Rotation(i*2.39996+R.uniform(-.16, .16), 4, "Z") @ Matrix.Rotation(R.uniform(-.05, .05), 4, "Y"); o = len(V)
        V += [tuple(m @ Vector(p)) for p in pv]; F += [tuple(o+x for x in f) for f in pf]; U += pu; M += [min(len(mats)-1, int(k**1.1*len(mats)))]*len(pf)
    return me_from(name, V, F, mats, True, U, M)
