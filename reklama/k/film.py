"""The ad, shot by shot. film.py SHOT w h spp f0 f1 step out_dir [variant]   (spp 0: only the camera data for the montage)"""
import os as _os; AD = _os.environ.get('AD') or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import sys, time, json; sys.path.insert(0, AD+'/k')
from land import *
import roses as RS
FPS = 30; BAR = 2.409; B0 = 2.1
def beat(n): return B0+n*BAR
SHOTS = {'A': (0, 134), 'C': (135, 207), 'D': (208, 279), 'E': (280, 387), 'F': (388, 496), 'G': (497, 568), 'H': (569, 640), 'I': (641, 758)}
clamp = lambda x: min(1., max(0., x))
def ss(a, b, x): t = clamp((x-a)/(b-a)); return t*t*(3-2*t)
def eo(a, b, x, p=3): return 1-(1-clamp((x-a)/(b-a)))**p                    # fast start, soft stop
def ei(a, b, x, p=3): return clamp((x-a)/(b-a))**p                            # soft start, fast end
def back(a, b, x, s=1.9): t = clamp((x-a)/(b-a))-1; return 0. if x <= a else 1+t*t*((s+1)*t+s)
def mix(a, b, t): return a+(b-a)*t
def path(keys, t):
    """smooth curve through (time, value...) points: Hermite with flat-safe tangents"""
    K = keys
    if t <= K[0][0]: return np.array(K[0][1:], float)
    if t >= K[-1][0]: return np.array(K[-1][1:], float)
    i = max(j for j in range(len(K)) if K[j][0] <= t); a, b = K[i], K[i+1]; h = b[0]-a[0]; u = (t-a[0])/h; P0, P1 = np.array(a[1:], float), np.array(b[1:], float)
    m0 = (P1-np.array(K[i-1][1:], float))/(b[0]-K[i-1][0]) if i > 0 else (P1-P0)/h; m1 = (np.array(K[i+2][1:], float)-P0)/(K[i+2][0]-a[0]) if i+2 < len(K) else (P1-P0)/h
    return (2*u**3-3*u**2+1)*P0+(u**3-2*u**2+u)*h*m0+(-2*u**3+3*u**2)*P1+(u**3-u**2)*h*m1

class Film:
    def __init__(s, f0, f1, step, L=None):
        s.f0, s.f1, s.step = f0, f1, step; s.L = L or list(range(f0, f1+1, step)); s.F = sorted({g for f in s.L for g in (f-1, f, f+1)}); s.each = []; s.phones = []; s.marks = {}
        bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
    def anim(s, o, fn, F=None):
        """fn(t) -> dict(loc, rot (euler), q, scale, hide)"""
        if not isinstance(fn(s.f0/FPS), dict): raise TypeError
        last = {}
        for f in F or s.F:
            d = fn(f/FPS)
            if 'q' in d: o.rotation_mode = 'QUATERNION'
            for k, p in (('loc', 'location'), ('rot', 'rotation_euler'), ('q', 'rotation_quaternion'), ('scale', 'scale'), ('hide', 'hide_render')):
                if k in d:
                    v = d[k]; v = (v,)*3 if k == 'scale' and isinstance(v, (int, float)) else v; setattr(o, p, v); o.keyframe_insert(p, frame=f)
    def val(s, sock, fn):
        for f in s.F: sock.default_value = fn(f/FPS); sock.keyframe_insert('default_value', frame=f)
    def cam(s, fn, fstop=2.2):
        """fn(t) -> pos, target, lens, focus point, roll"""
        c = D.cameras.new('cam'); o = link(D.objects.new('cam', c)); c.sensor_fit = 'HORIZONTAL'; c.sensor_width = 24; c.clip_start = .0008; c.clip_end = 100; o.rotation_mode = 'QUATERNION'; bpy.context.scene.camera = o; c.dof.use_dof = True; prev = None
        for f in s.F:
            p, tg, ln, fc, ro = fn(f/FPS); p, tg = Vector(p), Vector(tg); q = (tg-p).to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), ro); q = -q if prev and prev.dot(q) < 0 else q; prev = q.copy()
            o.location = p; o.rotation_quaternion = q; c.lens = ln; c.dof.focus_distance = max(.01, (Vector(fc)-p).dot((q @ Vector((0, 0, -1))))) if fc is not None else 1; c.dof.aperture_fstop = fstop(f/FPS) if callable(fstop) else fstop
            for a in ('location', 'rotation_quaternion'): o.keyframe_insert(a, frame=f)
            c.keyframe_insert('lens', frame=f); c.dof.keyframe_insert('focus_distance', frame=f); c.dof.keyframe_insert('aperture_fstop', frame=f)
        s.camo = o; return o

# ---------------------------------------------------------------- petals in the air
def petal_mesh(A):
    if 'pm' not in A.b:
        m = A.bloom.roses[0].materials; A.b['pm'] = []
        for i, k in enumerate((.45, .6, .75, .9)):
            V, F, U = RS.petal3(k, 7, 40+i, .8); c = np.mean(V, 0); A.b['pm'].append(me_from('pt', [tuple(np.array(v)-c) for v in V], F, [m[1+i % 2]], True, U))
    return A.b['pm']
