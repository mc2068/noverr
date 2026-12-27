"""Bonnet NOVERR à large revers et écusson imprimé.
blender -b --factory-startup --python collection.py -- [vues] [echantillons] [taille] [--save]"""
import bpy, math, os, sys
import numpy as np
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'captures'); os.makedirs(OUT, exist_ok=True)
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
VIEWS = (args[0] if args else 'face').split(','); SPP = int(args[1]) if len(args) > 1 else 48; SIZE = int(args[2]) if len(args) > 2 else 800
rng = np.random.default_rng(5)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; link = lambda o: (sc.collection.objects.link(o), o)[1]
sc.render.engine = 'CYCLES'; sc.cycles.use_denoising = True
try:
    pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
    for d in pr.devices: d.use = d.type == 'OPTIX'
    sc.cycles.device = 'GPU'
except Exception as e: print('CPU', e)
def srgb(h): h = h.lstrip('#'); return [(lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)]

# ================================================================ écussons : dessins originaux en formes simples
AW, AH = 2.4, 1.0
FONTS = 'C:/Windows/Fonts/'
def font(*names):
    for n in names:
        if os.path.exists(FONTS + n): return bpy.data.fonts.load(FONTS + n)
HEAVY, BOLD = font('seguibl.ttf', 'ariblk.ttf'), font('segoeuiz.ttf', 'arialbi.ttf')
def emit(v):
    m = bpy.data.materials.new('e'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); e, o = t.nodes.new('ShaderNodeEmission'), t.nodes.new('ShaderNodeOutputMaterial')
    e.inputs[0].default_value = (v, v, v, 1); t.links.new(e.outputs[0], o.inputs[0]); return m
class Art:
    def __init__(s): s.obs = []; s.w, s.k = emit(1), emit(0); s.z = 0
    def keep(s, d, black=False, name='a'):
        d.materials.append(s.k if black else s.w); o = link(bpy.data.objects.new(name, d)); s.z += .001; o.location.z = s.z; s.obs.append(o); return o
    def text(s, body, x, y, size, f, align='CENTER', space=1, width=None):
        c = bpy.data.curves.new('t', 'FONT'); c.body = body; c.font = f; c.size = size; c.align_x = align; c.space_character = space; o = s.keep(c); o.location.x, o.location.y = x, y
        bpy.context.view_layer.update()
        if width: k = width / o.dimensions.x; o.scale = (k, 1, 1)
        return o
    def poly(s, pts, black=False):
        c = bpy.data.curves.new('p', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; sp = c.splines.new('POLY'); sp.points.add(len(pts) - 1); sp.use_cyclic_u = True
        for p, q in zip(sp.points, pts): p.co = (*q, 0, 1)
        return s.keep(c, black)
    def line(s, pts, r, black=False, smooth=False, closed=False):
        # trait à bouts ronds, d'épaisseur variable : pastilles serrées le long du tracé
        pts = [(np.array(p, float)) for p in pts]; rs = r if isinstance(r, (list, tuple)) else [r] * len(pts); quads = []
        if smooth:
            P = ([pts[-1]] if closed else [2 * pts[0] - pts[1]]) + pts + ([pts[0], pts[1]] if closed else [2 * pts[-1] - pts[-2]]); R = ([rs[-1]] if closed else [rs[0]]) + list(rs) + ([rs[0], rs[1]] if closed else [rs[-1]]); q, k = [], []
            for i in range(1, len(P) - 2):
                a, b, c, d = P[i - 1:i + 3]
                for t in np.linspace(0, 1, 14, endpoint=False): q.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)); k.append(R[i] * (1 - t) + R[i + 1] * t)
            q.append(P[-2]); k.append(R[-2]); pts, rs = q, k
        V, F = [], []
        def disc(c, r):
            o = len(V); V.extend((c[0] + r * math.cos(a), c[1] + r * math.sin(a), 0) for a in np.linspace(0, math.tau, 28, endpoint=False)); F.append(tuple(range(o, o + 28)))
        for p, r_ in zip(pts, rs): disc(p, r_)
        for a, b, ra, rb in zip(pts, pts[1:], rs, rs[1:]):
            d = b - a; l = np.hypot(*d)
            if l < 1e-6: continue
            n = np.array((-d[1], d[0])) / l; o = len(V); V.extend([(*(a + n * ra), 0), (*(a - n * ra), 0), (*(b - n * rb), 0), (*(b + n * rb), 0)]); F.append((o, o + 1, o + 2, o + 3))
        me = bpy.data.meshes.new('l'); me.from_pydata(V, [], F); return s.keep(me, black)
    def person(s, x, y, h, j, flip=1):
        at = lambda p: (x + p[0] * h * flip, y + p[1] * h); L = lambda ps, rs: s.line([at(p) for p in ps], [r * h for r in rs])
        L([j['head'], (j['head'][0] + .012, j['head'][1] + .02)], [.066, .064]); L([j['neck'], j['hip']], [.078, .066]); L([j['head'], j['neck']], [.035, .04])
        for a in j['arms']: L([j['neck'], *a], [.045, .034, .024])
        for a in j['legs']: L([j['hip'], *a[:2]], [.062, .046, .03]); L([a[1], a[2]], [.03, .024])
    def save(s, path):
        c = bpy.data.cameras.new('ortho'); c.type = 'ORTHO'; c.ortho_scale = AW; o = link(bpy.data.objects.new('ortho', c)); o.location = (AW / 2, AH / 2, 5); sc.camera = o
        sc.view_settings.view_transform = 'Standard'; sc.cycles.samples = 24; sc.cycles.use_denoising = False; sc.render.resolution_x, sc.render.resolution_y = 1680, 700; sc.render.filepath = path
        bpy.ops.render.render(write_still=True); sc.cycles.use_denoising = True
        for q in s.obs + [o]: bpy.data.objects.remove(q)
