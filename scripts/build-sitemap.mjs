// Generuje public/sitemap.xml ze wszystkich indeksowalnych stron w public/ (pomija 404 i strony noindex).
// lastmod = dateModified z JSON-LD danej strony. Uruchamiane przez: npm run build
import { readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
const PUB = join(dirname(fileURLToPath(import.meta.url)), '..', 'public');
const SITE = 'https://punktywzon.pl';
const urls = readdirSync(PUB).filter(f => f.endsWith('.html')).sort().flatMap(f => {
  const html = readFileSync(join(PUB, f), 'utf8');
  if (/<meta name="robots" content="[^"]*noindex/.test(html)) return [];
  const mod = (html.match(/"dateModified":\s*"(\d{4}-\d{2}-\d{2})"/) || [])[1];
  if (!mod) throw new Error(`Brak dateModified w ${f}`);
  const path = f === 'index.html' ? '/' : '/' + f.replace(/\.html$/, '');
  const canonical = (html.match(/<link rel="canonical" href="([^"]+)"/) || [])[1];
  if (canonical !== SITE + path) throw new Error(`Canonical ${canonical} ≠ ${SITE + path} w ${f}`);
  return [{ loc: SITE + path, mod, pri: path === '/' ? '1.0' : '0.7' }];
});
const xml = `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${urls.map(u => `  <url>\n    <loc>${u.loc}</loc>\n    <lastmod>${u.mod}</lastmod>\n    <priority>${u.pri}</priority>\n  </url>`).join('\n')}
</urlset>
`;
writeFileSync(join(PUB, 'sitemap.xml'), xml);
console.log(`sitemap.xml: ${urls.length} adresów`);