def petals(fl, A, n, fn, size=.30, seed=1, col=None):
    """fn(i, rnd) -> (pos(t), t_on, t_off, size factor)"""
    R = random.Random(seed); P = petal_mesh(A)
    for i in range(n):
        pos, t0, t1, k = fn(i, R); o = ob('fp', R.choice(P), col=col); ax = Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized(); w, ph, sw = R.uniform(2.2, 6.5)*R.choice((-1, 1)), R.uniform(0, 6), R.uniform(.5, 1.4); sz = size*k
        def f(t, pos=pos, ax=ax, w=w, ph=ph, sw=sw, t0=t0, t1=t1, sz=sz):
            a = max(0, t-t0); q = Quaternion(ax, ph+w*a+.6*math.sin(a*2.3+ph)); p = pos(max(t, t0)); return dict(loc=p, q=q, scale=sz*clamp((t-t0)/.10+.02) if t0 > fl.f0/FPS+.01 else sz, hide=not (t0 <= t+1/FPS and t <= t1+1/FPS))
        F = [g for g in fl.F if g/FPS >= t0-.08 and g/FPS <= t1+.08]
        if not F: o.hide_render = True; continue
        if F[0] > fl.F[0]: o.hide_render = True; o.keyframe_insert('hide_render', frame=fl.F[0])
        fl.anim(o, f, F)
def burst(c, R, t0, up=2.2, out=1.5, g=1.1, drag=1.5, cam=None):
    """thrown from c, slowed by the air, then floating down"""
    a = R.uniform(0, tau); v = Vector((math.cos(a)*out*R.uniform(.2, 1), math.sin(a)*out*R.uniform(.2, 1), up*R.uniform(.45, 1.15))); s0 = Vector(c)+Vector((R.uniform(-.28, .28), R.uniform(-.6, .6), .03)); f1, f2, am = R.uniform(1.5, 3.2), R.uniform(0, 6), R.uniform(.03, .10); vt = R.uniform(.18, .42)*g
    def pos(t):
        x = max(0, t-t0); k = (1-math.exp(-drag*x))/drag; return s0+v*k+Vector((am*math.sin(f1*x+f2)*min(1, x), am*math.cos(f1*x*.8+f2)*min(1, x), -vt*(x-k)*1.6))
    return pos
def drift(R, box, vz=(-.35, -.15), vx=.12):
    """slow falling petal inside a box ((x0,x1),(y0,y1),(z0,z1)) at time 0"""
    p = Vector([R.uniform(*b) for b in box]); v = Vector((R.uniform(-vx, vx), R.uniform(-vx, vx), R.uniform(*vz))); f1, f2, am = R.uniform(1.2, 2.6), R.uniform(0, 6), R.uniform(.03, .12)
    return lambda t, t0=0: p+v*t+Vector((am*math.sin(f1*t+f2), am*math.cos(f1*t*.9+f2), 0))

# ---------------------------------------------------------------- the world grows out of the phone
MK = SW/10.62
def place_map(W, phone, y=-8.78*MK, rot=0.): r = W['root']; r.parent = phone; r.scale = (MK,)*3; r.location = (0, y, .004); r.rotation_euler = (0, 0, rot)
def grow(fl, W, b, t0, light=(.5, 1.75), end=None):
    """everything rises from the screen after t0 (and folds back before `end`)"""
    out = (lambda t: 1-ei(end-.42, end-.02, t, 2)) if end else (lambda t: 1.)
    z = lambda t: max(.004, back(t0, t0+.55, t, 1.4)*out(t))
    for k in ('land', 'road', 'edge', 'grass'): fl.anim(W[k], lambda t: dict(scale=(1, 1, z(t)), hide=t < t0-.01))
    fl.anim(W['mount'], lambda t: dict(scale=(1, 1, max(.004, back(t0+.10, t0+.85, t, 1.8)*out(t))), hide=t < t0+.05))
    fl.anim(W['pal'], lambda t: (lambda g: dict(scale=(1.22*(.82+.18*min(1, g)), 1.22*(.82+.18*min(1, g)), 1.35*max(.004, g*out(t))) if t > t0+.10 else (1e-4,)*3))(back(t0+.16, t0+.92, t, 2.0)))
    R = random.Random(4)
    for o, x, y, s in W['grow']: a = t0+.22+.62*min(1, abs(y-.6)/21)+R.uniform(0, .20); fl.anim(o, lambda t, a=a, s=s: dict(scale=s*max(.003, back(a, a+.48, t, 2.6)*out(t)), hide=t < a-.01))
    T = lambda t: -.1+1.18*clamp((t-t0-light[0])/(light[1]-light[0]))
    fl.val(b['road'].node_tree.nodes['T'].outputs[0], T)
    for o, x, y, s in W['lamps']: _, at = rd(np.array([x]), np.array([y])); a = t0+light[0]+(float(at[0])+.1)/1.18*(light[1]-light[0]); fl.anim(o, lambda t, a=a, s=s: dict(scale=s*max(.003, back(a-.02, a+.34, t, 3.)*out(t)), hide=t < a-.03))
    fl.val(b['pane'].node_tree.nodes['glow'].inputs[1], lambda t: .15+5.6*ss(t0+.75, t0+1.35, t)*(1-.35*math.exp(-((t-t0-1.0)/.05)**2)))
def flash_screen(fl, A, fn):
    e = [m for m in D.materials if m.name.startswith('screen')][0].node_tree.nodes['glow']; fl.val(e.inputs[1], fn)

