"""Kit for the S3 ad: phone, silk, roses, petals, gold, light. Blender 5.3 as a module, Cycles on the CPU."""
import os as _os; AD = _os.environ.get('AD') or _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import bpy, math, random, os, sys
import numpy as np
from mathutils import Matrix, Vector, Euler, Quaternion
D = bpy.data; pi, tau = math.pi, math.tau
T = AD + '/tex/'; G = T + 'g/'

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene

def link(o, col=None):
    (col or bpy.context.scene.collection).objects.link(o); return o

def me_from(name, V, F, mats=None, smooth=True, uv=None, mi=None):
    m = D.meshes.new(name); m.from_pydata([tuple(v) for v in V], [], [tuple(f) for f in F])
    for x in (mats if isinstance(mats, (list, tuple)) else [mats]):
        if x: m.materials.append(x)
    if smooth: m.polygons.foreach_set("use_smooth", [True] * len(m.polygons))
    if mi is not None: m.polygons.foreach_set("material_index", mi)
    if uv is not None:
        l = m.uv_layers.new(name="uv"); li = np.empty(len(m.loops), np.int32); m.loops.foreach_get("vertex_index", li)
        l.data.foreach_set("uv", np.asarray(uv, np.float32)[li].ravel())
    m.update(); return m

def ob(name, me, loc=(0, 0, 0), rot=(0, 0, 0), col=None, scale=1, parent=None):
    o = D.objects.new(name, me); o.location = loc; o.rotation_euler = rot
    o.scale = (scale,) * 3 if not isinstance(scale, (tuple, list)) else scale
    if parent: o.parent = parent
    return link(o, col)

def grid(name, X, Y, Z, mat, uv=True, col=None):
    """height field: X, Y, Z arrays (n,m)"""
    n, m = X.shape
    me = D.meshes.new(name); V = np.stack([X, Y, Z], -1).reshape(-1, 3).astype(np.float32)
    a = np.arange(n * m).reshape(n, m); q = np.stack([a[:-1, :-1], a[:-1, 1:], a[1:, 1:], a[1:, :-1]], -1).reshape(-1, 4)
    me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel())
    me.loops.add(q.size); me.loops.foreach_set("vertex_index", q.ravel().astype(np.int32))
    me.polygons.add(len(q)); me.polygons.foreach_set("loop_start", np.arange(0, q.size, 4, dtype=np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(len(q), bool)); me.update(calc_edges=True)
    if uv:
        u = np.stack(np.meshgrid(np.linspace(0, 1, m), np.linspace(0, 1, n)), -1).reshape(-1, 2)
        l = me.uv_layers.new(name="uv"); l.data.foreach_set("uv", u[q.ravel()].astype(np.float32).ravel())
    if mat: me.materials.append(mat)
    return link(D.objects.new(name, me), col)

# ---------------------------------------------------------------- materials
def pbr(name, color=(.8, .8, .8), rough=.5, metal=0., **k):
    m = D.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]; I = b.inputs
    I["Base Color"].default_value = (*color, 1); I["Roughness"].default_value = rough; I["Metallic"].default_value = metal
    for a, v in k.items():
        n = {"spec": "Specular IOR Level", "coat": "Coat Weight", "coatr": "Coat Roughness", "sheen": "Sheen Weight", "sheenr": "Sheen Roughness",
             "sss": "Subsurface Weight", "trans": "Transmission Weight", "ior": "IOR", "emit": "Emission Strength", "alpha": "Alpha", "aniso": "Anisotropic"}[a]
        I[n].default_value = v
    return m
def nd(m): t = m.node_tree; return t.nodes, t.links, t.nodes["Principled BSDF"]
def img(path, cs='sRGB'):
    i = D.images.load(path, check_existing=True); i.colorspace_settings.name = cs; return i
def tex(m, path, cs='sRGB', ext='EXTEND', interp='Cubic'):
    N, L, b = nd(m); t = N.new("ShaderNodeTexImage"); t.image = img(path, cs); t.extension = ext; t.interpolation = interp; return t

