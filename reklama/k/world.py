"""The map of the invitation as a living miniature: palace, gate, garden, golden road, trees, mountains.
Plan units: 1 = 100 px of the painted map, x from its middle axis (876 px), y up the map from the front of the palace (2050 px), z up."""
from props import *

class Mesh:
    """collects faces by material"""
    def __init__(s): s.V, s.F, s.M, s.m = [], [], [], []
    def mi(s, m):
        if m not in s.m: s.m.append(m)
        return s.m.index(m)
    def add(s, V, F, m): o = len(s.V); s.V += V; s.F += [tuple(o+i for i in f) for f in F]; s.M += [s.mi(m)]*len(F)
    def box(s, x0, x1, y0, y1, z0, z1, m):
        V = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]; s.add(V, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (1, 3, 7, 5), (3, 2, 6, 7), (2, 0, 4, 6)], m)
    def frus(s, x0, x1, y0, y1, z0, X0, X1, Y0, Y1, z1, m):
        V = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (X0, Y0, z1), (X1, Y0, z1), (X1, Y1, z1), (X0, Y1, z1)]
        s.add(V, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m)
    def ext(s, P, y0, y1, m, ox=0, oz=0):
        """outline in XZ (counter-clockwise seen from the front) pulled along Y"""
        n = len(P); V = [(x+ox, y0, z+oz) for x, z in P]+[(x+ox, y1, z+oz) for x, z in P]; F = [tuple(range(n)), tuple(reversed(range(n, 2*n)))]+[(i, i+n, (i+1) % n+n, (i+1) % n) for i in range(n)]; s.add(V, F, m)
    def lathe(s, P, cx, cy, n, m, z=0, a0=0, a1=tau):
        full = a1-a0 > 6.28; k = n if full else n+1; V = [(cx+r*math.cos(a0+(a1-a0)*i/n), cy+r*math.sin(a0+(a1-a0)*i/n), z+h) for r, h in P for i in range(k)]
        F = [(j*k+i, j*k+(i+1) % k, (j+1)*k+(i+1) % k, (j+1)*k+i) for j in range(len(P)-1) for i in range(k if full else k-1)]; s.add(V, F, m)
    def me(s, name, sharp=.6): m = me_from(name, s.V, s.F, s.m, True, None, s.M); m.set_sharp_from_angle(angle=sharp); return m
    def ob(s, name, col=None, parent=None, sharp=.6): return ob(name, s.me(name, sharp), col=col, parent=parent)

def archp(w, z0, z1, n=8):
    r = w/2; return [(-r, z0), (r, z0)]+[(r*math.cos(pi*i/n), z1-r+r*math.sin(pi*i/n)) for i in range(n+1)]
def window(M, x, y, w, z0, z1, wall, pane, arch=True, d=.018, mull=2):
    P = archp(w, z0, z1) if arch else [(-w/2, z0), (w/2, z0), (w/2, z1), (-w/2, z1)]; M.ext(P, y-.004, y+.05, pane, x)
    f = .028; O = archp(w+2*f, z0-f*.2, z1+f) if arch else [(-w/2-f, z0-f*.2), (w/2+f, z0-f*.2), (w/2+f, z1+f), (-w/2-f, z1+f)]; n = len(P)
    V = [(px+x, y-d, pz) for px, pz in O]+[(px+x, y-d, pz) for px, pz in P]+[(px+x, y+.01, pz) for px, pz in O]+[(px+x, y+.01, pz) for px, pz in P]; F = []
    for i in range(n): j = (i+1) % n; F += [(i, j, j+n, i+n), (i+2*n, j+2*n, j, i), (i+n, j+n, j+3*n, i+3*n)]
    M.add(V, F, wall)
    for k in range(1, mull): xx = x-w/2+w*k/mull; M.box(xx-.005, xx+.005, y-.010, y, z0, z1-(w*.06 if arch else 0), wall)
    for k in (1, 2): zz = z0+(z1-z0)*k/3; M.box(x-w/2, x+w/2, y-.010, y, zz-.005, zz+.005, wall)
    M.box(x-w/2-.045, x+w/2+.045, y-.035, y+.01, z0-.035, z0-.004, wall)
