// Le bonnet choisi : il surgit de l'œil du grimpeur, puis tourne devant les montagnes. On le manipule, on change de modèle et de couleur.
import * as THREE from 'three';
import { vue } from './accueil/accueil.js';
import { ajouter, ouvrir, ouvert } from './panier.js';
const D = 'bonnets/', $ = s => document.querySelector(s), { clamp, damp, lerp, degToRad: rad } = THREE.MathUtils;
const MODELES = {
  classique: { nom: 'Classique', prix: 129, teinte: 'cobalt', texte: 'Côtes fines et large revers. Il va avec tout, tous les jours.', haut: 2.12, relief: .0085, tuile: [.0552, .040] },
  pecheur: { nom: 'Pêcheur', prix: 119, teinte: 'sapin', texte: 'Court, posé au-dessus des oreilles, en grosse maille.', haut: 1.66, taille: 1.08, relief: .013, tuile: [.0845, .056] },
  pompon: { nom: 'Pompon', prix: 149, teinte: 'blanc', texte: 'La maille la plus épaisse, pour les jours de neige.', haut: 2.80, taille: .80, relief: .018, tuile: [.108, .074] },
  long: { nom: 'Long', prix: 139, teinte: 'bordeaux', texte: 'Sans revers, il retombe souplement vers l’arrière.', haut: 2.36, taille: .90, relief: .008, tuile: [.0552, .040] },
};
const COULEURS = { cobalt: ['Bleu cobalt', '#1d4397'], noir: ['Noir', '#1e1f24'], blanc: ['Blanc cassé', '#ebe6da'], gris: ['Gris pierre', '#808286'], nuit: ['Bleu nuit', '#161f42'], sapin: ['Vert sapin', '#1c4a34'], bordeaux: ['Bordeaux', '#6b1426'], moutarde: ['Jaune moutarde', '#c79c1c'] };
const calme = matchMedia('(prefers-reduced-motion:reduce)').matches, tactile = matchMedia('(pointer:coarse)').matches;
const entree = $('.scene'), toile = $('.bonnet'), info = $('.attente'), corps = document.body.classList, doux = THREE.MathUtils.smoothstep;

/* ---------------------------------------------------------------- lumière : le produit seul dans le noir */
const rendu = new THREE.WebGLRenderer({ canvas: toile, antialias: true, alpha: true, powerPreference: 'high-performance' });
rendu.toneMapping = THREE.NeutralToneMapping; rendu.toneMappingExposure = 1; rendu.shadowMap.enabled = true; rendu.shadowMap.type = THREE.PCFShadowMap;
const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(20, 1, 1, 30);
const cle = new THREE.DirectionalLight('#fff3e4', 4.6), bordD = new THREE.DirectionalLight('#a9cdff', 7.5), bordG = new THREE.DirectionalLight('#7fb0ff', 4.2), face = new THREE.DirectionalLight('#dfe9ff', .5), ciel = new THREE.HemisphereLight('#b9d2f5', '#3a4a60', .8);
// la lumière suit l'heure du décor : soleil ou lune à gauche, ciel, contre-jours
const HEURES = { classique: ['#f3f4ff', '#a9cdff', '#b9d2f5'], pecheur: ['#ffeadf', '#ffd2c6', '#d3cbe4'], pompon: ['#fff6ea', '#dfeaff', '#e2ecfa'], long: ['#ffe6cd', '#ffc096', '#c9bcc4'] };
bordD.position.set(4.2, 2.6, -3.6); bordG.position.set(-4.6, 1.0, -3.0); face.position.set(1.5, .2, 6);
cle.castShadow = true; cle.shadow.mapSize.set(tactile ? 1024 : 2048, tactile ? 1024 : 2048); Object.assign(cle.shadow.camera, { left: -1.8, right: 1.8, top: 1.9, bottom: -1.9, near: 1, far: 14 }); cle.shadow.bias = -.0006; cle.shadow.normalBias = .022; cle.shadow.radius = 4; cle.shadow.intensity = .85;
scene.add(cle, bordD, bordG, face, ciel);

