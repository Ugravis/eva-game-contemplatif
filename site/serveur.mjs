// Site d'Outrevoix : pages, et recueil des voix des joueurs. Aucune bibliotheque. Usage : CLE_MODERATION=... node serveur.mjs
// Une voix n'apparait sur le site qu'apres validation dans /moderation. Les remarques privees n'y apparaissent jamais.
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import crypto from 'node:crypto'; import zlib from 'node:zlib'; import { fileURLToPath } from 'node:url'; import { construire } from './construire.mjs';
const ICI = path.dirname(fileURLToPath(import.meta.url)), SORTIE = path.join(ICI, 'sortie'), DONNEES = process.env.DONNEES || path.join(ICI, 'donnees'), FICHIER = path.join(DONNEES, 'voix.json'), PORT = +process.env.PORT || 4790, CLE = process.env.CLE_MODERATION || '';
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.json': 'application/json; charset=utf-8', '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.woff2': 'font/woff2', '.mp4': 'video/mp4', '.mp3': 'audio/mpeg', '.vtt': 'text/vtt; charset=utf-8', '.xml': 'application/xml', '.txt': 'text/plain; charset=utf-8' };
construire(); fs.mkdirSync(DONNEES, { recursive: true });
let voix = []; if (fs.existsSync(FICHIER)) voix = JSON.parse(fs.readFileSync(FICHIER, 'utf8'));
function garder() { const t = FICHIER + '.tmp'; fs.writeFileSync(t, JSON.stringify(voix, null, 1)); fs.renameSync(t, FICHIER); }

const FINS = ['', 'rentrer', 'rester', 'aucune'], LIEUX = ['', 'temple', 'cite', 'lune', 'airs']; const propre = (s, n) => typeof s === 'string' ? s.replace(/[\u0000-\u0009\u000b-\u001f\u007f\u202a-\u202e\u2066-\u2069]/g, ' ').replace(/\n{3,}/g, '\n\n').trim().slice(0, n) : '';
// Cinq envois par heure et par visiteur. L'adresse n'est jamais gardee : seulement une empreinte, en memoire, dont le sel change a chaque demarrage.
const sel = crypto.randomBytes(16), passages = new Map(); function trop(q) { const ip = (process.env.DERRIERE_PROXY ? String(q.headers['x-forwarded-for'] || '').split(',').pop().trim() : '') || q.socket.remoteAddress || ''; const e = crypto.createHash('sha256').update(sel).update(ip).digest('base64'), t = Date.now(), l = (passages.get(e) || []).filter(x => t - x < 3600e3); if (passages.size > 5000) passages.clear(); if (l.length >= 5) return true; l.push(t); passages.set(e, l); return false; }
const permis = q => { if (CLE.length < 12) return false; const a = crypto.createHash('sha256').update(String(q.headers.authorization || '')).digest(), b = crypto.createHash('sha256').update('Bearer ' + CLE).digest(); return crypto.timingSafeEqual(a, b); };
const lire = q => new Promise((ok, non) => { let s = ''; q.setEncoding('utf8'); q.on('data', d => { s += d; if (s.length > 12000) { non(new Error('trop long')); q.destroy(); } }); q.on('end', () => { try { ok(JSON.parse(s)); } catch (e) { non(e); } }); q.on('error', non); });

