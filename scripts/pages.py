#!/usr/bin/env python3
"""Generuje podstrony statyczne (przewodniki, kontakt, polityka prywatności) we wspólnym szablonie.
Uruchom: python3 scripts/pages.py   (potem: npm run build)
Treść stron jest w tym pliku – po zmianie przepisów popraw tekst i datę MODIFIED."""
import html, json, os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public')
SITE = 'https://punktywzon.pl'
NAME = 'Kalkulator Punktów WZON'
MODIFIED = '2026-12-14'
MODIFIED_PL = '14 grudnia 2026 r.'
V = '20261214'

GUIDES = [
    ('/punkty-i-kwoty-2026', 'Punkty i kwoty 2026'),
    ('/odwolanie-od-decyzji-wzon', 'Odwołanie od decyzji WZON'),
    ('/jak-przygotowac-sie-do-oceny-wzon', 'Jak przygotować się do oceny'),
]

SRC = {
    'ustawa': ('Ustawa z dnia 7 lipca 2023 r. o świadczeniu wspierającym (tekst jedn. Dz.U. 2026 poz. 873)', 'https://api.sejm.gov.pl/eli/acts/DU/2026/873/text.pdf'),
    'rozp': ('Rozporządzenie Ministra Rodziny i Polityki Społecznej z dnia 23 listopada 2023 r. w sprawie ustalania poziomu potrzeby wsparcia (Dz.U. 2023 poz. 2581)', 'https://isap.sejm.gov.pl/isap.nsf/DocDetails.xsp?id=WDU20230002581'),
    'zus_kwoty': ('ZUS – kwoty najniższych świadczeń od 1 marca 2026 r. (renta socjalna 1978,49 zł)', 'https://www.zus.pl/swiadczenia/renty/kwoty-najnizszych-swiadczen-emerytalno-rentowych'),
    'zus_sw': ('ZUS – Świadczenie wspierające dla osób z niepełnosprawnością', 'https://www.zus.pl/-/%C5%9Awiadczenie-wspieraj%C4%85ce-dla-os%C3%B3b-z-niepe%C5%82nosprawno%C5%9Bci%C4%85-2'),
    'gov': ('gov.pl (MRPiPS) – Świadczenie wspierające', 'https://www.gov.pl/web/rodzina/swiadczenie-wspierajace'),
    'gov_krok': ('gov.pl (MRPiPS) – Świadczenie wspierające krok po kroku', 'https://www.gov.pl/web/rodzina/swiadczenie-wspierajace--krok-po-kroku'),
    'gov_faq': ('gov.pl (MRPiPS) – Pytania i odpowiedzi: świadczenie wspierające', 'https://www.gov.pl/web/rodzina/pytania-i-odpowiedzi---swiadczenie-wspierajace'),
    'kpa': ('Ustawa z dnia 14 czerwca 1960 r. – Kodeks postępowania administracyjnego (art. 57, 58, 127, 139)', 'https://isap.sejm.gov.pl/isap.nsf/DocDetails.xsp?id=WDU19600300168'),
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


def page(path, title, desc, h1, body, crumb, kind='WebPage', extra_ld=None):
    assert 50 <= len(title) <= 60, (path, len(title), title)
    assert 140 <= len(desc) <= 160, (path, len(desc), desc)
    url = SITE + path
    crumbs = [{'@type': 'ListItem', 'position': 1, 'name': NAME, 'item': SITE + '/'},
              {'@type': 'ListItem', 'position': 2, 'name': crumb, 'item': url}]
    main_ld = {'@context': 'https://schema.org', '@type': kind, 'headline' if kind == 'Article' else 'name': h1,
               'description': desc, 'url': url, 'inLanguage': 'pl-PL', 'dateModified': MODIFIED,
               'isPartOf': {'@type': 'WebSite', 'name': NAME, 'url': SITE + '/'},
               'publisher': {'@type': 'Organization', 'name': NAME, 'url': SITE + '/'}}
    if kind == 'Article':
        main_ld['datePublished'] = MODIFIED
        main_ld['author'] = {'@type': 'Organization', 'name': NAME, 'url': SITE + '/'}
        main_ld['image'] = SITE + '/og-image.png'
    lds = [{'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': crumbs}, main_ld] + (extra_ld or [])
    ld = '\n'.join(f'<script type="application/ld+json">\n{json.dumps(x, ensure_ascii=False, indent=1)}\n</script>' for x in lds)
    doc = f'''<!doctype html>
<html lang="pl">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; font-src 'self'; connect-src 'self'; manifest-src 'self'; base-uri 'none'; form-action 'none'; object-src 'none'; upgrade-insecure-requests">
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
{body}
  <p class="mt-10"><a href="/" class="btn-primary">Policz punkty WZON</a></p>
</main>
{FOOTER}
</body>
</html>
'''
    name = path.strip('/') + '.html'
    with open(os.path.join(ROOT, name), 'w', encoding='utf-8') as f:
        f.write(doc)
    print('OK', name, len(title), len(desc), len(' '.join(html.unescape(__import__('re').sub(r'<[^>]+>', ' ', body)).split())), 'słów' if False else '')


def words(s):
    import re
    return len(html.unescape(re.sub(r'<[^>]+>', ' ', s)).split())


AMOUNTS = [(70, 74, 40, 792), (75, 79, 60, 1188), (80, 84, 80, 1583), (85, 89, 120, 2375), (90, 94, 180, 3562), (95, 100, 220, 4353)]
rows = ''.join(f'<tr><td>{a}–{b} pkt</td><td>{p}%</td><td><strong>{m} zł</strong></td><td>{m * 12:,} zł</td></tr>'.replace(',', ' ') for a, b, p, m in AMOUNTS)
TABLE = f'''<div class="overflow-x-auto mt-4"><table class="w-full text-left border-collapse">
<caption class="text-left font-semibold mb-2">Świadczenie wspierające od 1 marca 2026 r. do 28 lutego 2027 r.</caption>
<thead><tr class="bg-slate-100"><th scope="col" class="p-2">Punkty</th><th scope="col" class="p-2">% renty socjalnej</th><th scope="col" class="p-2">Miesięcznie</th><th scope="col" class="p-2">Rocznie</th></tr></thead>
<tbody class="tabular-nums">{rows}</tbody></table></div>'''

# ---------------------------------------------------------------- 1. Punkty i kwoty 2026
G1 = f'''
  <p class="hero-lead mt-6"><strong>Świadczenie wspierające przysługuje od 70 punktów w decyzji WZON.</strong> Od 1 marca 2026 r. wynosi od 792 zł (70–74 pkt) do 4353 zł miesięcznie (95–100 pkt), bez względu na dochód i bez podatku. Kwota zależy wyłącznie od liczby punktów i wysokości renty socjalnej.</p>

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

  <h2>Wniosek do ZUS i termin na wyrównanie</h2>
  <p>Wniosek o świadczenie wspierające składa się do ZUS wyłącznie elektronicznie: przez PUE/eZUS, portal Emp@tia albo bankowość elektroniczną. ZUS przyjmuje go najwcześniej w miesiącu, w którym decyzja WZON stała się ostateczna. Jeżeli złożysz wniosek w ciągu 3 miesięcy od dnia <strong>wydania</strong> decyzji, świadczenie przysługuje od miesiąca, w którym złożono wniosek do WZON (art. 26 ust. 2 ustawy). Później – od miesiąca złożenia wniosku do ZUS (art. 26 ust. 1).</p>
''' + sources(['ustawa', 'rozp', 'zus_kwoty', 'zus_sw', 'gov', 'gov_faq'])

# ---------------------------------------------------------------- 2. Odwołanie
G2 = f'''
  <p class="hero-lead mt-6"><strong>Od decyzji WZON o poziomie potrzeby wsparcia składasz najpierw wniosek o ponowne rozpatrzenie sprawy – w ciągu 14 dni od doręczenia, do tego samego zespołu.</strong> Jeśli nowa decyzja nadal jest dla Ciebie niekorzystna, możesz złożyć odwołanie do sądu pracy i ubezpieczeń społecznych w ciągu miesiąca, za pośrednictwem WZON. Zawsze sprawdź pouczenie na końcu swojej decyzji.</p>

  <h2>Krok 1. Sprawdź, czy punkty policzono poprawnie</h2>
  <p>W decyzji WZON każda z 32 czynności ma przypisaną wartość punktową. Przepisz je do <a href="/#kalkulator">kalkulatora punktów WZON</a>. Zobaczysz sumę 25 najwyżej ocenionych czynności, kwotę świadczenia i to, ile brakuje do następnego progu. Zastanów się przy każdej czynności, czy opis rodzaju i częstotliwości wsparcia odpowiada rzeczywistości:</p>
  <ul class="list-disc pl-5">
    <li>czy opiekun tylko nadzoruje i przypomina (wsparcie towarzyszące, 0,80), pomaga fizycznie (częściowe, 0,90), czy wykonuje czynność za osobę (pełne, 0,99);</li>
    <li>czy wsparcie jest potrzebne czasami (0,50), często (0,75), bardzo często (0,95), czy zawsze (1,00);</li>
    <li>czy potrzebne są technologie wspomagające podtrzymujące funkcje organizmu albo zapewnienie bezpieczeństwa przy zachowaniach niebezpiecznych, agresywnych lub oporujących (wsparcie szczególne, 1,00).</li>
  </ul>
  <p>Definicje rodzajów wsparcia i współczynniki są w § 11 ust. 5–8 rozporządzenia w sprawie ustalania poziomu potrzeby wsparcia. Liczy się tylko 25 najwyższych wartości, więc poprawa czynności spoza tej grupy często nie zmienia wyniku.</p>

  <h2>Krok 2. Policz termin 14 dni</h2>
  <p>Termin liczy się od dnia następującego po dniu doręczenia decyzji. Jeżeli ostatni dzień wypada w sobotę, niedzielę lub dzień ustawowo wolny od pracy, termin upływa w najbliższym dniu roboczym (art. 57 § 1 i § 4 Kodeksu postępowania administracyjnego). Liczy się data nadania pisma w placówce Poczty Polskiej (art. 57 § 5). Jeśli nie odebrałeś listu, a był awizowany, doręczenie następuje z upływem 14-dniowego okresu przechowywania.</p>
  <p>Jeżeli termin minął bez Twojej winy (np. z powodu pobytu w szpitalu), możesz złożyć prośbę o przywrócenie terminu w ciągu 7 dni od ustania przyczyny – razem z wnioskiem o ponowne rozpatrzenie (art. 58 k.p.a.). Termin możesz policzyć w <a href="/#odwolanie">kalkulatorze terminów</a>, który uwzględnia święta.</p>

  <h2>Krok 3. Napisz wniosek o ponowne rozpatrzenie sprawy</h2>
  <p>Wniosek nie wymaga specjalnego formularza. Powinien zawierać:</p>
  <ol class="list-decimal pl-5">
    <li>Twoje dane i dane pełnomocnika (jeśli pismo podpisuje inna osoba – dołącz pełnomocnictwo),</li>
    <li>oznaczenie WZON, numer i datę decyzji oraz datę jej doręczenia,</li>
    <li>informację, że nie zgadzasz się z decyzją i prosisz o ponowne rozpatrzenie sprawy,</li>
    <li>listę czynności ocenionych zbyt nisko – z numerem czynności, oceną z decyzji i oceną, która Twoim zdaniem jest prawidłowa,</li>
    <li>konkretne przykłady z codziennego życia (co dokładnie robi opiekun, jak często, co się dzieje bez pomocy),</li>
    <li>listę załączników i podpis.</li>
  </ol>
  <p>Najlepiej działają konkretne opisy: „codziennie rano i wieczorem opiekun myje i osusza całe ciało, osoba nie utrzyma się sama w wannie" mówi więcej niż „wymaga dużej pomocy". Jeśli możesz, dołącz nowe dokumenty, np. aktualne zaświadczenie lekarskie, opinię terapeuty lub <strong>dzienniczek opieki</strong> prowadzony przez kilka tygodni (szablon pobierzesz bezpłatnie w <a href="/#odwolanie">generatorze</a>).</p>
  <p>Wniosek możesz złożyć osobiście w WZON (poproś o potwierdzenie na kopii), wysłać listem poleconym za potwierdzeniem odbioru albo elektronicznie przez ePUAP lub e-Doręczenia z podpisem zaufanym.</p>

  <h2>Czy WZON może obniżyć punkty?</h2>
  <p>Co do zasady nie. Do wniosku o ponowne rozpatrzenie sprawy stosuje się przepisy o odwołaniach (art. 127 § 3 k.p.a.), w tym zakaz wydania decyzji na niekorzyść strony (art. 139 k.p.a.). Wyjątkiem jest sytuacja, w której zaskarżona decyzja rażąco narusza prawo lub rażąco narusza interes społeczny.</p>

  <h2>Krok 4. Odwołanie do sądu</h2>
  <p>Od decyzji wydanej po ponownym rozpatrzeniu sprawy przysługuje odwołanie do sądu pracy i ubezpieczeń społecznych. Składa się je za pośrednictwem WZON, w terminie miesiąca od doręczenia tej decyzji – dokładny sąd i termin wskazuje pouczenie w decyzji. W sądzie można złożyć wniosek o powołanie biegłego, który oceni czynności od nowa. Bezpłatnej porady udzielają punkty nieodpłatnej pomocy prawnej w każdym powiecie oraz Biuro Rzecznika Praw Obywatelskich (infolinia 800 676 676).</p>

  <h2>Odwołanie a wniosek do ZUS</h2>
  <p>Jeżeli decyzja daje co najmniej 70 pkt, ale chcesz więcej, pamiętaj o terminach ZUS. ZUS przyjmie wniosek o świadczenie wspierające najwcześniej w miesiącu, w którym decyzja stała się ostateczna. Wniosek złożony w ciągu 3 miesięcy od dnia wydania decyzji zachowuje wyrównanie od miesiąca złożenia wniosku do WZON (art. 26 ust. 2 ustawy o świadczeniu wspierającym). Po ponownym rozpatrzeniu sprawy termin liczy się od wydania nowej decyzji.</p>
''' + sources(['kpa', 'rozp', 'ustawa', 'zus_sw', 'gov_krok'])

# ---------------------------------------------------------------- 3. Przygotowanie do oceny
G3 = f'''
  <p class="hero-lead mt-6"><strong>Do oceny WZON przygotuj dokumentację medyczną, posiadane orzeczenie i konkretny opis, w czym i jak często potrzebna jest pomoc przy 32 czynnościach.</strong> Najlepiej, jeśli na ocenie jest też osoba, która na co dzień opiekuje się osobą z niepełnosprawnością i potrafi opisać typowy dzień.</p>

  <h2>Kto składa wniosek i gdzie</h2>
  <p>Decyzję ustalającą poziom potrzeby wsparcia wydaje wojewódzki zespół do spraw orzekania o niepełnosprawności. Wniosek składa osoba z niepełnosprawnością, jej przedstawiciel ustawowy (np. opiekun prawny) albo – za ich zgodą – ośrodek pomocy społecznej. Można go złożyć bezpośrednio w WZON, za pośrednictwem powiatowego zespołu do spraw orzekania albo elektronicznie przez portal Emp@tia (gov.pl, „Świadczenie wspierające krok po kroku").</p>
  <p>Wniosek może złożyć osoba, która ma odpowiednie orzeczenie – np. o stopniu niepełnosprawności, o całkowitej lub częściowej niezdolności do pracy albo o niezdolności do samodzielnej egzystencji (gov.pl, pytania i odpowiedzi). Ustalenie poziomu potrzeby wsparcia nie zmienia posiadanego orzeczenia.</p>

  <h2>Dokumenty, które warto zabrać</h2>
  <ul class="list-disc pl-5">
    <li><strong>Dokument tożsamości</strong> osoby ocenianej i – jeśli działa pełnomocnik lub opiekun prawny – dokument potwierdzający umocowanie.</li>
    <li><strong>Posiadane orzeczenie</strong> o niepełnosprawności, stopniu niepełnosprawności lub niezdolności do pracy.</li>
    <li><strong>Aktualna dokumentacja medyczna</strong>: karty informacyjne leczenia szpitalnego, zaświadczenia lekarzy specjalistów, wyniki badań, opisy rehabilitacji. Szczególnie przydatne są dokumenty, które opisują ograniczenia w codziennym funkcjonowaniu, a nie tylko rozpoznanie.</li>
    <li><strong>Opinie innych specjalistów</strong>, np. psychologa, terapeuty zajęciowego, logopedy, pielęgniarki środowiskowej.</li>
    <li><strong>Lista leków i sprzętu</strong> (wózek, balkonik, cewnik, koncentrator tlenu, pieluchomajtki) – pokazuje, gdzie potrzebne są technologie wspomagające.</li>
    <li><strong>Dzienniczek opieki</strong> z ostatnich tygodni: kiedy, przy jakiej czynności i w jakiej formie potrzebna była pomoc. Szablon na 7 dni pobierzesz bezpłatnie w <a href="/#odwolanie">generatorze dokumentów</a>.</li>
  </ul>
  <p>Wymagane dokumenty i formularz wniosku mogą się różnić w poszczególnych urzędach wojewódzkich – sprawdź informacje na stronie swojego WZON lub w zaproszeniu na ocenę.</p>

  <h2>Jak opisywać codzienne funkcjonowanie</h2>
  <p>Skład orzekający ocenia 32 czynności z rozporządzenia. Przy każdej ustala, czy osoba wykonuje ją samodzielnie, a jeśli nie – jakiego wsparcia potrzebuje i jak często (§ 11 rozporządzenia). Pomaga przygotowanie krótkich notatek do każdej grupy czynności:</p>
  <ul class="list-disc pl-5">
    <li><strong>poruszanie się</strong> – zmiana pozycji ciała, chodzenie w domu i poza domem, korzystanie z transportu;</li>
    <li><strong>samoobsługa</strong> – mycie i osuszanie ciała, mycie i osuszanie rąk i twarzy, korzystanie z toalety, ubieranie się, jedzenie i picie, przyjmowanie leków;</li>
    <li><strong>komunikacja i myślenie</strong> – rozumienie bodźców, rozmowa, koncentracja, podejmowanie decyzji, uczenie się nowych czynności;</li>
    <li><strong>relacje i bezpieczeństwo</strong> – kontrola zachowań i emocji, pozostawanie w domu samemu, kontakty z bliskimi;</li>
    <li><strong>prowadzenie domu</strong> – zakupy, przygotowanie posiłków, sprzątanie, pieniądze, sprawy urzędowe, plan dnia.</li>
  </ul>
  <p>Opisuj typowy, a nie najlepszy dzień. Mów, co dzieje się bez pomocy (upadki, zapominanie, odmowa, zagrożenie), kto pomaga i jak często. Jeżeli stan zmienia się w ciągu dnia lub tygodnia, powiedz o tym. Nie zawyżaj i nie zaniżaj – podawanie nieprawdy w postępowaniu może mieć skutki prawne.</p>

  <h2>Na samej ocenie</h2>
  <ul class="list-disc pl-5">
    <li>Masz prawo do obecności osoby bliskiej lub opiekuna – to często ona najlepiej opisuje codzienną pomoc.</li>
    <li>Jeśli czegoś nie rozumiesz, poproś o wyjaśnienie pytania.</li>
    <li>Jeśli osoba nie może dotrzeć na ocenę z powodu stanu zdrowia, zapytaj w WZON o możliwość oceny w miejscu pobytu.</li>
    <li>Zachowaj kopie wszystkich złożonych dokumentów.</li>
  </ul>

  <h2>Po otrzymaniu decyzji</h2>
  <p>Przepisz wartości 32 czynności do <a href="/#kalkulator">kalkulatora punktów WZON</a>. Jeśli wynik jest niższy, niż wynika z rzeczywistej sytuacji, masz 14 dni od doręczenia na <a href="/odwolanie-od-decyzji-wzon">wniosek o ponowne rozpatrzenie sprawy</a>. Przy wyniku od 70 pkt sprawdź <a href="/punkty-i-kwoty-2026">kwotę świadczenia w 2026 r.</a> i złóż wniosek do ZUS przez PUE/eZUS, Emp@tia lub bankowość elektroniczną.</p>
''' + sources(['rozp', 'gov_krok', 'gov_faq', 'ustawa'])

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
  <p class="hero-lead mt-6">Kalkulator działa w Twojej przeglądarce. Wpisane dane – w tym informacje o zdrowiu i PESEL – nie są wysyłane do serwisu. Serwis sam nie używa plików cookies ani analityki; cookies może zapisać tylko reklama partnerska (Awin) i operator płatności (Stripe).</p>
  <h2>Administrator</h2>
  <p>Administratorem danych jest Mohammad Parsa Rezaei, ul. Politechniki 3B, pok. 717, 93-590 Łódź, e-mail: <a href="mailto:parsa.rezaei.2014@gmail.com">parsa.rezaei.2014@gmail.com</a>.</p>
  <h2>Dane w kalkulatorze i formularzach</h2>
  <p>Dane wpisywane do kalkulatora i generatora wniosku są przetwarzane wyłącznie lokalnie w Twojej przeglądarce i nie są przesyłane do administratora. Pliki PDF powstają na Twoim urządzeniu. Formularz jest przechowywany w pamięci bieżącej karty przeglądarki (sessionStorage) i usuwany po jej zamknięciu lub po kliknięciu „Usuń wszystkie dane". Na stałe (localStorage) – tylko po zaznaczeniu „Zapamiętaj na tym urządzeniu". PESEL nie jest zapisywany na stałe. Na czas płatności pełny formularz jest tymczasowo zapisywany w bieżącej karcie, aby po powrocie utworzyć PDF, i usuwany po jego pobraniu.</p>
  <h2>Pliki cookies i analityka</h2>
  <p>Serwis sam nie ustawia plików cookies i nie używa narzędzi analitycznych ani pikseli reklamowych. Wyjątki: (1) reklama partnerska pod wynikiem – po jej wyświetleniu serwery awin1.com zapisują plik cookies (obserwowany: AWSESS), a po kliknięciu Awin i reklamodawca mogą zapisać dalsze; (2) strona płatności Stripe, na którą przechodzisz po kliknięciu „Zamawiam”. Są to odrębni administratorzy, a Twoje dane z kalkulatora nie są im przekazywane. Cookies możesz usunąć w ustawieniach przeglądarki.</p>
  <h2>Płatności</h2>
  <p>Płatność za PDF wniosku obsługuje zewnętrzny operator płatności Stripe, który przetwarza dane płatnicze jako odrębny administrator. Administrator otrzymuje od operatora dane transakcji (np. adres e-mail, kwotę, identyfikator płatności) w celu wykonania umowy (art. 6 ust. 1 lit. b RODO) oraz realizacji obowiązków podatkowych i rachunkowych (art. 6 ust. 1 lit. c RODO). W pamięci przeglądarki zapisywany jest wyłącznie losowy identyfikator zamówienia i identyfikator płatności – bez danych osobowych.</p>
  <h2>Reklama</h2>
  <p>Pod wynikiem kalkulatora może być wyświetlana jedna reklama graficzna oznaczona słowem „Reklama" (program partnerski Awin). Obrazek reklamy jest pobierany z serwerów www.awin1.com i a1.awin1.com, który może rejestrować adres IP i – po kliknięciu reklamy – zapisać własne pliki cookies na potrzeby rozliczenia programu partnerskiego (Awin jest odrębnym administratorem danych). Dane wpisane do kalkulatora nie są przekazywane reklamodawcy ani Awin.</p>
  <h2>Hosting</h2>
  <p>Dostawca hostingu (Cloudflare) może rejestrować techniczne dane połączeń, np. adres IP i czas żądania, w celu zapewnienia bezpieczeństwa serwisu (art. 6 ust. 1 lit. f RODO).</p>
  <h2>Linki zewnętrzne</h2>
  <p>Po kliknięciu linku do strony urzędu lub partnera przechodzisz na stronę, której administrator przetwarza dane według własnych zasad. Kliknięcie nie przekazuje danych z kalkulatora.</p>
  <h2>Twoje prawa</h2>
  <p>Przysługuje Ci prawo dostępu do danych, ich sprostowania, usunięcia, ograniczenia przetwarzania, przenoszenia, sprzeciwu oraz skargi do Prezesa Urzędu Ochrony Danych Osobowych.</p>
'''

if __name__ == '__main__':
    for body, mn in [(G1, 600), (G2, 600), (G3, 600)]:
        assert mn <= words(body) <= 1300, words(body)
    page('/punkty-i-kwoty-2026', 'Świadczenie wspierające 2026 – punkty i kwoty od 70 pkt',
         'Ile punktów WZON trzeba mieć i ile wynosi świadczenie wspierające w 2026 r.? Tabela kwot 792–4353 zł, progi od 70 pkt, zasady liczenia i źródła prawne.',
         'Świadczenie wspierające 2026: ile punktów i jaka kwota', G1, 'Punkty i kwoty 2026', 'Article')
    page('/odwolanie-od-decyzji-wzon', 'Odwołanie od decyzji WZON – wniosek w 14 dni, krok po kroku',
         'Jak złożyć wniosek o ponowne rozpatrzenie sprawy od decyzji WZON o poziomie potrzeby wsparcia: termin 14 dni, co napisać, dowody, sąd i terminy ZUS.',
         'Odwołanie od decyzji WZON o poziomie potrzeby wsparcia', G2, 'Odwołanie od decyzji WZON', 'Article')
    page('/jak-przygotowac-sie-do-oceny-wzon', 'Jak przygotować się do oceny WZON – dokumenty i porady',
         'Jak przygotować się do oceny poziomu potrzeby wsparcia w WZON: jakie dokumenty zabrać, jak opisać 32 czynności, kto może być obecny i co zrobić po decyzji.',
         'Jak przygotować się do oceny WZON – dokumenty i opis potrzeb', G3, 'Jak przygotować się do oceny', 'Article')
    page('/kontakt', 'O serwisie i kontakt – Kalkulator Punktów WZON (punktywzon)',
         'Kto prowadzi punktywzon.pl, kontakt e-mail, reklama i współpraca dla kancelarii i organizacji. Serwis niezależny – to nie jest porada prawna ani medyczna.',
         'O serwisie i kontakt', KONTAKT, 'O serwisie i kontakt', 'AboutPage')
    page('/polityka-prywatnosci', 'Polityka prywatności i cookies – Kalkulator Punktów WZON',
         'Polityka prywatności punktywzon.pl: dane o zdrowiu zostają w przeglądarce, brak analityki, cookies tylko od reklamy Awin i płatności Stripe, prawa RODO.',
         'Polityka prywatności i informacja o cookies', PRIV, 'Polityka prywatności', 'WebPage')
    for g, b in [('G1', G1), ('G2', G2), ('G3', G3)]:
        print(g, words(b), 'słów')
