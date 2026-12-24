"""Hero props: the cameo seal, gold letters, the emerald ring."""
from stage import *
import cv2
from fontTools.ttLib import TTFont

def relief(name, hmap, amap, size, depth, mats, step=2, mask=None, back=True, thr=128, thick=.03):
    """a picture turned into real relief: height map, alpha for the outline; mats=[front,(second by mask)]; front looks to +Z, middle at 0"""
    H = cv2.imread(hmap, -1).astype(np.float32); H = H/(65535 if H.max() > 255 else 255); H = H if H.ndim == 2 else H[..., 0]; A = cv2.imread(amap, 0); h, w = H.shape
    H, A = H[::step, ::step], A[::step, ::step]; n, m = H.shape; sx = size/h*step; X, Y = np.meshgrid((np.arange(m)-(m-1)/2)*sx, -(np.arange(n)-(n-1)/2)*sx)
    keep = A >= thr; edge = cv2.distanceTransform(keep.astype(np.uint8), cv2.DIST_L2, 3); Z = H*depth*np.clip(edge/2.5, 0, 1)**.5
    a = np.arange(n*m).reshape(n, m); q = np.stack([a[1:, :-1], a[1:, 1:], a[:-1, 1:], a[:-1, :-1]], -1).reshape(-1, 4); ok = keep.ravel()[q].all(1); q = q[ok]
    U = np.stack([(np.arange(m)[None]+.5).repeat(n, 0)/m, 1-(np.arange(n)[:, None]+.5).repeat(m, 1)/n], -1).reshape(-1, 2)
    V = np.stack([X, Y, Z], -1).reshape(-1, 3); parts = [(V, q)]
    if back: Vb = V.copy(); Vb[:, 2] = -Z.ravel()*.8-thick*.0; parts.append((Vb, q[:, ::-1]))
    VV = np.concatenate([p[0] for p in parts]).astype(np.float32); FF = np.concatenate([p[1]+i*len(V) for i, p in enumerate(parts)]); UU = np.concatenate([U]*len(parts))
    me = D.meshes.new(name); me.vertices.add(len(VV)); me.vertices.foreach_set("co", VV.ravel()); me.loops.add(FF.size); me.loops.foreach_set("vertex_index", FF.ravel().astype(np.int32)); me.polygons.add(len(FF)); me.polygons.foreach_set("loop_start", np.arange(0, FF.size, 4, dtype=np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(FF), bool))
    me.update(calc_edges=True); l = me.uv_layers.new(name="uv"); l.data.foreach_set("uv", UU[FF.ravel()].astype(np.float32).ravel())
    for x in mats: me.materials.append(x)
    return me

def cameo_mat():
    m = pbr('cameo', GOLD, .2, 1.); N, L, b = nd(m); t = tex(m, T+'cameo_m.png', 'Non-Color'); c = tex(m, T+'cameo_c.png')
    g = N.new("ShaderNodeMix"); g.data_type = 'RGBA'; g.blend_type = 'MULTIPLY'; g.inputs[0].default_value = .55; g.inputs[6].default_value = (1., .70, .33, 1); hs = N.new("ShaderNodeBrightContrast"); hs.inputs[1].default_value = .35; L.new(c.outputs[0], hs.inputs[0]); L.new(hs.outputs[0], g.inputs[7])
    iv = N.new("ShaderNodeMix"); iv.data_type = 'RGBA'; iv.inputs[0].default_value = .45; iv.inputs[6].default_value = (.93, .87, .74, 1); L.new(c.outputs[0], iv.inputs[7])
    mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'; L.new(t.outputs[0], mx.inputs[0]); L.new(g.outputs[2], mx.inputs[6]); L.new(iv.outputs[2], mx.inputs[7]); L.new(mx.outputs[2], b.inputs["Base Color"])
    iv2 = N.new("ShaderNodeMath"); iv2.operation = 'SUBTRACT'; iv2.inputs[0].default_value = 1; L.new(t.outputs[0], iv2.inputs[1]); L.new(iv2.outputs[0], b.inputs["Metallic"])
    r = N.new("ShaderNodeMapRange"); r.inputs[3].default_value = .19; r.inputs[4].default_value = .34; L.new(t.outputs[0], r.inputs[0]); L.new(r.outputs[0], b.inputs["Roughness"]); return m