async function api(q, r, u) {
  const rendre = (c, o) => { r.writeHead(c, { 'content-type': TYPES['.json'], 'cache-control': 'no-store' }); r.end(JSON.stringify(o)); };
  if (u.pathname === '/api/voix' && q.method === 'GET') return rendre(200, voix.filter(v => v.etat === 'publiee').map(({ id, nom, texte, fin, lieu, date }) => ({ id, nom, texte, fin, lieu, date: date.slice(0, 10) })));
  if (u.pathname === '/api/voix' && q.method === 'POST') {
    if (!/^application\/json/.test(q.headers['content-type'] || '')) return rendre(415, { erreur: 'Format inattendu.' }); let m; try { m = await lire(q); } catch { return rendre(400, { erreur: 'Message illisible.' }); }
    if (m.site) return rendre(200, { ok: true });      // champ invisible : seul un robot le remplit
    const v = { id: crypto.randomUUID(), date: new Date().toISOString(), etat: 'attente', nom: propre(m.nom, 40), texte: propre(m.texte, 400), prive: propre(m.prive, 2000), fin: FINS.includes(m.fin) ? m.fin : '', lieu: LIEUX.includes(m.lieu) ? m.lieu : '', confort: [1, 2, 3, 4, 5].includes(+m.confort) ? +m.confort : null };
    if (!v.texte && !v.prive) return rendre(400, { erreur: 'Écrivez au moins quelques mots.' }); if (trop(q)) return rendre(429, { erreur: 'Beaucoup de messages en peu de temps. Réessayez dans une heure.' }); if (voix.length > 20000) return rendre(503, { erreur: 'Le ciel est plein pour le moment.' }); voix.push(v); garder(); return rendre(201, { ok: true });
  }
  if (u.pathname === '/api/moderation') {
    if (!permis(q)) return setTimeout(() => rendre(401, { erreur: CLE.length < 12 ? 'Modération désactivée : définir CLE_MODERATION, 12 caractères au moins.' : 'Clé refusée.' }), 600); if (q.method === 'GET') return rendre(200, voix);
    if (q.method === 'POST') { let m; try { m = await lire(q); } catch { return rendre(400, { erreur: 'Illisible.' }); } const v = voix.find(x => x.id === m.id); if (!v) return rendre(404, { erreur: 'Voix inconnue.' }); if (m.etat === 'supprimer') voix = voix.filter(x => x !== v); else if (['publiee', 'attente', 'refusee'].includes(m.etat)) v.etat = m.etat; else return rendre(400, { erreur: 'Etat inconnu.' }); garder(); return rendre(200, { ok: true }); }
  }
  rendre(404, { erreur: 'Introuvable.' });
}

http.createServer((q, r) => {
  r.setHeader('x-content-type-options', 'nosniff'); r.setHeader('referrer-policy', 'strict-origin-when-cross-origin'); r.setHeader('x-frame-options', 'DENY'); r.setHeader('content-security-policy', "default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; media-src 'self' blob:; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'");
  let u, p; try { u = new URL(q.url, 'http://x'); p = path.normalize(decodeURIComponent(u.pathname)); } catch { r.writeHead(400); return r.end(); } if (p.startsWith('/api/')) return api(q, r, u).catch(e => { console.error(e); if (!r.headersSent) r.writeHead(500); r.end(); });
  if (q.method !== 'GET' && q.method !== 'HEAD') { r.writeHead(405); return r.end(); }
  let f = path.join(SORTIE, p === '/' ? 'index.html' : p); if (!path.extname(f)) f += '.html'; if (!f.startsWith(SORTIE + path.sep)) { r.writeHead(403); return r.end(); }
  fs.stat(f, (e, s) => {
    if (e || !s.isFile()) { r.writeHead(404, { 'content-type': TYPES['.html'] }); return fs.createReadStream(path.join(SORTIE, '404.html')).pipe(r); }
    const x = path.extname(f), h = { 'content-type': TYPES[x] || 'application/octet-stream', 'cache-control': ['.html', '.js', '.css'].includes(x) ? 'no-cache' : 'public, max-age=604800', 'last-modified': s.mtime.toUTCString(), 'accept-ranges': 'bytes' }; if (Date.parse(q.headers['if-modified-since'] || '') >= Math.floor(s.mtimeMs / 1000) * 1000) { r.writeHead(304, h); return r.end(); }
    const texte = ['.html', '.js', '.css', '.svg', '.xml', '.txt', '.vtt'].includes(x); if (texte && /\bgzip\b/.test(q.headers['accept-encoding'] || '')) { r.writeHead(200, { ...h, 'content-encoding': 'gzip', vary: 'accept-encoding' }); if (q.method === 'HEAD') return r.end(); return fs.createReadStream(f).pipe(zlib.createGzip()).pipe(r); }
    const g = /^bytes=(\d*)-(\d*)$/.exec(q.headers.range || ''); let a = 0, b = s.size - 1; if (g && (g[1] || g[2])) { a = g[1] ? +g[1] : Math.max(0, s.size - +g[2]); b = g[1] && g[2] ? Math.min(+g[2], b) : b; if (a > b) { r.writeHead(416, { 'content-range': `bytes */${s.size}` }); return r.end(); } h['content-range'] = `bytes ${a}-${b}/${s.size}`; }
    h['content-length'] = b - a + 1; r.writeHead(h['content-range'] ? 206 : 200, h); if (q.method === 'HEAD') return r.end(); fs.createReadStream(f, { start: a, end: b }).pipe(r);
  });
}).listen(PORT, () => console.log(`Outrevoix : http://localhost:${PORT}${CLE.length < 12 ? '\nModération désactivée (CLE_MODERATION absente ou trop courte).' : ''}`));
