#!/usr/bin/env python3
"""Generuje podstrony statyczne (przewodniki, kontakt, polityka prywatności) we wspólnym szablonie.
Uruchom: python3 scripts/pages.py   (potem: npm run build)
Treść stron jest w tym pliku – po zmianie przepisów popraw tekst i datę MODIFIED."""
import html, json, math, os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public')
SITE = 'https://punktywzon.pl'
NAME = 'Kalkulator Punktów WZON'
MODIFIED = '2026-12-23'
MODIFIED_PL = '23 grudnia 2026 r.'
V = '20261223'

GUIDES = [
    ('/punkty-i-kwoty-2026', 'Punkty i kwoty 2026'),
    ('/ile-punktow-swiadczenie-wspierajace', 'Ile punktów daje świadczenie'),
    ('/odwolanie-od-decyzji-wzon', 'Odwołanie od decyzji WZON'),
    ('/odwolanie-od-decyzji-wzon-wzor', 'Wzór wniosku o ponowne rozpatrzenie'),
    ('/jak-przygotowac-sie-do-oceny-wzon', 'Jak przygotować się do oceny'),
]

SRC = {
    'ustawa': ('Ustawa z dnia 7 lipca 2023 r. o świadczeniu wspierającym (tekst jedn. Dz.U. 2026 poz. 873)', 'https://api.sejm.gov.pl/eli/acts/DU/2026/873/text.pdf'),
    'rozp': ('Rozporządzenie Ministra Rodziny i Polityki Społecznej z dnia 23 listopada 2023 r. w sprawie ustalania poziomu potrzeby wsparcia (Dz.U. 2023 poz. 2581)', 'https://api.sejm.gov.pl/eli/acts/DU/2023/2581/text.pdf'),
    'rehab': ('Ustawa z dnia 27 sierpnia 1997 r. o rehabilitacji zawodowej i społecznej oraz zatrudnianiu osób niepełnosprawnych (tekst jedn. Dz.U. 2026 poz. 884)', 'https://api.sejm.gov.pl/eli/acts/DU/2026/884/text.pdf'),
    'kpc': ('Kodeks postępowania cywilnego (tekst jedn. Dz.U. 2026 poz. 468), art. 477⁹', 'https://api.sejm.gov.pl/eli/acts/DU/2026/468/text.pdf'),
    'dniwolne': ('Ustawa z dnia 18 stycznia 1951 r. o dniach wolnych od pracy (tekst jedn. Dz.U. 2025 poz. 296)', 'https://api.sejm.gov.pl/eli/acts/DU/2025/296/text.pdf'),
    'pielegn': ('MRPiPS – podwyższenie kwoty świadczenia pielęgnacyjnego od 1.01.2026 (M.P. 2025 poz. 1127)', 'https://www.gov.pl/web/rodzina/informacja-o-podwyzszeniu-kwoty-swiadczenia-pielegnacyjnego-od-1-stycznia-2026-r'),
    'kryt': ('Rozporządzenie Rady Ministrów z dnia 12 lipca 2024 r. w sprawie zweryfikowanych kryteriów dochodowych (Dz.U. 2024 poz. 1044)', 'https://api.sejm.gov.pl/eli/acts/DU/2024/1044/text.pdf'),
    'zus_kwoty': ('ZUS – kwoty najniższych świadczeń od 1 marca 2026 r. (renta socjalna 1978,49 zł)', 'https://www.zus.pl/swiadczenia/renty/kwoty-najnizszych-swiadczen-emerytalno-rentowych'),
    'zus_sw': ('ZUS – Świadczenie wspierające dla osób z niepełnosprawnością', 'https://www.zus.pl/-/%C5%9Awiadczenie-wspieraj%C4%85ce-dla-os%C3%B3b-z-niepe%C5%82nosprawno%C5%9Bci%C4%85-2'),
    'gov': ('gov.pl (MRPiPS) – Świadczenie wspierające', 'https://www.gov.pl/web/rodzina/swiadczenie-wspierajace'),
    'gov_krok': ('gov.pl (MRPiPS) – Świadczenie wspierające krok po kroku', 'https://www.gov.pl/web/rodzina/swiadczenie-wspierajace--krok-po-kroku'),
    'gov_faq': ('gov.pl (MRPiPS) – Pytania i odpowiedzi: świadczenie wspierające', 'https://www.gov.pl/web/rodzina/pytania-i-odpowiedzi---swiadczenie-wspierajace'),
    'kpa': ('Kodeks postępowania administracyjnego (tekst jedn. Dz.U. 2025 poz. 1691), art. 44, 57, 58', 'https://api.sejm.gov.pl/eli/acts/DU/2025/1691/text.pdf'),
}


def esc(s):
    return html.escape(s, quote=True)


def sources(keys):
    items = ''.join(f'<li><a href="{esc(SRC[k][1])}" rel="noopener" target="_blank">{esc(SRC[k][0])}</a></li>' for k in keys)
    return f'<h2 id="zrodla">Źródła</h2><ul class="list-disc pl-5">{items}</ul><p class="text-slate-700">Stan prawny na: {MODIFIED_PL}</p>'


FOOTER = f'''<footer class="site-footer mt-12">
  <div class="wrap py-10 grid md:grid-cols-3 gap-8 text-base">
    <nav aria-label="Przewodniki">
      <p class="font-semibold text-slate-900">Przewodniki</p>
      <ul class="mt-2 space-y-1">
        <li><a href="/">Kalkulator punktów WZON</a></li>
        {''.join(f'<li><a href="{p}">{esc(t)}</a></li>' for p, t in GUIDES)}
      </ul>
    </nav>
    <div>
      <p class="font-semibold text-slate-900">Ważne</p>
      <p class="mt-2">Serwis niezależny – niepowiązany z WZON, ZUS ani administracją rządową. To nie jest porada prawna ani medyczna. Ostateczną liczbę punktów ustala WZON, a kwotę świadczenia – ZUS.</p>
      <p class="mt-2">Ostatnia aktualizacja: {MODIFIED_PL}</p>
    </div>
    <div>
      <p class="font-semibold text-slate-900">Serwis</p>
      <ul class="mt-2 space-y-1">
        <li><a href="/kontakt">O serwisie i kontakt / Reklama</a></li>
        <li><a href="/polityka-prywatnosci">Polityka prywatności i cookies</a></li>
        <li><a href="https://kalkulatorodprawy.pl/" rel="noopener">Kalkulator odprawy i ekwiwalentu (kalkulatorodprawy.pl)</a></li>
      </ul>
      <p class="mt-3">© 2026 {NAME} · punktywzon.pl</p>
    </div>
  </div>
</footer>'''


def words(s):
    return len(html.unescape(__import__('re').sub(r'<[^>]+>', ' ', s)).split())


def faq_html(faq):
    items = ''.join(f'<details class="py-3"><summary class="font-semibold">{esc(q)}</summary><p class="mt-2 text-slate-700">{esc(a)}</p></details>' for q, a in faq)
    return f'<section id="faq" aria-labelledby="h-faq"><h2 id="h-faq">Najczęstsze pytania</h2><div class="divide-y divide-slate-200">{items}</div></section>'


