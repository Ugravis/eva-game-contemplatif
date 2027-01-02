// Panneau « En direct » d'Outrevoix. Aucune bibliotheque : node serveur.mjs
//   casque -> TCP 47800, une ligne de JSON par message (Direct.cs) ; le casque trouve ce PC par un appel UDP sur le meme port
//   navigateur <- HTTP 4780, pages et flux d'evenements (/flux)
// Chaque voyage est garde dans voyages/, sans rien de personnel : numero tire au hasard, gestes, lieux, places dans la salle.
import http from 'node:http'; import net from 'node:net'; import dgram from 'node:dgram'; import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os'; import { fileURLToPath } from 'node:url';
import { resumer } from './public/calcul.js';

const ICI = path.dirname(fileURLToPath(import.meta.url)), PUBLIC = path.join(ICI, 'public'), VOYAGES = process.env.VOYAGES || path.join(ICI, 'voyages');
const PORT = +process.env.PORT || 4780, CASQUE = +process.env.PORT_CASQUE || 47800, LIGNE_MAX = 200_000, JOURNAL_MAX = 60_000;
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.json': 'application/json; charset=utf-8', '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg', '.ttf': 'font/ttf', '.woff2': 'font/woff2', '.mp4': 'video/mp4' };
fs.mkdirSync(VOYAGES, { recursive: true });

// ---------------------------------------------------------------- Voyage en cours
const clients = new Set(); let journal = [], voyage = null, fichier = null, relie = false, dernierEtat = 0;
const dire = (nom, o) => { const m = `event: ${nom}\ndata: ${JSON.stringify(o)}\n\n`; for (const r of clients) r.write(m); };
const ID = /^[a-z0-9]{4,32}$/i;

function recevoir(ligne) {
  if (!ligne.trim()) return; let m; try { m = JSON.parse(ligne); } catch { return; } if (!m || typeof m.t !== 'string') return;
  if (m.t === 'voyage') {
    if (!ID.test(m.id || '')) return;
    if (voyage !== m.id) { clore(); voyage = m.id; journal = []; fichier = fs.createWriteStream(path.join(VOYAGES, `${new Date().toISOString().slice(0, 19).replace(/:/g, '-')}_${m.id}.jsonl`), { flags: 'a' }); m.date = Date.now(); dire('nouveau', { id: m.id }); }
    else if (journal.length) return;      // liaison coupee puis revenue : le meme voyage continue
  }
  // Les places arrivent dix fois par seconde : toutes vont a l'ecran, deux par seconde au journal.
  const garder = m.t !== 'etat' || m.h - dernierEtat >= .5 || m.h < dernierEtat; if (m.t === 'etat' && garder) dernierEtat = m.h;
  if (garder && journal.length < JOURNAL_MAX) { journal.push(m); fichier?.write(JSON.stringify(m) + '\n'); } dire('m', m);
}
function clore() { fichier?.end(); fichier = null; passes = null; }

/** Resume de tous les voyages gardes : combien, duree, choix des fins. Calcule une fois, refait apres chaque voyage. */
let passes = null;
function voyages() {
  if (passes) return passes; passes = [];
  for (const n of fs.readdirSync(VOYAGES).filter(n => n.endsWith('.jsonl')).sort().slice(-400)) {
    try { const l = fs.readFileSync(path.join(VOYAGES, n), 'utf8').split('\n').filter(Boolean).map(x => JSON.parse(x)); const r = resumer(l); if (r.duree > 20 && (r.appareil !== 'editeur' || process.env.ESSAIS)) passes.push({ fichier: n, ...r }); } catch { /* fichier coupe : ignore */ }
  }
  return passes;
}