# ---------------------------------------------------------------- shots
def shot_A(fl, v):
    """0-2.1 the phone lands, a message, a touch; 2.1-4.5 the wedding grows out of it"""
    A = build(); W = world_map(A.b, A.bloom); ph = A.phone; place_map(W, ph); tl = .40; yaw = -.10
    def pf(t):
        h = 1.05*(1-min(1, max(0, (t+.16))/(tl+.16))**2) if t < tl else .055*math.exp(-9*(t-tl))*abs(math.sin(15*(t-tl))); k = 1-min(1, max(0, (t+.16)/(tl+.16)))**1.6; w = math.exp(-8*max(0, t-tl))*math.sin(17*max(0, t-tl))*.045 if t >= tl else 0
        kick = -.020*math.exp(-((t-B0-.05)/.07)**2); return dict(loc=(0, 0, h+kick), rot=(.62*k+w, -.50*k+w*.7, yaw+.75*k))
    fl.anim(ph, pf); fl.phones = [ph]; grow(fl, W, A.b, B0)
    # the silk answers with a wave
    Z0 = silk_z(A.X, A.Y); r = np.hypot(A.X, A.Y*.8); co = np.stack([A.X, A.Y, Z0], -1).astype(np.float32).copy()
    def wave(t, sil=A.silk):
        z = Z0.copy()
        for t1, amp, sp in ((tl, .060, 2.5), (B0, .085, 3.4)):
            x = t-t1
            if 0 < x < 1.6: z = z+amp*math.exp(-2.6*x)*np.sin(8.5*(r-sp*x))*np.exp(-((r-sp*x)/.55)**2)*np.clip((r-.45)/.4, 0, 1)
        co[..., 2] = z; sil.data.vertices.foreach_set('co', co.ravel()); sil.data.update()
    fl.each.append(wave)
    # petals lie around, jump at the landing, then the burst
    def lying(i, R):
        a = R.uniform(0, tau); d = R.uniform(.62, 1.5); x, y = d*math.cos(a)*.95, d*math.sin(a)*1.15; z = float(silk_z(np.array([[x]]), np.array([[y]]))[0, 0])+.05; up = R.uniform(.9, 1.9)*math.exp(-(d-.6)*.8); f = R.uniform(.5, 1.)
        def pos(t):
            q = Vector((x, y, z))
            for t1, k in ((tl+d*.10, 1.), (B0+d*.09, 1.5)):
                s = t-t1
                if s > 0: h = up*k*s-2.6*s*s; q += Vector((x*.22*min(s, .7)*k, y*.22*min(s, .7)*k, max(0, h)))
            return q
        return pos, -1, 9, R.uniform(.7, 1.2)
    petals(fl, A, 30, lying, .22, 2)
    petals(fl, A, 58, lambda i, R: (burst((0, 0, .02), R, B0+R.uniform(0, .10), 3.2, 2.7, 1.35, 1.9), B0+.0, 9, R.uniform(.55, 1.15)), .175, 5)
    def near(i, R):
        sx = 1 if i % 2 else -1; y = R.uniform(-.6, .3); t0 = B0+R.uniform(.02, .30); a, b_ = Vector((sx*.2, y, .05)), Vector((.36+sx*R.uniform(.42, .85), -1.9+R.uniform(-.4, .3), 1.55+R.uniform(-.5, .6))); return (lambda t: a.lerp(b_, eo(0, 1.5, t-t0, 2)*1.25)+Vector((0, 0, -.12*max(0, t-t0)**2))), t0, 9, R.uniform(.5, .9)
    petals(fl, A, 12, near, .20, 8)
    flash_screen(fl, A, lambda t: 1.6*ss(.72, .95, t)+26*math.exp(-((t-B0-.02)/.09)**2)*(t > B0-.3)+5*ss(B0, B0+.1, t)*math.exp(-1.6*max(0, t-B0)))
    burstl = area((0, 0, .5), (0, 0, 3), .7, 0, (1, .74, .40)); fl.anim(burstl, lambda t: dict(loc=(0, 0, .45)))
    for f in fl.F: t = f/FPS; burstl.data.energy = 60*math.exp(-((t-B0-.06)/.10)**2)+9*ss(B0, B0+.1, t)*math.exp(-2.*max(0, t-B0)); burstl.data.keyframe_insert('energy', frame=f)
    K = [(-.10, .95, -1.55, 2.75, .02, .20, .62, 45), (.42, .60, -1.85, 2.62, .01, .05, .12, 49), (1.1, .40, -1.98, 2.52, 0, -.01, .0, 52), (2.0, .30, -1.96, 2.42, 0, -.02, .0, 54), (2.32, .36, -2.18, 2.02, 0, .0, .10, 52), (2.95, .54, -2.16, 1.16, .0, .06, .24, 50), (3.75, .26, -2.06, .94, .0, .07, .25, 50), (4.25, .10, -1.85, .88, .0, .12, .28, 50), (4.50, .03, -1.15, 1.00, .0, .8, .62, 44)]
    def cam(t):
        k = path(K, t); sh = .012*math.exp(-7*max(0, t-tl))*math.sin(60*(t-tl))*(t > tl)+.016*math.exp(-6*max(0, t-B0))*math.sin(55*(t-B0))*(t > B0); fz = ss(B0, B0+.8, t); return (k[0]+sh, k[1], k[2]+sh), k[3:6], k[6], (0, mix(-.05, -.42, fz), mix(.0, .10, fz)), sh*.6
    fl.cam(cam, lambda t: mix(1.9, 2.8, ss(B0, B0+.8, t)))