GOLD = (1.0, .66, .30)
def gold(name="gold", rough=.16, c=GOLD): return pbr(name, c, rough, 1.)

def silk_mat(name="silk", c=(.012, .115, .072), c2=(.05, .32, .21)):
    """satin: dark in the folds, bright where the folds turn to the light"""
    m = pbr(name, c, .34, 0., spec=.9, sheen=.35, sheenr=.35, aniso=.5)
    N, L, b = nd(m); b.inputs["Sheen Tint"].default_value = (*c2, 1); b.inputs["Specular Tint"].default_value = (.45, 1, .75, 1)
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .35
    mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (*c, 1); mx.inputs[7].default_value = (*c2, 1)
    L.new(lw.outputs["Facing"], mx.inputs[0]); L.new(mx.outputs[2], b.inputs["Base Color"])
    return m

# ---------------------------------------------------------------- phone
PW, PH, PT = .76, 1.62, .085      # width, height, thickness
SW, SH = PW - .046, PH - .046     # the lit screen
def rrect(w, h, r, n=14):
    P = []
    for cx, cy, a0 in ((w/2-r, h/2-r, 0), (-w/2+r, h/2-r, pi/2), (-w/2+r, -h/2+r, pi), (w/2-r, -h/2+r, 1.5*pi)):
        for i in range(n + 1):
            a = a0 + pi/2*i/n; P.append((cx + r*math.cos(a), cy + r*math.sin(a)))
    return P
def loft(rings):
    V, F = [], []; n = len(rings[0])
    for R in rings: V += R
    for j in range(len(rings)-1):
        for i in range(n):
            a, b = j*n+i, j*n+(i+1) % n; F.append((a, b, b+n, a+n))
    return V, F
def phone(name="phone", frame=None, back=None, screen=None, col=None):
    """lies in XY, the screen looks along +Z, the top of the phone along +Y; origin in the middle of the screen plane"""
    root = link(D.objects.new(name, None), col)
    fr = frame or gold("pframe", .22, (1., .74, .45)); bz = pbr("bezel", (.004, .004, .004), .06, spec=.5); bk = back or pbr("pback", (.01, .09, .055), .18, coat=1., coatr=.03)
    re = .026; R = .128; rings = []
    for i in range(0, 7):
        a = pi/2*i/6; ins = re*(1-math.sin(a)); z = -PT + re*(1-math.cos(a))
        rings.append([(x, y, z) for x, y in rrect(PW-2*ins, PH-2*ins, R-ins)])
    for i in range(0, 7):
        a = pi/2*i/6; ins = re*.55*(1-math.cos(a)); z = -re*.55 + re*.55*math.sin(a)
        rings.append([(x, y, z) for x, y in rrect(PW-2*ins, PH-2*ins, R-ins)])
    V, F = loft(rings); n = len(rings[0]); k = len(V)
    F2 = [tuple(range(k-n, k))]; F3 = [tuple(reversed(range(n)))]
    me = me_from(name+"b", V, F+F2+F3, [fr, bz, bk], mi=[0]*len(F)+[1]+[2]); me.set_sharp_from_angle(angle=.5); ob(name+"b", me, col=col, parent=root)
    P = rrect(SW, SH, R-.026, 18); uv = [(x/SW+.5, y/SH+.5) for x, y in P]
    sm = screen or screen_mat()
    ob(name+"s", me_from(name+"s", [(x, y, .0008) for x, y in P], [tuple(range(len(P)))], sm, False, uv), col=col, parent=root)
    P = rrect(.205, .058, .029, 12); ob(name+"i", me_from(name+"i", [(x, y+SH/2-.062, .0016) for x, y in P], [tuple(range(len(P)))], bz, False), col=col, parent=root)
    # buttons and the camera block on the back
    for y, h, sx in ((.36, .13, -1), (.18, .13, -1), (.27, .2, 1)):
        P = rrect(.012, h, .006, 4); V, F = loft([[(sx*PW/2+sx*d, y+q, -PT/2+p) for p, q in P] for d in (-.002, .006)]); nn = len(P)
        ob(name+"k", me_from(name+"k", V, F+[tuple(range(nn, 2*nn))], fr, False), col=col, parent=root)
    P = rrect(.34, .34, .09, 10); V, F = loft([[(x-.16, y+.6, -PT-z) for x, y in P] for z in (0, .02)]); nn = len(P)
    ob(name+"c", me_from(name+"c", V, F+[tuple(range(nn, 2*nn))], bk, False), col=col, parent=root)
    for x, y in ((-.24, .68), (-.24, .52), (-.08, .60)):
        rr = []
        for r, z in ((.066, .02), (.066, .036), (.056, .036), (.05, .03), (.0, .03)): rr.append([(x+r*math.cos(tau*i/28), y+r*math.sin(tau*i/28), -PT-z) for i in range(28)])
        V, F = loft(rr); ob(name+"l", me_from(name+"l", V, F, [fr, bz], mi=[0]*84+[1]*28), col=col, parent=root)
    return root