def cameo(size=1., col=None, step=2):
    return ob('cameo', relief('cameo', T+'cameo_h.png', T+'cameo_a.png', size, .085*size, [cameo_mat()], step), col=col)

# ---------------------------------------------------------------- gold letters
FB = T+'f/CormorantGaramond_700Bold.ttf'
def glyph(ch, font, k, shrink=.0015, soft=.0030, px=1400):
    """outline of a letter from its picture: corners a little rounded, no spikes where strokes meet; closed loops of points, em units * k"""
    import cv2; from PIL import Image, ImageDraw, ImageFont
    im = Image.new('L', (px*2, px*2), 0); y0 = int(px*1.35); ImageDraw.Draw(im).text((px//2, y0), ch, font=ImageFont.truetype(font, px), fill=255, anchor='ls'); a = np.array(im)
    b = (a > 127).astype(np.uint8); sd = cv2.distanceTransform(b, cv2.DIST_L2, 5)-cv2.distanceTransform(1-b, cv2.DIST_L2, 5); sd = cv2.GaussianBlur(sd.astype(np.float32), (0, 0), soft*px); m = (sd > shrink*px).astype(np.uint8)
    C, _ = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); out = []
    for c in C:
        c = c[:, 0].astype(float); n = len(c)
        if n < 60: continue
        w = np.exp(-(np.arange(-12, 13)/5.)**2); w /= w.sum(); c = np.stack([np.convolve(np.concatenate([c[-12:, q], c[:, q], c[:12, q]]), w, 'valid') for q in (0, 1)], 1); d = np.r_[0, np.cumsum(np.hypot(*np.diff(np.vstack([c, c[:1]]), axis=0).T))]; N = max(24, int(d[-1]/(px*.0065))); u = np.linspace(0, d[-1], N, endpoint=False); cc = np.vstack([c, c[:1]]); out.append(np.stack([(np.interp(u, d, cc[:, 0])-px//2)/px*k, (y0-np.interp(u, d, cc[:, 1]))/px*k], 1))
    return out
def letters(text, size=.5, mat=None, col=None, font=FB, ext=.075, bev=.020, track=0.):
    """every letter an object of its own; returns [(object, x)] centred on 0, standing in XZ, face to -Y"""
    f = TTFont(font); up = f['head'].unitsPerEm; cm, hm = f.getBestCmap(), f['hmtx']; x = 0; out = []; k = size/.7; G = {}
    for ch in text:
        adv = hm[cm[ord(ch)]][0]/up*k*1.0+track
        if ch != ' ':
            if ch not in G:
                c = D.curves.new('ltr', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = ext*size; c.bevel_depth = bev*size; c.bevel_resolution = 4; c.materials.append(mat); G[ch] = c
                for P in glyph(ch, font, k):
                    sp = c.splines.new('POLY'); sp.points.add(len(P)-1); sp.points.foreach_set('co', np.c_[P, np.zeros(len(P)), np.ones(len(P))].astype(np.float32).ravel()); sp.use_cyclic_u = True; sp.use_smooth = True
            o = link(D.objects.new('ltr', G[ch]), col); o.rotation_euler = (pi/2, 0, 0); out.append((o, x, adv))
        x += adv
    return [(o, a-x/2, adv) for o, a, adv in out], x

# ---------------------------------------------------------------- the ring
def gem_outline(a, b, c): return [(a, b-c), (a-c, b), (-a+c, b), (-a, b-c), (-a, -b+c), (-a+c, -b), (a-c, -b), (a, -b+c)]
def emerald(a=.36, b=.50, mat=None):
    """step cut: table, three crown steps, girdle, four pavilion steps"""
    steps = [(.60, .115), (.72, .100), (.86, .062), (1.0, .012), (1.0, -.012), (.84, -.115), (.62, -.205), (.36, -.275), (.10, -.315)]; R = []
    for k, z in steps:
        ax, bx = a*k, b*k if k > .3 else b*(k+.18); R.append([(x, y, z) for x, y in gem_outline(ax, max(bx, .05), .27*a*k)])
    V, F = loft(R); n = 8; F = [tuple(reversed(f)) for f in F]; F = [tuple(range(n))]+F+[tuple(reversed(range(len(V)-n, len(V))))]
    return me_from('emerald', V, F, mat, False, None, [1]+[0]*(len(F)-1) if isinstance(mat, (list, tuple)) else None)
def brilliant(name, r, mat):
    R = [[(r*k*math.cos(tau*(i+o)/12), r*k*math.sin(tau*(i+o)/12), z*r) for i in range(12)] for k, z, o in ((.56, .32, 0), (.82, .20, .5), (1., .03, 0), (1., -.03, 0), (.52, -.44, .5), (.02, -.86, 0))]
    V, F = [], []; n = 12
    for q in R: V += q
    for j, o in zip(range(5), (1, 0, 0, 1, 0)):
        for i in range(n):
            a, b, c, d = j*n+i, j*n+(i+1) % n, (j+1)*n+i, (j+1)*n+(i+1) % n
            F += [(b, a, c), (b, c, d)] if o else [(a, c, d), (a, d, b)]
    return me_from(name, V, [tuple(range(n))]+F, mat, False)
def glass(name, c, ior):
    m = pbr(name, c, 0., trans=1., ior=ior); return m
def ring(col=None):
    """stone in the XZ plane, table to -Y; the band goes down and back; root empty at the stone"""
    root = link(D.objects.new('ring', None), col); g = gold('rgold', .10, (1., .70, .36)); em = glass('gem', (.03, .62, .30), 1.58); di = glass('dia', (.985, .99, 1.), 2.3)
    st = ob('stone', emerald(.36, .50, [em, glass('table', (.94, 1., .97), 1.58)]), (0, 0, 0), (pi/2, 0, 0), col, parent=root); br = brilliant('br', .047, di); br2 = brilliant('br2', .034, di)
    def track(a, b, c, n):
        P = gem_outline(a, b, c); P.append(P[0]); S_ = [math.dist(p, q) for p, q in zip(P, P[1:])]; T_ = sum(S_); out = []
        for i in range(n):
            d = T_*i/n; j = 0
            while d > S_[j]: d -= S_[j]; j += 1
            k = d/S_[j]; out.append((P[j][0]*(1-k)+P[j+1][0]*k, P[j][1]*(1-k)+P[j+1][1]*k))
        return out
    for x, z in track(.445, .585, .15, 38): ob('d', br, (x, .0, z), (pi/2, 0, random.Random(x*z).uniform(0, 1)), col, parent=root)
    # rails that hold the halo, bezel around the stone
    def rail(a, b, c, r, y): 
        cu = D.curves.new('rail', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 3; s = cu.splines.new('POLY'); P = gem_outline(a, b, c); s.points.add(7)
        for q, p in zip(s.points, P): q.co = (p[0], y, p[1], 1)
        s.use_cyclic_u = True; cu.materials.append(g); o = link(D.objects.new('rail', cu), col); o.parent = root
    rail(.372, .512, .105, .017, -.004); rail(.505, .645, .175, .020, .022); rail(.445, .585, .15, .034, .062)
    for x, z in track(.445, .585, .15, 38): ob('pr', bead(g), (x*1.0+.0, -.012, z), col=col, parent=root, scale=.010)
    # band
    Rb, cy = .66, .74; V = []; n = 96; q = 14
    for i in range(n+1):
        a = pi*.5+tau*i/n; wd = .095+.10*max(0, math.cos(a-pi*1.5))**6*0+.05*max(0, -math.sin(a))**4; ring_ = []
        for j in range(q):
            b = tau*j/q; r = Rb+.040*math.cos(b); V.append((wd*math.sin(b), cy+r*math.sin(a), r*math.cos(a)*1.0))
    F = [(i*q+j, i*q+(j+1) % q, (i+1)*q+(j+1) % q, (i+1)*q+j) for i in range(n) for j in range(q)]; bd = ob('band', me_from('band', V, F, g), (0, 0, 0), (0, 0, 0), col, parent=root)
    for sg in (1, -1):
        for i in range(9):
            a = -pi/2+sg*(.52+i*.115); r = Rb+.040; ob('d2', br2, (0, cy+r*math.sin(a), r*math.cos(a)*1.), (0, 0, 0), col, parent=root).rotation_euler = Vector((0, math.sin(a), math.cos(a))).to_track_quat('Z', 'X').to_euler()
    return root
_bd = {}
def bead(m):
    if m.name not in _bd:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=1); o = bpy.context.active_object; me = o.data; D.objects.remove(o); me.materials.append(m); me.polygons.foreach_set("use_smooth", [True]*len(me.polygons)); _bd[m.name] = me
    return _bd[m.name]