NAMES = {'cyr': ('Нурбек', 'Арууке'), 'lat': ('Nurbek', 'Aruuke')}
def shot_C(fl, v):
    """names of gold gather in the arch; a band of light runs over them"""
    A = build(); t0 = beat(1); g = gold('ltr', .115, (1., .66, .27)); q = g.node_tree.nodes.new("ShaderNodeOutputAOV"); q.aov_name = "gld"; q.inputs["Value"].default_value = 1
    fl.anim(A.phone, lambda t: dict(loc=(0, 0, 0), rot=(0, 0, 0))); fl.phones = [A.phone]; a, b_ = NAMES[v or 'cyr']; R = random.Random(6); n = 0; A.up.data.energy *= .42; A.warm.data.energy *= .7
    for o in D.objects:                                                        # the arch opens a little wider around the names
        if o.name.startswith(('rose', 'lf')) and 3.0 < o.matrix_world.translation.y < 4.0: o.matrix_world = Matrix.Translation(Vector((o.matrix_world.translation.x*.13, 0, 0))) @ o.matrix_world
    for text, z, size, d0 in ((a, 1.575, .315, 0.), ('&', 1.262, .20, .30), (b_, .915, .315, .22)):
        P, w = letters(text, size, g, ext=.115, bev=.027)
        for o, x, adv in P:
            s0 = t0-.12+d0+n*.035; n += 1; st = Vector((R.uniform(-.25, .25), R.uniform(-.5, .4), .05)); en = Vector((x, .0, z)); mid = st.lerp(en, .5)+Vector((R.uniform(-.9, .9), R.uniform(-.7, .1), R.uniform(.1, .5))); r0 = Vector((R.uniform(-4, 4), R.uniform(-4, 4), R.uniform(-3, 3))); ph = R.uniform(0, 6)
            def f(t, s0=s0, st=st, en=en, mid=mid, r0=r0, ph=ph):
                u = eo(s0, s0+.80, t, 3); p = st*(1-u)**2+mid*2*u*(1-u)+en*u*u; k = (1-u)**1.4; fl_ = .010*math.sin(t*2.6+ph)*u; return dict(loc=p+Vector((0, 0, fl_)), rot=(pi/2+r0.x*k+.03*math.sin(t*2+ph), r0.y*k, r0.z*k+.09*math.sin(t*1.7+ph)), scale=max(.02, min(1, u*1.5)), hide=t < s0)
            fl.anim(o, f)
    sw = area((0, -2.3, 1.3), (0, 0, 1.25), .22, 0, (1, .84, .56), 3.4); e0 = 22.; X = lambda t: mix(-2.3, 2.3, ss(t0+.86, t0+1.72, t))
    fl.anim(sw, lambda t: dict(loc=(X(t), -2.3, 1.3)))
    for f in fl.F: t = f/FPS; sw.data.energy = e0*ss(t0+.84, t0+.98, t)*(1-ss(t0+1.60, t0+1.75, t)); sw.data.keyframe_insert('energy', frame=f)
    def swirl(i, R):
        a0, h0, r0, w, vz = R.uniform(0, tau), R.uniform(.1, 2.9), R.uniform(.95, 1.6), R.uniform(1.1, 1.9), R.uniform(-.1, .35); return (lambda t: Vector((r0*math.cos(a0+w*(t-t0)), .85+r0*.8*math.sin(a0+w*(t-t0)), h0+vz*(t-t0)+.06*math.sin(3*t+a0)))), -1, 99, R.uniform(.5, 1.)
    petals(fl, A, 60, swirl, .26, 3); flash_screen(fl, A, lambda t: 6*math.exp(-2.2*max(0, t-t0))+1.5)
    K = [(t0-.05, -.55, -2.30, .62, .0, .1, .98, 40), (t0+.28, -.42, -3.05, .90, .0, .1, 1.10, 42), (t0+1.0, -.17, -3.36, 1.12, .0, .1, 1.13, 43), (t0+2.0, .13, -3.14, 1.22, .0, .1, 1.14, 43), (t0+2.22, .15, -2.70, 1.22, .0, .1, 1.20, 44), (t0+2.45, .02, -.55, 1.19, .0, .6, 1.19, 40)]
    fl.cam(lambda t: (lambda k: (k[0:3], k[3:6], k[6], (0, .0, 1.15), 0))(path(K, t)), 1.7)
