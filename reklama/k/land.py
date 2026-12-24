"""The landscape of the map around the palace: relief, golden road, mountains, trees, roses, lamps. Same plan units as world.py."""
from world import *
import re
KX = .75                                  # the painted map is squeezed a little to fit the phone
def P_(px, py): return ((px-876)/100*KX, (2050-py)/100)
def road_line(n=420):
    d = open(T+'road.txt').read(); tk = re.findall(r'[MC]|-?[\d.]+', d); pts = []; i = 0; cur = None; q = []
    while i < len(tk):
        if tk[i] == 'M': cur = np.array([float(tk[i+1]), float(tk[i+2])]); pts.append(cur); i += 3
        elif tk[i] == 'C':
            i += 1
            while i < len(tk) and tk[i] not in 'MC':
                a, b, c = [np.array([float(tk[i+2*k]), float(tk[i+2*k+1])]) for k in range(3)]; i += 6
                for t in np.linspace(.1, 1, 10): pts.append((1-t)**3*cur+3*(1-t)**2*t*a+3*(1-t)*t*t*b+t**3*c)
                cur = c
    p = np.array(pts)*1.752; p = np.stack([(p[:, 0]-876)/100*KX, (2050-p[:, 1])/100], 1); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; u = np.linspace(0, s[-1], n)
    return np.stack([np.interp(u, s, p[:, 0]), np.interp(u, s, p[:, 1])], 1)
