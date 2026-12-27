"""Convertit les quatre bonnets pour le navigateur : géométrie allégée, ombres de contact calculées, fibres.
blender -b --factory-startup --python temps_reel.py -- classique,pecheur,pompon,long"""
import os, sys, json, math
H_ = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(H_, 'collection.py'), encoding='utf8').read(); src = src[:src.index('# ================================================================ matières')]
def q(a, b, n=1):
    global src
    if src.count(a) != n: raise SystemExit(f'X {src.count(a)} {a}')
    src = src.replace(a, b)
q("nr=116, row=.040, sub=8, per=5", "nr=116, row=.040, sub=6, per=1", 2); q("nr=76, row=.056, sub=12, per=12", "nr=76, row=.056, sub=6, per=4"); q("nr=60, row=.074, sub=15, per=15", "nr=60, row=.074, sub=8, per=4")
q("        if S['knit']: h = h +", "        NRIB = normals(P + N * (small * h)[..., None]); GR[name] = dict(U=U, V=V, sub=sub, rangs=length / S['row'], n=NRIB)\n        if S['knit']: h = h +")
q("M = 360;", "M = 168;"); q("np.linspace(0, .88, 26)", "np.linspace(0, .88, 9)"); q("cu.bevel_resolution = 2", "cu.bevel_resolution = 0"); q("m = 20000;", "m = 15000;"); q("    cu = bpy.data.curves.new(key + ' fibres'", "    GR[key + ' fibres'] = (a, b, c, N[i])\n    cu = bpy.data.curves.new(key + ' fibres'")
q("TT = (.35, .6, .8, .94, 1.0); RR = (.007, .010, .0135, .0145, .0085); C6 = 6", "TT = (.45, .92, 1.0); RR = (.009, .0150, .0088); C6 = 5")
q("+ [((L - 1) * C6, (L - 1) * C6 + 1, (L - 1) * C6 + 2, (L - 1) * C6 + 3), ((L - 1) * C6, (L - 1) * C6 + 3, (L - 1) * C6 + 4, (L - 1) * C6 + 5)]", "+ [((L - 1) * C6, (L - 1) * C6 + 1, (L - 1) * C6 + 2, (L - 1) * C6 + 3)]")
GR = {}; __file__ = os.path.join(H_, 'collection.py'); clefs = sys.argv[sys.argv.index('--') + 1].split(','); exec(compile(src, 'collection', 'exec'))
DEST = os.path.join(H_, '..', 'docs', 'bonnets'); os.makedirs(DEST, exist_ok=True); B0, B1 = -1.7, 3.3
sc.cycles.samples = 48; w = sc.world = bpy.data.worlds.new('w'); w.light_settings.distance = .55
gris = bpy.data.materials.new('g')
for key in clefs:
    parts = build(key); obs = {}
    for n, d in parts.items():
        if n == 'fibres': continue
        o = link(bpy.data.objects.new(n, d))
        if n == 'couture': dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); o = link(bpy.data.objects.new(n, me)); d = me
        d.materials.clear(); d.materials.append(gris); d.color_attributes.new('ao', 'FLOAT_COLOR', 'POINT'); d.color_attributes.active_color_index = 0; obs[n] = o
    for o in bpy.data.objects: o.select_set(o.name in [x.name for x in obs.values()])
    bpy.context.view_layer.objects.active = obs['corps']; bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
    tete, blob, pos = {'min': B0, 'max': B1, 'pieces': {}}, [], 0
    def ecrire(a):
        global pos
        b = a.tobytes(); b += b'\0' * (-len(b) % 4); o = pos; blob.append(b); pos += len(b); return o
    quant = lambda P: np.clip((P - B0) / (B1 - B0) * 65535 + .5, 0, 65535).astype('<u2')
    def sommets(P, N, A): return {'n': len(P), 'pos': ecrire(np.c_[quant(P), np.zeros(len(P), '<u2')]), 'nor': ecrire(np.c_[np.round(N * 127).astype('i1'), np.zeros(len(P), 'i1')]), 'ao': ecrire(np.clip(A * 255, 0, 255).astype('u1'))}
    for n, o in obs.items():
        d = o.data; m = len(d.vertices); P = np.empty(m * 3, 'f'); d.vertices.foreach_get('co', P); P = P.reshape(-1, 3); C = np.empty(m * 4, 'f'); d.color_attributes[0].data.foreach_get('color', C); A = C.reshape(-1, 4)[:, 0]
        if n in ('corps', 'revers'):
            g = GR[f'{key} {n}']; U, V = g['U'], g['V']; col = np.r_[np.arange(U), 0]; P = P.reshape(V, U, 3)[:, col].reshape(-1, 3); N = g['n'][:, col].reshape(-1, 3); A = A.reshape(V, U)[:, col].ravel()
            tete['pieces'][n] = {**sommets(P, N, A), 'U': U + 1, 'V': V, 'sub': g['sub'], 'rangs': g['rangs']}
        else:
            N = np.empty(m * 3, 'f'); d.vertices.foreach_get('normal', N); N = N.reshape(-1, 3)
            if n == 'pompon': S_ = STYLES[key]; c = P.mean(0); s = P - c; r = np.linalg.norm(s, axis=1, keepdims=True); N = N * .55 + s / r * .75; N /= np.linalg.norm(N, axis=1, keepdims=True); A = A * (.35 + .65 * np.clip((r[:, 0] / S_['pom'] - .45) / .5, 0, 1))
            d.calc_loop_triangles(); T3 = np.empty(len(d.loop_triangles) * 3, 'i4'); d.loop_triangles.foreach_get('vertices', T3); T3 = T3.reshape(-1, 3); T3 = T3[(T3[:, 0] != T3[:, 1]) & (T3[:, 1] != T3[:, 2]) & (T3[:, 0] != T3[:, 2])]; e = sommets(P, N, A); e['ind'] = ecrire(T3.astype('<u4').ravel()); e['nind'] = int(T3.size)
            if n == 'ecusson':
                uv = np.zeros((m, 2), 'f'); l = d.uv_layers[0].data
                for lp in d.loops: uv[lp.vertex_index] = l[lp.index].uv
                e['uv'] = ecrire(uv.astype('<f4'))
            tete['pieces'][n] = e
    a, b, c, N = GR[key + ' fibres']; F = np.stack([a, b, b, c], 1).reshape(-1, 3); tete['pieces']['fibres'] = sommets(F, np.repeat(N, 4, 0), np.tile([1., .75, .75, .25], len(a)))
    j = json.dumps(tete, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); open(os.path.join(DEST, key + '.bin'), 'wb').write(len(j).to_bytes(4, 'little') + j + b''.join(blob))
    print('EXPORT', key, round(os.path.getsize(os.path.join(DEST, key + '.bin')) / 1e6, 2), 'Mo', {n: v['n'] for n, v in tete['pieces'].items()}, 'ao', round(float(A.min()), 2))
    for o in obs.values(): bpy.data.objects.remove(o)
# maille : relief (R), orientation (GB) ; écusson
n = T.shape[0]; gx = (np.roll(T, -1, 1) - np.roll(T, 1, 1)) * n / 2; gy = (np.roll(T, -1, 0) - np.roll(T, 1, 0)) * n / 2
def sauver(a, nom): h, w_ = a.shape[:2]; i = bpy.data.images.new(nom, w_, h, is_data=True); i.pixels.foreach_set(np.dstack([a, np.ones((h, w_))]).astype('f').ravel()); i.filepath_raw = os.path.join(DEST, nom + '.png'); i.file_format = 'PNG'; i.save()
if 'classique' in clefs:
    G = 12; print('PENTE', np.abs(gx).max().round(1), np.abs(gy).max().round(1)); sauver(np.dstack([T, np.clip(gx / G / 2 + .5, 0, 1), np.clip(gy / G / 2 + .5, 0, 1)]), 'maille')
    i = bpy.data.images.load(os.path.join(H_, 'ecusson-montagne.png')); i.scale(1024, 427); i.filepath_raw = os.path.join(DEST, 'ecusson.png'); i.file_format = 'PNG'; i.save()