/* ---------------------------------------------------------------- matières */
const chargeurT = new THREE.TextureLoader(), tex = (f, srgb) => chargeurT.loadAsync(D + f).then(t => { t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; else { t.wrapS = t.wrapT = THREE.RepeatWrapping; } return t; });
// la laine éclairée paraît plus vive que son nuancier : saturation et valeur corrigées
const JUSTE = { cobalt: [.80, .74], noir: [.15, 1.7], blanc: [1, 1.1], nuit: [.85, 1.1], sapin: [.88, 1], bordeaux: [.9, .95], moutarde: [.9, .9] };
const lainage = id => { const c = new THREE.Color(COULEURS[id][1]), [a, v] = JUSTE[id] ?? [1, 1], g = .25 * c.r + .65 * c.g + .1 * c.b; return c.setRGB(...[c.r, c.g, c.b].map(x => Math.max(0, g + (x - g) * a) * v)); };
// temps qu'il fait : vent (direction dans le repère du bonnet) et neige déposée
const temps = { uVent: { value: new THREE.Vector3() }, uT: { value: 0 }, uNeige: { value: 0 } };
const VENT = `uniform vec3 uVent; uniform float uT;
vec3 souffle(vec3 p, float bout){ if (dot(uVent, uVent) < 1e-6) return vec3(0.); vec3 q = p * 5. - 1.7; float h = smoothstep(.7, 3.0, q.z), f = sin(uT*5.1 + q.x*2.3 + q.z*1.7)*.6 + sin(uT*8.7 + q.y*5. - q.z*3.)*.4; return uVent * (h*h*(.20 + .07*f) + bout*(.030 + .035*f)) / 5.; }`;
const BRUIT = `float hb(vec3 p){ return fract(sin(dot(p, vec3(12.9, 78.2, 37.7))) * 43758.5); }
float bruit(vec3 p){ vec3 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(mix(hb(i),hb(i+vec3(1,0,0)),f.x),mix(hb(i+vec3(0,1,0)),hb(i+vec3(1,1,0)),f.x),f.y),mix(mix(hb(i+vec3(0,0,1)),hb(i+vec3(1,0,1)),f.x),mix(hb(i+vec3(0,1,1)),hb(i+vec3(1,1,1)),f.x),f.y),f.z); }`;
const teinte = { uC: { value: new THREE.Color(COULEURS.cobalt[1]) }, uK: { value: .4 }, uMaille: { value: null } };
const lum = c => .3 * c.r + .6 * c.g + .1 * c.b, creux = c => .30 + .32 * Math.min(1, lum(c) / .6);
function laine(m, pompon) {
  const t = new THREE.MeshPhysicalMaterial({ roughness: 1, specularIntensity: .25, sheen: .42, sheenRoughness: .5, side: pompon ? THREE.FrontSide : THREE.DoubleSide });
  const u = { ...teinte, ...temps, uRelief: { value: m.relief }, uTuile: { value: new THREE.Vector2(...m.tuile) } }; t.sheenColor = new THREE.Color(1, 1, 1); t.userData.u = u;
  t.onBeforeCompile = s => {
    Object.assign(s.uniforms, u);
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nattribute float ao; varying float vAo; varying vec2 vM; varying vec3 vP; uniform float uNeige; ${VENT}\n${BRUIT}`).replace('#include <begin_vertex>', `#include <begin_vertex>\nvP = position * 5. - 1.7; if (uNeige > .001) { float up = normalize(mat3(modelMatrix) * objectNormal).y; transformed += objectNormal * uNeige * smoothstep(.35, .95, up + (bruit(vP * 6.) - .5) * .5) * ${pompon ? '.012' : '.0075'}; } if (dot(uVent, uVent) > 1e-6) { transformed += souffle(position, ${pompon ? 'ao * .9' : '0.'}); } vAo = ao; vM = ${pompon ? 'vec2(0.)' : 'uv'};`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
varying float vAo; varying vec2 vM; varying vec3 vP; uniform float uNeige; ${BRUIT}
uniform vec3 uC; uniform float uK, uRelief; uniform vec2 uTuile; uniform sampler2D uMaille;
float hz(vec2 p){ return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5); }`)
      .replace('#include <color_fragment>', pompon ? 'diffuseColor.rgb = uC * mix(.26, 1.30, vAo);' : `
vec3 mm = texture2D(uMaille, vM / vec2(4., 16.)).rgb; float ch = hz(floor(vM)), nu = .5 + .5 * sin(vM.x * .31 + 2. * sin(vM.y * .17));
diffuseColor.rgb = uC * mix(uK * .55, 1.30, mm.r) * mix(.96, 1.04, ch) * mix(.94, 1.05, nu) * mix(.16, 1., smoothstep(.0, .85, vAo)); if (!gl_FrontFacing) diffuseColor.rgb *= .25;`)
      .replace('#include <normal_fragment_maps>', (pompon ? '' : `
vec3 pv = -vViewPosition, dx = dFdx(pv), dy = dFdy(pv); vec2 ux = dFdx(vM), uy = dFdy(vM); float det = ux.x * uy.y - uy.x * ux.y;
if (abs(det) > 1e-9) { vec3 Tu = (dx * uy.y - dy * ux.y) / det, Tv = (dy * ux.x - dx * uy.x) / det; vec2 g = (mm.gb * 2. - 1.) * .85;
  normal = normalize(normal + normalize(Tu) * g.x + normalize(Tv) * g.y); }`) + `
if (uNeige > .001 && gl_FrontFacing) { // la neige tient sur ce qui regarde le ciel, d'abord entre les mailles
  float up = inverseTransformDirection(nonPerturbedNormal, viewMatrix).y, d = up * .8 + (bruit(vP * 7.) - .5) * .55 + (bruit(vP * 31.) - .5) * .30 + (${pompon ? 'vAo' : 'mm.r'} - .5) * .22, s = mix(1.25, .30, uNeige), ng = smoothstep(s, s + .10, d);
  diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.80, .87, .95) * (.88 + .16 * bruit(vP * 60.)), ng); normal = normalize(mix(normal, nonPerturbedNormal, ng * .75)); }`)
      .replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\n{ float oc = mix(.35, 1., vAo); reflectedLight.indirectDiffuse *= oc; sheenSpecularDirect *= oc * mix(uC + .18, vec3(1.), .12); sheenSpecularIndirect *= oc * uC; }');
  };
  t.customProgramCacheKey = () => 'laine' + pompon; return t;
}
const fibre = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { ...teinte, ...temps, uCle: { value: new THREE.Vector3() }, uD: { value: bordD.position.clone().normalize() }, uG: { value: bordG.position.clone().normalize() } },
  vertexShader: VENT + 'attribute float ao; varying float a; varying float l, r; uniform vec3 uCle, uD, uG; void main(){ vec3 n = normalize(mat3(modelMatrix) * normal); vec4 v = modelViewMatrix * vec4(position + souffle(position, 1.-ao),1.); l = max(dot(n,uCle),0.)*1.1+.08; r = pow(max(dot(n,uD),0.),1.)*1.3+max(dot(n,uG),0.)*.8; float bord = 1.-abs(dot(normalize(normalMatrix*normal), normalize(-v.xyz))); a = ao * mix(.16,.62,bord*bord); gl_Position = projectionMatrix * v; }',
  fragmentShader: 'uniform vec3 uC; varying float a, l, r; void main(){ vec3 c = (uC*.95+.02)*l + (uC*.8+.05)*vec3(.72,.86,1.)*r; gl_FragColor = vec4(c, a); #include <tonemapping_fragment>\n#include <colorspace_fragment>\n }'.replace('; #include', ';\n#include') });
let ecusson, fil;

/* ---------------------------------------------------------------- lecture des modèles */
const faits = {};
async function lire(id, avance) {
  const r = await fetch(D + id + '.bin'); if (!r.ok) throw Error(id + ' introuvable'); const total = +r.headers.get('content-length') || 2e6, lecteur = r.body.getReader(), morceaux = []; let n = 0;
  for (;;) { const { done, value } = await lecteur.read(); if (done) break; morceaux.push(value); n += value.length; avance?.(Math.min(1, n / total)); }
  const o = new Uint8Array(n); let i = 0; for (const m of morceaux) { o.set(m, i); i += m.length; } return o.buffer;
}
function construire(id, buf) {
  const m = MODELES[id], pieces = {}, L = new DataView(buf).getUint32(0, true), t = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, L))), base = 4 + L, k = (t.max - t.min), g = new THREE.Group(), axe = new THREE.Group();
  const mat = laine(m, false), poil = id === 'pompon' ? laine(m, true) : null;
  for (const [nom, p] of Object.entries(t.pieces)) {
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(new Uint16Array(buf, base + p.pos, p.n * 4), 4), 3, 0, true));
    geo.setAttribute('normal', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(new Int8Array(buf, base + p.nor, p.n * 4), 4), 3, 0, true)); geo.setAttribute('ao', new THREE.BufferAttribute(new Uint8Array(buf, base + p.ao, p.n), 1, true));
    if (p.U) {
      const uv = new Float32Array(p.n * 2), ind = new Uint32Array((p.U - 1) * (p.V - 1) * 6); let i = 0;
      for (let v = 0; v < p.V; v++) for (let u = 0; u < p.U; u++) { uv[2 * (v * p.U + u)] = u / p.sub + .5; uv[2 * (v * p.U + u) + 1] = v * p.rangs / (p.V - 1); }
      for (let v = 0; v < p.V - 1; v++) for (let u = 0; u < p.U - 1; u++) { const a = v * p.U + u, b = a + 1, c = b + p.U, d = a + p.U; ind[i++] = a; ind[i++] = b; ind[i++] = c; ind[i++] = a; ind[i++] = c; ind[i++] = d; }
      geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); geo.setIndex(new THREE.BufferAttribute(ind, 1));
    } else { geo.setAttribute('uv', new THREE.BufferAttribute(p.uv !== undefined ? new Float32Array(buf, base + p.uv, p.n * 2) : new Float32Array(p.n * 2), 2)); if (p.nind) geo.setIndex(new THREE.BufferAttribute(new Uint32Array(buf, base + p.ind, p.nind), 1)); }
    const o = nom === 'fibres' ? new THREE.LineSegments(geo, fibre) : new THREE.Mesh(geo, nom === 'ecusson' ? ecusson : nom === 'couture' ? fil : nom === 'pompon' ? poil : mat);
    pieces[nom] = geo; o.frustumCulled = false; if (nom !== 'fibres' && nom !== 'couture') o.castShadow = o.receiveShadow = true; axe.add(o);
  }
  // Blender : z vers le haut, face vers -y ; ici : y vers le haut, face vers la caméra
  axe.scale.setScalar(k); axe.position.setScalar(t.min); const pivot = new THREE.Group(); pivot.add(axe, etiquette(pieces, t.min, k)); g.userData.pivot = pivot; pivot.rotation.x = -Math.PI / 2; pivot.position.y = -m.haut / 2; g.add(pivot); g.scale.setScalar(m.taille ?? 1); g.visible = false; plateau.add(g); return faits[id] = g;
}
// petite étiquette NOVERR cousue à l'arrière, visible quand un prénom prend la place de la marque
function etiquette(pieces, min, k) {
  const lit = g => { const a = g.attributes.position.data.array, r = []; for (let i = 0; i < a.length; i += 4) r.push([a[i] / 65535 * k + min, a[i + 1] / 65535 * k + min, a[i + 2] / 65535 * k + min]); return r; };
  const zc = lit(pieces.ecusson).reduce((s, v, i, t) => s + v[2] / t.length, 0), W = .34, H = .125, J = 6, I = 14, R = new Float32Array(J + 1); for (const [x, y, z] of lit(pieces.revers ?? pieces.corps)) if (y > 0 && Math.abs(x) < W * .6) { const j = Math.round(((z - zc) / H + .5) * J); if (j >= 0 && j <= J) R[j] = Math.max(R[j], y / Math.sqrt(1 - Math.min(.5, (x / 1.1) ** 2))); }
  const P = [], UV = [], F = []; for (let j = 0; j <= J; j++) for (let i = 0; i <= I; i++) { const x = (.5 - i / I) * W; P.push(x, (R[j] || Math.max(...R)) * Math.sqrt(1 - (x / 1.1) ** 2) + .010, zc + (j / J - .5) * H); UV.push(i / I, j / J); if (i < I && j < J) { const a = j * (I + 1) + i; F.push(a, a + 1, a + I + 2, a, a + I + 2, a + I + 1); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(UV, 2)); g.setIndex(F); g.computeVertexNormals(); const o = new THREE.Mesh(g, marque); o.receiveShadow = true; return o;
}
const plateau = new THREE.Group(); scene.add(plateau);
const flocons = (() => { const n = tactile ? 380 : 760, a = new Float32Array(n * 3).map(() => Math.random()), g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(a, 3));
  const o = new THREE.Points(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { t: { value: 0 }, dep: { value: new THREE.Vector2() }, dose: { value: 0 }, h: { value: 800 } },
    vertexShader: 'uniform float t, dose, h; uniform vec2 dep; varying float a; void main(){ vec3 s = position; float v = .5 + s.z; vec3 q = vec3(fract(s.x + dep.x*v + .012*sin(t*.7+s.y*40.)), fract(s.y - dep.y*v), s.z); a = step(fract(s.x*91.7), dose) * smoothstep(0.,.08,q.y) * smoothstep(1.,.9,q.y) * mix(.35,.8,fract(s.y*57.)); vec4 m = modelViewMatrix * vec4((q.x-.5)*9., (q.y-.5)*5.4, (s.z-.5)*7., 1.); gl_Position = projectionMatrix * m; gl_PointSize = h * mix(.05,.12,fract(s.x*33.)) / -m.z; }',
    fragmentShader: 'varying float a; void main(){ float d = length(gl_PointCoord-.5)*2.; gl_FragColor = vec4(vec3(.93,.96,1.), a*smoothstep(1.,.15,d)); }' })); o.frustumCulled = false; if (!calme) scene.add(o); o.material.uniforms.objet = o; return o.material.uniforms; })();
const DOSE = { classique: .19, pecheur: .11, pompon: .42, long: .09 };
// la neige secouée : une gerbe qui part quand le bonnet tourne vite
const gerbe = (() => { const n = 320, g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3).map(() => Math.random()), 3)); const u = { age: { value: 9 }, dose: { value: 0 }, sens: { value: 1 }, h: { value: 800 } };
  const o = new THREE.Points(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: u, vertexShader: 'uniform float age, dose, sens, h; varying float a; void main(){ vec3 s = position; float g = s.x*6.2832, v = .6+1.5*fract(s.x*71.3), e = (1.-exp(-1.6*age))/1.6; vec3 r = vec3(cos(g),0.,sin(g)), q = r*mix(.55,1.05,s.z) + vec3(0.,mix(-.1,1.05,s.y*s.y*.4+.6-.5*s.z),0.) + (r*.8 + vec3(-sin(g),0.,cos(g))*-1.5*sens + vec3(0.,.55*s.y,0.))*v*e; q.y -= 1.5*age*age; a = step(fract(s.y*53.), dose)*(1.-smoothstep(.5,1.5,age)); vec4 m = viewMatrix*vec4(q,1.); gl_Position = projectionMatrix*m; gl_PointSize = h*mix(.05,.17,fract(s.z*37.))/-m.z; }', fragmentShader: 'varying float a; void main(){ gl_FragColor = vec4(vec3(.93,.96,1.), a*smoothstep(1.,.25,length(gl_PointCoord-.5)*2.)); }' })); o.frustumCulled = false; o.visible = false; scene.add(o); u.objet = o; return u; })();
const obtenir = (id, avance) => faits[id] ??= lire(id, avance).then(b => construire(id, b));

/* ---------------------------------------------------------------- mouvement */
const etat = window.produit = { modele: 'classique', couleur: 'cobalt', angle: rad(-24), penche: 0, vitesse: 0, ips: 0, pret: false, tour: 1, arrive: 0, vol: 1, neige: false, vent: false, loupe: false, texte: '' };
const viser = q => setTimeout(() => $(q).focus({ preventScroll: true }), 80);
let affiche = null, demande = 'classique', saisi = null, lache = -1e9, elan = 0, finesse = Math.min(devicePixelRatio, tactile ? 1.75 : 2), bas = 0, force = 0, loupe = 0, angleAvant = 0, vite = 0, cumul = 0, nb = 0, t0 = 0, cadre = 1;
const souris = { x: 0, y: 0 }, lisse = { x: 0, y: 0 }, quat = new THREE.Quaternion(), tmp = new THREE.Color(), neutre = new THREE.Color('#e6ecf8'), cible = new THREE.Color(COULEURS.cobalt[1]);
const auto = a => calme ? 0 : .50 * (1 - .52 * Math.cos(a));   // plus lent quand l'écusson est de face
function taille() {
  const l = entree.clientWidth, h = entree.clientHeight, haut = l / h < .9; rendu.setPixelRatio(finesse); rendu.setSize(l, h, false); camera.aspect = l / h;
  // le bonnet occupe presque toute la hauteur, décalé à droite du titre (au centre en haut sur téléphone)
  const vue = haut ? Math.max(4.7, 2.95 * h / l) : Math.max(3.55, 5.6 * h / l); etat.vue = vue; camera.fov = 20; camera.position.set(0, .62, vue / 2 / Math.tan(rad(10))); camera.lookAt(0, 0, 0);
  place = [haut ? 0 : -l * .17, haut ? h * .168 : -h * .015, l, h]; cadrer(1); flocons.h.value = gerbe.h.value = h * finesse;
}
let place, point = [0, 0];
const cadrer = c => { const [x, y, l, h] = place, z = 1 + 2.7 * loupe, i = 1 - 1 / z; camera.setViewOffset(l, h, x * c + point[0] * i, y * c + point[1] * i, l / z, h / z); camera.updateProjectionMatrix(); }; // au centre de l'œil, puis à côté du texte
function image(t) {
  const brut = Math.min(.1, (t - t0) / 1000 || 0), dt = Math.min(brut, .05); t0 = t; if (!etat.pret) return;
  const p = vue.p, dedans = p > .55; if (corps.contains('arrive') !== (p > .93 && !!vue.but)) { corps.toggle('arrive', p > .93 && !!vue.but); if (vue.but) viser('h2'); }
  if (!vue.but && p < .16 && corps.contains('dedans')) { corps.remove('dedans'); viser(`.portes [value=${demande}]`); } // le titre revient une fois sorti de l'œil
  if (toile.style.visibility !== (dedans ? 'visible' : '')) toile.style.visibility = dedans ? 'visible' : ''; if (!dedans) return;
  if (etat.modele === demande && affiche) { etat.arrive = Math.min(1, etat.arrive + dt / .6); } corps.toggle('attend', p === 1 && !affiche);
  const sortie = calme ? 1 : doux(p, .58, .97), entre = sortie * (affiche ? 1 - (1 - etat.arrive) ** 3 : 0); toile.style.opacity = doux(p, .57, .68) * Math.min(1, etat.arrive * 2);
  toile.style.clipPath = p < .97 && vue.r < 1e4 ? `circle(${(vue.r * .93).toFixed(1)}px at 50% 50%)` : ''; if (cadre !== (cadre = doux(p, .78, 1)) || p < 1 || loupe !== +etat.loupe) {
    loupe = calme ? +etat.loupe : damp(loupe, +etat.loupe, 5, dt); if (Math.abs(loupe - etat.loupe) < .001) loupe = +etat.loupe; vue.loupe = loupe; cadrer(cadre); }
  if (!saisi) {
    const repos = clamp((t - lache - 900) / 1400, 0, 1); elan *= Math.exp(-2.6 * dt); etat.vitesse = elan + auto(etat.angle) * (1 - .8 * loupe) * repos * (Math.abs(elan) < .05 || repos === 1 ? 1 : .5); etat.angle += etat.vitesse * dt; etat.penche = damp(etat.penche, 0, 2.2, dt);
  }
  // changement de modèle : un tour rapide, l'échange se fait au plus vite de la rotation
  if (etat.tour < 1) { const a = etat.tour, b = Math.min(1, a + dt / (calme ? .01 : .75)), e = x => x * x * (3 - 2 * x); etat.angle += (e(b) - e(a)) * 2 * Math.PI * (calme ? 0 : 1); if (a < .5 && b >= .5) montrer(demande); etat.tour = b; }
  lisse.x = damp(lisse.x, calme ? 0 : souris.x, 3.5, dt); lisse.y = damp(lisse.y, calme ? 0 : souris.y, 3.5, dt); vue.souris[0] = lisse.x; vue.souris[1] = lisse.y;
  plateau.rotation.set(etat.penche + rad(3) - lisse.y * .05, etat.angle - (1 - sortie) * 3.4, 0, 'XYZ'); plateau.rotation.z = lisse.x * -.02 + rad(-2.5); plateau.position.y = (calme ? 0 : Math.sin(t / 1900) * .018) - (1 - sortie) * .25; const s = (etat.tour < 1 ? 1 - .10 * Math.sin(Math.PI * etat.tour) : 1) * lerp(.22, 1, entre); plateau.scale.setScalar(s); plateau.position.x = 0;
  if (etat.vol < 1) voler(dt, s);
  // vent : par rafales, il penche le bonnet et agite les fibres et le pompon
  force = damp(force, etat.vent ? 1 : 0, 2, dt); const raf = force * (.72 + .28 * Math.sin(t / 830) * Math.sin(t / 1370 + 1)); temps.uT.value = t / 1000 % 1000; plateau.rotation.z -= raf * (.045 + .012 * Math.sin(t / 210)); plateau.updateMatrixWorld();
  if (affiche?.userData.pivot) temps.uVent.value.set(1, .06, .18).multiplyScalar(raf).applyQuaternion(affiche.userData.pivot.getWorldQuaternion(quat).invert());
  // neige : elle se pose en une douzaine de secondes, et tombe si on tourne vite
  vite = damp(vite, dt ? (etat.angle - angleAvant) / dt : 0, 14, dt); angleAvant = etat.angle; const N = temps.uNeige; N.value = clamp(N.value + (etat.neige ? dt / 12 : -dt / 2.5), 0, 1); gerbe.age.value += dt; gerbe.objet.visible = gerbe.age.value < 1.5;
  if (Math.abs(vite) > 3.4 && t > lache && N.value > .12 && !calme) { if (gerbe.age.value > 1.1) { gerbe.age.value = 0; gerbe.dose.value = Math.min(1, N.value * 1.3); gerbe.sens.value = Math.sign(vite); } etat.secoue = .5; }
  if (etat.secoue > 0) { etat.secoue -= dt; N.value = Math.max(0, N.value - dt * 2.4); }
  flocons.dep.value.x += dt * (.021 + raf * .30); flocons.dep.value.y += dt * (.045 + (etat.neige ? .035 : 0));
  const H = HEURES[etat.modele], kh = 1 - Math.exp(-3 * dt); for (const [o, c] of [[cle, H[0]], [bordD, H[1]], [ciel, H[2]]]) o.color.lerp(tmp.set(c).lerp(neutre, etat.couleur === 'noir' ? .85 : .1), kh); // le noir reste noir au coucher du soleil
  flocons.t.value = t / 1000; flocons.dose.value = damp(flocons.dose.value, (etat.neige ? 1 : DOSE[etat.modele]) * doux(p, .85, 1) * (1 - .6 * loupe), 2, dt);
  cle.position.set(-4.3 + lisse.x * 3.4, 3.4 + lisse.y * 1.3, 3.1); fibre.uniforms.uCle.value.copy(cle.position).normalize();
  const k = calme ? 1 : 1 - Math.exp(-9 * dt); teinte.uC.value.lerp(cible, k); teinte.uK.value = creux(teinte.uC.value); const clair = clamp(lum(teinte.uC.value) / .55, 0, 1); cle.intensity = lerp(5.0, 2.7, clair); bordD.intensity = lerp(6.8, 2.6, clair); bordG.intensity = lerp(4.4, 1.8, clair);
  rendu.render(scene, camera); cumul += brut; nb++;
  if (cumul > 1) { etat.ips = Math.round(nb / cumul); bas = etat.ips < 45 ? bas + 1 : 0; if (bas >= 2 && finesse > .9) { finesse = Math.max(.85, finesse * .82); taille(); bas = 0; } etat.finesse = finesse; cumul = nb = 0; }
}
function montrer(id) { if (!(faits[id] instanceof THREE.Group)) return; if (affiche) affiche.visible = false; affiche = faits[id]; affiche.visible = true; etat.modele = id; }

/* ---------------------------------------------------------------- choix */
$('.modeles').innerHTML = Object.entries(MODELES).map(([k, m], i) => `<label><input type="radio" name="modele" value="${k}"${i ? '' : ' checked'}><span>${m.nom}</span></label>`).join('');
$('.couleurs').innerHTML = Object.entries(COULEURS).map(([k, c], i) => `<label title="${c[0]}"><input type="radio" name="couleur" value="${k}" aria-label="${c[0]}"${i ? '' : ' checked'}><i style="--c:${c[1]}"></i></label>`).join('');
$('.portes').innerHTML = Object.entries(MODELES).map(([k, m]) => `<button type="button" value="${k}"><img src="bonnets/vignette-${k}.webp" alt="" width="360" height="360"><b>${m.nom}</b><span>${m.prix} DT</span></button>`).join('');
function decrire(id) { const m = MODELES[id]; $('h2').textContent = m.nom; $('.detail').textContent = m.texte; $('.prix').textContent = m.prix + ' DT'; $(`.modeles [value=${id}]`).checked = true; vue.lieu = id; }
function colorer(id, net) { etat.couleur = id; const n = COULEURS[id][0]; cible.copy(lainage(id)); if (net) teinte.uC.value.copy(cible); $('.teinte').textContent = n; $(`.couleurs [value=${id}]`).checked = true; dispatchEvent(new CustomEvent('noverr:couleur', { detail: id })); }
async function charger(id) { try { await obtenir(id); return demande === id; } catch (x) { console.error(x); delete faits[id]; info.textContent = 'Ce bonnet ne s’est pas chargé. Choisissez-en un autre.'; corps.add('attend'); } }
// depuis le grimpeur : on entre dans son œil, le bonnet choisi en sort
async function entrer(id, direct) {
  demande = id; decrire(id); colorer(MODELES[id].teinte, true); etat.arrive = 0; etat.tour = 1; elan = 0; lache = -1e9; etat.angle = rad(-24); info.textContent = 'Le bonnet arrive…'; if (affiche && etat.modele !== id) { affiche.visible = false; affiche = null; }
  vue.but = 1; corps.add('dedans'); if (direct) vue.direct(1); if (await charger(id)) montrer(id);
}
function sortir() { rapprocher(false); vue.but = 0; corps.remove('attend'); }
$('.portes').addEventListener('click', e => { const b = e.target.closest('button'); if (!b || vue.but) return; adresse('pushState', '#' + b.value); entrer(b.value); });
const adresse = (quoi, u) => { try { history[quoi](null, '', u); } catch {} }; // certains cadres refusent l'historique : le site marche quand même
const suivre = () => { const id = location.hash.slice(1); if (MODELES[id]) { if (!vue.but) entrer(id); else if (demande !== id) changer(id); } else if (vue.but) sortir(); };
addEventListener('popstate', suivre);
const quitter = () => { adresse('pushState', location.href.split('#')[0]); suivre(); };
$('.retour').addEventListener('click', quitter); addEventListener('keydown', e => { if (e.key !== 'Escape' || !vue.but || ouvert()) return; if (etat.loupe) rapprocher(false); else quitter(); });
// devant la montagne : le bonnet fait un tour et devient le nouveau modèle, le décor glisse ailleurs
async function changer(id) { demande = id; decrire(id); if (await charger(id) && demande === id) { if (affiche) etat.tour = 0; else montrer(id); lache = performance.now() - 900; elan = 0; } }
$('.modeles').addEventListener('change', e => { adresse('replaceState', '#' + e.target.value); changer(e.target.value); });
$('.couleurs').addEventListener('change', e => colorer(e.target.value));

/* ---------------------------------------------------------------- prénom sur l'écusson */
let dessin; const feuille = Object.assign(document.createElement('canvas'), { width: 1024, height: 427 }), brode = new THREE.CanvasTexture(feuille), tissu = Object.assign(document.createElement('canvas'), { width: 512, height: 188 }), marque = new THREE.MeshStandardMaterial({ map: new THREE.CanvasTexture(tissu), roughness: .75, visible: false }); marque.map.colorSpace = THREE.SRGBColorSpace; brode.anisotropy = marque.map.anisotropy = 8;
function broder(texte) {
  etat.texte = texte; const c = feuille.getContext('2d'); c.setTransform(1, 0, 0, 1, 0, 0); c.fillStyle = '#000'; c.fillRect(0, 0, 1024, 427); marque.visible = !!texte;
  if (!texte) c.drawImage(dessin, 0, 0); else {
    c.drawImage(dessin, 0, 0, 1024, 250, 0, 0, 1024, 250); const arabe = /\p{Script=Arabic}/u.test(texte); c.fillStyle = '#fff'; c.textAlign = 'center'; c.textBaseline = 'alphabetic'; c.direction = arabe ? 'rtl' : 'ltr';
    c.font = arabe ? '700 128px "Segoe UI","Geeza Pro","Noto Sans Arabic",Tahoma,sans-serif' : '900 112px "Segoe UI Black","Arial Black",Roboto,"Helvetica Neue",sans-serif'; const w = c.measureText(texte).width, large = Math.min(arabe ? 1.25 : 1.55, 850 / w); c.setTransform(large, 0, 0, Math.min(arabe ? 1.1 : 1, large * 1.25), 512, arabe ? 362 : 380); c.fillText(texte, 0, 0);
  }
  brode.needsUpdate = true;
}
const nom = $('#prenom');
const nettoyer = v => Array.from(v.normalize('NFC').toLocaleUpperCase('fr').replace(/[^\p{Script=Latin}\p{Script=Arabic}\p{M}\d '’-]/gu, '').replace(/^\s+/, '')).slice(0, 10).join('');
const saisir = () => { const v = nettoyer(nom.value); if (v !== nom.value) nom.value = v; if (v.trim() !== etat.texte) { broder(v.trim()); face_(); } };
nom.addEventListener('input', e => { if (!e.isComposing) saisir(); }); nom.addEventListener('compositionend', saisir);
// l'écusson revient de face pendant qu'on écrit
function face_(vers = -.3) { const T = 2 * Math.PI, d = ((vers - etat.angle) % T + 3 * Math.PI) % T - Math.PI; elan = clamp(d * 2.6, -9, 9); lache = performance.now() + 900; }

/* ---------------------------------------------------------------- neige, vent, laine de près */
for (const n of ['neige', 'vent']) $('.' + n).addEventListener('click', e => { etat[n] = !etat[n]; e.currentTarget.setAttribute('aria-pressed', etat[n]); });
if (calme) $('.vent').hidden = true;
function rapprocher(oui, x, y) { if (oui) { const [dx, dy, l, h] = place; point = [x ?? l / 2 - dx, y ?? h / 2 - dy + (l / h < .9 ? l * .30 : h * .25)]; if (x === undefined) face_(l / h < .9 ? -.05 : -.22); } etat.loupe = oui; corps.toggle('loupe', oui); $('.laine').textContent = oui ? 'Reculer' : 'Voir la laine'; $('.laine').setAttribute('aria-pressed', oui); }
$('.laine').addEventListener('click', () => rapprocher(!etat.loupe));

/* ---------------------------------------------------------------- mettre dans le sac */
function portrait() { // photo du bonnet pour le panier, écusson de face, sans neige
  const [, , l, h] = place, r = plateau.rotation.clone(), pos = plateau.position.clone(), n = temps.uNeige.value; plateau.rotation.set(rad(3), -.35, 0); plateau.position.set(0, 0, 0); plateau.scale.setScalar(1); temps.uNeige.value = 0; temps.uVent.value.set(0, 0, 0); flocons.objet.visible = gerbe.objet.visible = false; teinte.uC.value.copy(cible); camera.setViewOffset(l, h, 0, 0, l, h); rendu.render(scene, camera);
  const c = Object.assign(document.createElement('canvas'), { width: 224, height: 224 }), a = toile.height * 2.75 / etat.vue; c.getContext('2d').drawImage(toile, (toile.width - a) / 2, (toile.height - a) / 2, a, a, 0, 0, 224, 224);
  plateau.rotation.copy(r); plateau.position.copy(pos); temps.uNeige.value = n; flocons.objet.visible = !calme; cadrer(cadre); return c.toDataURL('image/webp', .86);
}
const but = {};
$('.ajouter').addEventListener('click', () => {
  if (etat.vol < 1 || !affiche || etat.modele !== demande) return; rapprocher(false); loupe = vue.loupe = 0; const m = MODELES[etat.modele]; ajouter({ m: etat.modele, c: etat.couleur, texte: etat.texte, nom: m.nom, teinte: COULEURS[etat.couleur][0], prix: m.prix, img: portrait() });
  if (calme) return ouvrir(); const b = $('.ouvrir-sac').getBoundingClientRect(), s = entree.getBoundingClientRect(), [dx, dy, l, h] = place; but.x = (b.left - s.left + b.width / 2 - (l / 2 - dx)) / h * etat.vue; but.y = -(b.top - s.top + b.height / 2 - (h / 2 - dy)) / h * etat.vue; etat.vol = 0;
});
// le bonnet se plie, file dans le sac, puis un autre prend sa place
function voler(dt, s) {
  const v = etat.vol = Math.min(1, etat.vol + dt / 1.05), plie = doux(v, 0, .3), f = doux(v, .26, .95), k = s * lerp(1, .07, f); plateau.scale.set(k * (1 + .10 * plie), k * (1 - .52 * plie), k * (1 + .10 * plie)); plateau.position.x = but.x * f * f; plateau.position.y += but.y * f + Math.sin(Math.PI * f) * .12 - .25 * plie * (1 - f); plateau.rotation.z += f * .9;
  if (v === 1) { etat.arrive = 0; etat.angle = angleAvant = -.9; elan = 0; plateau.scale.setScalar(.01); const b = $('.ouvrir-sac'); b.animate([{ transform: 'none' }, { transform: 'translateY(3px) scale(1.18,.86)' }, { transform: 'translateY(-3px) scale(.94,1.08)' }, { transform: 'none' }], 420); setTimeout(ouvrir, 380); }
}


/* ---------------------------------------------------------------- souris, doigt, clavier */
const prise = $('.prise');
prise.addEventListener('pointerdown', e => { saisi = { x: e.clientX, y: e.clientY, t: e.timeStamp }; prise.depart = [e.clientX, e.clientY, e.timeStamp]; elan = 0; prise.setPointerCapture(e.pointerId); });
prise.addEventListener('pointermove', e => { if (!saisi) return; const dx = e.clientX - saisi.x, dy = e.clientY - saisi.y, dt = Math.max(4, e.timeStamp - saisi.t) / 1000, f = 5.2 / Math.min(innerWidth, 1100) / (1 + 2 * loupe); etat.angle += dx * f; if (e.pointerType === 'mouse') etat.penche = clamp(etat.penche + dy * f * .6, -.3, .55); elan = lerp(elan, dx * f / dt, .35); saisi = { x: e.clientX, y: e.clientY, t: e.timeStamp }; });
const fin = e => { if (!saisi) return; if (e.timeStamp - saisi.t > 80) elan = 0; elan = clamp(elan, -9, 9); saisi = null; lache = performance.now();
  // deux clics ou deux appuis au même endroit : la laine de près
  const [x, y, d] = prise.depart, court = e.type === 'pointerup' && e.timeStamp - d < 320 && Math.hypot(e.clientX - x, e.clientY - y) < 12, a = prise.avant; prise.avant = null;
  if (court && a && e.timeStamp - a[2] < 420 && Math.hypot(x - a[0], y - a[1]) < 32) { const s = entree.getBoundingClientRect(); rapprocher(!etat.loupe, x - s.left, y - s.top); } else if (court) prise.avant = [x, y, e.timeStamp]; }; for (const n of ['pointerup', 'pointercancel']) prise.addEventListener(n, fin);
prise.addEventListener('keydown', e => { const d = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (d) { e.preventDefault(); elan = d * 2.2; lache = performance.now(); } });
if (!tactile) addEventListener('pointermove', e => { souris.x = e.clientX / innerWidth * 2 - 1; souris.y = 1 - e.clientY / innerHeight * 2; }, { passive: true });
addEventListener('resize', taille); taille();

/* ---------------------------------------------------------------- départ */
try {
  const [maille, img] = await Promise.all([tex('laine.png'), tex('ecusson.png', false)]); teinte.uMaille.value = maille; dessin = img.image; broder(''); { const c = tissu.getContext('2d'); c.fillStyle = '#0d0f13'; c.fillRect(0, 0, 512, 188); c.strokeStyle = '#6d737d'; c.lineWidth = 4; c.setLineDash([12, 8]); c.strokeRect(12, 12, 488, 164); c.globalCompositeOperation = 'lighten'; c.drawImage(dessin, 80, 285, 880, 110, 50, 69, 412, 52); marque.map.needsUpdate = true; }
  ecusson = new THREE.MeshStandardMaterial({ color: '#fff', roughness: .72, map: brode, emissive: '#fff', emissiveIntensity: .2 });
  ecusson.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <map_fragment>', 'vec2 e = (vMapUv - .5) * 1.13 + .5; float dedans = step(0., e.x) * step(e.x, 1.) * step(0., e.y) * step(e.y, 1.); float enc = texture2D(map, clamp(e, 0., 1.)).r * dedans; float trame = .5 + .5 * sin((vMapUv.x * 2.4 + vMapUv.y) * 420.); diffuseColor.rgb = mix(vec3(.0055, .006, .0075) * (.8 + .4 * trame), vec3(.86, .85, .82) * (.93 + .07 * trame), smoothstep(.25, .75, enc));').replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance *= diffuseColor.rgb;'); };
  fil = new THREE.MeshStandardMaterial({ color: '#23252b', roughness: .8 });
  etat.pret = true; rendu.setAnimationLoop(image);
  if (MODELES[location.hash.slice(1)]) entrer(location.hash.slice(1), true);
  // les modèles se chargent pendant que le visiteur regarde le grimpeur
  for (const id of ['classique', 'long', 'pecheur', 'pompon']) { const g = await obtenir(id); g.visible = true; await rendu.compileAsync(scene, camera); if (g !== affiche) g.visible = false; } etat.tous = true;
} catch (e) { console.error(e); info.textContent = 'Le bonnet 3D ne s’est pas chargé. Rechargez la page.'; }

// si la page est mise à jour pendant la visite, le prénom et la couleur sont remis
const vif = window.claude?.hot; vif?.snapshot?.(() => ({ texte: etat.texte, couleur: etat.couleur }));
vif?.ready?.(d => { if (typeof d?.texte === 'string' && d.texte && dessin) { nom.value = d.texte; saisir(); } if (COULEURS[d?.couleur]) colorer(d.couleur, true); });
