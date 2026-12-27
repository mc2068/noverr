// Accueil NOVERR : le regard suit le curseur ; choisir un modèle fait entrer dans l'œil, jusqu'aux montagnes où produit.js montre le bonnet.
const D = 'accueil/', $ = s => document.querySelector(s);
const PREMIERE = 58, NB = 115, W = 1920, H = 1080, REPOS = 115, VISAGE = .57;

// teinte : couleur moyenne de la laine sous la lune ; contraste : force des plis et des mailles
const COULEURS = [
  { id: 'cobalt', nom: 'Bleu cobalt' },
  { id: 'noir', nom: 'Noir', teinte: [.082, .088, .102], contraste: .85 },
  { id: 'blanc', nom: 'Blanc cassé', teinte: [.70, .70, .67], contraste: .5 },
  { id: 'gris', nom: 'Gris pierre', teinte: [.315, .33, .35], contraste: .68 },
  { id: 'nuit', nom: 'Bleu nuit', teinte: [.062, .092, .185], contraste: .85 },
  { id: 'sapin', nom: 'Vert sapin', teinte: [.055, .185, .135], contraste: .8 },
  { id: 'bordeaux', nom: 'Bordeaux', teinte: [.31, .055, .105], contraste: .8 },
  { id: 'moutarde', nom: 'Jaune moutarde', teinte: [.66, .47, .08], contraste: .62 },
];
// curseur (-1 à gauche, 0 sur le visage, 1 à droite) -> image de la vidéo ; yeux fermés : on traverse sans s'arrêter
const REPERES = [[-1, 62], [-.55, 78], [-.42, 88], [-.16, 96], [0, 115], [.12, 133], [.26, 141], [.65, 152], [1, 167]];
const CLIGNE = [[79, 88], [134, 141]];
// zoom : pupille dans l'image 115, pupille et iris dans la photo de l'œil (pixels sur 1344 x 756), rapport entre les deux
const PUPILLE = [1155, 405], OEIL = [646, 443], IRIS = 95, RAPPORT = 7.3;

