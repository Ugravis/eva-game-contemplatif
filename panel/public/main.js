import { LIEUX, ETAPES, VOIX, CACHES } from './donnees.js'; import { vide, avancer, portrait, place, traits } from './calcul.js';
const $ = s => document.querySelector(s), B = document.body, OR = '#e8c896', LILAS = '#cdbdf0', VIO = '#9654ff'; let v = vide(), relie = false, dernier = 0, lisse = null;
const duree = s => { s = Math.max(0, Math.round(s)); return s < 60 ? [s, 's'] : s < 3600 ? [Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0'), 'min'] : [Math.floor(s / 3600) + ' h ' + String(Math.floor(s / 60) % 60).padStart(2, '0'), '']; }, pluriel = (n, a, b) => n > 1 ? b : a;

// ---------------------------------------------------------------- Liaison
const Q = new URLSearchParams(location.search), rejoue = Q.get('rejouer'), flux = rejoue ? new EventTarget() : new EventSource('flux');
/** ?rejouer=fichier.jsonl&vitesse=20 : revoir un voyage garde, ou montrer le panneau sans casque. */
async function rejouer() {
  const l = await (await fetch('voyage/' + encodeURIComponent(rejoue))).json(), k = +Q.get('vitesse') || 1; let i = 0; const t0 = performance.now(); relie = true;
  const suite = () => { const h = (performance.now() - t0) / 1000 * k; while (i < l.length && (l[i].h ?? 0) <= h) { const m = l[i++]; avancer(v, m); dernier = performance.now(); if (m.t === 'replique') parler(m); if (m.t === 'geste') faire(m); if (m.t !== 'etat') tout(); } if (i < l.length) setTimeout(suite, 30); else setInterval(() => dernier = performance.now(), 3000); }; suite();
}
if (rejoue) rejouer();
flux.addEventListener('tout', e => { const d = JSON.parse(e.data); v = vide(); for (const m of d.journal) avancer(v, m); relie = d.relie; dernier = relie ? performance.now() : 0; lisse = null; parler(null); tout(); });
flux.addEventListener('nouveau', () => { v = vide(); lisse = null; parler(null); tout(); });
flux.addEventListener('liaison', e => { relie = JSON.parse(e.data).relie; if (relie) dernier = performance.now(); tout(); });
flux.addEventListener('m', e => { const m = JSON.parse(e.data); avancer(v, m); dernier = performance.now(); if (m.t === 'replique') parler(m); if (m.t === 'geste') faire(m); if (m.t !== 'etat') tout(); });
flux.onerror = () => { relie = false; tout(); };

// ---------------------------------------------------------------- Textes
let minuteur, finGeste;
/** Comme dans le jeu : chaque lettre est d'abord un signe du peuple ancien, puis devient lisible. */
function parler(m) {
  const z = $('#parole'); clearInterval(minuteur); if (!m) return z.className = ''; const figure = ['naem', 'ilvane', 'teour', 'ame'].includes(m.voix), p = z.querySelector('p'); z.querySelector('b').textContent = VOIX[m.voix] || ''; z.className = 'la ' + m.voix; p.setAttribute('aria-label', m.texte);
  p.replaceChildren(...[...m.texte].map((c, i) => { const s = document.createElement('i'); s.textContent = c; s.style.opacity = 0; s.style.setProperty('--a', (i * 97 % 4) * 90 + 'deg'); if (figure && /\S/.test(c)) s.className = 'signe'; return s; })); let n = 0; const l = [...p.children];
  minuteur = setInterval(() => { if (l[n]) l[n].style.opacity = 1; if (l[n - 7]) l[n - 7].className = ''; if (++n > l.length + 7) { clearInterval(minuteur); minuteur = setTimeout(() => z.classList.remove('la'), 1800 + 35 * m.texte.length); } }, 40);
}
function faire(m) { $('#geste').textContent = m.nom in CACHES ? 'Trouvé : ' + CACHES[m.nom] : m.action; clearTimeout(finGeste); finGeste = setTimeout(() => $('#geste').textContent = '', 6000); }

function tout() {
  const actif = relie && (v.scene || v.etape) && v.etape !== 'Attente'; B.dataset.etat = actif ? 'joue' : 'attente'; $('#liaison').textContent = relie ? 'Casque relié' : 'Casque absent'; if (!actif) veiller(); else $('#veille video').pause();
  const l = LIEUX[v.scene], e = ETAPES[v.etape]; B.style.setProperty('--teinte', l?.teinte || OR); $('#lieu-rang').textContent = e ? 'Prologue' : l ? l.rang < 4 ? `Scène ${l.rang + 1} sur 4` : 'Épilogue' : ''; $('#lieu-nom').textContent = e || l?.nom || ''; $('#lieu-zone').textContent = v.menu ? 'Le menu est ouvert' : e ? '' : l?.zones[v.zone] || '';
  route(); ame(); chiffres();
}
function ame() {
  const p = portrait(v); $('#ame h2').textContent = p.nom; $('#ame > p').textContent = p.phrase; const n = { marche: 'Marcher', touche: 'Toucher', veille: 'Contempler', lit: 'Chercher' }, u = $('#ame ul');
  if (!u.children.length) for (const k in n) { const li = document.createElement('li'); li.innerHTML = `<span>${n[k]}</span><b data-k="${k}"></b>`; u.append(li); } for (const b of u.querySelectorAll('b')) b.style.setProperty('--v', p.penchants[b.dataset.k].toFixed(3));
}
function chiffres() {
  const t = v.regard.haut + v.regard.loin + v.regard.bas, c = v.calme > 8 ? [...duree(v.calme), 'immobile, en ce moment'] : [...duree(v.calmeMax), 'la plus longue contemplation'];
  const l = [[...duree(v.h), 'depuis l\'appel'], [Math.round(v.metres), 'm', 'parcourus à pied'], c, [t ? Math.round(v.regard.haut / t * 100) : 0, '%', 'du temps, les yeux au ciel'], [v.objets.size, '', pluriel(v.objets.size, 'chose touchée ou regardée', 'choses touchées ou regardées')], [v.caches.size, `/ ${Object.keys(CACHES).length}`, 'choses cachées'], [v.mots, '', 'mots entendus'], [Math.round(v.gesteMains), 'm', 'parcourus par les mains']];
  const z = $('#chiffres'); while (z.children.length < l.length) { const d = document.createElement('div'); d.innerHTML = '<b></b><span></span>'; z.append(d); } l.forEach(([a, u, n], i) => { const [b, s] = z.children[i].children; const x = `${a} <small>${u}</small>`; if (b.dataset.x !== x) { b.dataset.x = x; b.innerHTML = x; } s.textContent = n; });
}
/** Quatre planetes sur une orbite, puis les deux fins. */
function route() {
  const z = $('#route'), L = z.clientWidth || 1000, H = z.clientHeight || 84, r = LIEUX[v.scene]?.rang ?? -1, ordre = ['S1_TempleTerre', 'S2_Cite', 'S3_Lune', 'S4_TempleAir'], X = i => L * (.06 + i * .215), Y = x => H * .30 + 15 * ((x / L - .45) / .5) ** 2; let s = `<path d="M0 ${Y(0)} Q${L * .45} ${H * .30 - 15} ${L * .80} ${Y(L * .8)}" fill="none" stroke="${OR}" stroke-opacity=".6" stroke-width="1.5"/>`;
  const rond = (x, y, nom, k, la, c, fait) => `<g><circle cx="${x}" cy="${y}" r="${la ? 13 : 8}" fill="${fait || la ? c : '#3a2466'}"/>${la ? `<ellipse cx="${x}" cy="${y}" rx="25" ry="7" transform="rotate(-16 ${x} ${y})" fill="none" stroke="${OR}" stroke-width="1.8"/>` : ''}<text x="${x}" y="${y + 36}" text-anchor="middle" fill="${la ? '#fff' : LILAS}" font-size="17">${L > 620 || la ? nom : ''}</text></g>`;
  ordre.forEach((k, i) => s += rond(X(i), Y(X(i)), LIEUX[k].nom, k, i === r, LIEUX[k].teinte, i < r)); for (const [k, x, d] of [['S5_FinRentrer', .875, -4], ['S5_FinRester', .965, -4]]) { const y = Y(L * .8) + d; s += `<path d="M${L * .80} ${Y(L * .8)} L${L * x} ${y}" stroke="${OR}" stroke-opacity=".28" stroke-dasharray="2 6"/>` + rond(L * x, y, LIEUX[k].nom, k, v.scene === k, LIEUX[k].teinte, false); } z.innerHTML = `<svg viewBox="0 0 ${L} ${H}">${s}</svg>`;
}

// ---------------------------------------------------------------- Dessins
function toile(c) { const d = Math.min(2, devicePixelRatio || 1), l = c.clientWidth, h = c.clientHeight; if (c.width !== Math.round(l * d) || c.height !== Math.round(h * d)) { c.width = Math.round(l * d); c.height = Math.round(h * d); } const g = c.getContext('2d'); g.setTransform(d, 0, 0, d, 0, 0); g.clearRect(0, 0, l, h); return [g, l, h]; }
const semis = Array.from({ length: 130 }, (_, i) => [(i * .61803) % 1, (i * .41421 + i * i * .0137) % 1, .5 + (i * 7 % 10) / 10]);
/** La constellation : une etoile par objet, toujours a la meme place ; le trait suit l'ordre du joueur. */
export function ciel(c, etoiles, { fond = true, t = 0, nom = false } = {}) {
  const [g, l, h] = toile(c); if (!l) return; const X = x => l * (.5 + x * .46), Y = y => h * (.48 + y * .80); if (fond) for (const [x, y, r] of semis) { g.globalAlpha = .18 + .22 * r; g.fillStyle = '#fff'; g.beginPath(); g.arc(x * l, y * h, r * .8, 0, 7); g.fill(); } g.globalAlpha = 1;
  g.strokeStyle = OR; g.lineWidth = 1; g.globalAlpha = .30; for (const k of [.62, .86]) { g.beginPath(); g.ellipse(l / 2, h * .48, l * .5 * k, h * .5 * k, -.12, 0, 7); g.stroke(); } g.globalAlpha = 1; const e = Math.max(.55, Math.min(1.25, l / 420));
  for (const [i, j, ici] of traits(etoiles)) { const a = place(etoiles[i]), b = place(etoiles[j]); g.strokeStyle = ici ? '#cfb2ff' : '#a98be0'; g.globalAlpha = ici ? .75 : .45; g.lineWidth = 1.3 * e; g.setLineDash(ici ? [] : [2, 5]); g.beginPath(); g.moveTo(X(a[0]), Y(a[1])); g.lineTo(X(b[0]), Y(b[1])); g.stroke(); } g.setLineDash([]); g.globalAlpha = 1;
  etoiles.forEach((s, i) => { const [x, y] = place(s), u = X(x), w = Y(y), der = i === etoiles.length - 1, r = (s.cache ? 6.5 : 4) * e * (1 + .12 * Math.min(5, (s.n || 1) - 1)) * (der ? 1 + .22 * Math.sin(t * 3) : 1); g.fillStyle = s.cache ? OR : '#fff'; if (s.cache) { g.beginPath(); for (let k = 0; k < 8; k++) { const q = k % 2 ? r * .36 : r * 1.35, b = k * Math.PI / 4; g.lineTo(u + Math.sin(b) * q, w - Math.cos(b) * q); } g.fill(); } else { g.beginPath(); g.arc(u, w, r * .72, 0, 7); g.fill(); g.strokeStyle = LIEUX[s.scene]?.teinte || VIO; g.lineWidth = 1.6 * e; g.beginPath(); g.arc(u, w, r * 1.55, s.a * 7, s.a * 7 + 5); g.stroke(); } });
  if (nom) { g.fillStyle = LILAS; g.textAlign = 'center'; g.font = `${Math.round(15 * e)}px Forum`; g.fillText(nom, l / 2, h - 6); }
}
/** La salle vue d'en haut, 15 m x 8 m. Le joueur avance vers la droite, ou vers le haut quand la place est etroite. */
function salle(t) {
  const [g, l, h0] = toile($('#salle canvas')); if (!l) return; const h = h0 - 30, haut = h > l * .85, k = haut ? Math.min(l / 8.4, h / 15.4) : Math.min(l / 15.4, h / 8.4), c = LIEUX[v.scene]?.teinte || OR, tour = haut ? -Math.PI / 2 : 0; g.save(); g.translate(l / 2, h / 2); g.rotate(tour); const X = z => z * k, Y = x => x * k;
  g.fillStyle = '#180c38'; g.beginPath(); g.roundRect(X(-7.5), Y(-4), 15 * k, 8 * k, 12); g.fill(); g.clip(); g.strokeStyle = '#ffffff12'; g.lineWidth = 1; for (let m = -7; m <= 7; m++) { g.beginPath(); g.moveTo(X(m), Y(-4)); g.lineTo(X(m), Y(4)); g.stroke(); } for (let m = -3; m <= 3; m++) { g.beginPath(); g.moveTo(X(-7.5), Y(m)); g.lineTo(X(7.5), Y(m)); g.stroke(); }
  const T = v.trace; g.lineCap = g.lineJoin = 'round'; g.strokeStyle = c; for (let i = 1; i < T.length; i++) { const a = T[i - 1], b = T[i]; if (Math.hypot(a.x - b.x, a.z - b.z) > 2) continue; g.globalAlpha = .18 + .62 * Math.max(0, 1 - (v.h - b.h) / 45); g.lineWidth = .11 * k; g.beginPath(); g.moveTo(X(a.z), Y(a.x)); g.lineTo(X(b.z), Y(b.x)); g.stroke(); } g.globalAlpha = 1;
  for (const d of v.lieu?.dalles || []) { g.strokeStyle = VIO; g.lineWidth = 2.5; g.beginPath(); g.arc(X(d.z), Y(d.x), .62 * k, 0, 7); g.stroke(); g.globalAlpha = .25 + .2 * Math.sin(t * 1.6); g.fillStyle = VIO; g.beginPath(); g.arc(X(d.z), Y(d.x), .40 * k, 0, 7); g.fill(); g.globalAlpha = 1; }
  for (const o of v.lieu?.objets || []) { if (Math.abs(o.x) > 4 || Math.abs(o.z) > 7.5) continue; const fait = v.objets.has(v.scene + '/' + o.n), cache = o.n in CACHES, r = Math.max(3, .11 * k), vis = v.etat?.vise === o.n || v.tenu === o.n; g.strokeStyle = g.fillStyle = cache && fait ? OR : '#fff'; g.globalAlpha = fait || vis ? 1 : .42; g.lineWidth = 1.5; g.beginPath(); g.arc(X(o.z), Y(o.x), vis ? r * 1.9 : r * 1.4, o.x, o.x + (fait ? 7 : 5)); g.stroke(); if (fait) { g.beginPath(); g.arc(X(o.z), Y(o.x), r * .7, 0, 7); g.fill(); } } g.globalAlpha = 1;
  const e = lisse; if (e) { const x = X(e.p[2]), y = Y(e.p[0]), a = Math.atan2(e.r[0], e.r[2]); const d = g.createRadialGradient(x, y, 0, x, y, 2.6 * k); d.addColorStop(0, '#fff6'); d.addColorStop(1, '#fff0'); g.fillStyle = d; g.beginPath(); g.moveTo(x, y); g.arc(x, y, 2.6 * k, a - .55, a + .55); g.fill(); g.fillStyle = OR; for (const q of ['mg', 'md']) if (e[q] && Math.hypot(e[q][0] - e.p[0], e[q][2] - e.p[2]) < 1.3) { g.beginPath(); g.arc(X(e[q][2]), Y(e[q][0]), .09 * k, 0, 7); g.fill(); } g.fillStyle = '#fff'; g.beginPath(); g.arc(x, y, .20 * k, 0, 7); g.fill(); } g.restore();
}
/** La tapisserie : un fil par seconde. Sa couleur suit le lieu, sa lumiere la hauteur du regard, son trouble le mouvement ; un noeud d'or par geste. */
const rvb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16)), mele = (a, b, k) => a.map((x, i) => x + (b[i] - x) * k); let tisses = -1, cadre = '';
function tapis() {
  const c = $('#tapis canvas'); if (!c.clientWidth) return; const cle = c.clientWidth + 'x' + c.clientHeight + v.id; if (v.trame.length === tisses && cle === cadre) return; tisses = v.trame.length; cadre = cle; const [g, l, h0] = toile(c), h = h0 - 26, n = Math.max(240, v.trame.length + 20), w = l / n, R = 34, e = h / R; g.fillStyle = '#180c38'; g.fillRect(0, 0, l, h);
  v.trame.forEach((f, i) => {
    const pal = (LIEUX[f.s]?.fil || ['#333344', '#666688', '#aaaacc']).map(rvb), m = .5 + Math.max(-1, Math.min(1, f.y * 1.5)) * .42; for (let r = 0; r < R; r++) { const y = 1 - r / (R - 1), o = Math.sin(r * 1.7 + f.c * 2 + i * .11) * Math.min(.16, f.v * .16), d = Math.abs(y + o - m), q = Math.exp(-d * d * 42), b = .5 + .5 * Math.sin(y * 9 + f.c); let p = mele(pal[0], pal[1], .25 + .5 * b * (1 - d)); p = mele(p, pal[2], q); const s = (i + r) % 2 ? 1 : .80; g.fillStyle = `rgb(${p.map(x => x * s | 0)})`; g.fillRect(i * w, r * e, w + .6, e + .6); }
  });
  v.trame.forEach((f, i) => { const m = .5 + Math.max(-1, Math.min(1, f.y * 1.5)) * .42;
    if (f.noeud) { const x = (i + .5) * w, y = h * (1 - m), q = f.noeud === 2 ? 9 : 5.5; g.fillStyle = '#180c38'; g.beginPath(); g.moveTo(x, y - q - 2); g.lineTo(x + q + 2, y); g.lineTo(x, y + q + 2); g.lineTo(x - q - 2, y); g.fill(); g.fillStyle = f.noeud === 2 ? '#fff' : OR; g.beginPath(); g.moveTo(x, y - q); g.lineTo(x + q, y); g.lineTo(x, y + q); g.lineTo(x - q, y); g.fill(); }
  });
  g.font = '17px Forum'; g.fillStyle = LILAS; let a = ''; v.trame.forEach((f, i) => { if (f.s === a) return; a = f.s; g.fillText(LIEUX[f.s]?.nom || '', i * w + 2, h + 20); }); if (!v.trame.length) g.fillText('Le premier fil sera posé au réveil.', 4, h + 20);
}

