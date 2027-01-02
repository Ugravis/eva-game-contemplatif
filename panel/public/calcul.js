// Un voyage, message apres message. Le meme calcul sert en direct, au rechargement de la page et pour les voyages gardes.
import { LIEUX, CACHES } from './donnees.js';

const plat = (a, b) => Math.hypot(a[0] - b[0], a[2] - b[2]);
export function vide() {
  return { id: '', debut: 0, h: 0, scene: '', zone: 0, etape: '', menu: '', lieu: null, etat: null, tenu: '', replique: null, fin: '', metres: 0, gesteMains: 0, mots: 0, gestes: 0, portes: 0,
    etoiles: [], objets: new Map(), temps: {}, voix: {}, caches: new Set(), trace: [], trame: [], regard: { haut: 0, loin: 0, bas: 0 }, calme: 0, calmeMax: 0, calmeOu: '', vus: 0, evenements: [] };
}
const hachage = s => { let h = 2166136261; for (const c of s) h = Math.imul(h ^ c.charCodeAt(0), 16777619); return (h >>> 0) / 4294967296; };

export function avancer(v, m) {
  if (typeof m.h === 'number') v.h = Math.max(v.h, m.h);
  if (m.t === 'voyage') { v.id = m.id; v.debut = m.date || 0; v.appareil = m.appareil || ''; return v; }
  if (m.t === 'etape') { v.etape = m.nom; if (m.nom && m.nom !== 'Attente') noter(v, 'etape', m.nom); return v; }
  if (m.t === 'menu') { v.menu = m.page; return v; }
  if (m.t === 'lieu') {
    if (v.scene !== m.scene || v.zone !== m.zone) noter(v, 'lieu', m.scene, { zone: m.zone }); v.scene = m.scene; v.zone = m.zone; v.lieu = m; v.trace = []; v.etat = null; v.calme = 0; if (m.scene.startsWith('S5')) v.fin = m.scene; return v;
  }
  if (m.t === 'replique') { v.replique = m; v.mots += m.texte.split(/\s+/).filter(x => /\p{L}/u.test(x)).length; v.voix[m.voix] = (v.voix[m.voix] || 0) + 1; return v; }
  if (m.t === 'lache') { v.tenu = ''; return v; }
  if (m.t === 'geste') {
    v.gestes++; if (m.geste === 'Saisir') v.portes++; v.calme = 0; const cle = v.scene + '/' + m.nom, deja = v.objets.get(cle);
    if (deja) deja.n++; else { const e = { cle, nom: m.nom, action: m.action, geste: m.geste, scene: v.scene, zone: v.zone, h: m.h, n: 1, cache: m.nom in CACHES, a: hachage(cle), b: hachage(cle + '*'), p: m.p }; v.objets.set(cle, e); v.etoiles.push(e); if (e.cache) v.caches.add(m.nom); noter(v, 'geste', m.nom, e); }
    const d = v.trame.at(-1); if (d) d.noeud = m.nom in CACHES ? 2 : 1; return v;
  }
  if (m.t !== 'etat') return v;
  const a = v.etat; v.etat = m; v.tenu = m.tenu || ''; v.vus++;
  if (a && v.scene) {
    const dt = Math.min(2, Math.max(0, m.h - a.h)); if (dt === 0) return v; const d = plat(m.p, a.p), ok = d < Math.max(.5, 3 * dt); const k = v.scene + '/' + v.zone; v.temps[k] = (v.temps[k] || 0) + dt;
    // On ne compte que de vrais pas : en dessous de 12 cm, la tete oscille sur place.
    const pas = v.pas || m.p, e = plat(m.p, pas); if (!v.pas) v.pas = m.p; else if (e > .12) { if (ok && e < 2.5) v.metres += e; v.pas = m.p; }
    for (const q of ['mg', 'md']) if (m[q] && a[q]) { const g = Math.hypot(...m[q].map((x, i) => x - a[q][i])); if (g < 1) v.gesteMains += g; }
    v.regard[m.r[1] > .28 ? 'haut' : m.r[1] < -.35 ? 'bas' : 'loin'] += dt;
    const vitesse = d / dt; v.vitesse = (v.vitesse || 0) * .8 + vitesse * .2; v.calme = v.vitesse < .22 ? v.calme + dt : 0; if (v.calme > v.calmeMax) { v.calmeMax = v.calme; v.calmeOu = k; }
  } else v.pas = m.p;
  const t = v.trace, l = t.at(-1); if (!l || m.h - l.h >= .45) { t.push({ x: m.p[0], z: m.p[2], h: m.h }); if (t.length > 4000) t.shift(); }
  const f = v.trame, g = f.at(-1); if (!g || m.h - g.h >= .95) { f.push({ h: m.h, s: v.scene, y: m.r[1], c: Math.atan2(m.r[0], m.r[2]), v: v.vitesse || 0, m: m.tenu ? 1 : 0, noeud: 0 }); if (f.length > 9000) f.shift(); }
  return v;
}
function noter(v, genre, nom, o = {}) { v.evenements.push({ genre, nom, h: v.h, ...o }); if (v.evenements.length > 600) v.evenements.shift(); }