BAL = [(.010, 0), (.018, .012), (.010, .024), (.019, .055), (.008, .085), (.016, .098), (.012, .105)]
def balus(M, x0, x1, y, z, m, step=.052, h=1., post=None):
    M.box(x0, x1, y-.022, y+.022, z-.012, z+.004, m); M.box(x0, x1, y-.026, y+.026, z+.105*h, z+.130*h, m); n = max(2, int((x1-x0)/step))
    for i in range(n): M.lathe([(r, a*h) for r, a in BAL], x0+(x1-x0)*(i+.5)/n, y, 6, m, z)
def column(M, x, y, z0, z1, r, m):
    h = z1-z0; M.box(x-r*1.5, x+r*1.5, y-r*1.5, y+r*1.5, z0, z0+.02, m); M.lathe([(r*1.3, .02), (r*1.3, .032), (r, .045), (r*.86, h-.05), (r*1.0, h-.045), (r*1.35, h-.02)], x, y, 12, m, z0); M.box(x-r*1.5, x+r*1.5, y-r*1.5, y+r*1.5, z1-.022, z1, m)
def finial(M, x, y, z, s, g): M.lathe([(.03*s, 0), (.034*s, .02*s), (.012*s, .04*s), (.032*s, .075*s), (.010*s, .11*s), (.006*s, .19*s), (.0, .24*s)], x, y, 8, g, z)

