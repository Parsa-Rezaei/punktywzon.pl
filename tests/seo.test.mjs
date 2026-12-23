// Testy SEO/GEO stron statycznych: tytuły, opisy, h1, canonical, JSON-LD, FAQ, sitemap, robots, llms.txt.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
const PUB = join(dirname(fileURLToPath(import.meta.url)), '..', 'public');
const SITE = 'https://punktywzon.pl';
const pages = readdirSync(PUB).filter(f => f.endsWith('.html') && f !== '404.html');
const read = f => readFileSync(join(PUB, f), 'utf8');
const ldOf = h => [...h.matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g)].flatMap(m => { const j = JSON.parse(m[1]); return j['@graph'] || [j]; });
const text = s => s.replace(/<[^>]+>/g, ' ').replace(/&quot;/g, '"').replace(/&amp;/g, '&').replace(/\s+/g, ' ').trim();

for (const f of pages) {
  test(`${f}: lang, title ≤60, description 120–158, jeden h1, canonical, brak noindex`, () => {
    const h = read(f);
    assert.match(h, /<html lang="pl">/);
    const title = h.match(/<title>([^<]*)<\/title>/)[1];
    assert.ok(title.length >= 30 && title.length <= 60, `${title.length}: ${title}`);
    const desc = h.match(/<meta name="description" content="([^"]*)">/)[1];
    assert.ok(desc.length >= 120 && desc.length <= 158, `${desc.length}`);
    assert.equal((h.match(/<h1[\s>]/g) || []).length, 1);
    const path = f === 'index.html' ? '/' : '/' + f.replace(/\.html$/, '');
    assert.match(h, new RegExp(`<link rel="canonical" href="${SITE}${path}">`));
    assert.doesNotMatch(h, /noindex/);
    for (const m of ['og:title', 'og:description', 'og:image', 'og:url']) assert.match(h, new RegExp(`property="${m}"`));
    assert.match(h, /property="og:locale" content="pl_PL"/);
    assert.match(h, /name="twitter:card"/);
    assert.match(h, /rel="apple-touch-icon"/);
    assert.match(h, /rel="manifest"/);
    assert.doesNotMatch(h, new RegExp(['kalkulator', 'wzon'].join(''), 'i'));
    const lds = ldOf(h);
    assert.ok(lds.length >= 2, 'JSON-LD');
    for (const ld of lds) assert.doesNotMatch(JSON.stringify(ld), /aggregateRating|"review"/);
    if (f !== 'index.html') assert.ok(lds.some(x => x['@type'] === 'BreadcrumbList'), 'BreadcrumbList');
    const dm = lds.map(x => x.dateModified).find(Boolean);
    assert.ok(dm, 'dateModified');
    const [y, mo, d] = dm.split('-').map(Number);
    const months = ['stycznia','lutego','marca','kwietnia','maja','czerwca','lipca','sierpnia','września','października','listopada','grudnia'];
    assert.ok(h.includes(`Ostatnia aktualizacja: <time datetime="${dm}">${d} ${months[mo - 1]} ${y} r.</time>`), 'widoczna data = dateModified');
  });
}

test('index: WebSite, Organization, WebApplication (cena 19.99 PLN), FAQ = widoczne FAQ', () => {
  const h = read('index.html');
  const lds = ldOf(h);
  const types = lds.map(x => x['@type']);
  for (const t of ['WebSite', 'Organization', 'WebApplication', 'FAQPage']) assert.ok(types.includes(t), t);
  const app = lds.find(x => x['@type'] === 'WebApplication');
  assert.ok(app.offers.some(o => o.price === '19.99' && o.priceCurrency === 'PLN'));
  assert.equal(app.inLanguage, 'pl');
  const faq = lds.find(x => x['@type'] === 'FAQPage').mainEntity;
  assert.ok(faq.length >= 8 && faq.length <= 12);
  const visible = [...h.matchAll(/<summary class="font-semibold">([^<]*)<\/summary><p class="mt-2 text-slate-700">([^<]*)<\/p>/g)].map(m => [text(m[1]), text(m[2])]);
  assert.deepEqual(visible, faq.map(q => [q.name, q.acceptedAnswer.text]));
  assert.ok(h.includes('800 676 676'));
  assert.doesNotMatch(h.replace(/\s/g, ''), /579139744/, 'telefon właściciela nie na stronie głównej');
});

