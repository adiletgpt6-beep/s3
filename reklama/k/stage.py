"""The set: emerald silk, roses, an arch, candles, drapes. build() returns everything the shots move."""
from kit import *
import roses as RS

def nz(x, y, sd, k=6, lo=.5, hi=1.6):
    r = np.random.default_rng(sd); z = 0
    for i in range(k):
        a = r.uniform(0, tau); f = r.uniform(lo, hi); z = z+np.sin((x*np.cos(a)+y*np.sin(a))*f+r.uniform(0, tau))
    return z/k

# ---------------------------------------------------------------- a rose with round petals
def petal_r(w, l, cup, curl, n=8, tip=.0, ruf=0., seed=0):
    r = random.Random(seed); p1, p2 = r.uniform(0, 6), r.uniform(0, 6); V, F, U = [], [], []
    for j in range(n+1):
        for i in range(n+1):
            u, v = i/n*2-1, j/n*2-1; x, y = u*math.sqrt(1-v*v/2), v*math.sqrt(1-u*u/2); h = (y+1)/2
            k = .34+.66*min(1, max(0, h/.55))**.7; X = x*w/2*k; Z = l*h+tip*l*max(0, y)**3*(1-abs(x))**2
            e = max(0, h-.52)/.48; rim = (x*x+y*y)**2
            Y = -cup*w*(x*x*.75+.35*(1-h)**2)+curl*l*e*e*(1+.35*abs(x))+ruf*l*rim*(math.sin(4*x+p1)+.6*math.sin(7*y+p2))*max(0, h-.25)
            V.append((X, Y, Z)); U.append((x*.5+.5, h))
    for j in range(n):
        for i in range(n): a = j*(n+1)+i; F.append((a, a+1, a+n+2, a+n+1))
    return V, F, U
def rose(name, mats, petals=40, n=8, open_=1., seed=0):
    R = random.Random(seed); V, F, M, U = [], [], [], []
    for i in range(petals):
        k = (i+.5)/petals; ang = i*2.39996+R.uniform(-.2, .2); w = .20+.50*k**.8; l = .40+.17*k
        lean = (-.10+1.42*k**1.55)*open_+R.uniform(-.05, .05); base = .012+.115*k; dz = .10*(1-k)-.10*k
        pv, pf, pu = petal_r(w, l, .72-.36*k, .02+.62*k**1.6, n, .05, .045*k+.01, seed*99+i)
        m = Matrix.Rotation(ang, 4, "Z") @ Matrix.Translation((0, base, dz)) @ Matrix.Rotation(-lean, 4, "X") @ Matrix.Rotation(R.uniform(-.12, .12), 4, "Y"); o = len(V)
        V += [tuple(m @ Vector(p)) for p in pv]; F += [tuple(o+x for x in f) for f in pf]; U += pu; M += [min(len(mats)-1, int(k**1.2*len(mats)))]*len(pf)
    return me_from(name, V, F, mats, True, U, M)