def art_montagne(p):
    a = Art()
    a.poly([(.50, .47), (.79, .68), (.86, .65), (1.17, .955), (1.235, .90), (1.29, .92), (1.55, .66), (1.63, .70), (1.90, .47)])
    # faces à l'ombre : une seule direction de lumière
    a.poly([(1.185, .895), (1.215, .80), (1.18, .73), (1.26, .64), (1.215, .565), (1.29, .47), (1.43, .47), (1.335, .575), (1.385, .65), (1.275, .74), (1.30, .80)], True)
    a.poly([(1.635, .66), (1.65, .59), (1.63, .55), (1.68, .47), (1.77, .47), (1.70, .56), (1.72, .60)], True)
    a.text('NOVERR', 1.2, .115, .34, HEAVY, width=1.98); a.save(p)
ARTS = dict(montagne=art_montagne)
if not os.path.exists(os.path.join(HERE, 'ecusson-montagne.png')): art_montagne(os.path.join(HERE, 'ecusson-montagne.png'))

# ================================================================ outils de forme
ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def spline(pts, n=400):
    P = np.array(pts, float); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for i in range(1, len(P) - 2):
        t = np.linspace(0, 1, 60, endpoint=False)[:, None]; a, b, c, d = P[i - 1:i + 3]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    out = np.vstack(out + [P[-2:-1]]); l = np.r_[0, np.cumsum(np.hypot(*np.diff(out, axis=0).T))]; s = np.linspace(0, l[-1], n)
    return np.c_[np.interp(s, l, out[:, 0]), np.interp(s, l, out[:, 1])], l[-1]
def tile(n=256): # relief d'une maille en V sur une côte
    y, x = np.mgrid[0:n, 0:n] / n; h = np.zeros((n, n))
    for m in (-1, 1):
        for k in (-1, 0, 1):
            a, b = np.array([.5 + .03 * m, k - .02]), np.array([.5 + .27 * m, k + .98]); d = b - a; t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / (d @ d), 0, 1)
            dist = np.hypot((x - a[0] - t * d[0]), (y - a[1] - t * d[1]) * .75); h = np.maximum(h, np.sqrt(np.clip(1 - (dist / .135) ** 2, 0, 1)) * (.55 + .45 * np.sin(np.pi * t)))
    ply = .06 * np.sin((x * 3 + y * 5) * math.tau); purl = .22 * np.exp(-((np.minimum(x, 1 - x)) / .13) ** 2) * (.5 + .5 * np.cos(y * math.tau)); return np.clip(h + ply * (h > .1) + purl, 0, 1)
T = tile(); img = bpy.data.images.new('maille', 256, 256, float_buffer=True, is_data=True); img.pixels.foreach_set(np.dstack([T, T, T, np.ones_like(T)]).astype('f').ravel()); img.pack()
def smp(u, v): # lecture douce du relief
    n = 256; x = (u % 1) * n - .5; y = (v % 1) * n - .5; i, j = np.floor(x).astype(int), np.floor(y).astype(int); a, b = x - i, y - j
    return (T[j % n, i % n] * (1 - a) + T[j % n, (i + 1) % n] * a) * (1 - b) + (T[(j + 1) % n, i % n] * (1 - a) + T[(j + 1) % n, (i + 1) % n] * a) * b