test('sitemap.xml: wszystkie strony, absolutne URL, lastmod', () => {
  const x = readFileSync(join(PUB, 'sitemap.xml'), 'utf8');
  assert.ok(x.startsWith('<?xml'));
  for (const f of pages) assert.ok(x.includes(`<loc>${SITE}${f === 'index.html' ? '/' : '/' + f.replace(/\.html$/, '')}</loc>`), f);
  assert.equal((x.match(/<lastmod>\d{4}-\d{2}-\d{2}<\/lastmod>/g) || []).length, pages.length);
});

test('robots.txt i llms.txt', () => {
  const r = readFileSync(join(PUB, 'robots.txt'), 'utf8');
  assert.match(r, /Sitemap: https:\/\/punktywzon\.pl\/sitemap\.xml/);
  assert.doesNotMatch(r, /Disallow: \/\s*$/m);
  assert.match(r, /Disallow: \/api\//);
  for (const bot of ['Googlebot', 'Bingbot', 'GPTBot', 'OAI-SearchBot', 'ChatGPT-User', 'ClaudeBot', 'Claude-SearchBot', 'Claude-User', 'PerplexityBot', 'Perplexity-User', 'Google-Extended', 'Applebot']) assert.match(r, new RegExp(`User-agent: ${bot}\\nAllow: /\\n`));
  const l = readFileSync(join(PUB, 'llms.txt'), 'utf8');
  assert.match(l, /^# Kalkulator Punktów WZON/);
  assert.match(l, /Ostatnia aktualizacja: \d{4}-\d{2}-\d{2}/);
});

test('brak szablonowych placeholderów i fałszywych „brak cookies” (reklama usunięta)', () => {
  const bad = /\[imię i nazwisko[^\]]*\]|\[adres\]|\[e-mail\]|\[uzupełnij[^\]]*\]|TWOJA-DOMENA|Wzór regulaminu|Wzór polityki/;
  for (const f of readdirSync(PUB).filter(x => x.endsWith('.html'))) {
    const h = read(f);
    assert.doesNotMatch(h, bad, f);
    assert.doesNotMatch(h, /brak cookies|Strona nie używa (plików )?cookies/i, f);
  }
  for (const f of readdirSync(PUB).filter(x => x.endsWith('.html'))) assert.doesNotMatch(read(f), /awin/i, f);
  assert.doesNotMatch(readFileSync(join(PUB, '_headers'), 'utf8'), /awin/i);
  assert.doesNotMatch(readFileSync(join(PUB, 'assets', 'config.js'), 'utf8'), /awin|affiliate/i);
});

test('JSON-LD @graph: Organization @id, bez aggregateRating, FAQPage tylko z widocznym FAQ', () => {
  for (const f of pages) {
    const h = read(f);
    const g = ldOf(h);
    const org = g.find(x => x['@type'] === 'Organization');
    assert.equal(org['@id'], SITE + '/#organization', f);
    assert.ok(g.some(x => x['@type'] === 'WebSite'), f);
    const faq = g.find(x => x['@type'] === 'FAQPage');
    if (faq) for (const q of faq.mainEntity) assert.ok(text(h).includes(q.name) && text(h).includes(q.acceptedAnswer.text.slice(0, 60)), `${f}: ${q.name}`);
    assert.doesNotMatch(h, /aggregateRating/);
  }
});

test('brak pustych href, # i placeholderów w nawiasach kwadratowych', () => {
  for (const f of readdirSync(PUB).filter(x => x.endsWith('.html'))) {
    const h = read(f);
    assert.doesNotMatch(h, /href=""|href="#"/, f);
    assert.doesNotMatch(text(h.replace(/<script[\s\S]*?<\/script>/g, '')), /\[[^\]]{0,40}\]/, f);
  }
});

test('nowe strony i linki wewnętrzne: strona główna linkuje do każdego przewodnika', () => {
  const home = read('index.html');
  for (const f of pages.filter(x => x !== 'index.html' && x !== 'polityka-prywatnosci.html' && x !== 'kontakt.html')) assert.ok(home.includes(`href="/${f.replace('.html', '')}"`), f);
});

test('_headers: /llms.txt noindex, CSP zachowane', () => {
  const h = readFileSync(join(PUB, '_headers'), 'utf8');
  assert.match(h, /\/llms\.txt\n\s+X-Robots-Tag: noindex/);
  assert.match(h, /Content-Security-Policy: default-src 'none'; script-src 'self'/);
});

test('żadnych kwot na 2027 r. bez urzędowego źródła', () => {
  for (const f of pages) assert.doesNotMatch(text(read(f)), /w 2027 r\.? (wynosi|wyniesie)|od 1 marca 2027 r\.? (wynosi|wyniesie)/i, f);
});