def graph(path, title, desc, h1, crumb, kind, faq, modified=None):
    url = SITE + path
    org = {'@type': 'Organization', '@id': SITE + '/#organization', 'name': NAME, 'url': SITE + '/',
           'logo': {'@type': 'ImageObject', 'url': SITE + '/icon-512.png'},
           'email': 'parsa.rezaei.2014@gmail.com'}
    site = {'@type': 'WebSite', '@id': SITE + '/#website', 'url': SITE + '/', 'name': NAME, 'inLanguage': 'pl-PL',
            'publisher': {'@id': SITE + '/#organization'}}
    main = {'@type': kind, '@id': url + '#' + ('article' if kind == 'Article' else 'webpage'), 'url': url, 'inLanguage': 'pl-PL',
            'isPartOf': {'@id': SITE + '/#website'}, 'publisher': {'@id': SITE + '/#organization'},
            'description': desc, 'dateModified': modified or MODIFIED}
    if kind == 'Article':
        main.update({'headline': h1, 'datePublished': modified or MODIFIED, 'author': {'@id': SITE + '/#organization'},
                     'image': SITE + '/og-image.png', 'mainEntityOfPage': {'@type': 'WebPage', '@id': url}})
    else:
        main['name'] = h1
    crumbs = {'@type': 'BreadcrumbList', '@id': url + '#breadcrumb', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': NAME, 'item': SITE + '/'},
        {'@type': 'ListItem', 'position': 2, 'name': crumb, 'item': url}]}
    g = [org, site, main, crumbs]
    if faq:
        g.append({'@type': 'FAQPage', '@id': url + '#faq', 'mainEntity': [
            {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]})
    return {'@context': 'https://schema.org', '@graph': g}


def page(path, title, desc, h1, body, crumb, kind='Article', answer=None, faq=None, src=None):
    assert 30 <= len(title) <= 60, (path, len(title), title)
    assert 120 <= len(desc) <= 158, (path, len(desc), desc)
    url = SITE + path
    ld = '<script type="application/ld+json">\n' + json.dumps(graph(path, title, desc, h1, crumb, kind, faq), ensure_ascii=False, indent=1) + '\n</script>'
    ans = ''
    if answer:
        assert words(answer) <= 120, (path, words(answer))
        ans = f'<div class="answer mt-6" role="note"><p class="font-semibold text-slate-900">W skrócie</p><p class="mt-1">{answer}</p></div>'
    tail = (faq_html(faq) if faq else '') + (sources(src) if src else '')
    doc = f'''<!doctype html>
<html lang="pl">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self' https://aiweblifting.com; style-src 'self'; img-src 'self' https://aiweblifting.com; font-src 'self'; connect-src 'self' https://aiweblifting.com wss://aiweblifting.com; manifest-src 'self'; base-uri 'none'; form-action 'none'; object-src 'none'; upgrade-insecure-requests; frame-src https://aiweblifting.com; media-src https://aiweblifting.com https://storage.googleapis.com">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#0f625c">
<meta property="og:type" content="{'article' if kind == 'Article' else 'website'}">
<meta property="og:locale" content="pl_PL">
<meta property="og:site_name" content="{NAME}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Kalkulator punktów WZON – świadczenie wspierające 2026">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{SITE}/og-image.png">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="stylesheet" href="/assets/app.css?v={V}">
{ld}
</head>
<body>
<a href="#tresc" class="skip-link">Przejdź do treści</a>
<header class="topbar"><div class="wrap py-3 flex flex-wrap items-center justify-between gap-3"><a href="/" class="link-strong">{NAME}</a><a href="/" class="btn-quiet">Policz punkty WZON</a></div></header>
<main id="tresc" class="page">
  <nav aria-label="Ścieżka" class="text-sm text-slate-700"><a href="/">Strona główna</a> › <span aria-current="page">{esc(crumb)}</span></nav>
  <h1 class="mt-4">{esc(h1)}</h1>
  <p class="text-sm text-slate-700">Ostatnia aktualizacja: <time datetime="{MODIFIED}">{MODIFIED_PL}</time></p>
{ans}
{body}
{tail}
  <p class="mt-10"><a href="/" class="btn-primary">Policz punkty WZON</a></p>
</main>
{FOOTER}
<script src="https://aiweblifting.com/widget.js" data-client="punktywzon-pl" data-token="be80708b-fa96-4ce9-8166-c9dc874a510a" async></script>
</body>
</html>
'''
    name = path.strip('/') + '.html'
    with open(os.path.join(ROOT, name), 'w', encoding='utf-8') as f:
        f.write(doc)
    print('OK', name, len(title), len(desc), words(body))


AMOUNTS = [(70, 74, 40, 792), (75, 79, 60, 1188), (80, 84, 80, 1583), (85, 89, 120, 2375), (90, 94, 180, 3562), (95, 100, 220, 4353)]
rows = ''.join(f'<tr><td>{a}–{b} pkt</td><td>{p}%</td><td><strong>{m} zł</strong></td><td>{m * 12:,} zł</td></tr>'.replace(',', ' ') for a, b, p, m in AMOUNTS)
TABLE = f'''<div class="overflow-x-auto mt-4"><table class="w-full text-left border-collapse">
<caption class="text-left font-semibold mb-2">Świadczenie wspierające od 1 marca 2026 r. do 28 lutego 2027 r.</caption>
<thead><tr class="bg-slate-100"><th scope="col" class="p-2">Punkty</th><th scope="col" class="p-2">% renty socjalnej</th><th scope="col" class="p-2">Miesięcznie</th><th scope="col" class="p-2">Rocznie</th></tr></thead>
<tbody class="tabular-nums">{rows}</tbody></table></div>'''

# ---------------------------------------------------------------- 1. Punkty i kwoty 2026
G1 = f'''

  <h2>Skala punktów 0–100 – co oznacza wynik w decyzji</h2>
  <p>Wojewódzki zespół do spraw orzekania o niepełnosprawności (WZON) ustala poziom potrzeby wsparcia w skali od 0 do 100 punktów. Ocenia 32 czynności codziennego funkcjonowania – od zmiany pozycji ciała, przez mycie i ubieranie się, po załatwianie spraw urzędowych. Każda czynność może dostać od 0,000 do 4,000 pkt, a do wyniku wchodzi tylko 25 najwyżej ocenionych czynności. Suma jest zaokrąglana w górę do pełnego punktu (§ 11 ust. 9 i 11 rozporządzenia w sprawie ustalania poziomu potrzeby wsparcia).</p>
  <p>Świadczenie wspierające przysługuje osobie, która ukończyła 18 lat i ma decyzję ustalającą poziom potrzeby wsparcia na poziomie <strong>od 70 do 100 punktów</strong> (art. 3 i art. 4 ustawy o świadczeniu wspierającym). Wynik poniżej 70 pkt nie daje prawa do świadczenia – wtedy warto sprawdzić decyzję i rozważyć <a href="/odwolanie-od-decyzji-wzon">wniosek o ponowne rozpatrzenie sprawy</a>.</p>

  <h2>Kwoty świadczenia wspierającego w 2026 r.</h2>
  <p>Kwota to procent renty socjalnej (art. 4 ust. 1 ustawy). Od 1 marca 2026 r. renta socjalna wynosi <strong>1978,49 zł</strong> (komunikat ZUS o kwotach najniższych świadczeń). Wynik mnożenia zaokrągla się do pełnych złotych w górę (art. 4 ust. 2 ustawy).</p>
  {TABLE}
  <p>Przykład: 90 pkt to 180% renty socjalnej, czyli 1978,49 zł × 1,8 = 3561,28 zł, po zaokrągleniu w górę 3562 zł miesięcznie. Kwoty obowiązują od 1 marca 2026 r. do 28 lutego 2027 r. Od 1 marca 2027 r. zmienią się razem z coroczną waloryzacją renty socjalnej – nie trzeba składać żadnego wniosku.</p>

  <h2>Od kiedy przysługuje świadczenie przy 70–77 punktach</h2>
  <p>Ustawa wprowadzała świadczenie w trzech etapach (art. 71 ustawy): od 1 stycznia 2024 r. dla 87–100 pkt, od 1 stycznia 2025 r. także dla 78–86 pkt, a <strong>od 1 stycznia 2026 r. także dla 70–77 pkt</strong>. Od 2026 r. obowiązuje więc pełna skala: każda osoba z decyzją od 70 pkt może złożyć wniosek do ZUS. Osoby, których opiekunowie pobierali świadczenie pielęgnacyjne, specjalny zasiłek opiekuńczy albo zasiłek dla opiekuna, mogły korzystać ze świadczenia od 70 pkt już od 2024 r. (art. 64 ustawy).</p>

  <h2>Czy dochód i inne świadczenia mają znaczenie</h2>
  <ul class="list-disc pl-5">
    <li><strong>Dochód nie ma znaczenia</strong> – świadczenie przysługuje bez kryterium dochodowego (gov.pl).</li>
    <li><strong>Podatek</strong> – świadczenie wspierające jest zwolnione z podatku dochodowego (art. 21 ust. 1 pkt 8e ustawy o podatku dochodowym od osób fizycznych, dodany art. 36 ustawy o świadczeniu wspierającym).</li>
    <li><strong>Renta i emerytura</strong> – świadczenie można pobierać razem z rentą socjalną i innymi rentami lub emeryturami (gov.pl, pytania i odpowiedzi).</li>
    <li><strong>Świadczenie pielęgnacyjne opiekuna</strong> – nie można go pobierać w tym samym czasie co świadczenie wspierające na tę samą osobę. Złożenie wniosku do ZUS wstrzymuje wypłatę świadczeń opiekuńczych (gov.pl, pytania i odpowiedzi). Zanim złożysz wniosek, porównaj oba warianty w <a href="/#opiekun">kalkulatorze dla opiekuna</a>.</li>
    <li><strong>Pobyt w placówce całodobowej</strong> – świadczenie nie przysługuje m.in. w czasie pobytu w domu pomocy społecznej, zakładzie opiekuńczo-leczniczym czy zakładzie pielęgnacyjno-opiekuńczym (art. 5 pkt 1 ustawy).</li>
  </ul>

  <h2>Jak sprawdzić, ile punktów da decyzja</h2>
  <p>Wartość jednej czynności to iloczyn: rodzaj wsparcia (towarzyszące 0,80, częściowe 0,90, pełne 0,99, szczególne 1,00) × częstotliwość (czasami 0,50, często 0,75, bardzo często 0,95, zawsze 1,00) × waga 4. Jeżeli osoba wykonuje czynność samodzielnie, wartość wynosi 0 (§ 11 ust. 3–9 rozporządzenia). Na przykład wsparcie częściowe, potrzebne zawsze: 0,90 × 1,00 × 4 = 3,600 pkt. Wsparcie pełne, potrzebne zawsze: 0,99 × 1,00 × 4 = 3,960 pkt.</p>
  <p>Ponieważ suma jest zaokrąglana w górę, wynik 89,001 pkt w sumie 25 czynności oznacza już 90 pkt – i 3562 zł zamiast 2375 zł miesięcznie. Dlatego przy wyniku tuż pod progiem warto dokładnie sprawdzić ocenę każdej czynności. <a href="/#kalkulator">Kalkulator punktów WZON</a> liczy sumę 25 najwyższych wartości tak samo jak rozporządzenie i pokazuje, ile brakuje do kolejnego progu.</p>

  <h2 id="od-marca-2027">Od 1 marca 2027 r. – co się zmieni</h2>
  <p>Kwoty z tabeli obowiązują do <strong>28 lutego 2027 r.</strong> Świadczenie wspierające jest procentem renty socjalnej (art. 4 ust. 1 ustawy), a gov.pl podaje, że jest waloryzowane razem z coroczną waloryzacją renty socjalnej. Zmienią się więc <em>kwoty w złotych</em>, a nie progi punktowe ani procenty (40–220%).</p>
  <p>Na dzień {MODIFIED_PL} nie znaleźliśmy w źródłach urzędowych ogłoszonego wskaźnika waloryzacji od 1 marca 2027 r., dlatego <strong>nie podajemy kwot na 2027 rok</strong>. Gdy ZUS i MRPiPS opublikują nową kwotę renty socjalnej, zaktualizujemy tabelę i kalkulator. Nowe kwoty zaczną obowiązywać z urzędu – nie trzeba składać wniosku (ZUS waloryzuje świadczenia z urzędu).</p>
  <p>Podobnie świadczenie pielęgnacyjne wynosi <strong>3386 zł</strong> tylko w 2026 r. (obwieszczenie MRPiPS, M.P. 2025 poz. 1127); kwotę na kolejny rok ogłasza minister odrębnym obwieszczeniem.</p>

  <h2>Wniosek do ZUS i termin na wyrównanie</h2>
  <p>Wniosek o świadczenie wspierające składa się do ZUS wyłącznie elektronicznie: przez PUE/eZUS, portal Emp@tia albo bankowość elektroniczną. ZUS przyjmuje go najwcześniej w miesiącu, w którym decyzja WZON stała się ostateczna. Jeżeli złożysz wniosek w ciągu 3 miesięcy od dnia <strong>wydania</strong> decyzji, świadczenie przysługuje od miesiąca, w którym złożono wniosek do WZON (art. 26 ust. 2 ustawy). Później – od miesiąca złożenia wniosku do ZUS (art. 26 ust. 1).</p>
'''

# ---------------------------------------------------------------- liczby dla przykładów (wzór z rozporządzenia)
def milli(t, f):          # t, f w setnych (np. 90, 100) → wartość czynności w tysięcznych, w górę (§ 11 ust. 9)
    return -(-t * f * 4 // 10)

def total(vals):          # § 11 ust. 11: suma 25 najwyższych, w górę do pełnego punktu
    top = sorted(vals, reverse=True)[:25]
    return sum(top), -(-sum(top) // 1000)

def zl_for(pts):          # art. 4 ust. 1–2 ustawy; renta socjalna 1978,49 zł
    for lo, hi, pct, _ in AMOUNTS:
        if lo <= pts <= hi:
            return -(-197849 * pct // 10000)
    return 0

def pl3(m):
    return f'{m // 1000},{m % 1000:03d}'

C_A, P_A, C_C = milli(90, 100), milli(99, 100), milli(90, 75)
assert (C_A, P_A, C_C) == (3600, 3960, 2700)
EX = {
    'a': total([C_A] * 25), 'b': total([C_A] * 24 + [C_C]), 'c': total([C_A] * 22 + [C_C] * 3),
    'd': total([P_A] * 17), 'e': total([P_A] * 17 + [C_C]),
}
assert EX['a'] == (90000, 90) and EX['b'] == (89100, 90) and EX['c'] == (87300, 88) and EX['d'] == (67320, 68) and EX['e'] == (70020, 71)
assert (zl_for(90), zl_for(88), zl_for(68), zl_for(71)) == (3562, 2375, 0, 792)

# ---------------------------------------------------------------- 2. Odwołanie
FAQ2 = [
    ('Ile mam czasu na wniosek o ponowne rozpatrzenie sprawy po decyzji WZON?',
     '14 dni od dnia doręczenia decyzji (art. 6b⁵ ust. 5 ustawy o rehabilitacji zawodowej i społecznej). Termin liczy się od dnia następującego po doręczeniu, a jeśli kończy się w sobotę lub dzień wolny od pracy, upływa następnego dnia roboczego (art. 57 k.p.a.).'),
    ('Jak długo WZON rozpatruje wniosek o ponowne rozpatrzenie sprawy?',
     'Nie dłużej niż 3 miesiące od dnia wpływu wniosku do wojewódzkiego zespołu (art. 6b⁴ ust. 5 ustawy o rehabilitacji zawodowej i społecznej).'),
    ('Gdzie i kiedy składam odwołanie do sądu od decyzji WZON?',
     'Od decyzji ustalającej poziom potrzeby wsparcia przysługuje odwołanie do sądu pracy i ubezpieczeń społecznych (art. 6c ust. 8). Wnosi się je na piśmie do WZON, który wydał decyzję, w terminie miesiąca od dnia doręczenia decyzji (art. 477⁹ § 1 k.p.c.). WZON przekazuje je do sądu w ciągu 30 dni albo sam zmienia decyzję, jeśli uzna odwołanie w całości za słuszne.'),
    ('Co zrobić, gdy spóźnię się z terminem?',
     'Możesz złożyć prośbę o przywrócenie terminu w ciągu 7 dni od ustania przyczyny uchybienia i jednocześnie dopełnić czynności, dla której był termin. Przywrócenie jest możliwe, jeśli uprawdopodobnisz, że uchybienie nastąpiło bez Twojej winy (art. 58 k.p.a.).'),
    ('Czy mogę złożyć nowy wniosek, gdy mój stan się zmienił?',
     'Tak. Jeśli zmieniła się zdolność do samodzielnego wykonywania czynności lub rodzaj wymaganego wsparcia, możesz w każdym czasie wystąpić o wydanie nowej decyzji (art. 6b⁶ ust. 1 ustawy o rehabilitacji zawodowej i społecznej).'),
    ('Gdzie uzyskam bezpłatną pomoc przy odwołaniu?',
     'Bezpłatną infolinię prowadzi Rzecznik Praw Obywatelskich (800 676 676). W każdym powiecie działają też punkty nieodpłatnej pomocy prawnej (np.ms.gov.pl).'),
]
ANS2 = ('Od decyzji WZON o poziomie potrzeby wsparcia składasz wniosek o ponowne rozpatrzenie sprawy do wojewódzkiego zespołu – w ciągu <strong>14 dni od doręczenia</strong> (art. 6b⁵ ust. 5 ustawy o rehabilitacji). '
        'Zespół rozpatruje go do 3 miesięcy od wpływu (art. 6b⁴ ust. 5). Do sądu pracy i ubezpieczeń społecznych odwołujesz się na piśmie przez WZON, który wydał decyzję, w terminie <strong>miesiąca od doręczenia</strong> (art. 6c ust. 8 ustawy; art. 477⁹ § 1 k.p.c.). Zawsze sprawdź pouczenie w swojej decyzji.')
G2 = f'''
  <p class="mt-6">Ten przewodnik pokazuje, jak sprawdzić punkty w decyzji i jak przygotować wniosek. Gotowy szablon pisma znajdziesz na stronie <a href="/odwolanie-od-decyzji-wzon-wzor">wzór wniosku o ponowne rozpatrzenie sprawy</a>. To nie jest porada prawna – w trudnej sprawie skorzystaj z bezpłatnej pomocy prawnej.</p>

  <h2>Krok 1. Sprawdź, czy punkty policzono poprawnie</h2>
  <p>W decyzji WZON każda z 32 czynności ma przypisaną wartość punktową. Przepisz je do <a href="/#kalkulator">kalkulatora punktów WZON</a>: zobaczysz sumę 25 najwyżej ocenionych czynności, kwotę świadczenia i to, ile brakuje do następnego progu. Przy każdej czynności zastanów się, czy rodzaj i częstotliwość wsparcia z decyzji odpowiadają rzeczywistości:</p>
  <ul class="list-disc pl-5">
    <li><strong>wsparcie towarzyszące (0,80)</strong> – instruowanie, ukierunkowanie, przypominanie lub przygotowanie rzeczy, ale osoba wykonuje czynność sama;</li>
    <li><strong>wsparcie częściowe (0,90)</strong> – współpraca przy wykonywaniu czynności lub częściowa kompensacja technologią wspomagającą;</li>
    <li><strong>wsparcie pełne (0,99)</strong> – całkowite wyręczenie przez inną osobę lub całkowita kompensacja funkcji technologią;</li>
    <li><strong>wsparcie szczególne (1,00)</strong> – jedno z powyższych oraz konieczność stosowania rozwiązań podtrzymujących podstawowe funkcje organizmu albo zapewniających bezpieczeństwo przy zachowaniach niebezpiecznych, agresywnych lub oporujących;</li>
    <li><strong>częstotliwość</strong>: czasami 0,50, często 0,75, bardzo często 0,95, zawsze 1,00.</li>
  </ul>
  <p>Definicje i współczynniki są w § 11 ust. 5–8 rozporządzenia w sprawie ustalania poziomu potrzeby wsparcia. Do wyniku wchodzi tylko 25 najwyższych wartości, więc poprawa czynności spoza tej grupy zwykle nic nie zmienia.</p>

  <h2>Przykład z liczbami</h2>
  <p>Decyzja daje 89 pkt (suma 25 czynności: 88,470) i świadczenie 2375 zł. Cztery czynności (nr 13, 16, 17 i 18) ocenione jako wsparcie częściowe „zawsze” (0,90 × 1,00 × 4 = 3,600) w rzeczywistości wymagają całkowitego wyręczenia „zawsze” (0,99 × 1,00 × 4 = 3,960). Każda korekta dodaje 0,360. Już dwie z czterech dają 88,470 + 0,720 = 89,190, czyli po zaokrągleniu w górę <strong>90 pkt</strong> i 3562 zł – o 1187 zł miesięcznie więcej (14 244 zł rocznie). To przykład obliczeniowy; to, czy ocena była błędna, rozstrzyga WZON lub sąd na podstawie dowodów.</p>

  <h2>Krok 2. Policz termin 14 dni</h2>
  <p>Do postępowań o ustalenie poziomu potrzeby wsparcia stosuje się Kodeks postępowania administracyjnego w sprawach nieuregulowanych w ustawie (art. 66 ust. 1 ustawy o rehabilitacji). Termin w dniach liczy się od dnia następującego po dniu doręczenia; jeśli ostatni dzień wypada w sobotę lub dzień ustawowo wolny od pracy, termin upływa następnego dnia roboczego (art. 57 § 1 i 4 k.p.a.). Dniem wolnym jest także 24 grudnia (ustawa o dniach wolnych od pracy).</p>
  <p>Termin jest zachowany, jeśli przed jego upływem pismo nadano w placówce pocztowej operatora wyznaczonego (Poczta Polska) albo wysłano na adres do doręczeń elektronicznych urzędu (art. 57 § 5 k.p.a.). Jeśli list był awizowany i go nie odebrałeś, doręczenie uważa się za dokonane z upływem 14-dniowego okresu przechowywania (art. 44 § 4 k.p.a.) – i od tej daty liczysz swój termin. <a href="/#odwolanie">Kalkulator terminów</a> uwzględnia soboty i święta.</p>

  <h2>Krok 3. Napisz wniosek o ponowne rozpatrzenie sprawy</h2>
  <p>Wniosek nie ma urzędowego wzoru. Powinien zawierać: Twoje dane (i dane pełnomocnika – wtedy dołącz pełnomocnictwo), oznaczenie WZON, numer i datę decyzji oraz datę jej doręczenia, informację, że prosisz o ponowne rozpatrzenie sprawy, listę czynności ocenionych Twoim zdaniem zbyt nisko z numerem czynności, oceną z decyzji i oceną, którą uważasz za prawidłową, konkretne przykłady z codziennego życia, wykaz załączników i podpis.</p>
  <p>Najlepiej działają konkretne opisy: „codziennie rano i wieczorem opiekun myje i osusza całe ciało, osoba nie utrzyma się sama w wannie” mówi więcej niż „wymaga dużej pomocy”. Dołącz nowe dokumenty, np. aktualne zaświadczenie lekarskie, opinię terapeuty lub dzienniczek opieki prowadzony kilka tygodni (szablon pobierzesz bezpłatnie w <a href="/#odwolanie">generatorze</a>).</p>
  <p>Wniosek możesz złożyć osobiście w WZON (poproś o potwierdzenie na kopii), wysłać listem poleconym za potwierdzeniem odbioru albo – jeśli zespół ma adres do doręczeń elektronicznych – przez e-Doręczenia. Zachowaj kopię i dowód nadania.</p>

  <h2>Czy po wniosku punkty mogą się zmienić?</h2>
  <p>Ustawa o rehabilitacji nie wskazuje wprost, że przy ponownym rozpatrzeniu sprawy zespół nie może wydać decyzji mniej korzystnej (zakaz z art. 139 k.p.a. dotyczy organu odwoławczego, a to postępowanie ma własną podstawę w art. 6b⁵ ust. 5 ustawy). Nie zakładaj więc, że wynik nie może się zmienić – oceń swoją sytuację i dowody, a przy wątpliwościach skorzystaj z bezpłatnej pomocy prawnej przed złożeniem wniosku.</p>

  <h2>Krok 4. Odwołanie do sądu</h2>
  <p>Od decyzji ustalającej poziom potrzeby wsparcia przysługuje odwołanie do sądu pracy i ubezpieczeń społecznych (art. 6c ust. 8 ustawy o rehabilitacji). Wnosi się je na piśmie do wojewódzkiego zespołu, który wydał decyzję, w terminie miesiąca od dnia doręczenia decyzji. Zespół przekazuje odwołanie wraz z aktami do sądu niezwłocznie, najpóźniej w ciągu 30 dni; jeżeli uzna odwołanie w całości za słuszne, może sam zmienić lub uchylić decyzję (art. 477⁹ § 1–2 k.p.c.). Od której decyzji i w jakim terminie przysługuje Ci odwołanie w Twojej sprawie, wskazuje pouczenie w decyzji – trzymaj się go.</p>

  <h2>Odwołanie a wniosek do ZUS</h2>
  <p>ZUS przyjmuje wniosek o świadczenie wspierające najwcześniej w miesiącu, w którym decyzja WZON stała się ostateczna. Wniosek złożony w ciągu 3 miesięcy od dnia wydania decyzji zachowuje prawo do świadczenia od miesiąca, w którym złożono wniosek o decyzję (art. 26 ust. 2 ustawy o świadczeniu wspierającym). Gdy trwa postępowanie odwoławcze, zapytaj ZUS, od kiedy liczy się termin w Twojej sprawie.</p>
'''
SRC2 = ['rehab', 'kpc', 'kpa', 'dniwolne', 'rozp', 'ustawa', 'zus_sw']

# ---------------------------------------------------------------- 3. Przygotowanie do oceny
FAQ3 = [
    ('Kto może złożyć wniosek o ustalenie poziomu potrzeby wsparcia?',
     'Osoba z niepełnosprawnością, jej przedstawiciel ustawowy albo – za zgodą tej osoby – ośrodek pomocy społecznej lub centrum usług społecznych. Wniosek można złożyć w wojewódzkim zespole, przez powiatowy zespół albo elektronicznie przez portal Emp@tia (gov.pl).'),
    ('Czy trzeba dołączyć kwestionariusz samooceny?',
     'Tak. Do wniosku dołącza się wypełniony kwestionariusz samooceny trudności w zakresie wykonywania czynności związanych z funkcjonowaniem (art. 6b⁴ ust. 3 ustawy o rehabilitacji zawodowej i społecznej).'),
    ('Jak długo czeka się na decyzję WZON?',
     'Ustawa wymaga rozpatrzenia wniosku w terminie nie dłuższym niż 3 miesiące od dnia wpływu do wojewódzkiego zespołu (art. 6b⁴ ust. 5).'),
    ('Gdzie odbywa się ocena?',
     'Za zgodą osoby ubiegającej się – w miejscu jej stałego pobytu na terenie Polski, albo w siedzibie wojewódzkiego zespołu lub w miejscu przez niego wyznaczonym (art. 4c ust. 2 ustawy). We wniosku wskazuje się, czy wyrażasz zgodę na ocenę pod adresem zamieszkania.'),
    ('Na jak długo wydawana jest decyzja i kiedy złożyć kolejny wniosek?',
     'Decyzję wydaje się na okres zaliczenia do osób niepełnosprawnych, ale nie dłuższy niż 7 lat (art. 6b⁵ ust. 3). Kolejny wniosek można złożyć nie wcześniej niż 3 miesiące przed upływem ważności decyzji (art. 6b³ ust. 2).'),
]
ANS3 = ('Wniosek o ustalenie poziomu potrzeby wsparcia składasz do wojewódzkiego zespołu (WZON) – papierowo albo elektronicznie – razem z <strong>kwestionariuszem samooceny</strong> (art. 6b⁴ ust. 3 ustawy o rehabilitacji). Zespół ma 3 miesiące na decyzję. '
        'Zabierz posiadane orzeczenie i aktualną dokumentację medyczną oraz przygotuj konkretny opis, w czym i jak często potrzebna jest pomoc przy 32 czynnościach.')
G3 = '''
  <p class="mt-6">Ocena poziomu potrzeby wsparcia opiera się na obserwacji, wywiadzie bezpośrednim, ocenie funkcjonowania, formularzu oraz informacjach z kwestionariusza samooceny (art. 4c ust. 1 ustawy o rehabilitacji). Im dokładniej opiszesz codzienność, tym lepiej skład orzekający oceni każdą z 32 czynności.</p>

  <h2>Kto składa wniosek i gdzie</h2>
  <p>Decyzję ustalającą poziom potrzeby wsparcia wydaje wojewódzki zespół do spraw orzekania o niepełnosprawności. Wniosek składa osoba z niepełnosprawnością, jej przedstawiciel ustawowy (np. opiekun prawny) albo – za zgodą tej osoby – ośrodek pomocy społecznej lub centrum usług społecznych. Można go złożyć bezpośrednio w WZON, za pośrednictwem powiatowego zespołu albo elektronicznie przez portal Emp@tia (gov.pl, „Świadczenie wspierające krok po kroku”). Wniosek składa się w postaci elektronicznej albo papierowej (art. 6b³ ust. 4 ustawy).</p>
  <p>Wniosek może złożyć osoba, która ma odpowiednie orzeczenie – np. o stopniu niepełnosprawności, o całkowitej lub częściowej niezdolności do pracy albo o niezdolności do samodzielnej egzystencji (gov.pl, pytania i odpowiedzi). Ustalenie poziomu potrzeby wsparcia nie zmienia posiadanego orzeczenia.</p>

  <h2>Kwestionariusz samooceny</h2>
  <p>Do wniosku dołącza się wypełniony kwestionariusz samooceny trudności w zakresie wykonywania czynności związanych z funkcjonowaniem. Służy on do opisania ograniczenia lub utraty autonomii fizycznej, psychicznej, intelektualnej lub sensorycznej przy poszczególnych czynnościach oraz wskazania oczekiwanego wsparcia i jego częstotliwości (art. 6b⁴ ust. 3–4). Wypełnij go razem z osobą, która na co dzień pomaga – zapisz tyle konkretów, ile potrafisz.</p>

  <h2>Dokumenty, które warto zabrać</h2>
  <ul class="list-disc pl-5">
    <li><strong>Dokument tożsamości</strong> osoby ocenianej i – jeśli działa pełnomocnik lub opiekun prawny – dokument potwierdzający umocowanie.</li>
    <li><strong>Posiadane orzeczenie</strong> o niepełnosprawności, stopniu niepełnosprawności lub niezdolności do pracy.</li>
    <li><strong>Aktualna dokumentacja medyczna</strong>: karty informacyjne leczenia szpitalnego, zaświadczenia lekarzy specjalistów, wyniki badań, opisy rehabilitacji. Najbardziej pomagają dokumenty opisujące ograniczenia w codziennym funkcjonowaniu, a nie tylko rozpoznanie.</li>
    <li><strong>Opinie innych specjalistów</strong>, np. psychologa, terapeuty zajęciowego, logopedy, pielęgniarki środowiskowej.</li>
    <li><strong>Lista leków i sprzętu</strong> (wózek, balkonik, cewnik, koncentrator tlenu, środki chłonne) – pokazuje, gdzie potrzebne są technologie wspomagające.</li>
    <li><strong>Dzienniczek opieki</strong> z ostatnich tygodni: kiedy, przy jakiej czynności i w jakiej formie potrzebna była pomoc. Szablon na 7 dni pobierzesz bezpłatnie w <a href="/#odwolanie">generatorze dokumentów</a>.</li>
  </ul>
  <p>Wymagane dokumenty i wzory formularzy ustala minister w rozporządzeniach, a szczegóły praktyczne mogą różnić się między urzędami wojewódzkimi – sprawdź informacje swojego WZON lub zaproszenie na ocenę.</p>

  <h2>Jak opisywać codzienne funkcjonowanie</h2>
  <p>Skład orzekający ocenia 32 czynności z rozporządzenia. Przy każdej ustala, czy osoba wykonuje ją samodzielnie, a jeśli nie – jakiego wsparcia potrzebuje i jak często (§ 11 rozporządzenia). Przygotuj krótkie notatki do każdej grupy czynności:</p>
  <ul class="list-disc pl-5">
    <li><strong>poruszanie się</strong> – zmiana pozycji ciała, chodzenie w domu i poza domem, korzystanie z transportu;</li>
    <li><strong>samoobsługa</strong> – mycie i osuszanie ciała, mycie i osuszanie rąk i twarzy, korzystanie z toalety, ubieranie się, jedzenie i picie, stosowanie zalecanych środków terapeutycznych;</li>
    <li><strong>komunikacja i myślenie</strong> – rozumienie bodźców, rozmowa, koncentracja, podejmowanie decyzji, uczenie się nowych czynności;</li>
    <li><strong>relacje i bezpieczeństwo</strong> – kontrola zachowań i emocji, pozostawanie w domu samemu, kontakty z bliskimi;</li>
    <li><strong>prowadzenie domu</strong> – zakupy, przygotowanie posiłków, sprzątanie, pieniądze, sprawy urzędowe, plan dnia.</li>
  </ul>
  <p>Opisuj typowy, a nie najlepszy dzień. Mów, co dzieje się bez pomocy (upadki, zapominanie, odmowa, zagrożenie), kto pomaga i jak często. Jeśli stan zmienia się w ciągu dnia lub tygodnia, powiedz o tym. Nie zawyżaj i nie zaniżaj – podawanie nieprawdy w postępowaniu może mieć skutki prawne.</p>

  <h2>Na samej ocenie</h2>
  <ul class="list-disc pl-5">
    <li>Zapytaj zespół wcześniej, kto może uczestniczyć w ocenie – osoba, która na co dzień opiekuje się osobą z niepełnosprawnością, najlepiej opisze codzienną pomoc.</li>
    <li>Jeśli czegoś nie rozumiesz, poproś o wyjaśnienie pytania.</li>
    <li>Jeśli dojazd jest dla osoby oceniane zbyt trudny, pamiętaj, że ocenę można za jej zgodą przeprowadzić w miejscu stałego pobytu (art. 4c ust. 2).</li>
    <li>Zachowaj kopie wszystkich złożonych dokumentów.</li>
  </ul>

  <h2>Po otrzymaniu decyzji</h2>
  <p>Przepisz wartości 32 czynności do <a href="/#kalkulator">kalkulatora punktów WZON</a>. Jeśli wynik jest niższy, niż wynika z rzeczywistej sytuacji, masz 14 dni od doręczenia na <a href="/odwolanie-od-decyzji-wzon">wniosek o ponowne rozpatrzenie sprawy</a> (gotowy szablon: <a href="/odwolanie-od-decyzji-wzon-wzor">wzór wniosku</a>). Przy wyniku od 70 pkt sprawdź <a href="/punkty-i-kwoty-2026">kwotę świadczenia</a> i złóż wniosek do ZUS elektronicznie.</p>
'''
SRC3 = ['rehab', 'rozp', 'gov_krok', 'gov_faq', 'ustawa']

# ---------------------------------------------------------------- 4. Wzór wniosku
FAQ4 = [
    ('Czy istnieje urzędowy wzór wniosku o ponowne rozpatrzenie sprawy WZON?',
     'Ustawa o rehabilitacji przewiduje wniosek o ponowne rozpatrzenie sprawy (art. 6b⁵ ust. 5), ale nie określa jego wzoru. Wniosek powinien jasno wskazywać decyzję, której dotyczy, i czego żądasz; poniższy szablon to pomoc w przygotowaniu pisma, nie formularz urzędowy.'),
    ('Do kogo adresuję wniosek i gdzie go składam?',
     'Do wojewódzkiego zespołu do spraw orzekania o niepełnosprawności (art. 6b⁵ ust. 5). Nazwę i adres zespołu znajdziesz w decyzji. Złóż go osobiście, listem poleconym albo przez e-Doręczenia, jeśli zespół ma adres do doręczeń elektronicznych.'),
    ('Czy muszę podać, ile punktów chcę uzyskać?',
     'Nie ma takiego obowiązku. Skuteczniej jest wskazać konkretne czynności, ich numery, ocenę z decyzji i ocenę, którą uważasz za prawidłową, wraz z przykładami i dowodami. Liczbę punktów możesz podać pomocniczo, jeśli policzysz ją w kalkulatorze.'),
    ('Czy wniosek można podpisać za osobę z niepełnosprawnością?',
     'Wniosek podpisuje osoba zainteresowana albo jej przedstawiciel ustawowy lub pełnomocnik. Pełnomocnik dołącza pełnomocnictwo.'),
]
ANS4 = ('Wniosek o ponowne rozpatrzenie sprawy kierujesz do <strong>wojewódzkiego zespołu</strong>, który wydał decyzję, w ciągu <strong>14 dni od doręczenia</strong> (art. 6b⁵ ust. 5 ustawy o rehabilitacji). '
        'Urzędowego wzoru nie ma. Poniżej znajdziesz szablon pisma, wskazówki do każdego pola i przykład uzupełnionych czynności z liczbami. Przed wysłaniem policz termin i punkty.')
G4 = '''
  <h2>Szablon wniosku (do skopiowania)</h2>
  <p>Wpisz dane w miejsce kropek i usuń punkty, które Cię nie dotyczą. Szablon możesz też wygenerować automatycznie, z obliczeniami i terminem, w <a href="/#odwolanie">generatorze wniosku</a>.</p>
  <div class="template" role="region" aria-label="Szablon wniosku">
    <p>……………………, dnia ………………… r.</p>
    <p>Imię i nazwisko: ……………………………<br>Adres: ……………………………<br>PESEL (nieobowiązkowo): ……………………………<br>Telefon / e-mail (nieobowiązkowo): ……………………………</p>
    <p><strong>Wojewódzki Zespół do Spraw Orzekania o Niepełnosprawności w ……………………………</strong><br>(adres jak w decyzji)</p>
    <p class="text-center"><strong>WNIOSEK O PONOWNE ROZPATRZENIE SPRAWY</strong><br>dotyczący decyzji nr …………………… z dnia …………………, ustalającej poziom potrzeby wsparcia</p>
    <p>Na podstawie art. 6b⁵ ust. 5 ustawy z dnia 27 sierpnia 1997 r. o rehabilitacji zawodowej i społecznej oraz zatrudnianiu osób niepełnosprawnych wnoszę o ponowne rozpatrzenie sprawy zakończonej wskazaną decyzją, doręczoną mi w dniu …………………. Wniosek składam w terminie 14 dni od doręczenia.</p>
    <p>Nie zgadzam się z oceną następujących czynności:<br>
    1) czynność nr ……… („………………………”): w decyzji przyjęto ……………………… (wartość ………), a w rzeczywistości ………………………, ponieważ ………………………………………;<br>
    2) czynność nr ……… („………………………”): …………………………………………….</p>
    <p>Wnoszę o zmianę decyzji przez uwzględnienie powyższych korekt oraz o wzięcie pod uwagę dołączonych dokumentów.</p>
    <p>Załączniki: 1) ……………………………; 2) ……………………………; 3) ……………………………</p>
    <p class="text-right">………………………………<br>(podpis)</p>
  </div>

  <h2>Jak wypełnić poszczególne pola</h2>
  <ul class="list-disc pl-5">
    <li><strong>Numer i data decyzji</strong> – z pierwszej strony decyzji. <strong>Data doręczenia</strong> – dzień odbioru listu; przy awizo – dzień, w którym minęło 14 dni przechowywania (art. 44 § 4 k.p.a.).</li>
    <li><strong>Numer czynności</strong> – według listy 32 czynności z rozporządzenia; ta sama numeracja jest w decyzji i w <a href="/#kalkulator">kalkulatorze</a>.</li>
    <li><strong>Ocena z decyzji</strong> – rodzaj i częstotliwość wsparcia oraz wartość punktowa (np. 3,600).</li>
    <li><strong>Ocena rzeczywista</strong> – opisz, co dokładnie robi opiekun, jak często i co dzieje się bez pomocy. Podawaj fakty, nie ogólniki.</li>
    <li><strong>Załączniki</strong> – nowe dokumenty medyczne, opinie specjalistów, dzienniczek opieki; pełnomocnictwo, jeśli pismo podpisuje inna osoba.</li>
  </ul>

  <h2>Przykład uzupełnionych czynności</h2>
  <p>Przykład ilustracyjny (dane wymyślone): w decyzji suma 25 czynności wynosi 88,470, czyli 89 pkt i 2375 zł miesięcznie.</p>
  <ol class="list-decimal pl-5">
    <li><strong>czynność nr 16 („Korzystanie z toalety”)</strong>: w decyzji wsparcie częściowe, zawsze (0,90 × 1,00 × 4 = 3,600). W rzeczywistości opiekun całkowicie wyręcza przy każdej wizycie w toalecie – dzień i noc – bo osoba nie utrzyma się w pozycji siedzącej (wsparcie pełne, zawsze: 0,99 × 1,00 × 4 = 3,960). Różnica +0,360.</li>
    <li><strong>czynność nr 17 („Ubieranie się”)</strong>: w decyzji wsparcie częściowe, zawsze (3,600). W rzeczywistości opiekun ubiera osobę w całości, bo nie współpracuje ruchowo (3,960). Różnica +0,360.</li>
  </ol>
  <p>Przy uznaniu obu korekt suma wynosi 88,470 + 0,720 = 89,190, czyli po zaokrągleniu w górę <strong>90 pkt</strong> (art. 4 ust. 1 ustawy o świadczeniu wspierającym: 180% renty socjalnej, 3562 zł zamiast 2375 zł). Sprawdź własne liczby w <a href="/#kalkulator">kalkulatorze punktów WZON</a>.</p>

  <h2>Najczęstsze błędy</h2>
  <ul class="list-disc pl-5">
    <li>brak numeru decyzji lub daty doręczenia – urząd musi wiedzieć, której sprawy dotyczy pismo;</li>
    <li>ogólnikowe uzasadnienie („stan zdrowia się pogorszył”) bez wskazania czynności i przykładów;</li>
    <li>spóźnienie – licz 14 dni od doręczenia i pamiętaj, że liczy się data nadania w placówce Poczty Polskiej (art. 57 § 5 k.p.a.);</li>
    <li>brak podpisu albo brak pełnomocnictwa, gdy pismo podpisuje inna osoba.</li>
  </ul>
  <p>Cały proces krok po kroku, razem z odwołaniem do sądu, opisuje przewodnik <a href="/odwolanie-od-decyzji-wzon">odwołanie od decyzji WZON</a>.</p>
'''
SRC4 = ['rehab', 'kpa', 'rozp', 'ustawa']

# ---------------------------------------------------------------- 5. Ile punktów
FAQ5 = [
    ('Od ilu punktów przysługuje świadczenie wspierające w 2026 roku?',
     'Od 70 punktów w decyzji WZON (art. 4 ust. 1 ustawy o świadczeniu wspierającym). Od 1 stycznia 2026 r. obowiązuje pełna skala 70–100 pkt.'),
    ('Czy 69 punktów daje jakiekolwiek świadczenie wspierające?',
     'Nie. Poniżej 70 punktów świadczenie wspierające nie przysługuje – ustawa określa kwoty tylko dla przedziałów 70–74, 75–79, 80–84, 85–89, 90–94 i 95–100 pkt.'),
    ('Dlaczego suma 89,100 daje 90 punktów?',
     'Bo poziom potrzeby wsparcia to suma 25 najwyższych wartości czynności zaokrąglona w górę do pełnego punktu (§ 11 ust. 11 rozporządzenia). Każda część punktu ponad pełną liczbę podnosi wynik do następnej liczby całkowitej.'),
    ('Ile wynosi świadczenie przy 90 punktach?',
     'Od 1 marca 2026 r. do 28 lutego 2027 r. 3562 zł miesięcznie: 180% renty socjalnej (1978,49 zł), czyli 3561,28 zł zaokrąglone w górę do pełnych złotych (art. 4 ust. 1 pkt 2 i ust. 2 ustawy).'),
]
ANS5 = ('Świadczenie wspierające przysługuje od <strong>70 punktów</strong>. Progi kwot to 70, 75, 80, 85, 90 i 95 pkt; od 1 marca 2026 r. do 28 lutego 2027 r. odpowiadają im kwoty 792, 1188, 1583, 2375, 3562 i 4353 zł miesięcznie. '
        'Wynik to suma 25 najwyżej ocenionych czynności zaokrąglona w górę do pełnego punktu – dlatego już ułamek punktu może przesunąć kwotę o cały próg.')
_stages = '''<div class="overflow-x-auto mt-4"><table class="w-full text-left border-collapse">
<caption class="text-left font-semibold mb-2">Etapy wprowadzania świadczenia (art. 71 ustawy, gov.pl)</caption>
<thead><tr class="bg-slate-100"><th scope="col" class="p-2">Od kiedy</th><th scope="col" class="p-2">Punkty w decyzji WZON</th></tr></thead>
<tbody><tr><td class="p-2">1 stycznia 2024 r.</td><td class="p-2">87–100 pkt</td></tr><tr><td class="p-2">1 stycznia 2025 r.</td><td class="p-2">78–100 pkt</td></tr><tr><td class="p-2">1 stycznia 2026 r.</td><td class="p-2"><strong>70–100 pkt</strong> (pełna skala)</td></tr></tbody></table></div>'''
G5 = f'''
  <h2>Progi punktowe i etapy</h2>
  <p>Ustawa przewiduje sześć przedziałów punktowych. Każdy daje stały procent renty socjalnej: 70–74 pkt – 40%, 75–79 – 60%, 80–84 – 80%, 85–89 – 120%, 90–94 – 180%, 95–100 – 220% (art. 4 ust. 1). Świadczenie wprowadzano etapami:</p>
  {_stages}
  <p>Osoby, których opiekunowie pobierali świadczenie pielęgnacyjne, specjalny zasiłek opiekuńczy lub zasiłek dla opiekuna, mogły korzystać ze świadczenia od 70 pkt już od 2024 r. (art. 64 ustawy). Pełną tabelę kwot w złotych znajdziesz w przewodniku <a href="/punkty-i-kwoty-2026">punkty i kwoty 2026</a>.</p>

  <h2>Dlaczego ułamek punktu ma znaczenie</h2>
  <p>Każda z 32 czynności ma wartość od 0,000 do 4,000 pkt: rodzaj wsparcia (0,80 / 0,90 / 0,99 / 1,00) × częstotliwość (0,50 / 0,75 / 0,95 / 1,00) × waga 4, zaokrąglone w górę do tysięcznych. Do wyniku wchodzi 25 najwyższych wartości, a suma jest zaokrąglana w górę do pełnego punktu (§ 11 ust. 9 i 11 rozporządzenia). Dlatego wynik 89,100 to już 90 pkt, a 87,300 – tylko 88.</p>

  <h2>Pięć przykładów z liczbami</h2>
  <div class="overflow-x-auto mt-4"><table class="w-full text-left border-collapse">
  <caption class="text-left font-semibold mb-2">Przykłady obliczeń (wartości 3,600 = wsparcie częściowe zawsze; 3,960 = pełne zawsze; 2,700 = częściowe często)</caption>
  <thead><tr class="bg-slate-100"><th scope="col" class="p-2">Układ 25 najwyższych czynności</th><th scope="col" class="p-2">Suma</th><th scope="col" class="p-2">Punkty</th><th scope="col" class="p-2">Świadczenie</th></tr></thead>
  <tbody class="tabular-nums">
  <tr class="border-b border-slate-200"><td class="p-2">25 × 3,600</td><td class="p-2">{pl3(EX['a'][0])}</td><td class="p-2">{EX['a'][1]}</td><td class="p-2">{zl_for(EX['a'][1])} zł</td></tr>
  <tr class="border-b border-slate-200"><td class="p-2">24 × 3,600 + 1 × 2,700</td><td class="p-2">{pl3(EX['b'][0])}</td><td class="p-2">{EX['b'][1]}</td><td class="p-2">{zl_for(EX['b'][1])} zł</td></tr>
  <tr class="border-b border-slate-200"><td class="p-2">22 × 3,600 + 3 × 2,700</td><td class="p-2">{pl3(EX['c'][0])}</td><td class="p-2">{EX['c'][1]}</td><td class="p-2">{zl_for(EX['c'][1])} zł</td></tr>
  <tr class="border-b border-slate-200"><td class="p-2">17 × 3,960 (pozostałe niżej, poza sumą)</td><td class="p-2">{pl3(EX['d'][0])}</td><td class="p-2">{EX['d'][1]}</td><td class="p-2">{zl_for(EX['d'][1])} zł</td></tr>
  <tr><td class="p-2">17 × 3,960 + 1 × 2,700</td><td class="p-2">{pl3(EX['e'][0])}</td><td class="p-2">{EX['e'][1]}</td><td class="p-2">{zl_for(EX['e'][1])} zł</td></tr>
  </tbody></table></div>
  <p>Wnioski z tabeli: (1) wiersz drugi pokazuje zaokrąglenie – 89,100 daje 90 pkt, tak samo jak 90,000; (2) różnica między wierszem drugim a trzecim to trzy czynności ocenione o 0,900 pkt niżej: 90 pkt (3562 zł) zamiast 88 pkt (2375 zł), czyli 1187 zł miesięcznie; (3) dodanie jednej czynności o wartości 2,700 do wyniku 67,320 przesuwa decyzję z braku prawa do świadczenia (68 pkt) do 792 zł (71 pkt). Własne liczby wpiszesz w <a href="/#kalkulator">kalkulatorze</a>.</p>

  <h2>Jak sprawdzić swój wynik w czterech krokach</h2>
  <ol class="list-decimal pl-5">
    <li>Weź decyzję WZON i znajdź listę 32 czynności z oceną każdej z nich (rodzaj wsparcia, częstotliwość, wartość punktowa).</li>
    <li>Wybierz te same oceny w <a href="/#kalkulator">kalkulatorze punktów WZON</a> – numeracja czynności jest taka sama jak w rozporządzeniu.</li>
    <li>Porównaj sumę z decyzją. Jeśli wynik się nie zgadza, sprawdź, czy wpisano wszystkie 32 wartości; do sumy wchodzi 25 najwyższych.</li>
    <li>Zobacz, ile brakuje do następnego progu i które czynności mają największy wpływ – kalkulator pokazuje to w sekcji „najbliższy próg”.</li>
  </ol>

  <h2>Co zrobić, gdy brakuje kilku punktów</h2>
  <p>Przepisz oceny czynności z decyzji do kalkulatora i porównaj je z rzeczywistą pomocą, której potrzebuje osoba z niepełnosprawnością. Jeśli któraś ocena nie odpowiada rzeczywistości, możesz złożyć <a href="/odwolanie-od-decyzji-wzon">wniosek o ponowne rozpatrzenie sprawy</a> – w ciągu 14 dni od doręczenia decyzji (<a href="/odwolanie-od-decyzji-wzon-wzor">szablon wniosku</a>). Gdy zmienił się stan zdrowia, możesz w każdym czasie wnioskować o nową decyzję (art. 6b⁶ ust. 1 ustawy o rehabilitacji). To tylko narzędzie pomocnicze: punkty ustala WZON, a o prawie do świadczenia decyduje ZUS.</p>
'''
SRC5 = ['ustawa', 'rozp', 'zus_kwoty', 'gov_krok', 'rehab']

# ---------------------------------------------------------------- Kontakt / O serwisie
KONTAKT = '''
  <p class="hero-lead mt-6">punktywzon.pl to niezależny, bezpłatny kalkulator punktów WZON i generator dokumentów dla osób z niepełnosprawnościami i ich rodzin. Liczy poziom potrzeby wsparcia tak, jak opisuje to rozporządzenie, i pokazuje kwotę świadczenia wspierającego.</p>

  <h2>Kto prowadzi serwis</h2>
  <p>Serwis prowadzi Mohammad Parsa Rezaei, ul. Politechniki 3B, pok. 717, 93-590 Łódź. Kontakt e-mail: <a href="mailto:parsa.rezaei.2014@gmail.com">parsa.rezaei.2014@gmail.com</a>.</p>
  <p>Serwis nie jest powiązany z WZON, ZUS, Ministerstwem Rodziny, Pracy i Polityki Społecznej ani inną instytucją publiczną. Dane i kwoty sprawdzamy w tekstach ustaw, rozporządzeń i na stronach gov.pl oraz zus.pl – źródła są podane przy każdym przewodniku.</p>

  <div class="card"><p class="font-semibold text-slate-900">Ważne</p><p>To nie jest porada prawna ani medyczna. Kalkulator ma charakter informacyjny. Ostateczną liczbę punktów ustala WZON, a prawo do świadczenia i jego kwotę – ZUS. W indywidualnej sprawie skorzystaj z bezpłatnej pomocy prawnej.</p></div>

  <h2>Reklama i współpraca</h2>
  <p>Prowadzisz kancelarię lub organizację pomagającą osobom z niepełnosprawnościami i ich rodzinom? Porozmawiajmy o współpracy. Reklamy w serwisie są zawsze wyraźnie oznaczone i nie zawierają linków afiliacyjnych.</p>
  <div class="card">
    <p class="font-semibold text-slate-900">Telefon (WhatsApp / SMS)</p>
    <p class="text-2xl font-bold"><a href="tel:+48579139744">+48 579 139 744</a></p>
    <p class="flex flex-wrap gap-x-6"><a class="link-strong" href="https://wa.me/48579139744" rel="noopener" target="_blank">Napisz na WhatsApp</a><a class="link-strong" href="sms:+48579139744">Wyślij SMS</a></p>
  </div>

  <h2>Bezpłatna pomoc w Twojej sprawie</h2>
  <ul class="list-disc pl-5">
    <li><strong>Rzecznik Praw Obywatelskich</strong> – bezpłatna infolinia 800 676 676.</li>
    <li><strong>Nieodpłatna pomoc prawna</strong> w każdym powiecie: <a href="https://np.ms.gov.pl/" rel="noopener" target="_blank">np.ms.gov.pl</a>.</li>
    <li><strong>ZUS</strong> – w placówkach pracownicy pomagają złożyć wniosek elektroniczny.</li>
  </ul>
  <p>Zobacz też: <a href="/polityka-prywatnosci">Polityka prywatności i cookies</a>.</p>
'''

PRIV = '''
  <p class="hero-lead mt-6">Kalkulator działa w Twojej przeglądarce. Wpisane dane – w tym informacje o zdrowiu i PESEL – nie są wysyłane do serwisu. Serwis sam nie używa plików cookies ani analityki; cookies może zapisać tylko operator płatności (Stripe) na własnej stronie.</p>
  <h2>Administrator</h2>
  <p>Administratorem danych jest Mohammad Parsa Rezaei, ul. Politechniki 3B, pok. 717, 93-590 Łódź, e-mail: <a href="mailto:parsa.rezaei.2014@gmail.com">parsa.rezaei.2014@gmail.com</a>.</p>
<p><strong>Czat i asystent głosowy AI.</strong> Na stronie działa czat tekstowy i głosowy AiWebLifting (aiweblifting.com). Odpowiada sztuczna inteligencja, nie człowiek, i może się mylić. Skrypt czatu ładuje się z serwera aiweblifting.com, który otrzymuje techniczne dane połączenia (np. adres IP). Czat może otrzymać adres i tytuł strony, tekst widoczny na stronie (do ok. 5000 znaków) oraz to, co napiszesz lub powiesz w czacie. Formularze i kalkulatory same nie wysyłają wpisanych danych, ale dane wyświetlone na ekranie (np. w wyniku lub podglądzie dokumentu) mogą trafić do czatu – to wyjątek od zapewnień, że dane zostają tylko w przeglądarce. Mikrofon działa tylko po Twojej zgodzie w przeglądarce. Czat zapisuje ustawienia i ostatnie wiadomości w pamięci przeglądarki (localStorage), od 30 minut do ok. 14 dni. Nie podawaj w czacie numeru PESEL, danych o zdrowiu, numerów kont ani haseł. Podstawa: art. 6 ust. 1 lit. f RODO (odpowiadanie na pytania użytkowników).</p>
  <h2>Dane w kalkulatorze i formularzach</h2>
  <p>Dane wpisywane do kalkulatora i generatora wniosku są przetwarzane wyłącznie lokalnie w Twojej przeglądarce i nie są przesyłane do administratora. Pliki PDF powstają na Twoim urządzeniu. Formularz jest przechowywany w pamięci bieżącej karty przeglądarki (sessionStorage) i usuwany po jej zamknięciu lub po kliknięciu „Usuń wszystkie dane". Na stałe (localStorage) – tylko po zaznaczeniu „Zapamiętaj na tym urządzeniu". PESEL nie jest zapisywany na stałe. Na czas płatności pełny formularz jest tymczasowo zapisywany w bieżącej karcie, aby po powrocie utworzyć PDF, i usuwany po jego pobraniu.</p>
  <h2>Pliki cookies i analityka</h2>
  <p>Serwis sam nie ustawia plików cookies i nie używa narzędzi analitycznych ani pikseli reklamowych. Wyjątek: strona płatności Stripe, na którą przechodzisz po kliknięciu „Zamawiam”, może zapisać własne cookies jako odrębny administrator; nie otrzymuje ona danych z kalkulatora. Cookies możesz usunąć w ustawieniach przeglądarki.</p>
  <h2>Płatności</h2>
  <p>Płatność za PDF wniosku obsługuje zewnętrzny operator płatności Stripe, który przetwarza dane płatnicze jako odrębny administrator. Administrator otrzymuje od operatora dane transakcji (np. adres e-mail, kwotę, identyfikator płatności) w celu wykonania umowy (art. 6 ust. 1 lit. b RODO) oraz realizacji obowiązków podatkowych i rachunkowych (art. 6 ust. 1 lit. c RODO). W pamięci przeglądarki zapisywany jest wyłącznie losowy identyfikator zamówienia i identyfikator płatności – bez danych osobowych.</p>
  <h2>Hosting</h2>
  <p>Dostawca hostingu (Cloudflare) może rejestrować techniczne dane połączeń, np. adres IP i czas żądania, w celu zapewnienia bezpieczeństwa serwisu (art. 6 ust. 1 lit. f RODO).</p>
  <h2>Linki zewnętrzne</h2>
  <p>Po kliknięciu linku do strony urzędu lub partnera przechodzisz na stronę, której administrator przetwarza dane według własnych zasad. Kliknięcie nie przekazuje danych z kalkulatora.</p>
  <h2>Twoje prawa</h2>
  <p>Przysługuje Ci prawo dostępu do danych, ich sprostowania, usunięcia, ograniczenia przetwarzania, przenoszenia, sprzeciwu oraz skargi do Prezesa Urzędu Ochrony Danych Osobowych.</p>
'''

if __name__ == '__main__':
    FAQ1 = [
        ('Ile punktów trzeba mieć, żeby dostać świadczenie wspierające w 2026 roku?', 'Co najmniej 70 punktów w decyzji WZON (art. 4 ust. 1 ustawy o świadczeniu wspierającym). Od 1 stycznia 2026 r. obowiązuje pełna skala 70–100 pkt.'),
        ('Ile wynosi świadczenie wspierające od 1 marca 2026 roku?', 'Od 1 marca 2026 r. do 28 lutego 2027 r.: 70–74 pkt – 792 zł, 75–79 – 1188 zł, 80–84 – 1583 zł, 85–89 – 2375 zł, 90–94 – 3562 zł, 95–100 – 4353 zł miesięcznie (40–220% renty socjalnej 1978,49 zł).'),
        ('Czy świadczenie wspierające zależy od dochodu i jest opodatkowane?', 'Nie zależy od dochodu (gov.pl) i jest zwolnione z podatku dochodowego (art. 21 ust. 1 pkt 8e ustawy o PIT, dodany ustawą o świadczeniu wspierającym).'),
        ('Co się zmieni od 1 marca 2027 roku?', 'Kwoty w złotych zmienią się wraz z waloryzacją renty socjalnej; progi punktowe i procenty (40–220%) pozostają. Wskaźnika waloryzacji od 1.03.2027 nie znaleźliśmy jeszcze w źródłach urzędowych, więc nie podajemy kwot na 2027 r.'),
    ]
    for name, body, extra in [('G1', G1, FAQ1), ('G2', G2, FAQ2), ('G3', G3, FAQ3), ('G4', G4, FAQ4), ('G5', G5, FAQ5)]:
        n = words(body) + sum(words(q) + words(a) for q, a in extra) + words(globals()['ANS' + name[1]] if 'ANS' + name[1] in globals() else '')
        print(name, 'body', words(body), 'with FAQ', n)
        assert 600 <= n <= 1500, (name, n)
    FAQ1G = FAQ1[:3] + [FAQ1[3]]
    page('/punkty-i-kwoty-2026', 'Świadczenie wspierające 2026 – punkty i kwoty od 70 pkt',
         'Ile punktów WZON trzeba mieć i ile wynosi świadczenie wspierające w 2026 r.? Tabela kwot 792–4353 zł, progi od 70 pkt, zasady liczenia i źródła prawne.',
         'Świadczenie wspierające 2026: ile punktów i jaka kwota', G1, 'Punkty i kwoty 2026', 'Article',
         answer='Świadczenie wspierające przysługuje od <strong>70 punktów</strong> w decyzji WZON. Od 1 marca 2026 r. do 28 lutego 2027 r. wynosi od <strong>792 zł</strong> (70–74 pkt) do <strong>4353 zł</strong> (95–100 pkt) miesięcznie – to 40–220% renty socjalnej (1978,49 zł), zaokrąglone w górę do pełnych złotych. Nie zależy od dochodu i jest zwolnione z podatku dochodowego. Kwoty na kolejne okresy zmienią się wraz z waloryzacją renty socjalnej.',
         faq=FAQ1G, src=['ustawa', 'rozp', 'zus_kwoty', 'zus_sw', 'gov', 'gov_faq', 'pielegn'])
    page('/ile-punktow-swiadczenie-wspierajace', 'Ile punktów trzeba mieć na świadczenie wspierające? Progi',
         'Świadczenie wspierające od 70 punktów: progi 70, 75, 80, 85, 90 i 95 pkt, etapy 2024–2026 i pięć przykładów z liczbami pokazujących zaokrąglanie wyniku.',
         'Ile punktów trzeba mieć, żeby dostać świadczenie wspierające', G5, 'Ile punktów daje świadczenie', 'Article',
         answer=ANS5, faq=FAQ5, src=SRC5)
    page('/odwolanie-od-decyzji-wzon', 'Odwołanie od decyzji WZON – wniosek w 14 dni, krok po kroku',
         'Jak złożyć wniosek o ponowne rozpatrzenie sprawy od decyzji WZON o poziomie potrzeby wsparcia: termin 14 dni, co napisać, dowody, sąd i terminy ZUS.',
         'Odwołanie od decyzji WZON o poziomie potrzeby wsparcia', G2, 'Odwołanie od decyzji WZON', 'Article',
         answer=ANS2, faq=FAQ2, src=SRC2)
    page('/odwolanie-od-decyzji-wzon-wzor', 'Wzór wniosku o ponowne rozpatrzenie sprawy WZON',
         'Szablon wniosku o ponowne rozpatrzenie sprawy od decyzji WZON o poziomie potrzeby wsparcia: pola do uzupełnienia, przykład z liczbami i najczęstsze błędy.',
         'Wzór wniosku o ponowne rozpatrzenie sprawy (decyzja WZON)', G4, 'Wzór wniosku o ponowne rozpatrzenie', 'Article',
         answer=ANS4, faq=FAQ4, src=SRC4)
    page('/jak-przygotowac-sie-do-oceny-wzon', 'Jak przygotować się do oceny WZON – dokumenty i porady',
         'Jak przygotować się do oceny poziomu potrzeby wsparcia w WZON: kwestionariusz samooceny, dokumenty, opis 32 czynności, miejsce oceny i co zrobić po decyzji.',
         'Jak przygotować się do oceny WZON – dokumenty i opis potrzeb', G3, 'Jak przygotować się do oceny', 'Article',
         answer=ANS3, faq=FAQ3, src=SRC3)
    page('/kontakt', 'O serwisie i kontakt – Kalkulator Punktów WZON (punktywzon)',
         'Kto prowadzi punktywzon.pl, kontakt e-mail, reklama i współpraca dla kancelarii i organizacji. Serwis niezależny – to nie jest porada prawna ani medyczna.',
         'O serwisie i kontakt', KONTAKT, 'O serwisie i kontakt', 'WebPage')
    page('/polityka-prywatnosci', 'Polityka prywatności i cookies – Kalkulator Punktów WZON',
         'Polityka prywatności punktywzon.pl: dane o zdrowiu zostają w przeglądarce, brak analityki i reklam, cookies tylko na stronie płatności Stripe, prawa RODO.',
         'Polityka prywatności i informacja o cookies', PRIV, 'Polityka prywatności', 'WebPage')
    for g, b in [('G1', G1), ('G2', G2), ('G3', G3), ('G4', G4), ('G5', G5)]:
        print(g, words(b), 'słów')