const calme = matchMedia('(prefers-reduced-motion: reduce)').matches;
const borne = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), doux = (a, b, x) => { x = borne((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const scene = $('.scene'), toile = $('.monde'), info = $('.charge');
// partagé avec produit.js : vue.but = 1 entre dans l'œil, 0 revient au grimpeur ; p et r décrivent le passage en cours
export const vue = { but: 0, p: 0, r: 0, loupe: 0, lieu: 'classique', souris: [0, 0], direct(b) { this.but = this.p = p = b; sale = true; } };
// chaque modèle a son endroit et son heure dans la montagne : centre et grossissement dans la photo, teinte des ombres et des lumières
const LIEUX = {
  classique: { cadre: [775, 340, 1.32], ombre: [.80, .88, 1], clair: [.92, .97, 1.04] },
  pecheur: { cadre: [330, 330, 1.75], ombre: [1.05, .86, .98], clair: [1.42, 1.0, .92] },
  pompon: { cadre: [800, 470, 1.5], ombre: [1.12, 1.10, 1.06], clair: [1.32, 1.24, 1.14] },
  long: { cadre: [990, 330, 1.62], ombre: [1.0, .70, .72], clair: [1.75, 1.0, .58] },
};

/* ------------------------------------------------------------------ rendu */
const gl = toile.getContext('webgl2', { alpha: false, antialias: false, powerPreference: 'high-performance' });
const VERT = `#version 300 es
in vec2 a; out vec2 s; uniform vec2 ecran; void main(){ s = vec2(a.x*.5+.5, .5-a.y*.5)*ecran; gl_Position = vec4(a,0.,1.); }`;
const FRAG = `#version 300 es
precision highp float; in vec2 s; out vec4 o;
uniform sampler2D image, zones, oeil, mont; uniform vec2 ecran, point, jeu; uniform float ech, numero, pOeil, rOeil, sourcil, pMont, rIris, eMont, fondu, flou;
uniform vec3 cad, ombre, clair;
uniform vec4 de, vers;
const vec2 P = vec2(${PUPILLE.join('.,')}.), Q = vec2(${OEIL.join('.,')}.);
float laine(vec3 c){ return smoothstep(.325,.40,(c.b-c.g)/max(c.b,.02))*smoothstep(.005,.03,c.b); }
vec3 une(vec3 c, vec4 k, float y){ if(k.a<=0.) return c; float n = pow(y/.185,k.a); vec3 t = k.rgb*n; t = mix(t, vec3(.92,.98,1.08)*max(y,dot(t,vec3(.3,.59,.11))), smoothstep(.26,.62,y)*.55); return t/(1.+max(vec3(0.),t-.75)*.9); }
vec3 teindre(vec3 c, float w){ float y = dot(c,vec3(.3,.59,.11)); return mix(c, mix(une(c,de,y),une(c,vers,y),fondu), w); }
void main(){
  vec2 f = P + (s-point)/ech; vec3 c = vec3(.01,.03,.06);
  {
    vec2 u = vec2((f.x-jeu.x)/jeu.y, f.y/${H}.); c = texture(image,u).rgb;
    float g = numero, li = floor(g/11.); vec2 z = (f-vec2(830.,60.))/vec2(600.,500.); bool ici = all(greaterThan(z,vec2(0.)))&&all(lessThan(z,vec2(1.))); z = clamp(z,.004,.996); z = (vec2(g-li*11.,li)+z)/11.;
    float w = texture(zones,z).r;
    if(ici && w>.01){ vec2 e = vec2(1.6/jeu.y,1.6/${H}.); vec3 m = (c*2.+texture(image,u+vec2(e.x,0.)).rgb+texture(image,u-vec2(e.x,0.)).rgb+texture(image,u+vec2(0.,e.y)).rgb+texture(image,u-vec2(0.,e.y)).rgb)/6.; c = teindre(c, w*smoothstep(.07,.15,(m.b-m.g)/max(m.b,.02))); }
  }
  vec2 q = Q + (f-P)*${RAPPORT.toFixed(2)};
  if(pOeil>0.){
    float dy = Q.y-q.y; if(dy>90.) q.y = Q.y-90.-(dy-90.)*sourcil; // aligne le sourcil des deux images pendant le passage
    vec2 v = q/vec2(1344.,756.); vec3 e = texture(oeil,v).rgb; float r = length(q-Q);
    e = teindre(e, laine(e)*smoothstep(170.,230.,r)); e *= mix(vec3(.70,.76,.88), vec3(.92,.95,1.), smoothstep(.6,1.,pOeil));
    vec2 b = abs(v-.5)*2.; float bord = (1.-smoothstep(.6,.97,b.x))*(1.-smoothstep(.6,.97,b.y)); // l'œil net s'étend depuis la pupille
    c = mix(c, e, pOeil*bord*(1.-smoothstep(rOeil*.55,rOeil,length((q-Q)/vec2(720.,440.)))));
  }
  if(pMont>0.){
    float k = max(ecran.x/1344., ecran.y/756.)*eMont; vec2 m = (s-point)/(k*cad.z) + cad.xy, tm = vec2(1344.,756.); vec3 e = texture(mont,m/tm).rgb;
    if(flou>.05){ float a = fract(sin(dot(s,vec2(12.9,78.2)))*43758.5)*6.283; e = vec3(0.); for(int i=0;i<14;i++){ float j = float(i); e += texture(mont,(m+vec2(cos(a+j*2.4),sin(a+j*2.4))*sqrt((j+.5)/14.)*flou)/tm,.6).rgb; } e /= 14.; }
    else e = teindre(e, laine(e)*(1.-smoothstep(5.,8.,length(m-vec2(673.,480.)))));
    float y = dot(e,vec3(.3,.59,.11)); e *= mix(ombre,clair,smoothstep(.08,.62,y)); e = e/(1.+max(vec3(0.),e-.72)*.8);
    c = mix(c, e, pMont*(rIris<0. ? 1. : 1.-smoothstep(.72,1.,length(s-point)/rIris)));
  }
  o = vec4(c,1.);
}`;
let U = {}, tex = {};
function preparerGL() {
  const pr = gl.createProgram();
  for (const [t, src] of [[gl.VERTEX_SHADER, VERT], [gl.FRAGMENT_SHADER, FRAG]]) { const h = gl.createShader(t); gl.shaderSource(h, src); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(h)); gl.attachShader(pr, h); }
  gl.linkProgram(pr); gl.useProgram(pr);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(gl.getAttribLocation(pr, 'a'), 2, gl.FLOAT, false, 0, 0);
  for (let i = 0, n = gl.getProgramParameter(pr, gl.ACTIVE_UNIFORMS); i < n; i++) { const { name } = gl.getActiveUniform(pr, i); U[name] = gl.getUniformLocation(pr, name); }
  ['image', 'zones', 'oeil', 'mont'].forEach((n, i) => {
    tex[n] = { unite: i, t: gl.createTexture() }; gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, tex[n].t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4));
    for (const k of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, k, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.uniform1i(U[n], i);
  });
}
function envoyer(nom, bitmap, detail) {
  const x = tex[nom]; gl.activeTexture(gl.TEXTURE0 + x.unite);
  if (x.l === bitmap.width && x.h === bitmap.height) gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, gl.RGBA, gl.UNSIGNED_BYTE, bitmap);
  else { gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, bitmap); x.l = bitmap.width; x.h = bitmap.height; }
  if (detail) { gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); }
}