// ---------------------------------------------------------------- Casque
net.createServer(s => {
  s.setNoDelay(true); s.setEncoding('utf8'); s.write('OUTREVOIX !'); let reste = ''; relie = true; dire('liaison', { relie, depuis: s.remoteAddress }); console.log('Casque relié :', s.remoteAddress); s.setTimeout(8000, () => s.destroy());
  s.on('data', d => { reste += d; if (reste.length > LIGNE_MAX) return s.destroy(); let i; while ((i = reste.indexOf('\n')) >= 0) { recevoir(reste.slice(0, i)); reste = reste.slice(i + 1); } });
  s.on('error', () => {}); s.on('close', () => { casques.delete(s); relie = casques.size > 0; passes = null; dire('liaison', { relie }); console.log('Casque parti.'); });
  for (const c of casques) c.destroy(); casques.clear(); casques.add(s);      // un seul joueur a la fois : le dernier arrive
}).on('error', e => { console.error(`Port ${CASQUE} indisponible : ${e.message}`); process.exit(1); }).listen(CASQUE);
const casques = new Set();
const appel = dgram.createSocket({ type: 'udp4', reuseAddr: true }); appel.on('message', (m, de) => { if (m.toString() === 'OUTREVOIX ?') appel.send('OUTREVOIX !', de.port, de.address); }); appel.on('error', e => console.error('Recherche du casque impossible :', e.message)); appel.bind(CASQUE);

// ---------------------------------------------------------------- Pages
const serveur = http.createServer((q, r) => {
  const u = new URL(q.url, 'http://x'); const json = o => { r.writeHead(200, { 'content-type': TYPES['.json'], 'cache-control': 'no-store' }); r.end(JSON.stringify(o)); };
  if (q.method !== 'GET' && q.method !== 'HEAD') { r.writeHead(405); return r.end(); }
  if (u.pathname === '/flux') {
    r.writeHead(200, { 'content-type': 'text/event-stream', 'cache-control': 'no-store', connection: 'keep-alive' }); r.write(`event: tout\ndata: ${JSON.stringify({ relie, journal })}\n\n`);
    clients.add(r); const b = setInterval(() => r.write(': ici\n\n'), 15000); q.on('close', () => { clearInterval(b); clients.delete(r); }); return;
  }
  if (u.pathname === '/voyages') return json(voyages());
  if (u.pathname === '/adresse') return json({ ips: Object.values(os.networkInterfaces()).flat().filter(i => i.family === 'IPv4' && !i.internal).map(i => i.address), port: PORT });
  if (u.pathname.startsWith('/voyage/')) { const n = path.basename(decodeURIComponent(u.pathname.slice(8))); const f = path.join(VOYAGES, n); if (!/^[\w-]+\.jsonl$/.test(n) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); } return json(fs.readFileSync(f, 'utf8').split('\n').filter(Boolean).map(x => JSON.parse(x))); }
  let p; try { p = path.normalize(decodeURIComponent(u.pathname)); } catch { r.writeHead(400); return r.end(); }
  const f = path.join(PUBLIC, p.endsWith('/') ? p + 'index.html' : p); if (!f.startsWith(PUBLIC + path.sep)) { r.writeHead(403); return r.end(); }
  fs.stat(f, (e, s) => {
    if (e || !s.isFile()) { r.writeHead(404, { 'content-type': TYPES['.html'] }); return r.end('Introuvable'); } const h = { 'content-type': TYPES[path.extname(f)] || 'application/octet-stream', 'cache-control': 'no-cache', 'accept-ranges': 'bytes' };
    const g = /^bytes=(\d*)-(\d*)$/.exec(q.headers.range || ''); let a = 0, b = s.size - 1; if (g && (g[1] || g[2])) { a = g[1] ? +g[1] : Math.max(0, s.size - +g[2]); b = g[1] && g[2] ? Math.min(+g[2], b) : b; if (a > b) { r.writeHead(416); return r.end(); } h['content-range'] = `bytes ${a}-${b}/${s.size}`; }
    h['content-length'] = b - a + 1; r.writeHead(h['content-range'] ? 206 : 200, h); if (q.method === 'HEAD') return r.end(); fs.createReadStream(f, { start: a, end: b }).pipe(r);
  });
}).on('error', e => { console.error(`Port ${PORT} indisponible : ${e.message}`); process.exit(1); }).listen(PORT, () => console.log(`Outrevoix, en direct : http://localhost:${PORT}\nEn attente du casque (port ${CASQUE})…`));
for (const s of ['SIGINT', 'SIGTERM']) process.on(s, () => { clore(); process.exit(0); });
