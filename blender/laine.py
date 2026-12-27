"""Bonnets NOVERR, laine construite brin par brin (la forme vient de collection.py).
blender -b --factory-startup --python laine.py -- [vues] [echantillons] [taille] [--save]"""
import os, sys, math
H_ = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(H_, 'collection.py'), encoding='utf8').read(); src = src[:src.index('# ================================================================ matières')]
def q(a, b):
    global src
    if src.count(a) != 1: raise SystemExit(f'X {src.count(a)} {a}')
    src = src.replace(a, b)
q("        if S['knit']: h = h +", "        GR[name] = dict(P=P, N=N, U=U, V=V, sub=sub, rangs=length / S['row'], small=small[:, 0])\n        if S['knit']: h = h +")
q("h = h + S['knit'] * (smp(uu, vv) - .4)", "h = h - S['knit'] * .25")            # le relief vient maintenant du fil
q("[(O * t, H) for t in np.linspace(0, .88, 26)]", "[(O * t, H) for t in np.linspace(.02, .88, 25)]")
q("for j in range(M)]\n    me = bpy.data.meshes.new(key + ' ecusson')", "for j in range(M)] + [tuple(range(M))]\n    me = bpy.data.meshes.new(key + ' ecusson')")
q("m = 20000;", "m = 8;")
GR = {}; __file__ = os.path.join(H_, 'collection.py'); exec(compile(src, 'collection', 'exec'))
TAU = math.tau

# ================================================================ fil : brins torsadés posés le long de chaque maille
def poser(g, S, uu, vv, off): # coordonnées de maille -> espace
    U, V, sub = g['U'], g['V'], g['sub']; x = ((uu - .5) * sub) % U; y = np.clip(vv / g['rangs'] * (V - 1), 0, V - 1.001); i, j = np.floor(x).astype(int) % U, np.floor(y).astype(int); a, b = (x - np.floor(x))[..., None], (y - j)[..., None]; i2 = (i + 1) % U
    lit = lambda A: (A[j, i] * (1 - a) + A[j, i2] * a) * (1 - b) + (A[j + 1, i] * (1 - a) + A[j + 1, i2] * a) * b
    P, N = lit(g['P']), lit(g['N']); N = N / np.linalg.norm(N, axis=-1, keepdims=True); sm = np.interp(y, np.arange(V), g['small']); c = np.cos(TAU * (uu - .5)); rib = S['rib'] * np.sign(c) * np.abs(c) ** .7 - S['knit'] * .25
    return P + N * (sm * (rib + off))[..., None], N
def lisse(rng, n, m, k): # bruit doux par rang et par côte
    a = rng.normal(size=(n, m)); 
    for _ in range(k): a = (a + np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1)) / 5
    return a / a.std()
