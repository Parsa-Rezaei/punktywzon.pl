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
const text = s => s.replace(/<[^>]+>/g, ' ').replace(/&quot;/g, '"').replace(/&amp;/g, '&').replace(/\s+/g, ' ').trim();

for (const f of pages) {
  test(`${f}: lang, title 50–60, description 140–160, jeden h1, canonical, brak noindex`, () => {
    const h = read(f);
    assert.match(h, /<html lang="pl">/);
    const title = h.match(/<title>([^<]*)<\/title>/)[1];
    assert.ok(title.length >= 50 && title.length <= 60, `${title.length}: ${title}`);
    const desc = h.match(/<meta name="description" content="([^"]*)">/)[1];
    assert.ok(desc.length >= 140 && desc.length <= 160, `${desc.length}`);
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
    const lds = [...h.matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g)].map(m => JSON.parse(m[1]));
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
  const lds = [...h.matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g)].map(m => JSON.parse(m[1]));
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
  assert.doesNotMatch(r, /Disallow: \//);
  for (const bot of ['Googlebot', 'Bingbot', 'OAI-SearchBot', 'ChatGPT-User', 'PerplexityBot', 'Claude-SearchBot', 'Claude-User', 'Applebot']) assert.match(r, new RegExp(`User-agent: ${bot}\\nAllow: /`));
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