HILL = [(260, 640, 2.6, .9, .85), (420, 520, 2.6, .8, .7), (1230, 520, 2.8, .8, .75), (1200, 690, 2.6, .9, .7), (330, 900, 2.6, 1.2, .9), (1500, 1230, 2.4, 1.3, .9), (300, 1430, 2.4, 1.3, .8), (1480, 1740, 2.2, 1.2, .75), (240, 1740, 2., 1.2, .6), (760, 640, 1.4, .8, .35), (760, 1290, 1.3, .8, .3), (1010, 1560, 1.2, .9, .3), (980, 1000, 1.2, .8, .3)]
def smooth(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
_R = None
def rd(x, y):
    """distance to the road and how far along it (0..1)"""
    global _R
    if _R is None: _R = road_line()
    x, y = np.asarray(x, float), np.asarray(y, float); q = np.stack([x.ravel(), y.ravel()], 1); best = np.full(len(q), 1e9); at = np.zeros(len(q))
    for i in range(0, len(_R), 2): d = np.hypot(q[:, 0]-_R[i, 0], q[:, 1]-_R[i, 1]); m = d < best; best[m] = d[m]; at[m] = i/len(_R)
    return best.reshape(x.shape), at.reshape(x.shape)
def big(x, y):
    h = .05*0+.10*nz(x*.7, y*.7, 21)
    for px, py, sx, sy, a in HILL: cx, cy = P_(px, py); h = h+a*np.exp(-(((x-cx)/(sx*KX*1.1))**2+((y-cy)/(sy*1.1))**2))
    pal = smooth(1.6, 3.0, y)+smooth(4.4, 5.6, np.abs(x))*0; h = h*np.clip(pal, 0, 1); return h+.55*smooth(9, 19, y)
def land(x, y):
    h = big(x, y); d, _ = rd(x, y); k = smooth(.30, 1.1, d); fine = .09*nz(x*2.2, y*2.2, 33)+.045*nz(x*5, y*5, 35); flat = smooth(1.2, 2.6, y); return h+fine*k*flat+.05*k*flat
def z_at(x, y): return float(land(np.array([x]), np.array([y]))[0])

def land_mat():
    m = pbr('land', (.03, .12, .06), .75, spec=.25, sheen=.6, sheenr=.4); N, L, b = nd(m); b.inputs["Sheen Tint"].default_value = (.45, .75, .40, 1)
    a = N.new("ShaderNodeAttribute"); a.attribute_name = 'col'; L.new(a.outputs[0], b.inputs["Base Color"])
    tc = N.new("ShaderNodeTexCoord"); no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 16; no.inputs["Detail"].default_value = 5; bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .35; bp.inputs["Distance"].default_value = .03
    L.new(tc.outputs['Object'], no.inputs[0]); L.new(no.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"]); return m
def vcol(o, c):
    a = o.data.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); q = np.ones((len(o.data.vertices), 4), np.float32); q[:, :3] = c.reshape(-1, 3); a.data.foreach_set('color', q.ravel())
def mount_mat():
    m = pbr('mount', (.5, .5, .5), .6, spec=.4); N, L, b = nd(m); a = N.new("ShaderNodeAttribute"); a.attribute_name = 'col'; L.new(a.outputs[0], b.inputs["Base Color"]); g = N.new("ShaderNodeAttribute"); g.attribute_name = 'gold'; L.new(g.outputs[2], b.inputs["Metallic"])
    r = N.new("ShaderNodeMapRange"); r.inputs[3].default_value = .62; r.inputs[4].default_value = .24; L.new(g.outputs[2], r.inputs[0]); L.new(r.outputs[0], b.inputs["Roughness"]); return m
PEAK = [(415, 270, 5.6, 2.1), (1345, 262, 5.8, 2.1), (640, 330, 3.7, 1.6), (1085, 325, 3.8, 1.6), (205, 340, 3.6, 1.7), (1540, 335, 3.7, 1.7), (520, 300, 4.3, 1.3), (1230, 300, 4.2, 1.3), (60, 380, 2.6, 1.6), (1690, 380, 2.6, 1.6)]
def ridged(x, y, sd, oct=5):
    r = np.random.default_rng(sd); h, a, f = 0, .5, 1.
    for i in range(oct):
        p = r.uniform(0, 50, 2); n = nz((x+p[0])*f, (y+p[1])*f, sd+i, 5, .8, 1.7); h = h+a*(1-np.abs(np.clip(n*1.9, -1, 1))); a *= .5; f *= 2.05
    return h
def mountains(col=None, parent=None):
    x, y = np.meshgrid(np.linspace(-7.2, 7.2, 620), np.linspace(14.6, 21.2, 300)); wx, wy = x+.28*nz(x*1.6, y*1.6, 50), y+.28*nz(x*1.6, y*1.6, 51); h = np.zeros_like(x)
    for px, py, a, w in PEAK:
        cx, cy = P_(px, py); w *= KX*1.18; an = np.arctan2(wy-cy, wx-cx); d = np.hypot((wx-cx)/w, (wy-cy)/(w*1.12)); h = np.maximum(h, a*np.clip(1-d*(.60+.10*np.cos(an*5+px)), 0, 1)**1.12)
    h = h*(1-smooth(4.05, 5.30, np.abs(x)+.35*nz(x*1.3, y*1.3, 52)))      # the outer slopes come down before the edge
    r = ridged(x*.95, y*.95, 60); z = h*(.62+.52*r); z = z*smooth(14.6, 16.2, y)*(1-.0*x); val = np.exp(-((x-.02)/.85)**2); z = z*(1-.80*val)+big(x, y)-.02
    gy, gx = np.gradient(z, y[1, 0]-y[0, 0], x[0, 1]-x[0, 0]); lap = np.gradient(gy, axis=0)+np.gradient(gx, axis=1); sl = np.hypot(gx, gy); rel = np.clip((z-big(x, y))/3.6, 0, 1.4)
    snow = smooth(.30, .62, rel+.22*nz(x*3, y*3, 70)-.10*np.clip(gx, -1, 1)); gd = smooth(.030, .075, -lap)*smooth(.16, .34, rel)*(nz(x*2.2, y*2.2, 77) > -.05); gd = np.clip(gd, 0, 1)
    # the relief ends with the phone: nothing flat may hang over its edge
    rx, ry, rc = 5.27, 20.42, 1.45; ax, ay = np.abs(x)-(rx-rc), y-(ry-rc); out = np.where((ax > 0) & (ay > 0), np.hypot(np.maximum(ax, 0), np.maximum(ay, 0))-rc, np.maximum(ax, ay)-rc); gone = out > .004; gd = gd*(out < -.05)
    gr = np.array([.030, .105, .062]); g2 = np.array([.10, .20, .13]); iv = np.array([.86, .84, .76]); go = np.array([1., .68, .30]); k = np.clip(rel*1.6, 0, 1)[..., None]; c = gr*(1-k)+g2*k; c = c*(1-snow[..., None])+iv*snow[..., None]; c = c*(1-gd[..., None])+go*gd[..., None]
    o = grid('mount', x, y, z, mount_mat(), col=col); vcol(o, c); a = o.data.attributes.new('gold', 'FLOAT', 'POINT'); a.data.foreach_set('value', gd.astype(np.float32).ravel()); o.parent = parent
    import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); g = np.flatnonzero(gone.ravel()); bmesh.ops.delete(bm, geom=[bm.verts[int(i)] for i in g], context='VERTS'); bm.to_mesh(o.data); bm.free(); return o

