// Assemble les pages : pages/*.html (un titre, une description, un corps) et le gabarit ci-dessous, vers sortie/. Aucune bibliotheque. Usage : node construire.mjs
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const ICI = path.dirname(fileURLToPath(import.meta.url)), SORTIE = path.join(ICI, 'sortie'), ADRESSE = process.env.ADRESSE || 'https://outrevoix.ulysse.host';
/** Les sept pages, dans l'ordre. Chacune a son signe : un anneau ouvert, qui se ferme quand on l'a visitee. */
export const PAGES = [['index', "L’appel"], ['essai', "L’essai"], ['lieux', 'Les lieux'], ['ecriture', "L’écriture"], ['coulisses', 'Les coulisses'], ['cachees', 'Choses cachées'], ['repondre', 'Répondre']];
export const signe = (i, t = 22) => { const a = i * 51 + 20, r = 8, p = d => { const q = d * Math.PI / 180; return `${(12 + r * Math.cos(q)).toFixed(2)} ${(12 + r * Math.sin(q)).toFixed(2)}`; }; const c = ['', '<circle cx="12" cy="12" r="1.9" fill="currentColor" stroke="none"/>', '<path d="M9 12h6"/>', '<path d="M12 9v6"/>'][i % 4]; return `<svg class="signe" width="${t}" height="${t}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M${p(a + 32)}A${r} ${r} 0 1 1 ${p(a - 32)}"/><path class="reste" d="M${p(a - 32)}A${r} ${r} 0 0 1 ${p(a + 32)}"/>${c}</svg>`; };
const lien = n => n === 'index' ? '/' : '/' + n;
function gabarit(nom, { titre, description, classe = '', corps }) {
  const i = PAGES.findIndex(p => p[0] === nom), suite = i >= 0 ? PAGES[(i + 1) % PAGES.length] : PAGES[0], t = nom === 'index' ? 'Outrevoix, un jeu contemplatif en réalité virtuelle' : `${titre} · Outrevoix`;
  return `<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>${t}</title><meta name="description" content="${description}"><meta name="theme-color" content="#0d0720">
<meta property="og:title" content="${t}"><meta property="og:description" content="${description}"><meta property="og:image" content="${ADRESSE}/images/partage.jpg"><meta property="og:type" content="website"><meta property="og:url" content="${ADRESSE}${lien(nom)}"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/images/icone.png"><link rel="preload" href="/polices/Forum.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="/site.css"><script type="module" src="/site.js"></script></head>
<body class="${nom} ${classe}" data-page="${nom}"><a class="passer" href="#corps">Aller au contenu</a>
<header class="tete"><a class="nom" href="/">Outrevoix</a><button class="ouvrir" aria-expanded="false" aria-controls="menu">Menu</button><nav id="menu" aria-label="Pages">${PAGES.map(([n, x], k) => `<a href="${lien(n)}" data-n="${n}"${n === nom ? ' aria-current="page"' : ''}>${signe(k)}<span>${x}</span></a>`).join('')}</nav></header>
<main id="corps">${corps}</main>
<footer class="pied">${i >= 0 ? `<a class="suite" href="${lien(suite[0])}"><small>Ensuite</small>${suite[1]}</a>` : ''}<div class="quatrieme" data-quatrieme><p>Sept signes, sept pages. <span data-compte></span></p></div>
<p>Un jeu d’Ulysse Pennetier et Valentin Babic. Merci à EVA Games à Troyes, à l’IUT de Troyes, département MMI, et aux testeurs.</p><p class="petit">Polices Forum, de Denis Masharov, et Alegreya, de Juan Pablo del Peral. Aucun traceur, aucune publicité.</p><p class="ecoute">À ceux qui écoutent encore.</p></footer></body></html>`;
}
export function construire() {
  fs.rmSync(SORTIE, { recursive: true, force: true }); fs.cpSync(path.join(ICI, 'public'), SORTIE, { recursive: true });
  for (const f of fs.readdirSync(path.join(ICI, 'pages'))) {
    const s = fs.readFileSync(path.join(ICI, 'pages', f), 'utf8'), m = /^<!--([\s\S]*?)-->\s*/.exec(s); if (!m) throw new Error(`${f} : il manque l'entete <!-- {"titre": …} -->`); const nom = f.replace('.html', '');
    const corps = s.slice(m[0].length).replace(/\{\{signe (\d+)(?: (\d+))?\}\}/g, (_, i, t) => signe(+i, +t || 22)).replace(/>[^<]+/g, t => t.replace(/(?<=\p{L})'(?=\p{L})/gu, '’')); fs.writeFileSync(path.join(SORTIE, f), gabarit(nom, { ...JSON.parse(m[1].replace(/(?<=\p{L})'(?=\p{L})/gu, '’')), corps }));
  }
  fs.writeFileSync(path.join(SORTIE, 'sitemap.xml'), `<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">${PAGES.map(([n]) => `<url><loc>${ADRESSE}${lien(n)}</loc></url>`).join('')}</urlset>`); fs.writeFileSync(path.join(SORTIE, 'robots.txt'), `User-agent: *\nDisallow: /moderation\nSitemap: ${ADRESSE}/sitemap.xml\n`);
}
if (process.argv[1] === fileURLToPath(import.meta.url)) { construire(); console.log('Site construit dans sortie/'); }