// ---------------------------------------------------------------- Veille : personne ne joue
let veilleLe = -1e9;
async function veiller() {
  $('#veille video').play().catch(() => {}); if (performance.now() - veilleLe < 20000) return; veilleLe = performance.now(); let p = []; try { p = await (await fetch('voyages')).json(); } catch { return; }
  const r = p.filter(x => x.fin === 'S5_FinRentrer').length, s = p.filter(x => x.fin === 'S5_FinRester').length; $('#veille-mot').textContent = !p.length ? 'Quelqu\'un appelle. Personne n\'a encore répondu.' : `${p.length} ${pluriel(p.length, 'voyage', 'voyages')}` + (r + s ? ` : ${r} ${pluriel(r, 'âme est rentrée', 'âmes sont rentrées')}, ${s} ${pluriel(s, 'est restée', 'sont restées')}.` : '.');
  const z = $('#veille-cieux'); z.replaceChildren(); for (const x of p.slice(-5).reverse()) { const f = document.createElement('figure'); f.innerHTML = '<canvas></canvas><figcaption></figcaption>'; f.querySelector('figcaption').textContent = x.ame; z.append(f); ciel(f.querySelector('canvas'), x.etoiles, { fond: false }); }
}

// ---------------------------------------------------------------- Image du casque
const image = $('#image');
async function capter() { try { const s = await navigator.mediaDevices.getDisplayMedia({ video: { displaySurface: 'window', frameRate: 60, cursor: 'never' }, audio: false }); image.srcObject = s; B.classList.add('capte'); s.getVideoTracks()[0].onended = () => { B.classList.remove('capte'); image.srcObject = null; }; } catch { /* choix annule */ } }
const cad = { z: 1, x: 0, y: 0, a: 0, ...JSON.parse(localStorage.cadrage || '{}') }; function cadrer() { image.style.transform = `scale(${cad.z}) translate(${cad.x}%, ${cad.y}%) rotate(${cad.a}deg)`; localStorage.cadrage = JSON.stringify(cad); for (const k in cad) $(`#cadrage [name=${k}]`).value = cad[k]; } cadrer();
$('#cadrage').oninput = e => { cad[e.target.name] = +e.target.value; cadrer(); }; $('#zero').onclick = () => { Object.assign(cad, { z: 1, x: 0, y: 0, a: 0 }); cadrer(); };
function vue(n) { B.dataset.vue = n; localStorage.vue = n; for (const b of document.querySelectorAll('#barre [data-vue]')) b.setAttribute('aria-pressed', b.dataset.vue === n); cadre = ''; tout(); }
const plein = () => document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen();
/** Un souvenir a donner au joueur : sa constellation, en image. */
function garder() {
  const c = document.createElement('canvas'); c.style.cssText = 'position:fixed;left:-9999px;width:1400px;height:1000px'; B.append(c); const d = document.createElement('canvas'); d.style.cssText = 'position:fixed;left:-9999px;width:1400px;height:780px'; B.append(d); ciel(d, v.etoiles); const [g, l, h] = toile(c); g.fillStyle = '#0d0720'; g.fillRect(0, 0, l, h); g.drawImage(d, 0, 90, 1400, 780); g.textAlign = 'center'; g.fillStyle = '#fdf5ff'; g.font = '64px Forum'; g.fillText('Outrevoix', l / 2, 84); g.font = '38px Forum'; g.fillText(portrait(v).nom, l / 2, h - 82); g.fillStyle = LILAS; g.font = '24px Forum'; const t = duree(v.h); g.fillText(`${t[0]} ${t[1]}, ${Math.round(v.metres)} m à pied, ${v.caches.size} ${pluriel(v.caches.size, 'chose cachée trouvée', 'choses cachées trouvées')}. Le ${new Date().toLocaleDateString('fr-FR')}`, l / 2, h - 40);
  c.toBlob(b => { const a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = `outrevoix_${v.id || 'voyage'}.png`; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 5000); c.remove(); d.remove(); });
}
for (const b of document.querySelectorAll('#barre [data-vue]')) b.onclick = () => vue(b.dataset.vue); $('#capter').onclick = $('#b-capter').onclick = capter; $('#b-cadrer').onclick = () => $('#cadrage').open ? $('#cadrage').close() : $('#cadrage').show(); $('#b-plein').onclick = plein; $('#b-garder').onclick = garder;
onkeydown = e => { if (e.ctrlKey || e.metaKey || e.altKey) return; const f = { 1: () => vue('observatoire'), 2: () => vue('projection'), 3: () => vue('tapisserie'), c: capter, r: () => $('#b-cadrer').click(), f: plein, s: garder }[e.key.toLowerCase()]; if (f) f(); }; let calme; const bouger = () => { B.classList.remove('calme'); clearTimeout(calme); calme = setTimeout(() => B.classList.add('calme'), 4000); }; onpointermove = bouger; bouger();
if (!navigator.mediaDevices?.getDisplayMedia) { $('#sansimage').innerHTML = "<p>L'image du casque se montre sur le PC relié, à l'adresse localhost.</p>"; $('#b-capter').hidden = true; }

