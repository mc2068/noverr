"""Cuit la nouvelle laine (vrais brins) en une petite texture qui se répète : 4 côtes x 16 rangs, pour le navigateur.
R = ombre entre les brins, GB = orientation des brins. blender -b --factory-startup --python tuile.py"""
import os, sys, math
H_ = os.path.dirname(os.path.abspath(__file__)); s = open(os.path.join(H_, 'laine.py'), encoding='utf8').read(); s = s[:s.rindex('# ================================================================ matières')]
for a, b in (("W = TAU * 1.08 / S['nr']", "W = S['W']"),):
    assert s.count(a) == 1, a; s = s.replace(a, b)
sys.argv = sys.argv[:1] + ['--', 'x', '64', '512']; __file__ = os.path.join(H_, 'laine.py'); exec(compile(s, 'laine', 'exec'))
C, R, W, ROW = 4, 16, .0585, .040
S = dict(nr=C, row=ROW, W=W, knit=0, rib=.0125, cuff=[(1, 0)], body=[(1, 0)], patch=(.01, 0)); GR.clear(); GR['plat revers'] = dict(rangs=R, U=C * 6, V=2, sub=6, small=np.ones(2))
def poser(g, S, uu, vv, off): c = np.cos(TAU * (uu - .5)); return np.stack([uu * W, vv * ROW, S['rib'] * np.sign(c) * np.abs(c) ** .7 + off], -1), None
P, r, t, K = mailles('plat', S); n = len(P); L_, H = C * W, R * ROW; print('BRINS', n // K)
P = np.vstack([P + (i * L_, j * H, 0) for i in (-1, 0, 1) for j in (-1, 0, 1)]); r = np.tile(r, 9); t = np.tile(t, 9)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
fil = link(bpy.data.objects.new('fil', brins('fil', P, r, t, K)))
x = np.linspace(-L_, 2 * L_, 12 * C * 3 + 1); c = np.cos(TAU * (x / W - .5)); z = S['rib'] * np.sign(c) * np.abs(c) ** .7 - .012; vs = [(a, y, b) for a, b in zip(x, z) for y in (-H, 2 * H)]; me = bpy.data.meshes.new('ame'); me.from_pydata(vs, [], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(x) - 1)]); ame = link(bpy.data.objects.new('ame', me))
def mat(nom, f): m = bpy.data.materials.new(nom); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links.new; N.remove(N['Principled BSDF']); f(N, L, N['Material Output'].inputs[0]); return m
def dif(v, att):
    def f(N, L, out):
        d = N.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (v, v, v, 1); L(d.outputs[0], out)
        if att: a = N.new('ShaderNodeAttribute'); a.attribute_name = 'ton'; m = N.new('ShaderNodeMath'); m.operation = 'MULTIPLY'; m.inputs[1].default_value = v; L(a.outputs['Fac'], m.inputs[0]); L(m.outputs[0], d.inputs[0])
    return f
def nrm(N, L, out): g = N.new('ShaderNodeNewGeometry'); a = N.new('ShaderNodeVectorMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = a.inputs[2].default_value = (.5, .5, .5); e = N.new('ShaderNodeEmission'); L(g.outputs['Normal'], a.inputs[0]); L(a.outputs[0], e.inputs[0]); L(e.outputs[0], out)
cam = link(bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))); cam.data.type = 'ORTHO'; cam.data.ortho_scale = max(L_, H); cam.location = (L_ / 2, H / 2, 1); sc.camera = cam
w = sc.world = bpy.data.worlds.new('ciel'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1)
RX, RY = 512, 1024; sc.render.resolution_x, sc.render.resolution_y = RX, RY; sc.render.pixel_aspect_x = 1; k = (L_ / RX) / (H / RY); sc.render.pixel_aspect_x, sc.render.pixel_aspect_y = (k, 1) if k >= 1 else (1, 1 / k)
sc.view_settings.view_transform = 'Raw'; sc.cycles_curves.shape = 'THICK'; sc.cycles.use_denoising = False; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '32'; E = os.path.join(H_, 'essais')
def rendre(nom, a, b, spp):
    for o, m in ((fil, a), (ame, b)): o.data.materials.clear(); o.data.materials.append(m)
    sc.cycles.samples = spp; sc.render.filepath = os.path.join(E, nom + '.exr'); bpy.ops.render.render(write_still=True); i = bpy.data.images.load(sc.render.filepath); i.colorspace_settings.name = 'Non-Color'; p = np.empty(RX * RY * 4, 'f'); i.pixels.foreach_get(p); os.remove(sc.render.filepath); return p.reshape(RY, RX, 4)
lum = rendre('t-lum', mat('l', dif(.8, True)), mat('l2', dif(.2, False)), 256)[..., 0]; no = rendre('t-nor', mat('n', nrm), mat('n', nrm), 64)[..., :3] * 2 - 1
nx = no[..., 0] - no[..., 0].mean(0, keepdims=True); ny = no[..., 1] - no[..., 1].mean(); print('LUM', lum.min().round(3), lum.mean().round(3), np.percentile(lum, 99).round(3), 'N', nx.std().round(3), ny.std().round(3), 'bord', np.abs(lum[:, 0] - lum[:, -1]).mean().round(3), np.abs(lum[0] - lum[-1]).mean().round(3), 'voisin', np.abs(lum[:, 100] - lum[:, 101]).mean().round(3))
v = np.clip(lum / np.percentile(lum, 99), 0, 1); a = np.dstack([v, np.clip(nx * .5 + .5, 0, 1), np.clip(ny * .5 + .5, 0, 1), np.ones_like(v)]).astype('f')
D = os.path.join(H_, '..', 'docs', 'bonnets'); i = bpy.data.images.new('laine', RX, RY, is_data=True); i.pixels.foreach_set(a.ravel()); i.filepath_raw = os.path.join(D, 'laine.png'); i.file_format = 'PNG'; i.save(); print('TUILE', os.path.getsize(i.filepath_raw) // 1024, 'Ko')