/* ------------------------------------------------------------------ images */
const brut = { premultiplyAlpha: 'none', colorSpaceConversion: 'none' };
// toutes les images d'un format dans un seul fichier : NB tailles, puis les images ; la progression suit les octets reçus
async function paquet(f, compte) {
  const r = await fetch(D + f); if (!r.ok) throw Error(f + ' introuvable'); const bouts = []; let vus = 0, faits = 0, total = 0, tailles;
  for (const lecteur = r.body.getReader(); ;) {
    const { done, value } = await lecteur.read(); if (done) break; bouts.push(value); vus += value.length;
    if (!tailles && vus >= NB * 4) { tailles = new Uint32Array(await new Blob(bouts).slice(0, NB * 4).arrayBuffer()); total = tailles.reduce((a, b) => a + b, NB * 4); }
    if (total) for (const n = Math.min(NB, Math.floor(vus / total * NB)); faits < n; faits++) compte();
  }
  if (!total || vus !== total) throw Error(f + ' incomplet'); const tout = new Blob(bouts); let o = NB * 4; return Array.from(tailles, n => tout.slice(o, o += n, 'image/webp'));
}
const lire = async f => { const r = await fetch(D + f); if (!r.ok) throw Error(f + ' introuvable'); return new Blob([await r.arrayBuffer()], { type: 'image/webp' }); };
// Large, ou recadré autour du visage pour les écrans verticaux. Fichiers compressés en mémoire, décodés près du regard.
const JEUX = { large: { prefixe: 'r', x0: 0, l: W, ancre: 5, garde: 28 }, portrait: { prefixe: 'p', x0: 640, l: 960, ancre: 8, garde: 16 } };
let jeu = null, image = REPOS, cible = REPOS, cadre = {}, dernier = 0, t0 = performance.now(), montree = -1, sale = true, decors = null;
let p = 0, choix = COULEURS[0], avant = COULEURS[0], fondu = 1;

async function charger(nom) {
  const j = jeu = { ...JEUX[nom], nom, blobs: [], pret: new Map(), attente: new Set(), sens: 1 }, premiere = !decors;
  let faits = 0; const total = NB + (premiere ? 3 : 0), compte = x => { if (jeu === j) info.textContent = `${Math.round(++faits / total * 100)} %`; return x; };
  scene.classList.remove('pret'); montree = -1;
  decors ??= Promise.all([['zones', 'bonnet-zones.webp'], ['oeil', 'oeil.webp', 1], ['mont', 'montagne.webp', 1]].map(async ([n, f, d]) => { const b = await createImageBitmap(await lire(f), brut); envoyer(n, b, d); b.close(); compte(); }));
  [j.blobs] = await Promise.all([paquet(j.prefixe + '.bin', compte), decors]);
  await decoder(j, REPOS - PREMIERE);
  for (let i = 0; i < NB; i += j.ancre) await decoder(j, i);
  if (jeu === j) { scene.classList.add('pret'); document.body.classList.add('pret'); sale = true; }
}
async function decoder(j, i) {
  if (i < 0 || i >= NB || j.pret.has(i) || j.attente.has(i)) return;
  j.attente.add(i);
  try {
    const b = await createImageBitmap(j.blobs[i], brut); if (jeu !== j) return b.close();
    j.pret.set(i, b);
    const libres = [...j.pret.keys()].filter(k => k % j.ancre && k !== REPOS - PREMIERE);
    if (libres.length > j.garde) { const ici = Math.round(image) - PREMIERE, k = libres.reduce((a, b) => Math.abs(b - ici) > Math.abs(a - ici) ? b : a); j.pret.get(k).close(); j.pret.delete(k); }
  } finally { j.attente.delete(i); }
}
const suivi = { cadre: [672, 378, 1], ombre: [1, 1, 1], clair: [1, 1, 1] };
function choisirImage(n) {
  const j = jeu; if (!j?.blobs.length) return;
  const but = Math.round(cible) - PREMIERE; if (but !== n) j.sens = Math.sign(but - n);
  for (let k = 0; k <= 10 && j.attente.size < 6; k++) { const i = n + k * j.sens; if ((but - i) * j.sens >= -2) decoder(j, i); }
  let m = -1; for (const k of j.pret.keys()) if (m < 0 || Math.abs(k - n) < Math.abs(m - n)) m = k;
  if (m < 0 || m === montree) return;
  envoyer('image', j.pret.get(m)); montree = m; sale = true;
}