// ---------------------------------------------------------------- Boucle
let second = 0; function image_(ms) {
  const t = ms / 1000, e = v.etat; if (e) { if (!lisse || Math.hypot(lisse.p[0] - e.p[0], lisse.p[2] - e.p[2]) > 2.5) lisse = structuredClone(e); else { for (const k of ['p', 'r', 'mg', 'md']) if (e[k]) lisse[k] = lisse[k] ? lisse[k].map((x, i) => x + (e[k][i] - x) * .2) : [...e[k]]; else delete lisse[k]; } } else lisse = null;
  if (B.dataset.etat === 'joue') { salle(t); if ($('#ciel').offsetParent || B.dataset.vue !== 'tapisserie') ciel($('#ciel canvas'), v.etoiles, { t }); tapis(); } if (ms - second > 1000) { second = ms; if (relie && performance.now() - dernier > 9000) relie = false; if (B.dataset.etat === 'joue') { chiffres(); ame(); } else veiller(); if (relie !== (B.dataset.etat === 'joue')) tout(); } requestAnimationFrame(image_);
}
onresize = () => { cadre = ''; route(); }; document.fonts.ready.then(() => { vue(['observatoire', 'projection', 'tapisserie'].includes(new URLSearchParams(location.search).get('vue') || localStorage.vue) ? new URLSearchParams(location.search).get('vue') || localStorage.vue : 'observatoire'); requestAnimationFrame(image_); });