def bord(S, d): c = S['cuff'] or S['body']; R0 = max(p[0] for p in c) + .02; return math.sin((S['patch'][0] / 2 + d) / R0) * R0 * .985
def mailles(key, S):
    rng = np.random.default_rng(11); W = TAU * 1.08 / S['nr']; row = S['row']; gros = S['knit'] > 0; plis, br = (3, 9) if gros else (3, 6); K = 8; pos, rad, tint = [], [], []
    PW, PZ = S['patch']; PH = PW / 2.4
    for nom in ('corps', 'revers'):
        g = GR.get(f'{key} {nom}'); 
        if not g: continue
        nr, R = S['nr'], int(g['rangs']); J, I = np.meshgrid(np.arange(R), np.arange(nr), indexing='ij'); drift = lisse(rng, R, nr, 6) * .035; ton = 1 + .035 * lisse(rng, R, nr, 1) + .03 * lisse(rng, R, 1, 0)
        for m in (-1, 1, 0, 2): # deux jambes du V, puis la maille envers au creux
            n = R * nr; nf = plis * br; t = np.linspace(-.26, 1.26, K); I0, J0 = I.ravel()[:, None, None], J.ravel()[:, None, None]; dr = drift.ravel()[:, None, None]; e = rng.normal(size=(6, n))[..., None, None]
            pl = np.repeat(np.arange(plis), br)[None, :, None]; fb = np.tile(np.arange(br), plis)[None, :, None]; tt = t[None, None, :]; creux = m in (0, 2); sens = 1 if creux else m
            tw = 1.0 * tt * TAU * .62 * sens + e[0] * .5; a1 = TAU * pl / plis + tw; a2 = TAU * fb / br - tw * 1.9 + e[1] + rng.normal(size=(n, nf, 1)) * .5
            rr = (1 + .07 * e[2]) * (.19 if creux else .172); r1 = rr * .52; r2 = rr * .56 * np.sqrt(rng.uniform(.25, 1.15, (n, nf, 1)))
            cx = r1 * np.cos(a1) + r2 * np.cos(a2); cz = r1 * np.sin(a1) + r2 * np.sin(a2); cx = cx + rng.normal(size=(n, nf, K)) * .008; cz = cz + rng.normal(size=(n, nf, K)) * .008; serre = np.interp(t, [-.26, .05, .95, 1.26], [.35, 1, 1, .35]); cx = cx * serre; cz = cz * serre
            arch = np.sin(np.pi * np.clip((tt + .26) / 1.52, 0, 1)) ** .7
            if not creux: uu = I0 + .5 + dr + e[3] * .012 + m * (.055 + .235 * tt) * (1 + .05 * e[4]) + cx; vv = J0 + tt * 1.0 + .02 * e[5]; z = (-.13 + .30 * arch + cz)
            else: uu = I0 + dr + (tt - .5) * .66; vv = J0 + (.25 if m else .75) + (.14 if m else -.14) * np.sin(np.pi * np.clip(tt, 0, 1)) + cx * W / row; z = (-.12 + .24 * arch + cz * .8)
            uu, vv, z = np.broadcast_arrays(uu, vv, z); Q, _ = poser(g, S, uu, vv, z * W * (1.12 if gros else 1)); c = Q[:, nf // 2, K // 2]
            garde = ~((c[:, 1] < 0) & (np.abs(c[:, 0]) < bord(S, -.045)) & (np.abs(c[:, 2] - PZ) < PH / 2 - .045)) & (J.ravel() < R - (1 if nom == 'corps' else 0)); y = np.clip((J.ravel() + .5) / R * (g['V'] - 1), 0, g['V'] - 1); sm = np.interp(y, np.arange(g['V']), g['small'])
            pos.append(Q[garde].reshape(-1, 3)); k = garde.sum(); ep = rr[:, 0, 0] * W * .19 * np.clip(sm, .3, 1); prof = np.interp(t, [-.26, .02, .98, 1.26], [.5, 1, 1, .5]); rad.append((ep[garde][:, None, None] * rng.uniform(.75, 1.2, (k, nf, 1)) * prof).ravel()); tint.append((ton.ravel()[garde][:, None] * rng.uniform(.86, 1.12, (k, nf))).ravel())
    return np.vstack(pos), np.concatenate(rad), np.concatenate(tint), K
def duvet(key, S, base, K, n=60000): # poils fins qui s'échappent du fil, courbes et couchés
    rng = np.random.default_rng(21); L = 6; nb = len(base) // K; i = rng.integers(0, nb, n); k = rng.integers(2, K - 2, n); p = base[i * K + k]; d = base[i * K + k + 1] - p; d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
    PW, PZ = S['patch']; PH = PW / 2.4; g = GR[f'{key} corps']; ctr = np.array([0, 0, 0]) + np.c_[np.zeros(n), np.zeros(n), np.minimum(p[:, 2], 1.1)]; nrm = p - ctr; nrm /= np.linalg.norm(nrm, axis=1, keepdims=True)
    l = np.clip(rng.lognormal(math.log(.024), .55, n), .008, .085) * (1.35 if S['knit'] else 1); side = np.cross(nrm, d); v = d * rng.choice([-1, 1], n)[:, None] * .8 + nrm * rng.uniform(.15, 1.0, n)[:, None] + side * rng.normal(size=n)[:, None] * .8; v /= np.linalg.norm(v, axis=1, keepdims=True); curl = rng.normal(size=(n, 3)) * .9 - nrm * .55; pts = [p]
    for s in range(1, L): v = v + curl * (1.0 / L) + rng.normal(size=(n, 3)) * .12; v /= np.linalg.norm(v, axis=1, keepdims=True); pts.append(pts[-1] + v * (l / (L - 1))[:, None])
    P = np.stack(pts, 1); dedans = (P[..., 1] < 0) & (np.abs(P[..., 0]) < bord(S, .002)) & (np.abs(P[..., 2] - PZ) < PH / 2 + .004); P = P[~dedans.any(1)]; n = len(P)
    return P.reshape(-1, 3), np.tile(np.linspace(1, .45, L), n) * np.repeat(rng.uniform(.00032, .00062, n), L), rng.uniform(.95, 1.25, n), L
def pompon(S): # fils coupés, effilochés au bout
    rng = np.random.default_rng(31); R = S['pom']; top = max(p[1] for p in S['body']); ctr = np.array([.05, .13, top + R * .80]); n, nf, L = 5200, 34, 7; i = np.arange(n); y = 1 - 2 * (i + .5) / n; r = np.sqrt(1 - y * y); a = i * 2.39996; d = np.c_[np.cos(a) * r, np.sin(a) * r, y] + rng.normal(size=(n, 3)) * .06; d /= np.linalg.norm(d, axis=1, keepdims=True)
    ln = R * (.95 + .05 * rng.normal(size=n).clip(-2, 2)) * (1 + .035 * np.sin(d[:, 0] * 5 + 1) * np.sin(d[:, 2] * 4)); ln = np.where(d[:, 2] < -.55, ln * .86, ln); s1 = np.cross(d, rng.normal(size=(n, 3))); s1 /= np.linalg.norm(s1, axis=1, keepdims=True); s2 = np.cross(d, s1); t = np.linspace(.42, 1, L); sag = rng.normal(size=(n, 1)) * .05
    w = rng.uniform(0, TAU, (n, nf)); rr = .0165 * np.sqrt(rng.random((n, nf))); ev = (.55 + 1.1 * ss(t, .78, 1.0)); ang = w[..., None] + t * 7; lg = ln[:, None, None] * t * (1 + rng.normal(size=(n, nf, 1)) * .018 * t ** 6); bx = rr[..., None] * ev
    P = ctr + d[:, None, None] * lg[..., None] + s1[:, None, None] * (bx * np.cos(ang) + sag[..., None] * t ** 3 * R)[..., None] + s2[:, None, None] * (bx * np.sin(ang))[..., None]; P = P + rng.normal(size=P.shape) * .0012; m = n * nf
    return P.reshape(-1, 3), np.tile(np.linspace(1, .7, L), m) * np.repeat(rng.uniform(.0014, .0022, m), L), np.repeat(rng.uniform(.93, 1.07, n), nf) * rng.uniform(.88, 1.12, m), L, ctr, R
def brins(name, P, rad, tint, K):
    n = len(P) // K; c = bpy.data.hair_curves.new(name); c.add_curves([K] * n); c.attributes['position'].data.foreach_set('vector', P.astype('f').ravel()); r = c.attributes.get('radius') or c.attributes.new('radius', 'FLOAT', 'POINT'); r.data.foreach_set('value', rad.astype('f')); a = c.attributes.new('ton', 'FLOAT', 'CURVE'); a.data.foreach_set('value', tint.astype('f')); return c

# ================================================================ matières
COLORS = dict(noir='#1e1f24', blanc='#ebe6da', gris='#808286', cobalt='#1d4397', nuit='#161f42', sapin='#1c4a34', bordeaux='#6b1426', moutarde='#c79c1c'); BASE, INK = '#0d0e11', '#f1efe9'
def teinte(h, s, v): c = np.array(srgb(h)); g = c @ (.25, .65, .10); return [float(max(0, x)) for x in (g + (c - g) * s) * v] # la laine éclairée paraît plus vive que son nuancier
TEINTE = {k: teinte(h, *{'noir': (.15, 1.9), 'nuit': (.9, 1.25), 'cobalt': (.86, .86), 'sapin': (.9, 1.05), 'bordeaux': (.92, 1.0), 'moutarde': (.92, .92), 'blanc': (1, .97)}.get(k, (1, 1))) for k, h in COLORS.items()}
def neuf(nom): m = bpy.data.materials.new(nom); m.use_nodes = True; t = m.node_tree; return m, t, t.nodes['Principled BSDF'], t.nodes.new, t.links.new
def laine(nom, k, att): # une seule matière : la couleur vient de l'objet
    m, t, b, N, L = neuf(nom); o = N('ShaderNodeObjectInfo'); mx = N('ShaderNodeVectorMath'); mx.operation = 'SCALE'; L(o.outputs['Color'], mx.inputs[0]); mx.inputs['Scale'].default_value = k
    if att: a = N('ShaderNodeAttribute'); a.attribute_name = 'ton'; mu = N('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = k; L(a.outputs['Fac'], mu.inputs[0]); L(mu.outputs[0], mx.inputs['Scale'])
    L(mx.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .82; b.inputs['Specular IOR Level'].default_value = .22; b.inputs['Sheen Weight'].default_value = .28 if att else 0; b.inputs['Sheen Roughness'].default_value = .4; ad = N('ShaderNodeVectorMath'); ad.operation = 'ADD'; ad.inputs[1].default_value = (.12, .12, .12); L(o.outputs['Color'], ad.inputs[0]); L(ad.outputs[0], b.inputs['Sheen Tint'])
    if att: # les fibres laissent passer un peu de lumière
        tr, ms = N('ShaderNodeBsdfTranslucent'), N('ShaderNodeMixShader'); L(mx.outputs[0], tr.inputs[0]); ms.inputs[0].default_value = .22; L(b.outputs[0], ms.inputs[1]); L(tr.outputs[0], ms.inputs[2]); L(ms.outputs[0], t.nodes['Material Output'].inputs[0])
    return m
def ecusson():
    m, t, b, N, L = neuf('Ecusson'); f = os.path.join(HERE, 'ecusson-montagne.png'); i, h = N('ShaderNodeTexImage'), N('ShaderNodeTexImage'); i.image = bpy.data.images.load(f); h.image = bpy.data.images.load(f, check_existing=False); h.image.name = 'ecusson relief'; h.image.colorspace_settings.name = 'Non-Color'; i.extension = h.extension = 'CLIP'
    mp = N('ShaderNodeMapping'); uv = N('ShaderNodeUVMap'); uv.uv_map = 'UVMap'; k = 1.13; mp.inputs['Scale'].default_value = (k, k, 1); mp.inputs['Location'].default_value = ((1 - k) / 2, (1 - k) / 2, 0); L(uv.outputs[0], mp.inputs[0]); L(mp.outputs[0], i.inputs[0]); L(mp.outputs[0], h.inputs[0])
    # sergé tissé : diagonales serrées, dessin tissé en léger relief
    w = N('ShaderNodeTexWave'); w.bands_direction = 'DIAGONAL'; w.inputs['Scale'].default_value = 46; w.inputs['Distortion'].default_value = .35; m2 = N('ShaderNodeMapping'); m2.inputs['Scale'].default_value = (2.4, 1, 1); L(uv.outputs[0], m2.inputs[0]); L(m2.outputs[0], w.inputs[0])
    mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (*srgb(BASE), 1); mx.inputs[7].default_value = (*srgb(INK), 1); L(h.outputs[0], mx.inputs[0]); hs = N('ShaderNodeHueSaturation'); vr = N('ShaderNodeMapRange'); vr.inputs[3].default_value = .80; vr.inputs[4].default_value = 1.05; L(w.outputs['Fac'], vr.inputs[0]); L(vr.outputs[0], hs.inputs['Value']); L(mx.outputs[2], hs.inputs['Color']); L(hs.outputs[0], b.inputs['Base Color'])
    b1, b2 = N('ShaderNodeBump'), N('ShaderNodeBump'); b1.inputs['Strength'].default_value = .5; b1.inputs['Distance'].default_value = .0025; b2.inputs['Strength'].default_value = .7; b2.inputs['Distance'].default_value = .006; L(w.outputs['Fac'], b1.inputs['Height']); L(h.outputs[0], b2.inputs['Height']); L(b1.outputs[0], b2.inputs['Normal']); L(b2.outputs[0], b.inputs['Normal']); b.inputs['Roughness'].default_value = .7; b.inputs['Specular IOR Level'].default_value = .35; b.inputs['Sheen Weight'].default_value = .06; return m
def uni(nom, c, r=.9): m, t, b, N, L = neuf(nom); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; return m
FIL, AME, DUV, CLOTH, THREAD = laine('Laine fil', 1.0, True), laine('Laine ame', .30, False), laine('Laine duvet', 1.05, True), ecusson(), uni('Fil couture', (.035, .037, .043), .6); MESH, ROOTS = {}, {}
def modele(style):
    S = STYLES[style]; d = build(style); d.pop('fibres'); d.pop('pompon', None); P, r, t, K = mailles(style, S); d['fil'] = brins(style + ' fil', P, r, t, K); F, r2, t2, K2 = duvet(style, S, P, K); d['duvet'] = brins(style + ' duvet', F, r2, t2, K2)
    if S.get('pom'): Q, r3, t3, K3, ctr, R = pompon(S); d['pompon'] = brins(style + ' pompon', Q, r3, t3, K3); bpy.ops.mesh.primitive_uv_sphere_add(radius=R * .66, location=ctr, segments=48, ring_count=24); o = bpy.context.object; d['coeur'] = o.data; o.data.transform(o.matrix_world); bpy.data.objects.remove(o)
    M = dict(corps=AME, revers=AME, coeur=AME, fil=FIL, duvet=DUV, pompon=FIL, ecusson=CLOTH, couture=THREAD)
    for n, x in d.items(): x.materials.clear(); x.materials.append(M[n])
    print('LAINE', style, 'brins', len(P) // K, 'points', len(P) + len(F)); return d
def hat(style, color):
    if (style, color) in ROOTS: return ROOTS[style, color]
    if style not in MESH: MESH[style] = modele(style)
    root = link(bpy.data.objects.new(f'{style} {color}', None))
    for part, d in MESH[style].items(): o = link(bpy.data.objects.new(f'{style} {color} {part}', d)); o.parent = root; o.color = (*TEINTE[color], 1)
    ROOTS[style, color] = root; return root
def stage(*items):
    use = {}
    for s, c, x, y, z, a, t in items: r = hat(s, c); use[s, c] = 1; r.location = (x, y, z + abs(math.sin(math.radians(t))) * 1.02 + .012); r.rotation_euler = (math.radians(-2), math.radians(t), math.radians(a))
    for k, r in ROOTS.items():
        for o in r.children: o.hide_render = o.hide_viewport = k not in use

# ================================================================ studio : nuit bleue, lumière rasante, halo derrière le produit
def fond(): # halo doux derrière le produit, sol presque noir
    m, t, b, N, L = neuf('Fond'); b.inputs['Base Color'].default_value = (.034, .039, .047, 1); b.inputs['Roughness'].default_value = .62; g = N('ShaderNodeNewGeometry'); s = N('ShaderNodeSeparateXYZ'); L(g.outputs['Position'], s.inputs[0])
    def mr(o, a, b_, c, d, k='SMOOTHSTEP'): r = N('ShaderNodeMapRange'); r.interpolation_type = k; L(o, r.inputs[0]); r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = a, b_, c, d; return r.outputs[0]
    def op(k, a, b_): r = N('ShaderNodeMath'); r.operation = k; L(a, r.inputs[0]); (L(b_, r.inputs[1]) if hasattr(b_, 'links') else setattr(r.inputs[1], 'default_value', b_)); return r.outputs[0]
    x = op('DIVIDE', s.outputs[0], HALO[0]); z = op('DIVIDE', op('SUBTRACT', s.outputs[2], HALO[2]), HALO[1]); d = op('SQRT', op('ADD', op('MULTIPLY', x, x), op('MULTIPLY', z, z)), 0); e = op('MULTIPLY', mr(d, 0, 1, 1, .10), mr(s.outputs[1], -1, 11, 0, 1)); b.inputs['Emission Color'].default_value = (.135, .180, .250, 1); L(op('MULTIPLY', e, HALO[3]), b.inputs['Emission Strength']); return m
HALO = (9 if 'laine-gamme' in VIEWS or 'laine-couleurs' in VIEWS else 6.5, 7, 3.2, 1.0)
vs, fs = [], []; prof = [(-24, 0)] + [(7 + math.sin(a) * 5, 5 - math.cos(a) * 5) for a in np.linspace(0, math.pi / 2, 24)] + [(12, 26)]
for i, (y, z) in enumerate(prof):
    vs += [(-40, y, z), (40, y, z)]
    if i: fs.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i))
me = bpy.data.meshes.new('Fond'); me.from_pydata(vs, [], fs); me.polygons.foreach_set('use_smooth', [True] * len(fs)); me.materials.append(fond()); link(bpy.data.objects.new('Fond', me))
def lampe(nom, loc, vers, size, power, c, sy=None, spread=180): l = bpy.data.lights.new(nom, 'AREA'); l.shape = 'RECTANGLE'; l.size = size; l.size_y = sy or size; l.energy = power; l.color = c; l.spread = math.radians(spread); o = link(bpy.data.objects.new(nom, l)); o['b'] = (*loc, *vers, size, sy or size, power); return o
LAMPES = [lampe('Principale', (-4.3, -3.1, 4.3), (0, 0, 1.0), 1.6, 900, (1, .965, .92)), lampe('Contre droite', (3.9, 2.5, 3.1), (0, 0, 1.1), .9, 900, (.78, .88, 1), 2.6), lampe('Contre gauche', (-3.9, 3.0, 2.4), (0, 0, 1.2), .8, 600, (.78, .88, 1), 2.4), lampe('Face', (2.8, -6.5, 1.8), (0, 0, .8), 3.4, 230, (.95, .97, 1))]
SANS = bpy.data.collections.new('Contres sans fond'); SANS.objects.link(bpy.data.objects['Fond']); SANS.collection_objects[0].light_linking.link_state = 'EXCLUDE' # les contre-jours n'éclairent que le produit
for o in LAMPES[1:3]: o.light_linking.receiver_collection = SANS
def rig(k=1, at=(0, 0, 0), p=1, halo=1):
    A = Vector(at)
    for o in LAMPES: b = list(o['b']); a, v = Vector(b[:3]), Vector(b[3:6]); o.location = A + a * k; o.rotation_euler = ((v - a) * k).to_track_quat('-Z', 'Y').to_euler(); o.data.size, o.data.size_y = b[6] * k, b[7] * k; o.data.energy = b[8] * k * k * p * (halo if o.name == 'Halo' else 1); o.visible_camera = False
w = sc.world = bpy.data.worlds.new('Studio'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .70, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .16
cam = link(bpy.data.objects.new('Camera', bpy.data.cameras.new('Camera'))); sc.camera = cam
def look(loc, at, lens=85): cam.location = loc; cam.rotation_euler = (Vector(at) - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.cycles.samples = SPP; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .02; sc.render.use_persistent_data = False; sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 4; sc.cycles.transmission_bounces = 4; sc.cycles_curves.shape = 'RIBBONS'
def solo(style, color, a=18, t=4, loc=(0, -8.8, 2.3), at=(.02, .05, 1.0)): rig(); stage((style, color, 0, 0, 0, a, t)); look(loc, at)
def zoom(style, color): rig(); stage((style, color, 0, 0, 0, 18, 4)); look((-1.7, -6.4, 2.0), (-.18, -.95, .74), 210)
def gamme(): rig(1.7, (0, 0, 0), 1.0, 1.1); stage(('classique', 'noir', -4.0, 0, 0, 20, 3), ('pecheur', 'sapin', -1.35, -.15, 0, 16, 3), ('pompon', 'blanc', 1.35, 0, 0, -12, -2), ('long', 'bordeaux', 4.05, 0, 0, -34, 0)); look((0, -31, 4.6), (.02, 0, 1.28), 98)
def couleurs(): rig(2.3, (0, 1.2, 0), 1.05); C = ('noir', 'cobalt', 'bordeaux', 'gris', 'moutarde', 'blanc', 'sapin', 'nuit'); X = (-4.0, -1.35, 1.35, 4.0); stage(*[('classique', c, X[i % 4], -1.9 if i < 4 else 4.7, 0, 16 - 9 * (i % 4), 0) for i, c in enumerate(C)]); look((0, -25, 13.5), (0, 1.25, .80), 82)
SHOTS = {'laine-cobalt': (lambda: solo('classique', 'cobalt'), 1, 1), 'laine-noir': (lambda: solo('classique', 'noir'), 1, 1), 'laine-detail': (lambda: zoom('classique', 'cobalt'), 1.5, 1), 'laine-pecheur': (lambda: solo('pecheur', 'sapin', 18, 3, (0, -8.0, 2.0), (.02, 0, .80)), 1, 1), 'laine-pompon': (lambda: solo('pompon', 'blanc', 18, 2, (0, -10.4, 2.4), (.02, .05, 1.36)), 1, 1), 'laine-long': (lambda: solo('long', 'bordeaux', 40, 0, (0, -9.6, 2.1), (.22, .1, 1.08)), 1, 1), 'laine-gamme': (gamme, 2, 1), 'laine-couleurs': (couleurs, 1.6, 1)}
for v_, c_, h_ in (('classique', 'cobalt', 1.0), ('pecheur', 'sapin', .80), ('pompon', 'blanc', 1.36), ('long', 'bordeaux', 1.12)): SHOTS['vignette-' + v_] = ((lambda v_=v_, c_=c_, h_=h_: solo(v_, c_, 40 if v_ == 'long' else 18, 0, (0, -13, h_ + 1.6), (.02, .05, h_))), 1, 1)
import time
DOSSIER = os.path.join(HERE, 'essais') if '--essai' in sys.argv else OUT; os.makedirs(DOSSIER, exist_ok=True)
for v in VIEWS:
    f, rx, ry = SHOTS[v]; t0 = time.time(); f(); t1 = time.time(); sc.render.resolution_x, sc.render.resolution_y = int(SIZE * rx), int(SIZE * ry); sc.render.film_transparent = bpy.data.objects['Fond'].hide_render = v.startswith('vignette'); sc.render.image_settings.color_mode = 'RGBA' if v.startswith('vignette') else 'RGB'; sc.render.filepath = os.path.join(DOSSIER, v + '.png'); bpy.ops.render.render(write_still=True); print('RENDU', v, 'modele', round(t1 - t0), 's rendu', round(time.time() - t1), 's')
if '--save' in sys.argv: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'laine-noverr.blend'), compress=True); print('BLEND')
print('FINI')