/* ------------------------------------------------------------------ cadrage et regard */
function taille() {
  const l = scene.clientWidth, h = scene.clientHeight, haut = l < h, d = Math.min(devicePixelRatio, 2, Math.sqrt(2.6e6 / (l * h)));
  toile.width = Math.round(l * d); toile.height = Math.round(h * d); gl.viewport(0, 0, toile.width, toile.height);
  const e = Math.max(l / W, h / H), x = f => Math.min(0, Math.max(l - W * e, l * (haut ? .5 : VISAGE) - W * e * f));
  cadre = { l, h, e, haut, x, y: (h - H * e) * .3, visage: x(VISAGE) + W * e * VISAGE }; sale = true;
  const nom = l / h < .74 ? 'portrait' : 'large'; if (jeu?.nom !== nom) charger(nom).catch(erreur);
}
function vise(px) {
  const v = cadre.visage, u = borne(px < v ? (px - v) / v : (px - v) / (cadre.l - v), -1, 1);
  let k = 1; while (k < REPERES.length - 1 && u > REPERES[k][0]) k++;
  const [a, A] = REPERES[k - 1], [b, B] = REPERES[k]; let n = A + (B - A) * (u - a) / (b - a);
  for (const [d, f] of CLIGNE) if (n > d && n < f) n = n - d < f - n ? d : f;
  cible = n; dernier = performance.now();
}