def road_mats(b):
    m = pbr('road', (.80, .69, .50), .6, spec=.3); N, L, bs = nd(m); uv = N.new("ShaderNodeUVMap"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(uv.outputs[0], sp.inputs[0]); v = N.new("ShaderNodeValue"); v.name = 'T'; v.outputs[0].default_value = -1
    def ma(op, a, c=None, d=None):
        n = N.new("ShaderNodeMath"); n.operation = op
        for i, q in enumerate((a, c, d)):
            if q is None: continue
            if isinstance(q, (int, float)): n.inputs[i].default_value = q
            else: L.new(q, n.inputs[i])
        return n.outputs[0]
    df = ma('SUBTRACT', v.outputs[0], sp.outputs[0]); on = ma('GREATER_THAN', df, 0.); tail = ma('EXPONENT', ma('MULTIPLY', df, -16.)); e = ma('MULTIPLY', on, ma('ADD', ma('MULTIPLY', tail, 4.5), .20)); bs.inputs["Emission Color"].default_value = (1, .62, .22, 1); L.new(e, bs.inputs["Emission Strength"]); m.cycles.emission_sampling = 'NONE'; b['road'] = m; return b
def road(b, col=None, parent=None):
    R = road_line(420); d = np.gradient(R, axis=0); d /= np.hypot(*d.T)[:, None]; n = np.stack([-d[:, 1], d[:, 0]], 1); w = np.interp(R[:, 1], [2, 17], [.36, .17]); V, F, U = [], [], []; zc = np.array([float(big(np.array([p[0]]), np.array([p[1]]))[0]) for p in R])+.075
    prof = [(-1.0, -.06), (-1.0, 0), (-.5, .012), (0, .016), (.5, .012), (1., 0), (1., -.06)]
    for i, p in enumerate(R):
        for k, (a, h) in enumerate(prof): q = p+n[i]*w[i]*a; V.append((q[0], q[1], zc[i]+h)); U.append((i/len(R), k/6))
    m = len(prof); F = [(i*m+k, i*m+k+1, (i+1)*m+k+1, (i+1)*m+k) for i in range(len(R)-1) for k in range(m-1)]; o = ob('road', me_from('road', V, F, b['road'], True, U), col=col, parent=parent)
    M = Mesh()
    for s in (-1, 1): tube(M, [(*(R[i]+n[i]*w[i]*1.03*s), zc[i]+.012) for i in range(0, len(R), 2)], .030, b['pg'])
    e = M.ob('roade', col, parent); return o, e
def meadow(b, parent, n=5200, seed=8, y0=1.8, y1=15.):
    R = random.Random(seed); M = Mesh(); g = [petal_mat('gr1', (.05, .17, .06), .35), petal_mat('gr2', (.10, .25, .09), .35)]; fl = petal_mat('flo', (.95, .90, .76), .35); fl2 = petal_mat('flo2', (.95, .74, .60), .35); hrt = petal_mat('flo3', (.90, .56, .10), .2); RL = road_line(420); P = []
    for _ in range(n):
        if R.random() < .72: i = R.randrange(20, 410); x, y = RL[i]; r = R.gauss(0, 1.)*1.1; a = R.uniform(0, tau); x += r*math.cos(a); y += r*math.sin(a)
        else: x, y = R.uniform(-5.1, 5.1), R.uniform(y0, y1)
        if abs(x) < 5.15 and y0 < y < y1: P.append((x, y))
    P = np.array(P); d, _ = rd(P[:, 0], P[:, 1]); w = np.interp(P[:, 1], [2, 17], [.36, .17]); P = P[d > w+.07]; Z = land(P[:, 0], P[:, 1])
    for (x, y), z in zip(P, Z):
        if R.random() < .70:
            for k in range(5): a = R.uniform(0, tau); h = R.uniform(.07, .19); q = R.uniform(.02, .06); dx, dy = math.cos(a)*q, math.sin(a)*q; px, py = -math.sin(a)*.012, math.cos(a)*.012; M.add([(x+dx*.3-px, y+dy*.3-py, z-.02), (x+dx*.3+px, y+dy*.3+py, z-.02), (x+dx*2.1, y+dy*2.1, z+h)], [(0, 1, 2)], g[k % 2])
        else:
            # a small flower: stem, five cupped petals, golden heart; each leans its own way
            h = R.uniform(.07, .15); r = R.uniform(.038, .066); tx, ty = R.gauss(0, .28), R.gauss(0, .28); a0 = R.uniform(0, tau); mt = fl if R.random() < .86 else fl2; up = lambda dx, dy, e: (x+dx, y+dy, z+h+tx*dx+ty*dy+e)
            M.add([(x-.005, y, z-.02), (x+.005, y, z-.02), (x, y, z+h)], [(0, 1, 2)], g[0])
            for k in range(5):
                q = a0+tau*k/5; c, s_ = math.cos(q), math.sin(q); P5 = [(.10, 0, .0), (.55, .30, .10), (.92, .20, .20), (1.0, 0, .20), (.92, -.20, .20), (.55, -.30, .10)]; M.add([up(r*(u*c-v*s_), r*(u*s_+v*c), r*e) for u, v, e in P5], [(0, 1, 2, 3), (0, 3, 4, 5)], mt)
            M.add([up(r*.21*math.cos(tau*k/6), r*.21*math.sin(tau*k/6), r*.10) for k in range(6)]+[up(0, 0, r*.20)], [(k, (k+1) % 6, 6) for k in range(6)], hrt)
    return M.ob('meadow', None, parent, 0.)
def lamp_me(b):
    M = Mesh(); g = b['pg']; bulb = D.materials.new('bulb'); bulb.use_nodes = True; N, L = bulb.node_tree.nodes, bulb.node_tree.links; N.clear(); e = N.new("ShaderNodeEmission"); e.name = 'glow'; e.inputs[0].default_value = (1, .60, .22, 1); e.inputs[1].default_value = 16; q = N.new("ShaderNodeOutputMaterial"); L.new(e.outputs[0], q.inputs[0]); bulb.cycles.emission_sampling = 'NONE'; b['bulb'] = bulb
    M.lathe([(.05, 0), (.05, .02), (.016, .04), (.012, .42), (.03, .44), (.045, .46)], 0, 0, 8, g); M.lathe([(.034, .46), (.05, .52), (.05, .60), (.03, .65)], 0, 0, 8, bulb); M.lathe([(.062, .64), (.03, .69), (.0, .75)], 0, 0, 8, g); return M.me('lamp')

CYP = [(295, 550, .6), (322, 560, .6), (348, 575, .55), (455, 760, .95), (490, 725, 1.), (523, 680, .85), (1110, 590, .6), (1140, 585, .6), (1340, 530, .6), (1370, 532, .65), (1216, 890, 1.), (1258, 975, 1.15), (1310, 1010, 1.15), (1350, 990, .95), (600, 1165, 1.15), (655, 1130, 1.1), (703, 1130, .9), (360, 1440, 1.4), (420, 1465, 1.3), (1390, 1640, 1.4), (1450, 1640, 1.5), (250, 1180, 1.1), (1560, 1500, 1.2)]
RND = [(240, 540, .7), (190, 745, 1.1), (275, 740, 1.15), (355, 770, .95), (1205, 580, .9), (1160, 665, .7), (1030, 590, .6), (1465, 1060, 1.3), (1555, 1020, 1.1), (300, 1375, 1.15), (225, 1390, 1.1), (250, 1690, 1.7), (1560, 1640, 1.1), (1520, 870, 1.0), (205, 1080, 1.1), (470, 940, .9), (1500, 1420, 1.2)]
BSH = [(640, 870, .9), (600, 850, 1.), (555, 830, .9), (470, 790, .8), (980, 790, .8), (1080, 800, 1.), (1150, 825, .9), (950, 625, .7), (1235, 590, .8), (1370, 612, .7), (1370, 1090, 1.), (1090, 1190, 1.), (545, 1170, .9), (470, 1500, 1.), (845, 1610, 1.), (915, 1625, .8), (700, 1750, 1.1), (640, 1770, .9), (1345, 1665, .9), (760, 1280, .7), (820, 1500, .7), (560, 1590, 1.), (1210, 1430, .8), (1290, 1240, 1.), (330, 1560, 1.1), (700, 500, .6), (830, 600, .5)]
ROS = [(540, 735, .55), (580, 760, .4), (1035, 930, .55), (1080, 972, .6), (1010, 990, .4), (645, 1335, .6), (608, 1390, .66), (700, 1400, .4), (1120, 1560, .62), (1172, 1602, .62), (1060, 1640, .4), (1470, 700, .8), (1560, 740, .7), (290, 985, .9), (350, 1085, .7), (400, 930, .5), (1440, 1290, .9), (1370, 1390, .7), (1500, 1720, .8), (1420, 1790, .7), (330, 1850, .7), (260, 1900, .8)]
def nature(b, bl, col=None, parent=None, seed=11):
    """everything that grows; returns [(object, x, y, full scale)]"""
    R = random.Random(seed); O = trees(b); out = []
    def put(me, px, py, s, tilt=.0, lift=0.):
        x, y = P_(px, py); o = ob('gr', me, (x, y, z_at(x, y)-.03+lift), (R.uniform(-tilt, tilt), R.uniform(-tilt, tilt), R.uniform(0, 6)), col, s, parent); out.append((o, x, y, s)); return o
    for px, py, s in CYP: put(R.choice(O['cyp']), px, py, s*1.25)
    for px, py, s in RND: put(R.choice(O['round']), px, py, s*1.10)
    for px, py, s in BSH: put(R.choice(O['bush']), px, py, s*1.15)
    for px, py, s in ROS:
        put(R.choice(bl.roses), px, py, s*1.25, .5, .10*s); a0 = R.uniform(0, 6)
        for k in range(5): a = a0+k*1.26; o = ob('lf', bl.leaves[k % 2], (*P_(px, py), z_at(*P_(px, py))+.03), (0, 0, 0), col, s*1.0, parent); o.rotation_euler = Vector((math.cos(a), math.sin(a), .35)).to_track_quat('Z', 'Y').to_euler(); out.append((o, *P_(px, py), s*1.0))
    # bushes that spill over the edge of the phone
    for i in range(46):
        sx = -1 if i % 2 else 1; y = -1.0+20.*((i//2)+R.random()*.7)/23; x = sx*(5.12+R.uniform(-.25, .22)); k = R.random(); me = R.choice(O['bush'] if k < .6 else O['round'] if k < .8 else O['cyp']); s = R.uniform(.7, 1.2); o = ob('gr', me, (x, y, z_at(x, y)-.04), (0, 0, R.uniform(0, 6)), col, s, parent); out.append((o, x, y, s))
    # by the palace: cypresses, clipped balls, hedges of the parterre
    for x, y, s in ((-4.6, -.6, 1.25), (-4.15, -.95, 1.1), (4.6, -.6, 1.25), (4.15, -.95, 1.1), (-4.9, .5, 1.3), (4.9, .5, 1.3)): o = ob('gr', R.choice(O['cyp']), (x, y, 0), (0, 0, R.uniform(0, 6)), col, s, parent); out.append((o, x, y, s))
    for x, y, s in ((-3.9, 1.5, 1.2), (3.9, 1.5, 1.2), (-2.6, 1.9, 1.1), (2.6, 1.9, 1.1), (-4.7, 1.6, 1.1), (4.7, 1.6, 1.1)): o = ob('gr', R.choice(O['round']), (x, y, 0), (0, 0, R.uniform(0, 6)), col, s, parent); out.append((o, x, y, s))
    H = pbr('hedg', (.022, .095, .042), .8, sheen=.5); M = Mesh()
    for sx in (-1, 1):
        for x0, x1, y0, y1 in ((1.0, 2.0, -.92, -.84), (1.0, 2.2, -1.56, -1.48), (1.0, 1.08, -1.56, -.84), (2.4, 3.5, -.92, -.84), (2.5, 3.8, -1.56, -1.48), (3.5, 3.58, -1.4, -.84), (1.35, 1.95, -1.36, -1.30), (1.35, 1.95, -1.10, -1.04), (2.5, 3.2, -1.36, -1.30), (2.5, 3.2, -1.10, -1.04)): M.box(*sorted((sx*x0, sx*x1)), y0, y1, 0, .10, H)
    out.append((M.ob('hedges', col, parent), 0, -1.2, 1.))
    for sx in (-1, 1):
        for x, y, s in ((1.0, -.88, .75), (2.2, -1.2, .8), (3.55, -.9, .8), (.92, -.30, .5)): o = ob('gr', R.choice(O['bush']), (sx*x, y, 0), (0, 0, R.uniform(0, 6)), col, s, parent); out.append((o, sx*x, y, s))
    lm = lamp_me(b); RL = road_line(420); LP = []; d = np.gradient(RL, axis=0); d /= np.hypot(*d.T)[:, None]
    for i, k in enumerate(range(30, 400, 22)): s = 1 if i % 2 else -1; x, y = RL[k]+np.array([-d[k][1], d[k][0]])*s*(.62 if RL[k][1] < 10 else .42); o = ob('lamp', lm, (x, y, z_at(x, y)), col=col, scale=.95 if y < 10 else .7, parent=parent); LP.append((o, x, y, .95 if y < 10 else .7))
    return out, LP
def world_map(b, bl, col=None, grass=True):
    """the whole miniature; root: scale it by .0672 and put it on the screen of the phone (its middle is at y=8.8)"""
    A = {}; root = A['root'] = link(D.objects.new('map', None), col); mats_palace(b); road_mats(b)
    x, y = np.meshgrid(np.linspace(-5.34, 5.34, 330), np.linspace(-2.95, 20.45, 700)); rc = 1.45; cx, cy = np.clip(x, -5.34+rc, 5.34-rc), np.clip(y, -2.95+rc, 20.45-rc); dd = np.hypot(x-cx, y-cy); f = np.where(dd > rc, rc/np.maximum(dd, 1e-6), 1); x, y = cx+(x-cx)*f, cy+(y-cy)*f
    z = land(x, y); d, at = rd(x, y); n = nz(x*1.8, y*1.8, 91); ex = smooth(.0, .9, z)*.8+.25*n; k = np.clip(ex, 0, 1)[..., None]; c = np.array([.018, .085, .043])*(1-k)+np.array([.085, .20, .085])*k; p = (np.abs(x) < .60)*(y < -.40)*(y > -2.95)+((np.abs(y+.68) < .13)*(np.abs(x) < 4.2)); c = np.where(p[..., None] > 0, np.array([.70, .60, .43]), c)
    A['land'] = o = grid('land', x, y, z, land_mat(), col=col); vcol(o, c); o.parent = root; A['mount'] = mountains(col, root); A['road'], A['edge'] = road(b, col, root)
    e = A['pal'] = link(D.objects.new('pal', None), col); e.parent = root; e.scale = (1.22, 1.22, 1.35); palace(b, col, e); A['leaf'] = gate(b, col, e); A['grow'], A['lamps'] = nature(b, bl, col, root); A['grass'] = meadow(b, root) if grass else None; return A