/** Quatre penchants, de 0 a 1, et l'ame qui en ressort. Aucun n'est meilleur qu'un autre. */
export function portrait(v) {
  const min = Math.max(1, v.h / 60), tot = v.regard.haut + v.regard.loin + v.regard.bas || 1, lus = [...v.objets.values()].filter(e => e.nom.startsWith('Livre_')).length;
  const q = { marche: v.metres / min / 9, touche: v.objets.size / min / 3.2, veille: v.calmeMax / 55 * .6 + v.regard.haut / tot * 1.6, lit: lus / 3 * .7 + v.caches.size / 7 }; for (const k in q) q[k] = Math.min(1, q[k]);
  const noms = { marche: ['Une âme qui marche', 'Elle veut voir le bout de chaque lieu.'], touche: ['Une âme qui touche', 'Elle comprend avec les mains.'], veille: ['Une âme qui veille', 'Elle sait rester devant les choses.'], lit: ['Une âme qui cherche', 'Elle lit ce que les autres ont laissé.'] };
  const k = Object.keys(q).sort((a, b) => q[b] - q[a])[0]; return { penchants: q, nom: v.h < 60 ? 'Une âme arrive' : noms[k][0], phrase: v.h < 60 ? 'Laissons-lui le temps.' : noms[k][1] };
}
/** Place d'une etoile, de -1 a 1 : chaque lieu a son quartier du ciel, chaque objet toujours la meme place. Deux voyages differents, deux figures differentes. */
export function place(e) {
  const r = LIEUX[e.scene]?.rang ?? 0, c = [[-.66, .10], [-.25, -.16], [.20, .16], [.60, -.12], [.92, .05]][r], a = e.a * Math.PI * 2, d = .06 + .30 * Math.sqrt(e.b); return [c[0] + Math.cos(a) * d * (r === 4 ? .2 : .86), c[1] + Math.sin(a) * d * 1.25];
}
/** Les traits : chaque nouvelle etoile rejoint la plus proche de son quartier ; d'un lieu a l'autre, un pointille suit le voyage. Rend des couples [depuis, vers, meme lieu]. */
export function traits(etoiles) {
  const l = []; etoiles.forEach((s, i) => { if (!i) return; const [x, y] = place(s); let m = -1, d = 9; for (let k = 0; k < i; k++) if (etoiles[k].scene === s.scene) { const [u, w] = place(etoiles[k]), q = Math.hypot(u - x, (w - y) * .8); if (q < d) { d = q; m = k; } } l.push(m < 0 ? [i - 1, i, false] : [m, i, true]); }); return l;
}
export function resumer(l) {
  const v = vide(); for (const m of l) avancer(v, m); const temps = {}; for (const k in v.temps) { const s = k.split('/')[0]; temps[s] = (temps[s] || 0) + v.temps[k]; }
  return { id: v.id, appareil: v.appareil, debut: v.debut, duree: v.h, metres: v.metres, gestes: v.gestes, objets: v.objets.size, caches: [...v.caches], fin: v.fin, mots: v.mots, calme: v.calmeMax, ame: portrait(v).nom, temps, etoiles: v.etoiles.map(e => ({ nom: e.nom, scene: e.scene, a: e.a, b: e.b, cache: e.cache })) };
}