function dessiner() {
  const { l, h, e, haut } = cadre, u = (image - REPOS) / 52;
  const f = haut ? VISAGE + (u > 0 ? .045 : -.012) * Math.min(1, Math.abs(u)) : VISAGE; // sur téléphone, le cadrage accompagne la tête
  // l'iris doit dépasser l'écran à la fin : le zoom s'adapte à chaque format
  const rayon = IRIS / RAPPORT * e, zMax = Math.hypot(l, h) / 2 * 1.5 / rayon, a = calme ? 0 : doux(.03, .86, p) * .55 + borne((p - .03) / .83) * .45;
  const z = Math.exp(Math.log(zMax) * a), vers = doux(0, .45, a);
  const px = (cadre.x(f) + PUPILLE[0] * e) * (1 - vers) + l / 2 * vers, py = (cadre.y + PUPILLE[1] * e) * (1 - vers) + h / 2 * vers;
  const r = rayon * z, hMont = Math.max(l / 1344, h / 756) * 756, face = 1 - doux(1.5, 5, Math.abs(image - REPOS));
  const pMont = calme ? doux(.4, .6, p) : doux(.1, .34, r / Math.min(l, h)) * face, cap = r / (.47 * hMont);
  gl.uniform2f(U.ecran, l, h); gl.uniform2f(U.point, calme ? (pMont > 0 ? l / 2 : px) : px, calme && pMont > 0 ? h / 2 : py); gl.uniform1f(U.ech, e * z);
  gl.uniform2f(U.jeu, jeu.x0, jeu.l); gl.uniform1f(U.numero, montree);
  gl.uniform1f(U.pOeil, calme ? 0 : doux(2.2, 3.6, z) * face); gl.uniform1f(U.sourcil, .52 + .48 * doux(8, 22, z)); gl.uniform1f(U.rOeil, z < 9 ? .2 + .07 * z : .83 + (z - 9) * .4); gl.uniform1f(U.pMont, pMont); gl.uniform1f(U.rIris, calme ? -1 : r);
  gl.uniform1f(U.eMont, calme ? 1.001 : Math.min(1, cap) + .001);
  // arrivée : la vue glisse vers l'endroit du modèle, le fond devient flou derrière le bonnet
  const q = doux(.80, 1, p), mel = (a, b) => a.map((x, i) => x + (b[i] - x) * q), c = mel([672, 378, 1], suivi.cadre); c[2] *= 1 + .4 * vue.loupe; const k = Math.max(l / 1344, h / 756) * c[2], dx = l / 2 / k, dy = h / 2 / k;
  c[0] = borne(c[0] + vue.souris[0] * 14 * q, dx, 1344 - dx); c[1] = borne(c[1] - vue.souris[1] * 8 * q, dy, 756 - dy);
  gl.uniform3f(U.cad, ...c); gl.uniform1f(U.flou, q * (2.2 + 6 * vue.loupe) / c[2]); gl.uniform3f(U.ombre, ...mel([1, 1, 1], suivi.ombre)); gl.uniform3f(U.clair, ...mel([1, 1, 1], suivi.clair));
  vue.r = calme ? 1e5 : r;
  for (const [n, k] of [['de', avant], ['vers', choix]]) gl.uniform4f(U[n], ...(k.teinte ?? [0, 0, 0]), k.contraste ?? 0);
  gl.uniform1f(U.fondu, fondu); gl.drawArrays(gl.TRIANGLES, 0, 3);
  scene.style.setProperty('--voile', Math.max(1 - doux(.02, .14, p), doux(.86, 1, p)));
}
function boucle(t) {
  const dt = Math.min(.12, (t - t0) / 1000); t0 = t;
  const but = vue.but, ap = p;
  // on attend que la tête soit de face avant d'entrer dans l'œil
  if (!(but && !p && Math.abs(image - REPOS) > 14)) p = borne(p + Math.sign(but - p) * Math.min(Math.abs(but - p), dt / (calme ? .3 : but ? 2.9 : 1.9)));
  vue.p = p; if (p !== ap) sale = true;
  if (p > .6) { const L = LIEUX[vue.lieu], a = 1 - Math.exp(-(calme || p < .8 ? 60 : 2.6) * dt); for (const n in suivi) L[n].forEach((x, i) => { const d = (x - suivi[n][i]) * a; if (Math.abs(d) > 1e-5) { suivi[n][i] += d; sale = true; } }); if (p > .8) sale = true; }
  if (but > .015 || t - dernier > 3000) cible = REPOS;
  const pas = (cible - image) * (1 - Math.exp(-(but > .015 ? 9 : 5.5) * dt)), max = (but > .015 ? 130 : 75) * dt; image += borne(pas, -max, max); if (Math.abs(cible - image) < .02) image = cible;
  if (fondu < 1) { fondu = Math.min(1, fondu + dt / (calme ? .01 : .35)); sale = true; }
  const n = Math.round(image) - PREMIERE; choisirImage(n);
  if (sale && montree >= 0) { sale = false; dessiner(); }
  window.etat = { image, cible, p, retard: Math.abs(n - montree), decodees: jeu?.pret.size, couleur: choix.id };
  requestAnimationFrame(boucle);
}
function erreur(e) { info.textContent = 'Les images n’ont pas pu être chargées. Rechargez la page.'; console.error(e); }

/* ------------------------------------------------------------------ choix de la couleur */
// la couleur est choisie dans l'entrée (produit.js)
function teinter(id) { const c = COULEURS.find(c => c.id === id); if (!c || c === choix) return; avant = fondu > .5 ? choix : avant; choix = c; fondu = 0; sale = true; }
addEventListener('noverr:couleur', e => teinter(e.detail)); if (window.produit) teinter(window.produit.couleur);

if (!gl) { document.body.classList.add('pret'); scene.classList.add('pret'); toile.remove(); vue.p = vue.but; }
else try {
  preparerGL(); addEventListener('resize', taille); taille();
  if (!calme) for (const e of ['pointermove', 'pointerdown']) addEventListener(e, v => { if (!vue.but && p < .015) vise(v.clientX); });
  toile.addEventListener('webglcontextlost', () => location.reload());
  requestAnimationFrame(boucle);
} catch (e) { erreur(e); }