def screen_mat(name="screen", glow=None, strength=3.0):
    """camera rays see black glass with reflections (the picture is put in afterwards), every other ray sees its light"""
    m = pbr(name, (.002, .002, .002), .045, spec=.5); N, L, b = nd(m); out = N["Material Output"]
    lp = N.new("ShaderNodeLightPath"); em = N.new("ShaderNodeEmission"); em.name = "glow"; em.inputs[1].default_value = strength; em.inputs[0].default_value = (1, .86, .62, 1)
    if glow: t = N.new("ShaderNodeTexImage"); t.image = img(glow); t.name = "pic"; L.new(t.outputs[0], em.inputs[0])
    mx = N.new("ShaderNodeMixShader"); L.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); L.new(em.outputs[0], mx.inputs[1]); L.new(b.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    a = N.new("ShaderNodeOutputAOV"); a.aov_name = "scr"; a.inputs["Value"].default_value = 1
    return m

# ---------------------------------------------------------------- petals and roses
def petal_v(w, l, cup, curl, n=6, ruffle=0., seed=0):
    R = random.Random(seed); ph = R.uniform(0, 6); V, F, U = [], [], []
    for j in range(n+1):
        v = j/n; ww = w*(math.sin(pi*(.12+.72*v))**.8)
        for i in range(n+1):
            u = i/n*2-1; x = u*ww/2; e = v**3
            z = l*v-.10*l*u*u*v; y = -cup*w*(u*u)*.55+curl*l*e*(.6+.4*abs(u))+ruffle*l*e*math.sin(u*5+ph)
            V.append((x, y, z)); U.append((i/n, v))
    for j in range(n):
        for i in range(n): a = j*(n+1)+i; F.append((a, a+1, a+n+2, a+n+1))
    return V, F, U
def rose_me(name, mats, petals=34, n=7, open_=1., seed=0):
    R = random.Random(seed); V, F, M, U = [], [], [], []
    for i in range(petals):
        k = (i+1)/petals; ang = i*2.39996+R.uniform(-.15, .15); w = .22+.44*k; l = .36+.20*k
        lean = (.04+1.15*k**1.7)*open_+R.uniform(-.06, .06); base = .025+.10*k
        pv, pf, pu = petal_v(w, l, .6-.28*k, .04+.44*k*k, n, .035*k, seed*99+i)
        m = Matrix.Rotation(ang, 4, "Z") @ Matrix.Translation((0, base, .10*(1-k))) @ Matrix.Rotation(-lean, 4, "X"); o = len(V)
        V += [tuple(m @ Vector(p)) for p in pv]; F += [tuple(o+x for x in f) for f in pf]; U += pu; M += [min(len(mats)-1, int(k*len(mats)))]*len(pf)
    return me_from(name, V, F, mats, True, U, M)
def petal_mat(name, c, trans=.35):
    """thin living petal: light passes through"""
    m = pbr(name, c, .5, spec=.3); N, L, b = nd(m); out = N["Material Output"]
    tr = N.new("ShaderNodeBsdfTranslucent"); tr.inputs[0].default_value = (min(1, c[0]*1.05), c[1]*.96, c[2]*.80, 1); mx = N.new("ShaderNodeMixShader"); mx.inputs[0].default_value = trans
    L.new(b.outputs[0], mx.inputs[1]); L.new(tr.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    return m
def leaf_me(name, m):
    V, F, U = petal_v(.30, .8, .35, .22, 6); return me_from(name, V, F, m, True, U)

# ---------------------------------------------------------------- light, camera, render
def world(path=None, strength=1., rot=0., color=(1, 1, 1)):
    s = bpy.context.scene; w = D.worlds.new("w"); s.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; bg = N["Background"]; bg.inputs[1].default_value = strength
    if path:
        e = N.new("ShaderNodeTexEnvironment"); e.image = D.images.load(path); mp = N.new("ShaderNodeMapping"); tc = N.new("ShaderNodeTexCoord"); mp.inputs["Rotation"].default_value[2] = rot
        L.new(tc.outputs["Generated"], mp.inputs[0]); L.new(mp.outputs[0], e.inputs[0]); L.new(e.outputs[0], bg.inputs[0])
    else: bg.inputs[0].default_value = (*color, 1)
    return bg
def aim(o, p, t, roll=0.):
    o.location = p; q = (Vector(t)-Vector(p)).to_track_quat('-Z', 'Y'); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q @ Quaternion((0, 0, 1), roll)
def area(p, t, size, power, color=(1, 1, 1), size_y=None, spread=pi, vis=False):
    l = D.lights.new("a", "AREA"); l.energy, l.size, l.color, l.spread = power, size, color, spread
    if size_y: l.shape = "RECTANGLE"; l.size_y = size_y
    o = link(D.objects.new("a", l)); aim(o, p, t); o.visible_camera = vis; return o
def camera(p, t, lens=50, focus=None, fstop=2.8, roll=0.):
    c = D.cameras.new("cam"); o = link(D.objects.new("cam", c)); c.sensor_fit = 'HORIZONTAL'; c.sensor_width = 24; c.lens = lens; aim(o, p, t, roll); bpy.context.scene.camera = o
    c.clip_start = .01; c.clip_end = 200
    if focus is not None: c.dof.use_dof = True; c.dof.focus_distance = focus; c.dof.aperture_fstop = fstop; c.dof.aperture_blades = 0
    return o
def setup(w=1080, h=1920, spp=16, blur=0., bounces=5, clear=False):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = False
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'FAST'
    c.max_bounces = bounces; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.transmission_bounces = bounces; c.transparent_max_bounces = 12
    c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_indirect = 4; c.sample_clamp_direct = 20; c.blur_glossy = 1.; c.use_light_tree = True
    c.sampling_pattern = 'BLUE_NOISE' if 'BLUE_NOISE' in c.bl_rna.properties['sampling_pattern'].enum_items.keys() else c.sampling_pattern
    r = s.render; r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100; r.fps = 30; r.use_persistent_data = True; r.film_transparent = clear
    r.use_motion_blur = blur > 0; r.motion_blur_shutter = blur or .5
    s.view_settings.view_transform = 'Raw' if False else s.view_settings.view_transform
    v = s.view_layers[0]; a = v.aovs.add(); a.name = "scr"; a.type = 'VALUE'; a = v.aovs.add(); a.name = "gld"; a.type = 'VALUE'
    r.image_settings.media_type = 'MULTI_LAYER_IMAGE'; r.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; r.image_settings.color_depth = '16'; r.image_settings.exr_codec = 'DWAA'
    return s