def mats_palace(b):
    b['stone'] = pbr('stone', (.80, .70, .545), .55, spec=.35); b['trim'] = pbr('trim', (.90, .82, .68), .45, spec=.4); b['roof'] = pbr('roof', (.022, .105, .070), .42, spec=.5, coat=.25, coatr=.25); b['pg'] = gold('pg', .20)
    b['dark'] = pbr('pdark', (.012, .03, .022), .6); b['iron'] = pbr('iron', (.035, .062, .046), .32, .75)
    m = D.materials.new('pane'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); e = N.new("ShaderNodeEmission"); e.name = 'glow'; e.inputs[1].default_value = 7
    tc = N.new("ShaderNodeTexCoord"); no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 5.5; rp = N.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].position = .3; rp.color_ramp.elements[0].color = (1, .36, .07, 1); rp.color_ramp.elements[1].position = .7; rp.color_ramp.elements[1].color = (1, .66, .26, 1)
    L.new(tc.outputs['Object'], no.inputs[0]); L.new(no.outputs[0], rp.inputs[0]); L.new(rp.outputs[0], e.inputs[0]); o = N.new("ShaderNodeOutputMaterial"); L.new(e.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'; b['pane'] = m; return b

def palace(b, col=None, parent=None):
    st, tr, ro, g, pn, dk = (b[k] for k in ('stone', 'trim', 'roof', 'pg', 'pane', 'dark')); M = Mesh()
    # main block
    M.box(-1.75, 1.75, 0, 1.15, 0, 1.24, st); M.box(-1.80, 1.80, -.05, 1.2, 0, .10, tr)
    for z, h, o in ((.655, .045, .035), (1.20, .035, .03), (1.235, .035, .065), (1.27, .025, .09)): M.box(-1.75-o, 1.75+o, -o, 1.15+o, z, z+h, tr)
    for sx in (-1, 1):
        for k in range(5): z = .13+k*.105; M.box(sx*1.75-.055, sx*1.75+.055 if sx < 0 else sx*1.75+.012, -.014, .02, z, z+.085, tr)
        for x in (1.53, 1.17, .80):
            window(M, sx*x, 0, .155, .25, .60, tr, pn); window(M, sx*x, 0, .15, .82, 1.07, tr, pn, False)
        x0, x1 = sorted((sx*.66, sx*1.78)); balus(M, x0, x1, -.03, 1.30, tr)
        for x in (1.76, 1.36, 1.0): M.box(sx*x-.035, sx*x+.035, -.065, .005, 1.295, 1.46, tr); M.lathe([(.018, 0), (.034, .03), (.030, .055), (.010, .075), (.0, .11)], sx*x, -.03, 8, tr, 1.46)
        balus(M, *sorted((sx*.0, sx*1.78)), 1.18, 1.30, tr)
        # dormers, chimneys
        for x in (1.17, .81): M.box(sx*x-.07, sx*x+.07, .10, .34, 1.36, 1.52, tr); M.ext([(-.095, 1.52), (.095, 1.52), (.05, 1.575), (0, 1.60), (-.05, 1.575)], .08, .36, tr, sx*x); window(M, sx*x, .10, .075, 1.39, 1.50, tr, pn, True, .012, 1)
        for x, y, z in ((1.02, .62, 1.86), (1.60, .60, 1.62)): M.box(sx*x-.075, sx*x+.075, y-.09, y+.09, 1.40, z, st); M.box(sx*x-.095, sx*x+.095, y-.11, y+.11, z, z+.035, tr)
    M.frus(-1.68, 1.68, .03, 1.12, 1.30, -1.27, 1.27, .34, .85, 1.68, ro); M.box(-1.29, 1.29, .33, .86, 1.675, 1.705, tr)
    # portico
    M.box(-.62, .62, -.16, .3, 0, 1.30, st); fy = -.42; M.box(-.66, .66, fy-.03, -.1, 0, .20, tr)
    for x in (-.55, -.20, .20, .55): column(M, x, fy+.05, .20, .66, .034, tr); column(M, x, fy+.05, .83, 1.25, .030, tr)
    M.box(-.66, .66, fy-.03, 0, .655, .72, tr); balus(M, -.62, .62, fy+.005, .725, tr, .048, .8); M.box(-.66, .66, fy-.03, 0, 1.245, 1.30, tr); M.box(-.70, .70, fy-.07, 0, 1.30, 1.335, tr)
    M.ext([(-.66, 1.335), (.66, 1.335), (0, 1.625)], fy+.01, .4, st); 
    for sx in (-1, 1): a, c = (sx*.73, 1.335), (0, 1.66); P = [a, (sx*.66, 1.335), (0, 1.615), c]; M.ext(P if sx > 0 else P[::-1], fy-.075, .4, tr)
    M.lathe([(.0, 0), (.075, .0), (.085, .012), (.075, .024), (.0, .02)], 0, 0, 18, g); k = len(M.V)-5*18
    for i in range(k, len(M.V)): x, y, z = M.V[i]; M.V[i] = (x, fy+.012-z, 1.445+y)
    for x in (-.36, .36): window(M, x, -.16, .15, .27, .58, tr, pn); 
    for x in (-.36, 0, .36): window(M, x, -.16, .16, .82, 1.16, tr, pn)
    window(M, 0, -.16, .26, .205, .64, tr, pn, True, .025, 2)
    # the domed roof over the middle, golden cresting
    R = [(.60, 1.32), (.585, 1.45), (.535, 1.60), (.45, 1.73), (.33, 1.83), (.30, 1.86)]; yb = .30
    for (a, z0), (c, z1) in zip(R, R[1:]): M.frus(-a, a, yb-a*.62, yb+a*.62, z0, -c, c, yb-c*.62, yb+c*.62, z1, ro)
    for sx in (-1, 1):
        for sy in (-1, 1): tube(M, [(sx*a, yb+sy*a*.62, z) for a, z in R], .014, g)
    M.box(-.33, .33, yb-.21, yb+.21, 1.855, 1.885, g)
    for i in range(15): x = -.29+.58*i/14; M.lathe([(.006, 0), (.006, .06), (.013, .07), (.0, .10)], x, yb-.185, 5, g, 1.885)
    M.box(-.31, .31, yb-.19, yb-.18, 1.935, 1.945, g)
    for sx in (-1, 1): finial(M, sx*.31, yb-.185, 1.885, 1.05, g)
    # stairs
    for i in range(6): d = .075*i; M.box(-.66-.05*i, .66+.05*i, fy-.05-d-.075, fy-.03, 0, .20-.033*i, tr)
    for sx in (-1, 1): M.frus(*sorted((sx*.70, sx*.78)), fy-.10, fy, 0, *sorted((sx*.70, sx*.78)), fy-.10, fy, .30, tr); M.box(*sorted((sx*.98, sx*1.10)), fy-.56, fy-.44, 0, .20, tr); M.lathe([(.0, 0), (.05, .015), (.062, .05), (.05, .088), (.0, .10)], sx*1.04, fy-.50, 10, tr, .20)
    # arcades and round pavilions
    for sx in (-1, 1):
        M.box(*sorted((sx*1.80, sx*2.62)), .30, .72, 0, .06, tr); M.box(*sorted((sx*1.78, sx*2.62)), .28, .74, .72, .80, tr); M.box(*sorted((sx*1.78, sx*2.62)), .60, .72, 0, .74, dk); balus(M, *sorted((sx*1.80, sx*2.58)), .32, .80, tr)
        for i in range(4): x = sx*(1.83+i*.245); column(M, x, .34, .05, .50, .024, tr); column(M, x, .34, .05, .50, .024, tr)
        for i in range(3):
            x = sx*(1.9525+i*.245); r = .098; P = [(-.1225, .50), (-r, .50)]+[(r*math.cos(pi-pi*k/10), .50+r*math.sin(pi-pi*k/10)) for k in range(1, 10)]+[(r, .50), (.1225, .50), (.1225, .73), (-.1225, .73)]
            up = [(p[0], .73) for p in P[:13]]
            for a in range(12): q = [P[a], P[a+1], up[a+1], up[a]]; M.ext(q, .31, .37, tr, x)
            balus(M, x-.10, x+.10, .34, .06, tr, .05, .8)
        cx, cy = sx*2.88, .36; M.lathe([(.345, 0), (.345, .09), (.315, .10), (.315, .70), (.33, .71), (.34, .76), (.365, .79), (.365, .83), (.34, .84)], cx, cy, 36, st)
        for a in range(10): t = pi*(1.0+a/9); column(M, cx+.325*math.cos(t), cy+.325*math.sin(t), .09, .72, .020, tr)
        dm = [(.325, .84)]+[(.325*math.cos(t), .84+.34*math.sin(t)) for t in np.linspace(.08, pi/2-.10, 9)]; M.lathe(dm, cx, cy, 36, ro)
        for a in range(8): t = tau*a/8+pi/8; tube(M, [(cx+(r+.004)*math.cos(t), cy+(r+.004)*math.sin(t), z) for r, z in dm], .009, g)
        M.lathe([(.045, 1.17), (.045, 1.20), (.02, 1.215)], cx, cy, 10, g); finial(M, cx, cy, 1.21, 1.1, g)
        for t in (-pi/2, -pi/2-.95, -pi/2+.95):
            k = len(M.V); window(M, 0, 0, .15, .20, .55, tr, pn, True, .02, 2)
            for i in range(k, len(M.V)): x, y, z = M.V[i]; c, s_ = math.cos(t+pi/2), math.sin(t+pi/2); yy = y-.312; M.V[i] = (cx+x*c-yy*s_, cy+x*s_+yy*c, z)
    return M.ob('palace', col, parent)
def tube(M, P, r, m, n=6):
    P = [Vector(p) for p in P]; V = []
    for i, p in enumerate(P):
        d = (P[min(i+1, len(P)-1)]-P[max(i-1, 0)]).normalized(); u = d.cross(Vector((0, 0, 1))); u = u.normalized() if u.length > 1e-4 else Vector((1, 0, 0)); v = d.cross(u); V += [tuple(p+(u*math.cos(tau*k/n)+v*math.sin(tau*k/n))*r) for k in range(n)]
    M.add(V, [(i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k) for i in range(len(P)-1) for k in range(n)], m)

def gate(b, col=None, parent=None, y=-1.45):
    """pillars, low walls, balustrades and two leaves that open; returns (left, right)"""
    st, tr, ir, g = b['stone'], b['trim'], b['iron'], b['pg']; M = Mesh()
    def pillar(x, w, h, ball):
        M.box(x-w*.62, x+w*.62, y-w*.62, y+w*.62, 0, .09, tr); M.box(x-w/2, x+w/2, y-w/2, y+w/2, .09, h, st); M.box(x-w*.32, x+w*.32, y-w/2-.012, y, .16, h-.09, tr); M.box(x-w*.62, x+w*.62, y-w*.62, y+w*.62, h, h+.05, tr); M.box(x-w*.45, x+w*.45, y-w*.45, y+w*.45, h+.05, h+.08, tr)
        M.lathe([(.0, 0), (.03, .0), (.024, .02)]+[(ball*math.sin(t), .02+ball-ball*math.cos(t)) for t in np.linspace(.3, pi, 9)], x, y, 16, tr, h+.08)
    for sx in (-1, 1):
        pillar(sx*.73, .23, .74, .080); pillar(sx*1.50, .18, .46, .066)
        P = [(.84, .40)]+[(.84+.56*k/8, .40-.14*(.5-.5*math.cos(pi*k/8))) for k in range(1, 9)]
        for (a, za), (c, zc) in zip(P, P[1:]): M.ext([(a, 0), (c, 0), (c, zc), (a, za)] if sx > 0 else [(-c, 0), (-a, 0), (-a, za), (-c, zc)], y-.05, y+.05, st); M.ext([(a, za), (c, zc), (c, zc+.03), (a, za+.03)] if sx > 0 else [(-c, zc), (-a, za), (-a, za+.03), (-c, zc+.03)], y-.07, y+.07, tr)
        balus(M, *sorted((sx*1.60, sx*2.45)), y, .10, tr, .062, 1.5); M.box(*sorted((sx*1.60, sx*2.45)), y-.05, y+.05, 0, .10, st); pillar(sx*2.52, .16, .34, .05)
    M.ob('gatew', col, parent); L = []
    for sx in (-1, 1):
        m = Mesh(); W = .60; top = lambda x: .55+.24*(x/W)**1.6
        for z in (.04, .17, .50): tube(m, [(0, 0, z), (W, 0, z)], .010, ir)
        tube(m, [(W*k/14, 0, top(W*k/14)) for k in range(15)], .012, g)
        for k in range(11): x = .012+(W-.024)*k/10; h = top(x); tube(m, [(x, 0, .02), (x, 0, h)], .0075 if 0 < k < 10 else .014, ir, 5); m.lathe([(.0075, 0), (.015, .018), (.006, .035), (.0, .07)], x, 0, 6, g, h)
        for k in range(5): cx = .06+.12*k; tube(m, [(cx+.045*math.cos(a), 0, .105+.045*math.sin(a)) for a in np.linspace(0, tau, 13)], .006, g, 5)
        tube(m, [(W-.11+.085*math.cos(a), 0, .335+.085*math.sin(a)) for a in np.linspace(0, tau, 17)], .009, g, 5)
        for q in (0, 1): tube(m, [(.10+.20*q+(.075-.012*a)*math.cos(a), 0, .41+.012*q+(.075-.012*a)*math.sin(a)) for a in np.linspace(0, 5, 14)], .006, g, 5)
        V = [(sx*(-x), yy, z) for x, yy, z in m.V] if sx > 0 else m.V; m.V = V; m.F = [tuple(reversed(f)) for f in m.F] if sx > 0 else m.F
        o = m.ob('leafg', col, parent); o.location = (sx*.61, y, .0); L.append(o)
    return L

# ---------------------------------------------------------------- trees
def cards(M, P, Nn, size, m, R, asp=.6, tilt=.9):
    V, F = [], []
    for p, n in zip(P, Nn):
        n = (Vector(n)+Vector((R.gauss(0, tilt), R.gauss(0, tilt), R.gauss(0, tilt)))*.5).normalized(); t = n.orthogonal().normalized(); a = R.uniform(0, tau); u = (t*math.cos(a)+n.cross(t)*math.sin(a)); v = n.cross(u); s = size*R.uniform(.6, 1.3); p = Vector(p); o = len(V)
        V += [tuple(p-u*s*.5), tuple(p+v*s*asp*.5+n*s*.10), tuple(p+u*s*.5), tuple(p-v*s*asp*.5+n*s*.10)]; F.append((o, o+1, o+2, o+3))
    M.add(V, F, m)
def trees(b, seed=5):
    R = random.Random(seed); a = petal_mat('fol', (.035, .13, .055), .30); a2 = petal_mat('fol2', (.075, .20, .085), .32); cy = petal_mat('cyp', (.018, .085, .045), .22); tk = pbr('trunk', (.16, .10, .055), .8); core = pbr('core', (.008, .03, .016), .9); b['hedge'] = petal_mat('hedge', (.03, .125, .055), .2); O = {'round': [], 'cyp': [], 'bush': []}
    for i in range(3):
        M = Mesh(); M.lathe([(.045, 0), (.03, .10), (.026, .30), (.04, .42)], 0, 0, 7, tk); B = [(0, 0, .62, .25)]+[(.19*math.cos(tau*k/6+i), .19*math.sin(tau*k/6+i), .52+.10*R.random(), .17+.05*R.random()) for k in range(6)]+[(.09*math.cos(tau*k/3+i), .09*math.sin(tau*k/3+i), .80+.05*R.random(), .15) for k in range(3)]
        for x, y, z, r in B:
            M.lathe([(r*.86*math.sin(t), -r*.86*math.cos(t)) for t in np.linspace(0, pi, 6)], x, y, 8, core, z); P, Q = [], []
            for _ in range(int(230*(r/.2)**2)): d = Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized(); P.append(tuple(Vector((x, y, z))+d*r*R.uniform(.86, 1.10))); Q.append(tuple(d))
            h = len(P)//3; cards(M, P[:h], Q[:h], .062, a2, R); cards(M, P[h:], Q[h:], .062, a, R)
        O['round'].append(M.me('tr'))
    for i in range(3):
        M = Mesh(); H, W = 1.15, .115; f = lambda t: W*(math.sin(pi*min(1, t*.90+.10))**.65)*(1-.35*t); M.lathe([(.022, 0), (.022, .10)], 0, 0, 6, tk); M.lathe([(f(t)*.82, .06+H*t) for t in np.linspace(0, 1, 9)], 0, 0, 8, core); P, Q = [], []
        for _ in range(900): t = R.random()**.85; an = R.uniform(0, tau); r = f(t)*R.uniform(.86, 1.12)*(1+.12*math.sin(an*3+t*14+i)); P.append((r*math.cos(an), r*math.sin(an), .06+H*t)); Q.append((math.cos(an), math.sin(an), 1.1))
        cards(M, P, Q, .058, cy, R, .42, .5); O['cyp'].append(M.me('cy'))
    for i in range(3):
        M = Mesh()
        for k in range(5):
            r = .10+.05*R.random(); x, y, z = (.13*math.cos(k*1.3+i)*(k > 0), .10*math.sin(k*1.3+i)*(k > 0), r*.72); M.lathe([(r*.86*math.sin(t), -r*.86*math.cos(t)) for t in np.linspace(0, pi, 6)], x, y, 8, core, z); P, Q = [], []
            for _ in range(130): d = Vector((R.gauss(0, 1), R.gauss(0, 1), abs(R.gauss(0, 1))+.1)).normalized(); P.append(tuple(Vector((x, y, z))+d*r)); Q.append(tuple(d))
            cards(M, P, Q, .055, a if k % 2 else a2, R)
        O['bush'].append(M.me('bu'))
    return O