def rose_mat(name, edge, deep, trans=.28):
    """ivory petal: warmer and deeper at the foot, light at the rim, the light goes through"""
    m = pbr(name, edge, .48, spec=.28, sheen=.25, sheenr=.5); N, L, b = nd(m); out = N["Material Output"]
    uv = N.new("ShaderNodeUVMap"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(uv.outputs[0], sp.inputs[0]); rp = N.new("ShaderNodeValToRGB"); L.new(sp.outputs[1], rp.inputs[0])
    rp.color_ramp.elements[0].position = .10; rp.color_ramp.elements[0].color = (*deep, 1); rp.color_ramp.elements[1].position = .72; rp.color_ramp.elements[1].color = (*edge, 1)
    L.new(rp.outputs[0], b.inputs["Base Color"]); tr = N.new("ShaderNodeBsdfTranslucent"); L.new(rp.outputs[0], tr.inputs[0])
    mx = N.new("ShaderNodeMixShader"); mx.inputs[0].default_value = trans; L.new(b.outputs[0], mx.inputs[1]); L.new(tr.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    return m
def leaf(name, m, w=.34, l=.85, fold=.22, curl=.18, n=8):
    V, F, U = [], [], []
    for j in range(n+1):
        h = j/n; ww = w*math.sin(pi*min(1, h*.96+.04))**.75*(1-.25*h)
        for i in range(5):
            x = i/2-1; V.append((x*ww/2, fold*ww*abs(x)+curl*l*h*h*-1, l*h)); U.append((i/4, h))
    for j in range(n):
        for i in range(4): a = j*5+i; F.append((a, a+1, a+6, a+5))
    return me_from(name, V, F, m, True, U)

class Bloom:
    def __init__(s, seed=3, n=9, petals=32):
        a = [rose_mat('ra', (.95, .85, .68), (.84, .50, .24)), rose_mat('rb', (.96, .91, .79), (.90, .70, .45)), rose_mat('rc', (.97, .95, .88), (.94, .85, .68))]
        s.roses = [RS.rose(f'rose{i}', a, petals, n, o, seed+i) for i, o in enumerate((.66, .84, 1., 1.12))]; s.buds = [RS.rose('bud', a, 14, n, .34, 9)]
        g1 = pbr('g1', (.018, .075, .034), .38, spec=.5, sheen=.15); g2 = pbr('g2', (.07, .15, .085), .5, spec=.4, sheen=.3); g3 = pbr('g3', (.12, .22, .15), .55, spec=.35, sheen=.4)
        s.leaves = [leaf('l1', g1), leaf('l2', g1, .28, .7, .3, .3), leaf('e1', g2, .5, .55, .12, .1), leaf('e2', g3, .46, .5, .1, .15)]; s.R = random.Random(seed)
    def put(s, p, nrm, sz, col=None, kind=None, parent=None):
        R = s.R; q = Vector(nrm).to_track_quat("Z", "Y").to_matrix().to_4x4(); me = kind or R.choice(s.roses)
        o = link(D.objects.new('ro', me), col); o.matrix_world = Matrix.Translation(p) @ q @ Matrix.Rotation(R.uniform(0, tau), 4, "Z") @ Matrix.Rotation(R.uniform(-.25, .25), 4, "X") @ Matrix.Translation((0, 0, -.20*sz)) @ Matrix.Scale(sz*1.34, 4)
        if parent: o.parent = parent
        return o
    def leafs(s, p, nrm, sz, k=3, col=None, spread=.9, parent=None, out=.55):
        R = s.R
        for _ in range(k):
            d = (Vector(nrm)*out+Vector((R.gauss(0, spread), R.gauss(0, spread), R.gauss(0, spread)))).normalized(); q = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
            o = link(D.objects.new('lf', R.choice(s.leaves)), col); o.matrix_world = Matrix.Translation(Vector(p)-Vector(nrm)*sz*.22) @ q @ Matrix.Rotation(R.uniform(0, tau), 4, "Z") @ Matrix.Scale(sz*R.uniform(.8, 1.35), 4)
            if parent: o.parent = parent
    def heap(s, cx, cy, rr, k, sz, h=.22, z=-.06, col=None):
        for i in range(k):
            a = i*2.39996; d = rr*math.sqrt((i+.5)/k); x, y = cx+d*math.cos(a), cy+d*math.sin(a); q = 1-(d/rr)**2; zz = z+h*q
            n = Vector((math.cos(a)*d/rr*.9, math.sin(a)*d/rr*.9, .75)).normalized(); s.put((x, y, zz), n, sz*s.R.uniform(.72, 1.18), col); s.leafs((x, y, zz), n, sz*.8, 3, col)
    def arch(s, w, h, y, step=.15, sz=.30, thick=.17, col=None, dens=2):
        r = w/2; P = [(-r, z) for z in np.arange(-.1, h-r, step)]+[(-r*math.cos(a), h-r+r*math.sin(a)) for a in np.arange(0, pi, step/r)]+[(r, z) for z in np.arange(h-r, -.1, -step)]; R = s.R
        for x, z in P:
            for _ in range(dens):
                a = R.uniform(0, tau); n = Vector((math.cos(a), -.55-.6*abs(math.sin(a*1.7)), math.sin(a))).normalized(); k = thick*R.uniform(.55, 1.2)
                p = (x+n.x*k, y+n.y*k, z+n.z*k)
                if R.random() < .60: s.put(p, n, sz*R.uniform(.6, 1.25), col)
                s.leafs(p, n, sz*.85, 3, col)

def oval(s, c, rx, rz, n, sz, thick, col=None, parent=None, dens=2):
    R = s.R; o0 = len(D.objects)
    for i in range(n):
        for _ in range(dens):
            a = tau*(i+R.random()*.7)/n; b = R.uniform(0, tau); e = Vector((math.cos(a), 0, math.sin(a))); nn = (e*math.cos(b)+Vector((0, -1, 0))*(abs(math.sin(b))+.25)).normalized(); k = thick*R.uniform(.5, 1.15); p = Vector(c)+Vector((rx*math.cos(a), 0, rz*math.sin(a)))+nn*k
            if R.random() < .66: s.put(p, nn, sz*R.uniform(.55, 1.25), col, parent=parent)
            s.leafs(p, nn, sz*.8, 3, col, parent=parent)
Bloom.oval = oval
def silk_z(X, Y):
    u = X*.9+Y*.45+nz(X, Y, 1)*1.1; v = -X*.5+Y*.9+nz(X, Y, 2)*1.2; ridge = lambda t: np.exp(-((t % 1-.5)/.17)**2)
    Z = .13*ridge(u*.85+.35*nz(X*1.4, Y*1.4, 3))+.09*ridge(v*.9+.4*nz(X*1.3, Y*1.3, 5)+.3)+.05*nz(X*1.6, Y*1.6, 7)
    flat = np.exp(-((np.abs(X)/.60)**4+(np.abs(Y)/1.02)**4)); return Z*(1-flat)-.10

def candle(bl, x, y, h, r=.085, col=None):
    wax = bl.setdefault('wax', wax_mat()); g = bl.setdefault('cg', gold('cg', .2)); fl = bl.setdefault('fl', flame_mat())
    V, F = loft([[(rr*math.cos(tau*i/28), rr*math.sin(tau*i/28), z) for i in range(28)] for rr, z in ((r, 0), (r, h-.02), (r*.96, h), (r*.80, h-.012), (r*.02, h-.02))]); U = [(0, v[2]/h) for v in V]
    ob('candle', me_from('candle', V, F, wax, True, U), (x, y, -.08), col=col)
    V, F = loft([[(rr*math.cos(tau*i/28), rr*math.sin(tau*i/28), z) for i in range(28)] for rr, z in ((r*1.55, 0), (r*1.6, .025), (r*1.12, .035), (r*1.10, .10), (r*1.2, .11), (r*1.02, .115))]); ob('cup', me_from('cup', V, F, g), (x, y, -.08), col=col)
    V, F = loft([[(rr*math.cos(tau*i/12), rr*math.sin(tau*i/12), z) for i in range(12)] for rr, z in ((.002, 0), (.017, .03), (.021, .055), (.012, .10), (.001, .15))]); o = ob('flame', me_from('flame', V, F, fl), (x, y, h-.075), col=col); bl.setdefault('flames', []).append(o)
def wax_mat():
    m = pbr('wax', (.90, .80, .62), .42, spec=.4); N, L, b = nd(m); uv = N.new("ShaderNodeUVMap"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(uv.outputs[0], sp.inputs[0])
    p = N.new("ShaderNodeMath"); p.operation = 'POWER'; p.inputs[1].default_value = 3.; L.new(sp.outputs[1], p.inputs[0]); q = N.new("ShaderNodeMath"); q.operation = 'MULTIPLY'; q.inputs[1].default_value = 1.6; L.new(p.outputs[0], q.inputs[0])
    b.inputs["Emission Color"].default_value = (1, .50, .16, 1); L.new(q.outputs[0], b.inputs["Emission Strength"]); m.cycles.emission_sampling = 'NONE'; return m
def flame_mat():
    m = D.materials.new('flame'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); e = N.new("ShaderNodeEmission"); e.inputs[0].default_value = (1, .62, .22, 1); e.inputs[1].default_value = 28
    o = N.new("ShaderNodeOutputMaterial"); L.new(e.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'; return m

class Set: pass
def build(seed=3, light=True, n=9, petals=32):
    A = Set(); A.b = {}; s = bpy.context.scene
    X, Y = np.meshgrid(np.linspace(-3.6, 3.6, 440), np.linspace(-3.4, 5.4, 520)); A.X, A.Y = X, Y
    A.silk_m = silk_mat('silk', (.0018, .026, .0185), (.010, .104, .074)); A.silk = grid('silk', X, Y, silk_z(X, Y), A.silk_m)
    B = A.bloom = Bloom(seed, n, petals)
    B.heap(-1.12, .98, .60, 15, .40); B.heap(1.10, -1.28, .56, 13, .38); B.heap(1.22, 1.30, .42, 8, .36); B.heap(-1.18, -1.42, .38, 7, .34); B.heap(-1.75, 2.2, .7, 14, .42, .5); B.heap(1.85, 2.3, .7, 14, .42, .5)
    B.arch(3.5, 4.55, 3.5, .15, .40, .21, dens=3)
    # drapes far behind
    U, W = np.meshgrid(np.linspace(-6.5, 6.5, 560), np.linspace(-.6, 8.5, 60)); f = np.sin(U*4.2+.7*np.sin(U*1.3)+.25*np.sin(W*.8))*.20+np.sin(U*9.1+1.7*np.sin(U*.7))*.06
    A.drape_m = silk_mat('drape', (.0028, .038, .027), (.014, .130, .092)); grid('drape', U, 5.2+f*(1+.05*W), W, A.drape_m)
    for x, y, h in ((-.98, 2.15, .62), (-1.32, 1.72, .40), (.95, 2.25, .50), (1.36, 1.85, .72), (-1.62, .30, .34), (1.55, .22, .46), (-.70, 2.62, .36), (.66, 2.70, .66)): candle(A.b, x, y, h)
    A.phone = phone()
    if light:
        k, u, r_, w_, e = (1., 1., 1., 1., 1.) if light != 'dusk' else (.34, .62, .85, 1.5, .52)
        A.w = world(T+('dusk.exr' if light == 'dusk' else 'env.exr'), 1.0*e if light == 'dusk' else 1.)
        A.key = area((-2.8, .2, 3.9), (0, .1, 0), 1.7, 215*k, (1, .83, .60) if k == 1 else (1, .70, .42)); A.warm = area((2.9, -.8, 2.4), (0, .3, .2), 1.2, 70*w_*k**.5, (1, .62, .34)); A.rim = area((.5, 4.0, 3.3), (0, .3, .2), 1.8, 190*r_, (1, .76, .46) if k == 1 else (1, .62, .32)); A.up = area((0, 4.3, .1), (0, 5.4, 4.2), 4.2, 230*u, (1, .68, .36), .5)
    return A