# ================================================================ les quatre modèles
STYLES = {
    'classique': dict(nr=116, row=.040, sub=8, per=5, rib=.0125, knit=0, bump=.012, fold=1, patch=(1.13, .345),
        body=[(.985, .38), (1.02, .7), (1.03, 1.02), (.995, 1.33), (.915, 1.62), (.775, 1.86), (.58, 2.03), (.36, 2.115), (.16, 2.125), (.012, 2.10)],
        cuff=[(.955, .16), (.965, .05), (1.02, -.005), (1.09, .02), (1.132, .10), (1.152, .28), (1.148, .47), (1.132, .63), (1.10, .70), (1.05, .71), (1.0, .67)]),
    'pecheur': dict(nr=76, row=.056, sub=12, per=12, rib=.019, knit=.022, bump=.004, fold=.62, patch=(.80, .235),
        body=[(.985, .25), (1.02, .5), (1.012, .78), (.955, 1.06), (.835, 1.31), (.64, 1.49), (.40, 1.59), (.18, 1.62), (.012, 1.605)],
        cuff=[(.955, .12), (.965, .04), (1.02, -.005), (1.085, .015), (1.125, .08), (1.142, .20), (1.138, .33), (1.118, .43), (1.085, .475), (1.04, .48), (1.0, .45)]),
    'pompon': dict(nr=60, row=.074, sub=15, per=15, rib=.020, knit=.034, bump=.005, fold=.55, patch=(1.05, .345), pom=.43,
        body=[(.985, .38), (1.03, .7), (1.045, 1.02), (1.01, 1.33), (.92, 1.60), (.77, 1.83), (.56, 1.98), (.34, 2.05), (.16, 2.07), (.012, 2.06)],
        cuff=[(.95, .16), (.96, .05), (1.02, -.01), (1.10, .02), (1.15, .10), (1.172, .28), (1.168, .47), (1.15, .63), (1.115, .705), (1.055, .715), (1.0, .67)]),
    'long': dict(nr=116, row=.040, sub=8, per=5, rib=.0115, knit=0, bump=.012, fold=.5, patch=(1.05, .36), slouch=40,
        body=[(.965, .12), (.975, .03), (1.01, -.005), (1.045, .03), (1.055, .2), (1.045, .5), (1.05, .85), (1.065, 1.2), (1.04, 1.55), (.955, 1.86), (.79, 2.12), (.56, 2.28), (.30, 2.35), (.012, 2.36)], cuff=None),
}
def build(key):
    S = STYLES[key]; NR = S['nr']; BODY, LB = spline(S['body']); top = BODY[:, 1].max(); K = 2.1 / top; F = S['fold']; rng = np.random.default_rng(5)
    CUFF, LC = spline(S['cuff']) if S['cuff'] else (None, 0); slouch = math.radians(S.get('slouch', 0))
    if slouch: # axe courbe : le dessus retombe vers l'arrière
        zz = np.linspace(0, 3, 600); ang = slouch * ss(zz, .5, 2.6); cy = np.r_[0, np.cumsum(np.sin(ang[:-1]) * np.diff(zz))]; cz = np.r_[0, np.cumsum(np.cos(ang[:-1]) * np.diff(zz))]
    def surface(prof, th, s):
        i = s * (len(prof) - 1); r = np.interp(i, np.arange(len(prof)), prof[:, 0]); z0 = np.interp(i, np.arange(len(prof)), prof[:, 1]); z = z0 * K
        k = 1 + .012 * np.sin(2 * th + .7) + .009 * np.sin(3 * th - 2.3 * z + 1) + .006 * np.sin(5 * th + 3.1 * z)
        mid = ss(z, .75, 1.15) * (1 - ss(z, 1.75, 2.05)); k += F * mid * (.022 * np.sin(4 * th + 2.6 * z + .4) + .016 * np.sin(7 * th - 3.7 * z) + .010 * np.sin(9 * th + 6 * z))
        ph = th + 1.08 + .16 * np.sin(z * 2.6); amp = 1 + .30 * np.sin(th + .6) + .2 * np.sin(2 * th + 2); g = ss(z, 1.12, 2.06) * F
        v = np.exp(-(np.sin(2 * ph) / (.30 + .22 * np.clip(1 - g, 0, 1))) ** 2) * amp; w = np.exp(-(np.cos(2 * ph + .5) / .22) ** 2); k *= 1 - .20 * g * v - .06 * g * w + .06 * g
        f = np.clip(r / .45, 0, 1); dz = g * f * (-.165 * v - .045 * w + .05 * np.sin(th * 2 + 1.9) - .07 * np.cos(th - .4))
        dz += F * (-.045 * np.exp(-((z - 1.66) / .22) ** 2) * (.5 + .5 * np.sin(th + 2.2))); k += F * .022 * np.exp(-((z - 1.45) / .18) ** 2) * (.5 + .5 * np.sin(th + 2.2))
        if slouch: # plis couchés à l'arrière, là où la laine se tasse
            back = np.clip(-np.cos(th), 0, 1) ** .8; low = ss(z, .55, .95) * (1 - ss(z, 1.5, 1.9)); k += back * low * .022 * np.sin(z * 13 + 1.1 * np.sin(2 * th)) + .016 * low * np.sin(z * 7 + th * 2 + 1)
        r = r * k; x = np.sin(th) * r * .97; y = -np.cos(th) * r * 1.05
        if slouch:
            a = slouch * ss(z0, .5, 2.6); return np.stack([x + .10 * ss(z0, 1.0, 2.5), np.interp(z0, zz, cy) + y * np.cos(a) + dz * np.sin(a), np.interp(z0, zz, cz) - y * np.sin(a) * .92 + dz * np.cos(a)], -1)
        e = ss(z, 1.0, 2.1); return np.stack([x + .05 * e, y + .13 * e, z0 + dz / K], -1)
    def normals(P): n = np.cross(np.roll(P, -1, 1) - np.roll(P, 1, 1), np.gradient(P, axis=0)); return n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
    def grid(name, prof, length):
        sub = S['sub']; U = NR * sub; V = int(length / S['row'] * S['per']) + 1; th, s = np.meshgrid(np.linspace(0, math.tau, U, endpoint=False), np.linspace(0, 1, V)); P = surface(prof, th, s); N = normals(P)
        rad = np.interp(s * (len(prof) - 1), np.arange(len(prof)), prof[:, 0]); small = np.clip(rad / .75, .12, 1); c = np.cos(NR * th); h = S['rib'] * np.sign(c) * np.abs(c) ** .7
        uu = NR * th / math.tau + .5; vv = s * length / S['row']
        if S['knit']: h = h + S['knit'] * (smp(uu, vv) - .4)
        Q = P + N * (small * h)[..., None]; idx = np.arange(U * V).reshape(V, U); a, b = idx[:-1], idx[1:]; Fc = np.stack([a, np.roll(a, -1, 1), np.roll(b, -1, 1), b], -1).reshape(-1, 4)
        me = bpy.data.meshes.new(name); me.vertices.add(U * V); me.vertices.foreach_set('co', Q.astype('f').ravel()); me.loops.add(Fc.size); me.loops.foreach_set('vertex_index', Fc.ravel()); me.polygons.add(len(Fc)); me.polygons.foreach_set('loop_start', np.arange(0, Fc.size, 4)); me.update(calc_edges=True)
        me.polygons.foreach_set('use_smooth', np.ones(len(Fc), bool)); uv = me.uv_layers.new(name='UVMap'); u0 = np.tile(np.arange(U), V - 1); v0 = np.repeat(np.arange(V - 1), U); q = length / S['row'] / (V - 1)
        W = np.stack([np.c_[u0, v0 * q], np.c_[u0 + 1, v0 * q], np.c_[u0 + 1, (v0 + 1) * q], np.c_[u0, (v0 + 1) * q]], 1).reshape(-1, 2); W[:, 0] = W[:, 0] / sub + .5; uv.data.foreach_set('uv', W.astype('f').ravel()); return me, P, N
    out = {}; me, PB, NB = grid(key + ' corps', BODY, LB); out['corps'] = me; Ps, Ns = [PB.reshape(-1, 3)], [NB.reshape(-1, 3)]
    if CUFF is not None: me, PC, NC = grid(key + ' revers', CUFF, LC); out['revers'] = me; Ps.append(PC.reshape(-1, 3)); Ns.append(NC.reshape(-1, 3))
    # ---- écusson
    PW, PZ = S['patch']; PH = PW / 2.4; base = CUFF if CUFF is not None else BODY; zs = base[:, 1]; lo, hi = np.argmin(zs), np.argmax(zs); R0 = base[:, 0].max() + .02; lift = S['rib'] + S['knit'] * .5
    def on(x, y, off):
        s = np.interp(PZ + y, zs[lo:hi], np.arange(lo, hi)) / (len(base) - 1); th = x / R0; e = 1e-3; P = surface(base, th, s); n = np.cross(surface(base, th + e, s) - surface(base, th - e, s), surface(base, th, s + e) - surface(base, th, s - e)); n /= np.linalg.norm(n, axis=-1, keepdims=True); return P + n * np.asarray(off)[..., None], n
    def outline(w, h, r, n):
        seg = []
        for cx, cy_, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)): a = np.radians(np.linspace(a0, a0 + 90, 16)); seg.append(np.c_[cx + r * np.cos(a), cy_ + r * np.sin(a)])
        p = np.vstack(seg + [seg[0][:1]]); l = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; q = np.linspace(0, l[-1], n, endpoint=False); return np.c_[np.interp(q, l, p[:, 0]), np.interp(q, l, p[:, 1])]
    M = 360; rc = .068 * PW / 1.13; O = outline(PW, PH, rc, M); H = lift + .028; rings = [(O * t, H) for t in np.linspace(0, .88, 26)] + [(outline(PW - 2 * d, PH - 2 * d, max(.012, rc - d), M), h) for d, h in ((.012, H), (.005, H - .003), (.0015, H - .010), (0, H - .022), (0, -.015))]
    V = np.vstack([on(q[:, 0], q[:, 1], np.full(M, h))[0] for q, h in rings]); UV = np.vstack([np.c_[q[:, 0] / PW + .5, q[:, 1] / PH + .5] for q, h in rings]); Fc = [(i * M + j, (i + 1) * M + j, (i + 1) * M + (j + 1) % M, i * M + (j + 1) % M) for i in range(len(rings) - 1) for j in range(M)]
    me = bpy.data.meshes.new(key + ' ecusson'); me.from_pydata(V.tolist(), [], Fc); l = me.uv_layers.new(name='UVMap')
    for q in me.loops: l.data[q.index].uv = UV[q.vertex_index]
    me.polygons.foreach_set('use_smooth', [True] * len(Fc)); me.update(); out['ecusson'] = me
    Kn = int(133 * PW); q = outline(PW - .05, PH - .05, max(.012, rc - .025), Kn * 2); A, n = on(q[:, 0], q[:, 1], np.full(Kn * 2, H)); cu = bpy.data.curves.new(key + ' couture', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .0040; cu.bevel_resolution = 2; cu.use_fill_caps = True
    for i in range(0, Kn * 2, 2):
        a, b = A[i], A[(i + 1) % (Kn * 2)]; b = a + (b - a) * 1.35; sp = cu.splines.new('POLY'); sp.points.add(4)
        for p, t in zip(sp.points, (0, .2, .5, .8, 1)): p.co = (*(a + (b - a) * t + n[i] * (.004 * math.sin(math.pi * t) - .0015)), 1)
    out['couture'] = cu
    # ---- fibres, sauf sous l'écusson
    P, N = np.vstack(Ps), np.vstack(Ns); m = 20000; i = rng.integers(0, len(P), m); q = P[i]; i = i[~((q[:, 1] < 0) & (np.abs(q[:, 0]) < PW / 2 + .03) & (np.abs(q[:, 2] - PZ) < PH / 2 + .04))]; m = len(i)
    d = N[i] * (.1 + .6 * rng.random((m, 1))) + rng.normal(size=(m, 3)) * .75; d /= np.linalg.norm(d, axis=1, keepdims=True); big = 1.35 if S['knit'] else 1; a = P[i] + N[i] * (.006 + S['knit'] * .4); l = big * (.008 + .020 * rng.random((m, 1)) ** 2); b = a + d * l; e = d + rng.normal(size=(m, 3)) * .7; c = b + e / np.linalg.norm(e, axis=1, keepdims=True) * l * .8
    cu = bpy.data.curves.new(key + ' fibres', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .00045; cu.bevel_resolution = 0
    for tri in zip(a, b, c):
        sp = cu.splines.new('POLY'); sp.points.add(2)
        for p, v in zip(sp.points, tri): p.co = (*v, 1)
    out['fibres'] = cu
    # ---- pompon en brins de laine coupés
    if S.get('pom'):
        R = S['pom']; ctr = np.array([.05, .13, top + R * .80]); n = 6500; i = np.arange(n); y = 1 - 2 * (i + .5) / n; r = np.sqrt(1 - y * y); a = i * 2.39996; d = np.c_[np.cos(a) * r, np.sin(a) * r, y] + rng.normal(size=(n, 3)) * .07; d /= np.linalg.norm(d, axis=1, keepdims=True)
        ln = R * (.93 + .10 * rng.random(n)) * (1 + .05 * np.sin(d[:, 0] * 5 + 1) * np.sin(d[:, 2] * 4)); ln = np.where(d[:, 2] < -.55, ln * .86, ln); s1 = np.cross(d, rng.normal(size=(n, 3))); s1 /= np.linalg.norm(s1, axis=1, keepdims=True); s2 = np.cross(d, s1); bend = rng.random(n) * .05
        rg = []; TT = (.35, .6, .8, .94, 1.0); RR = (.007, .010, .0135, .0145, .0085); C6 = 6
        for t, rr in zip(TT, RR):
            c = ctr + d * (ln * t)[:, None] + s1 * (bend * t ** 2)[:, None]
            for j in range(C6): w = j / C6 * math.tau + t * 5; rg.append(c + (s1 * math.cos(w) + s2 * math.sin(w)) * rr)
        V = np.stack(rg, 1).reshape(-1, 3); L = len(TT); f = np.array([(i * C6 + j, i * C6 + (j + 1) % C6, (i + 1) * C6 + (j + 1) % C6, (i + 1) * C6 + j) for i in range(L - 1) for j in range(C6)] + [((L - 1) * C6, (L - 1) * C6 + 1, (L - 1) * C6 + 2, (L - 1) * C6 + 3), ((L - 1) * C6, (L - 1) * C6 + 3, (L - 1) * C6 + 4, (L - 1) * C6 + 5)])
        Fc = (f[None] + (np.arange(n) * L * C6)[:, None, None]).reshape(-1, 4); me = bpy.data.meshes.new(key + ' pompon'); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype('f').ravel()); me.loops.add(Fc.size); me.loops.foreach_set('vertex_index', Fc.ravel()); me.polygons.add(len(Fc)); me.polygons.foreach_set('loop_start', np.arange(0, Fc.size, 4)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(len(Fc), bool)); out['pompon'] = me
    print('MODELE', key, {k: len(v.vertices) if hasattr(v, 'vertices') else len(v.splines) for k, v in out.items()}); return out

# ================================================================ matières
COLORS = dict(noir='#1e1f24', blanc='#ebe6da', gris='#808286', cobalt='#1d4397', nuit='#161f42', sapin='#1c4a34', bordeaux='#6b1426', moutarde='#c79c1c')
BASE, INK = '#101114', '#f4f3ef'
def nodes(m): m.use_nodes = True; t = m.node_tree; return t, t.nodes['Principled BSDF'], t.nodes.new, t.links.new
def wool(name, hexa, dist, flat=False):
    m = bpy.data.materials.new(name); t, b, N, L = nodes(m); c = srgb(hexa); lum = .3 * c[0] + .6 * c[1] + .1 * c[2]; i = N('ShaderNodeTexImage'); i.image = img; bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0 if flat else .85; bp.inputs['Distance'].default_value = dist
    lowk = .30 + .32 * min(1, lum / .6); mix = N('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs[6].default_value = (*[x * lowk for x in c], 1); mix.inputs[7].default_value = (*c, 1); L(i.outputs[0], bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal'])
    if flat: mix.inputs[0].default_value = 1
    else: L(i.outputs[0], mix.inputs[0])
    n1, n2 = N('ShaderNodeTexNoise'), N('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 9; n1.inputs['Detail'].default_value = 6; n2.inputs['Scale'].default_value = 260; n2.inputs['Detail'].default_value = 3; tc = N('ShaderNodeTexCoord')
    for q in (n1, n2): L(tc.outputs['Object'], q.inputs['Vector'])
    ad = N('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; L(n1.outputs[0], ad.inputs[0]); ad.inputs[1].default_value = .5; L(n2.outputs[0], ad.inputs[2]); vr = N('ShaderNodeMapRange'); L(ad.outputs[0], vr.inputs[0]); vr.inputs[1].default_value = .5; vr.inputs[2].default_value = 1.0; vr.inputs[3].default_value = .62 + .2 * min(1, lum / .6); vr.inputs[4].default_value = 1.3 - .2 * min(1, lum / .6)
    hs = N('ShaderNodeHueSaturation'); L(mix.outputs[2], hs.inputs['Color']); L(vr.outputs[0], hs.inputs['Value']); L(hs.outputs[0], b.inputs['Base Color']); b2 = N('ShaderNodeBump'); b2.inputs['Strength'].default_value = .5; b2.inputs['Distance'].default_value = .004; L(n2.outputs[0], b2.inputs['Height']); L(b2.outputs[0], bp.inputs['Normal'])
    b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = .12; b.inputs['Sheen Weight'].default_value = .22; b.inputs['Sheen Roughness'].default_value = .45; b.inputs['Sheen Tint'].default_value = (*[min(1, x * .7 + .3) for x in c], 1); return m
def plain(name, c, rough=.9):
    m = bpy.data.materials.new(name); t, b, N, L = nodes(m); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = rough; return m
def cloth():
    m = bpy.data.materials.new('Ecusson'); t, b, N, L = nodes(m); i = N('ShaderNodeTexImage'); i.image = bpy.data.images.load(os.path.join(HERE, 'ecusson-montagne.png')); i.image.pack(); i.extension = 'CLIP'
    mp = N('ShaderNodeMapping'); uv = N('ShaderNodeUVMap'); uv.uv_map = 'UVMap'; k = 1.13; mp.inputs['Scale'].default_value = (k, k, 1); mp.inputs['Location'].default_value = ((1 - k) / 2, (1 - k) / 2, 0); L(uv.outputs[0], mp.inputs[0]); L(mp.outputs[0], i.inputs[0])
    mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (*srgb(BASE), 1); mx.inputs[7].default_value = (*srgb(INK), 1); L(i.outputs[0], mx.inputs[0]); L(mx.outputs[2], b.inputs['Base Color'])
    w = N('ShaderNodeTexWave'); w.bands_direction = 'DIAGONAL'; w.inputs['Scale'].default_value = 38; m2 = N('ShaderNodeMapping'); m2.inputs['Scale'].default_value = (2.4, 1, 1); L(uv.outputs[0], m2.inputs[0]); L(m2.outputs[0], w.inputs[0])
    b1, b2 = N('ShaderNodeBump'), N('ShaderNodeBump'); b1.inputs['Strength'].default_value = .22; b1.inputs['Distance'].default_value = .002; b2.inputs['Strength'].default_value = .5; b2.inputs['Distance'].default_value = .003; L(w.outputs['Fac'], b1.inputs['Height']); L(i.outputs[0], b2.inputs['Height']); L(b1.outputs[0], b2.inputs['Normal']); L(b2.outputs[0], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = .78; b.inputs['Specular IOR Level'].default_value = .3; return m
CLOTH, THREAD = cloth(), plain('Fil', [x * 1.25 + .006 for x in srgb(BASE)]); MATS, MESH, ROOTS = {}, {}, {}
def mat(style, color):
    k = (STYLES[style]['bump'], color)
    if k not in MATS: MATS[k] = wool(f'Laine {color} {style}', COLORS[color], k[0])
    if color not in MATS: c = srgb(COLORS[color]); MATS[color] = plain('Fibre ' + color, [min(1, x * .9 + .03) for x in c]); MATS['pom ' + color] = wool('Pompon ' + color, COLORS[color], .001, True)
    return dict(corps=MATS[k], revers=MATS[k], ecusson=CLOTH, couture=THREAD, fibres=MATS[color], pompon=MATS['pom ' + color])
def hat(style, color):
    if (style, color) in ROOTS: return ROOTS[style, color]
    if style not in MESH: MESH[style] = build(style)
    root = link(bpy.data.objects.new(f'{style} {color}', None)); M = mat(style, color)
    for part, d in MESH[style].items():
        if not d.materials: d.materials.append(M[part])
        o = link(bpy.data.objects.new(f'{style} {color} {part}', d)); o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = M[part]; o.parent = root
    ROOTS[style, color] = root; return root
def stage(*items): # (modèle, couleur, x, y, z, rotation°, roulis°)
    use = {}
    for s, c, x, y, z, a, t in items: r = hat(s, c); use[s, c] = 1; r.location = (x, y, z + abs(math.sin(math.radians(t))) * 1.02); r.rotation_euler = (math.radians(-2), math.radians(t), math.radians(a))
    for k, r in ROOTS.items():
        for o in r.children: o.hide_render = o.hide_viewport = k not in use

# ================================================================ studio
vs, fs = [], []; prof = [(-20, 0)] + [(6 + math.sin(a) * 3, 3 - math.cos(a) * 3) for a in np.linspace(0, math.pi / 2, 16)] + [(9, 20)]
for i, (y, z) in enumerate(prof):
    vs += [(-30, y, z - .012), (30, y, z - .012)]
    if i: fs.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i))
WALL = plain('Fond', (.80, .80, .81), .95); me = bpy.data.meshes.new('Fond'); me.from_pydata(vs, [], fs); me.polygons.foreach_set('use_smooth', [True] * len(fs)); me.materials.append(WALL); link(bpy.data.objects.new('Fond', me))
me = bpy.data.meshes.new('Etagere'); x, y0, y1, h = 6.2, 1.55, 4.4, 2.05; me.from_pydata([(-x, y0, -.1), (x, y0, -.1), (x, y1, -.1), (-x, y1, -.1), (-x, y0, h), (x, y0, h), (x, y1, h), (-x, y1, h)], [], [(0, 1, 5, 4), (1, 2, 6, 5), (3, 0, 4, 7), (4, 5, 6, 7)]); me.materials.append(WALL); SHELF = link(bpy.data.objects.new('Etagere', me)); bv = SHELF.modifiers.new('b', 'BEVEL'); bv.width = .05; bv.segments = 4
LIGHTS = []
def area(name, loc, size, power, c=(1, 1, 1)):
    l = bpy.data.lights.new(name, 'AREA'); l.size = size; l.energy = power; l.color = c; o = link(bpy.data.objects.new(name, l)); o.location = loc; LIGHTS.append((o, Vector(loc), size, power))
area('Principale', (-4.2, -3.0, 4.6), 1.5, 520, (1, .97, .93)); area('Contre droite', (4.4, 1.6, 3.4), 1.2, 420); area('Contre gauche', (-4.4, 2.6, 2.6), 1.2, 260); area('Face', (2.2, -6.5, 2.6), 3.2, 170)
def rig(k=1, at=(0, 0, 1), power=1):
    for o, loc, size, p in LIGHTS: o.location = Vector(at) + (loc - Vector((0, 0, 1))) * k; o.data.size = size * k; o.data.energy = p * k * k * power; o.rotation_euler = (Vector(at) - o.location).to_track_quat('-Z', 'Y').to_euler()
w = sc.world = bpy.data.worlds.new('Studio'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .42
cam = link(bpy.data.objects.new('Camera', bpy.data.cameras.new('Camera'))); sc.camera = cam
def look(loc, at, lens=85): cam.location = loc; cam.rotation_euler = (Vector(at) - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.cycles.samples = SPP; sc.render.use_persistent_data = True
def solo(style, color, a=18, t=4, loc=(0, -8.6, 2.6), at=(.02, .05, .99)): SHELF.hide_render = True; rig(); stage((style, color, 0, 0, 0, a, t)); look(loc, at)
def gamme(): SHELF.hide_render = True; rig(1.75, (0, 0, 1), .92); stage(('classique', 'noir', -4.2, 0, 0, 20, 3), ('pecheur', 'sapin', -1.45, -.15, 0, 16, 3), ('pompon', 'blanc', 1.35, 0, 0, -12, -2), ('long', 'bordeaux', 4.2, 0, 0, -34, 0)); look((0, -31, 5.8), (.02, 0, 1.2), 95)
def couleurs():
    SHELF.hide_render = False; rig(1.9, (0, .6, 1.8), .92); C = list(COLORS); X = (-4.05, -1.35, 1.35, 4.05); stage(*[('classique', c, X[i % 4], 0 if i < 4 else 2.75, 0 if i < 4 else 2.05, 16 - 9 * (i % 4), 0) for i, c in enumerate(('noir', 'cobalt', 'bordeaux', 'gris', 'moutarde', 'blanc', 'sapin', 'nuit'))]); look((0, -29, 6.0), (0, .6, 2.0), 92)
SHOTS = {'pecheur': (lambda: solo('pecheur', 'sapin', 18, 3, (0, -8.0, 2.3), (.02, 0, .80)), 1, 1), 'pompon': (lambda: solo('pompon', 'blanc', 18, 2, (0, -10.0, 2.8), (.02, .05, 1.36)), 1, 1),
    'long': (lambda: solo('long', 'bordeaux', 40, 0, (0, -9.6, 2.3), (.22, .1, 1.08)), 1, 1), 'long-profil': (lambda: solo('long', 'bordeaux', 82, 0, (0, -9.6, 2.3), (-.25, .1, 1.08)), 1, 1), 'classique': (lambda: solo('classique', 'noir'), 1, 1), 'gamme': (gamme, 2, 1), 'couleurs': (couleurs, 1.6, 1)}
for v in VIEWS:
    f, rx, ry = SHOTS[v]; f(); sc.render.resolution_x, sc.render.resolution_y = int(SIZE * rx), int(SIZE * ry); sc.render.filepath = os.path.join(OUT, v + '.png'); bpy.ops.render.render(write_still=True); print('RENDU', v)
if '--save' in sys.argv: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'collection-noverr.blend'), compress=True); print('BLEND')
print('FINI')