def film_plane(fl, w, h, first, col=None):
    """the film of the invitation, glowing inside the stone"""
    m = D.materials.new('inner'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); t = N.new('ShaderNodeTexImage'); im = D.images.load(AD+'/tex/film/000.png'); im.source = 'SEQUENCE'; t.image = im; t.image_user.frame_duration = 72; t.image_user.use_auto_refresh = True; t.image_user.frame_start = first; t.image_user.frame_offset = -1; t.extension = 'EXTEND'
    e = N.new('ShaderNodeEmission'); e.name = 'e'; e.inputs[1].default_value = 1.5; tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); mx.name = 'mx'; mx.inputs[0].default_value = .86; o = N.new('ShaderNodeOutputMaterial'); L.new(t.outputs[0], e.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'
    return ob('inner', me_from('inner', [(-w, 0, -h), (w, 0, -h), (w, 0, h), (-w, 0, h)], [(0, 1, 2, 3)], m, False, [(0, 0), (1, 0), (1, 1), (0, 1)]), col=col), m
def shot_D(fl, v):
    """the emerald ring, the film lives inside the stone"""
    A = build(); t0 = beat(2); A.phone.location = (0, 0, -9); r = ring(); r.scale = (1.15,)*3; p, m = film_plane(fl, .245, .345, 208); p.parent = r; p.location = (0, .012, 0); fl.phones = []
    fl.anim(r, lambda t: dict(loc=(0, 0, 1.15+.02*math.sin(2.2*t)), rot=(mix(.25, -.06, eo(t0, t0+1.3, t)), .0, mix(1.35, .30, eo(t0-.1, t0+1.25, t, 3))-.16*(t-t0))))
    fl.marks = {'ring': r}
    petals(fl, A, 44, lambda i, R: (drift(R, ((-1.7, 1.7), (-1.2, 2.4), (.6, 5.2)), (-.55, -.25)), -1, 99, R.uniform(.5, 1.)), .26, 12)
    K = [(t0-.05, .02, -1.02, 1.17, .0, .1, 1.15, 50), (t0+.35, .34, -2.35, 1.42, .0, .1, 1.30, 51), (t0+1.0, .26, -3.12, 1.50, .0, .1, 1.40, 52), (t0+1.90, .0, -2.98, 1.44, .0, .1, 1.40, 52), (t0+2.12, .0, -2.6, 1.34, .0, .1, 1.32, 52), (t0+2.42, .0, -.62, 1.15, .0, .1, 1.15, 50)]
    fl.cam(lambda t: (lambda k: (k[0:3], k[3:6], k[6], (0, -.05, 1.15), 0))(path(K, t)), lambda t: mix(4.5, 2.2, ss(t0, t0+.6, t))); return dict(bounces=10)
def flip_palace(W):
    """for the flight the palace turns to meet the road"""
    y0 = -.10; e = W['pal']; e.rotation_euler = (0, 0, pi); e.location = (0, y0, 0)
    for i, (o, x, y, s) in enumerate(W['grow']):
        if y < 2.0 and abs(x) < 5.0: o.location = (-x, y0-y*1.1, 0); o.rotation_euler[2] += pi
def shot_E(fl, v):
    """a flight along the golden road to the gate that opens"""
    A = build(light='dusk'); W = world_map(A.b, A.bloom); ph = A.phone; b = A.b; t0 = beat(3); T = 3.6; flip_palace(W); place_map(W, ph, 8.78*MK, pi); fl.phones = []; r = W['root']
    # an open field where the palace stood, light on the road runs ahead of the camera
    RL = road_line(420); w2 = lambda x, y, z: Vector((-x*MK, 8.78*MK-y*MK, .004+z*MK)); prog = lambda t: ei(0, 1, (t-t0+.15)/(T*.70), 1.0)
    fl.val(b['road'].node_tree.nodes['T'].outputs[0], lambda t: .16+1.0*eo(t0-.2, t0+T*.55, t, 1.7))
    fl.val(b['pane'].node_tree.nodes['glow'].inputs[1], lambda t: 5.4-1.6*ss(t0+1.6, t0+3.0, t))
    for o, s in zip(W['leaf'], (-1, 1)): fl.anim(o, lambda t, s=s: dict(rot=(0, 0, s*1.45*ss(t0+1.80, t0+2.95, t))))
    for o, x, y, q in W['grow']:                                    # nothing may stand on the road when the camera is this near; one cypress beside it covers it on the picture
        if y > 1.9 and float(rd(np.array([x]), np.array([y]))[0][0]) < .40+.17*q or (round(x, 2), round(y, 2)) == (-1.66, 9.2): o.hide_render = True; print('off the road', o.name, o.data.name if o.data else '', round(x, 2), round(y, 2), round(q, 2))
    sm = np.stack([np.convolve(np.pad(RL[:, i], 45, 'edge'), np.ones(91)/91, 'valid') for i in (0, 1)], 1); n = len(sm); rx = lambda u: (np.interp(u*(n-1), range(n), sm[:, 0]), np.interp(u*(n-1), range(n), sm[:, 1]))
    # the camera comes closer by the same share every second: an even, calm flight; it sways with the road and always sees the palace
    Y0, Y1, T1 = 19.6, 1.75, 3.62; kk = math.log((Y0+1.2)/(Y1+1.2))/T1; xr = lambda y: float(np.average(sm[:, 0], weights=np.exp(-((sm[:, 1]-y)/1.5)**2)+1e-9))
    H = [(.6, .80, .72, 32), (1.3, .74, .98, 31.5), (2.2, .70, 1.22, 31), (3.4, .84, 1.42, 30), (5.0, 1.22, 1.36, 29.5), (7.2, 1.95, 1.18, 29), (10., 3.05, 1.02, 28), (13.5, 4.45, .92, 27), (17.5, 6.0, .86, 26), (22., 7.6, .80, 25)]
    P = []
    for y in (22., 17.5, 13.5, 10., 7.2, 5.0, 3.4, 2.2, 1.3, .6):
        h, z, ln = next(q[1:] for q in H if q[0] == y); a = ss(2.6, 7.5, y); x = xr(y)*.60*a; P.append((t0+math.log((Y0+1.2)/(y+1.2))/kk, *w2(x, y, h), *w2(x*.30, -.6, z), ln))
    vx = lambda t: (path(P, t+.05)[0]-path(P, t-.05)[0])/.1
    fl.cam(lambda t: (lambda k: (k[0:3], k[3:6], k[6], (Vector(k[0:3]).lerp(Vector(k[3:6]), .8)), max(-.07, min(.07, -.16*vx(t)))))(path(P, t)), lambda t: mix(20, 13, ss(t0+1, t0+2.4, t)))
    for x, y, z, e, r_ in ((0, 1.9, .5, .045, .3), (0, .9, 1.6, .050, .5), (-3.2, 1.2, .9, .05, .3), (3.2, 1.2, .9, .05, .3)): q = D.lights.new('gl', 'POINT'); q.energy = e; q.color = (1, .60, .26); q.shadow_soft_size = r_*MK; link(D.objects.new('gl', q)).location = w2(x, y, z)
    petals(fl, A, 40, lambda i, R: (drift(R, ((-.4, .4), (-.7, .9), (.05, .75)), (-.07, -.03), .03), -1, 99, R.uniform(.5, 1.)), .030, 14); return dict(blur=.20)
def hoop(A, c=(0, .20, 1.10), rx=.71, rz=1.27):
    g = gold('hoop', .14); B = A.bloom; R = B.R; M = Mesh()
    for k, (dx, r) in enumerate(((0, .017), (.045, .009))): tube(M, [(c[0]+(rx+dx)*math.cos(a), c[1]+.03*k, c[2]+(rz+dx)*math.sin(a)) for a in np.linspace(0, tau, 121)], r, g, 10)
    M.ob('hoop')
    for a0, a1, n, sz in ((178, 292, 46, .34), (2, 50, 20, .25)):
        for i in range(n):
            u = (i+R.random()*.8)/n; a = math.radians(a0+(a1-a0)*u); t = math.sin(pi*u)**.6; b = R.uniform(0, tau); nn = (Vector((math.cos(a)*math.cos(b), -abs(math.sin(b))-.35, math.sin(a)*math.cos(b)))).normalized(); p = Vector((c[0]+rx*math.cos(a), c[1], c[2]+rz*math.sin(a)))+nn*.13*t*R.uniform(.3, 1.2)
            if R.random() < .74: B.put(p, nn, sz*(.45+.65*t)*R.uniform(.7, 1.2))
            B.leafs(p, nn, sz*(.5+.5*t), 4)
def shot_F(fl, v):
    """the phone stands in a wreath and turns; every turn is another page"""
    A = build(); t0 = beat(4.5); ph = A.phone; hoop(A); turn = lambda t: sum(ss(a, a+.52, t) for a in (t0+.98, t0+2.18))
    fl.anim(ph, lambda t: dict(loc=(0, 0, 1.13+.012*math.sin(2.4*t)), rot=(pi/2+.02*math.sin(1.7*t), 0, -tau*turn(t)+mix(-1.9, .0, eo(t0-.1, t0+.6, t, 3))+.10*math.sin((t-t0)*1.75-1.2)))); fl.phones = [ph]
    flash_screen(fl, A, lambda t: 2.)
    petals(fl, A, 52, lambda i, R: (drift(R, ((-1.6, 1.6), (-1.4, 2.2), (.2, 5.4)), (-.50, -.22)), -1, 99, R.uniform(.5, 1.)), .26, 15)
    K = [(t0-.05, .0, -1.55, 1.13, 0, .1, 1.13, 44), (t0+.40, .10, -2.55, 1.32, 0, .1, 1.30, 46), (t0+1.6, -.26, -2.68, 1.36, 0, .1, 1.30, 47), (t0+2.9, .26, -2.62, 1.30, 0, .1, 1.30, 47), (t0+3.40, .18, -2.5, 1.27, 0, .1, 1.27, 47), (t0+3.64, .05, -1.8, 1.05, 0, .1, 1.05, 46)]
    fl.cam(lambda t: (lambda k: (k[0:3], k[3:6], k[6], (0, -.02, 1.13), 0))(path(K, t)), 2.0)
def sprite(path, cols, rows, i, aspect, w, name='spr', emit=1.0):
    m = D.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); t = N.new('ShaderNodeTexImage'); t.image = img(path); t.extension = 'CLIP'; e = N.new('ShaderNodeEmission'); e.inputs[1].default_value = emit; tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); o = N.new('ShaderNodeOutputMaterial')
    g = N.new('ShaderNodeMix'); g.data_type = 'RGBA'; g.blend_type = 'MULTIPLY'; g.inputs[0].default_value = 1; g.inputs[7].default_value = (1., .90, .73, 1); L.new(t.outputs[0], g.inputs[6]); L.new(g.outputs[2], e.inputs[0]); L.new(t.outputs[1], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'; c, r = i % cols, i//cols; u0, v0 = c/cols, 1-(r+1)/rows; h = w*aspect
    return me_from(name, [(-w/2, 0, -h/2), (w/2, 0, -h/2), (w/2, 0, h/2), (-w/2, 0, h/2)], [(0, 1, 2, 3)], m, False, [(u0, v0), (u0+1/cols, v0), (u0+1/cols, v0+1/rows), (u0, v0+1/rows)])
def dove(fl, fn, w=1., phase=0, t_on=0):
    """fn(t) -> pos, scale, roll, mirrored"""
    me = fl.b.setdefault('dove', [sprite(G+'dove.webp', 3, 2, i, 1., 1., 'dove', 1.05) for i in range(6)])
    for i, q in enumerate(me):
        o = ob('dv', q)
        def f(t, i=i): p, s, ro, mi = fn(t); return dict(loc=p, rot=(0, ro, 0), scale=(s*w*(-1 if mi else 1), s*w, s*w), hide=t < t_on or (int(round(t*FPS))+phase) % 6 != i)
        fl.anim(o, f)
def envelope3(fl):
    """little emerald envelope of the invitation with its cameo"""
    e = link(D.objects.new('env', None)); w, h = .62, .465; q = pbr('envm', (.02, .1, .06), .42, spec=.5, coat=.15); t = tex(q, G+'envelope.webp'); N, L, b = nd(q); L.new(t.outputs[0], b.inputs['Base Color']); bw = N.new('ShaderNodeBump'); bw.inputs['Strength'].default_value = .35; L.new(t.outputs[0], bw.inputs['Height']); L.new(bw.outputs[0], b.inputs['Normal'])
    V = [(-w/2, y, z) for y in (-.012, .012) for z in (-h/2, h/2)]+[(w/2, y, z) for y in (-.012, .012) for z in (-h/2, h/2)]; F = [(0, 4, 5, 1), (6, 2, 3, 7), (0, 2, 6, 4), (1, 5, 7, 3), (0, 1, 3, 2), (4, 6, 7, 5)]; m = D.meshes.new('envb'); m.from_pydata(V, [], F); m.materials.append(q); l = m.uv_layers.new(name='uv'); cx, cy, ex, ey = .5, 1-958/1752, .425, .4115
    for p in m.polygons:
        for li in p.loop_indices: x, y, z = V[m.loops[li].vertex_index]; l.data[li].uv = (cx+x/w*2*ex, cy+z/h*2*ey)
    ob('envb', m, parent=e); c = cameo(.24, step=3); c.parent = e; c.rotation_euler = (pi/2, 0, 0); c.location = (0, -.016, -.03); return e
def shot_G(fl, v):
    """one touch: the answer flies off as an envelope, the envelope becomes doves"""
    A = build(); fl.b = A.b; t0 = beat(6); ph = A.phone; tt = t0+.80; th = tt+.50; te = t0+BAR
    fl.anim(ph, lambda t: dict(loc=(0, .0, .90+.01*math.sin(2.4*t)), rot=(1.30-.10*math.exp(-((t-tt)/.07)**2), 0, mix(.55, .05, eo(t0-.1, t0+.5, t))-.10*ss(th, te, t)))); fl.phones = [ph]
    e = envelope3(fl)
    def ef(t):
        u = clamp((t-tt)/(th-tt)); p = Vector((0, -.20, .52)).lerp(Vector((0, -.70, 1.50)), eo(0, 1, u, 2.2)); return dict(loc=p, rot=(-.45*(1-u)+.10, 0, 5.6*(1-eo(0, 1, u, 2.4))), scale=max(.01, back(0, .55, u, 1.6)*.92)*(1-ei(th-.05, th+.07, t, 1)))
    fl.anim(e, ef)
    for o in e.children: fl.anim(o, lambda t: dict(hide=t < tt or t > th+.08))
    def d1(t):
        x = clamp((t-th)/(te-th)); k = path([(0, 0, -.70, 1.50, .02), (.16, .10, -.80, 1.58, .62), (.55, .24, -1.10, 1.60, .74), (.80, .22, -1.62, 1.50, .80), (1.0, .02, -2.32, 1.38, .92)], x); return Vector(k[0:3])+Vector((0, 0, .025*math.sin(26*x))), k[3], .10-.16*x, False
    def d2(t):
        x = clamp((t-th)/(te-th)); k = path([(0, 0, -.70, 1.50, .02), (.16, -.16, -.66, 1.60, .46), (.6, -.42, -.10, 1.98, .50), (1.0, -.86, .60, 2.50, .52)], x); return Vector(k[0:3])+Vector((0, 0, .02*math.sin(24*x+1))), k[3], .12, True
    dove(fl, d1, 1., 0, th-.03); dove(fl, d2, 1., 3, th-.03)
    petals(fl, A, 54, lambda i, R: (burst((0, -.66, 1.44), R, th+R.uniform(-.05, .08), 1.7, 1.5, 1.2), th-.06, 99, R.uniform(.4, .85)), .17, 21)
    petals(fl, A, 26, lambda i, R: (drift(R, ((-1.6, 1.6), (-1., 2.2), (.2, 5.)), (-.50, -.22)), -1, 99, R.uniform(.5, 1.)), .20, 22)
    flash_screen(fl, A, lambda t: 2.+10*math.exp(-((t-tt)/.09)**2))
    K = [(t0-.05, .0, -1.15, 1.10, 0, .0, .90, 45), (t0+.35, .14, -2.15, 1.36, 0, .0, .98, 45), (t0+.75, .08, -2.34, 1.40, 0, .0, 1.05, 45), (t0+1.5, -.06, -2.62, 1.40, 0, .0, 1.20, 45), (t0+2.45, -.10, -2.62, 1.40, 0, .0, 1.24, 45)]
    fl.cam(lambda t: (lambda k: (k[0:3], k[3:6], k[6], Vector((0, -.05, .9)).lerp(Vector((0, -.75, 1.48)), ss(tt, th, t)), 0))(path(K, t)), 2.4)
def shot_H(fl, v):
    """one phone becomes six, each speaks its own language"""
    A = build(); t0 = beat(7); te = t0+BAR; A.phone.location = (0, 0, -9); P = [phone(f'ph{i}') for i in range(6)]; sc = .56
    for i, p in enumerate(P):
        c, r = i % 3, i//3; en = Vector(((c-1)*.585, .0 if c == 1 else -.13, 1.640 if r == 0 else .585)); a = t0+.10+abs(c-1)*.05+r*.05; ro = -(c-1)*.20; ph_ = i*1.3
        def f(t, i=i, en=en, a=a, ro=ro, ph_=ph_):
            k = back(a, a+.62, t, 1.25); q = eo(a, a+.70, t, 2.4); st = Vector((0, .02*i-.30, 1.08)); w = ei(te-.30, te+.02, t, 2.2); pos = st.lerp(en, k)+Vector((0, 0, .016*math.sin(2.4*t+ph_)*q)); pos = pos.lerp(Vector((0, .02*i, .9)), w)
            return dict(loc=pos, rot=(pi/2-.03+.03*math.sin(1.9*t+ph_), 0, ro*q*(1-w)+tau*(1-q)*(1 if i % 2 else -1)*.5*0+.07*math.sin(1.6*t+ph_)*q), scale=mix(.92, sc, q))
        fl.anim(p, f)
    fl.phones = P
    petals(fl, A, 60, lambda i, R: ((lambda a0, h0, r0, w, vz: (lambda t: Vector((r0*math.cos(a0-w*(t-t0)), .35+r0*math.sin(a0-w*(t-t0)), h0+vz*(t-t0)))))(R.uniform(0, tau), R.uniform(.1, 2.9), R.uniform(1.0, 1.6), R.uniform(1.2, 2.2), R.uniform(-.1, .4)), -1, 99, R.uniform(.5, 1.)), .19, 31)
    K = [(t0-.05, .0, -1.75, 1.12, 0, .3, 1.08, 44), (t0+.55, .16, -3.30, 1.30, 0, .3, 1.22, 44), (t0+1.95, -.20, -3.42, 1.22, 0, .3, 1.22, 44), (t0+2.2, -.12, -3.0, 1.15, 0, .3, 1.12, 44), (t0+2.45, .0, -1.7, 1.0, 0, .3, .85, 42)]
    fl.cam(lambda t: (lambda k: (k[0:3], k[3:6], k[6], (0, -.08, 1.1), 0))(path(K, t)), 2.8)
def lantern_me(b):
    M = Mesh(); m = D.materials.new('lant'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sp.inputs[0]); rp = N.new('ShaderNodeValToRGB'); L.new(sp.outputs[2], rp.inputs[0]); rp.color_ramp.elements[0].position = .0; rp.color_ramp.elements[0].color = (1, .62, .22, 1); rp.color_ramp.elements[1].position = .85; rp.color_ramp.elements[1].color = (1, .26, .05, 1)
    e = N.new('ShaderNodeEmission'); e.inputs[1].default_value = 3.4; L.new(rp.outputs[0], e.inputs[0]); o = N.new('ShaderNodeOutputMaterial'); L.new(e.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'; M.lathe([(.26, 0), (.31, .25), (.35, .55), (.33, .78), (.22, .92), (.0, .96)], 0, 0, 14, m); M.lathe([(.275, -.02), (.275, .02), (.255, .02)], 0, 0, 14, b['pg']); return M.me('lantern')
def shot_I(fl, v):
    """evening: the whole wedding on the phone, lanterns go up; the last petals close the circle"""
    A = build(light='dusk'); W = world_map(A.b, A.bloom); ph = A.phone; b = A.b; t0 = beat(8); te = 759/FPS; place_map(W, ph); fl.phones = []; fl.anim(ph, lambda t: dict(loc=(0, 0, 0), rot=(0, 0, -.08))); grow(fl, W, b, t0-.24, (.05, 1.3))
    fl.val(b['pane'].node_tree.nodes['glow'].inputs[1], lambda t: 7.); lm = lantern_me(b); R = random.Random(9)
    for x, y, z, e, r_ in ((0, -.9, .6, .16, .4), (0, .6, 3.2, .12, .5), (-3.6, -.6, .8, .09, .4), (3.6, -.6, .8, .09, .4), (0, 7, 2.2, .20, .8), (0, 13, 2.6, .20, .8)):
        q = D.lights.new('gl', 'POINT'); q.color = (1, .58, .24); q.shadow_soft_size = r_*MK; o = link(D.objects.new('gl', q)); o.parent = W['root']; o.location = (x, y, z); o.scale = (1/MK,)*3
        for f in fl.F: q.energy = e*ss(t0+.1, t0+.7, f/FPS); q.keyframe_insert('energy', frame=f)
    for i in range(34):
        x0, y0 = R.uniform(-.42, .42), R.uniform(-.35, .95); s0 = t0+.05+1.9*R.random()**1.2; vz, dx, dy, s = R.uniform(.24, .44), R.uniform(-.13, .13), R.uniform(-.08, .16), R.uniform(.075, .135); ph_ = R.uniform(0, 6); o = ob('ln', lm)
        fl.anim(o, lambda t, x0=x0, y0=y0, s0=s0, vz=vz, dx=dx, dy=dy, s=s, ph_=ph_: (lambda x: dict(loc=(x0+dx*x+.03*math.sin(1.4*x+ph_), y0+dy*x, .10+vz*x), rot=(.08*math.sin(1.9*x+ph_), .08*math.cos(1.6*x+ph_), x*.6), scale=s*ss(0, .35, x)+.0005, hide=t < s0))(max(0, t-s0)))
    petals(fl, A, 34, lambda i, R: (drift(R, ((-1.6, 1.6), (-1.0, 2.4), (10.2, 14.6)), (-.50, -.36)), -1, 99, R.uniform(.5, 1.)), .19, 41)
    def close(i, R):
        s = Vector((R.uniform(-1.4, 1.4), R.uniform(-.8, .6), R.uniform(-1.2, .2))); c = Vector((.0+R.uniform(-.40, .40), -2.05+R.uniform(-.20, .25), 1.22+R.uniform(-.60, .60))); s0 = te-.60+R.uniform(0, .16); return (lambda t: s.lerp(c, ei(0, 1, (t-s0)/(te-s0), 1.5))), s0, 99, R.uniform(.7, 1.15)
    petals(fl, A, 90, close, .27, 43); flash_screen(fl, A, lambda t: 4*math.exp(-2*max(0, t-t0)))
    K = [(t0-.05, .02, -1.25, .42, 0, .10, .14, 42), (t0+.55, .24, -1.98, .86, .0, .22, .44, 40), (t0+1.6, .20, -2.16, 1.10, .0, .32, .60, 39), (t0+3.4, -.10, -2.34, 1.24, 0, .40, .66, 39), (t0+3.95, -.12, -2.36, 1.26, 0, .40, .66, 39)]
    fl.cam(lambda t: (lambda k: (k[0:3], k[3:6], k[6], (0, -.42, .10), 0))(path(K, t)), 2.8)

if __name__ == '__main__':
    a = sys.argv; sh, w, h, spp, f0, f1, step, out = a[1], int(a[2]), int(a[3]), int(a[4]), a[5], int(a[6]), int(a[7]), a[8]; v = a[9] if len(a) > 9 else ''; L = [int(x) for x in f0.split(',') if x] if ',' in f0 else None; f0 = L[0] if L else int(f0)
    s0, s1 = SHOTS[sh]; f0, f1 = (f0, f1) if L else (max(f0, s0), min(f1, s1)); os.makedirs(out, exist_ok=True); T0 = time.time(); reset(); fl = Film(f0, f1, step, L); ex = globals()['shot_'+sh](fl, v) or {}; print('BUILD', sh, round(time.time()-T0, 1), len(D.objects), flush=True)
    s = bpy.context.scene; meta = {}
    if spp: setup(w, h, spp, ex.get('blur', .45), ex.get('bounces', 5))
    for f in fl.L:
        p = f'{out}/{f:04d}{v}.exr'
        s.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); c = fl.camo.evaluated_get(dg)
        meta[f] = dict(cam=[list(r) for r in c.matrix_world], lens=c.data.lens, focus=c.data.dof.focus_distance, fstop=c.data.dof.aperture_fstop, phones=[[list(r) for r in q.evaluated_get(dg).matrix_world] for q in fl.phones])
        if not spp or os.path.exists(p): continue
        for e in fl.each: e(f/FPS)
        t = time.time(); s.render.filepath = p[:-4]+'.part'; s.render.use_file_extension = False; bpy.ops.render.render(write_still=True); os.replace(s.render.filepath, p); print('F', f, round(time.time()-t, 1), flush=True)
    if not spp: json.dump(meta, open(f'{out}/meta_{sh}{v}.json', 'w'))
    print('DONE', sh, round(time.time()-T0, 1), flush=True)
