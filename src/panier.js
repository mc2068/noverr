// Le sac : panier de démonstration, gardé dans ce navigateur. Aucun paiement, aucune donnée envoyée.
const $ = s => document.querySelector(s), CLE = 'noverr-sac', sac = $('.sac'), liste = $('.sac ul'), bouton = $('.ouvrir-sac');
let lignes = []; try { lignes = JSON.parse(localStorage.getItem(CLE)) ?? []; } catch {}
const dt = n => n.toLocaleString('fr-FR') + ' DT', el = (n, c, t) => { const e = document.createElement(n); if (c) e.className = c; if (t !== undefined) e.textContent = t; return e; };
function dessiner() {
  const nb = lignes.reduce((a, l) => a + l.n, 0); $('.compte').textContent = nb || ''; bouton.setAttribute('aria-label', nb ? `Ouvrir le sac, ${nb} bonnet${nb > 1 ? 's' : ''}` : 'Ouvrir le sac, vide');
  liste.replaceChildren(...lignes.map((l, i) => {
    const li = el('li'), img = el('img'), corps = el('div', 'ligne'), qte = el('div', 'quantite'); img.src = l.img; img.alt = ''; corps.append(el('b', '', l.nom), el('span', 'nuance', l.teinte)); if (l.texte) { const t = el('span', 'nuance'), b = el('bdi', '', l.texte); t.append('Écusson : ', b); corps.append(t); }
    for (const [d, s, a] of [[-1, '−', 'Un de moins'], [1, '+', 'Un de plus']]) { const b = el('button', '', s); b.type = 'button'; b.setAttribute('aria-label', `${a}, ${l.nom} ${l.teinte}`); b.onclick = () => { l.n += d; if (l.n < 1) lignes.splice(i, 1); garder(); (liste.children[i]?.querySelectorAll('button')[d < 0 ? 0 : 1] ?? $('.fermer')).focus(); }; qte.append(b); if (d < 0) qte.append(el('span', '', l.n)); }
    corps.append(qte); li.append(img, corps, el('b', 'somme', dt(l.n * l.prix))); return li;
  }));
  sac.classList.toggle('vide', !nb); $('.total b').textContent = dt(lignes.reduce((a, l) => a + l.n * l.prix, 0)); $('.avis').textContent = '';
}
function garder() { try { localStorage.setItem(CLE, JSON.stringify(lignes)); } catch {} dessiner(); }
export function ajouter(l) { const meme = lignes.find(x => x.m === l.m && x.c === l.c && x.texte === l.texte); if (meme) { meme.n++; meme.img = l.img; } else lignes.push({ ...l, n: 1 }); garder(); }
export const ouvrir = () => { $('.avis').textContent = ''; if (!sac.open) sac.showModal(); };
export const ouvert = () => sac.open;
bouton.addEventListener('click', ouvrir); $('.fermer').addEventListener('click', () => sac.close()); sac.addEventListener('click', e => { if (e.target === sac) sac.close(); });
$('.commander').addEventListener('click', () => { $('.avis').textContent = 'Boutique de démonstration : aucune commande n’est envoyée et rien n’est payé.'; });
dessiner();
