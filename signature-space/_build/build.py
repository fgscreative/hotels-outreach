#!/usr/bin/env python3
"""Signature Space, static pages. English index.html is the source: edit it by hand, put the German text of
each data-i key in de.json, then run this script. It writes
  index.html            only the FAQ part of the structured data, from the visible FAQ
  de/index.html         the same page with the German text in the HTML
  <guides>, de/<guides> the price and the comparison page (copy in pages.py)
  legal/, de/legal/     legal details and privacy notice (copy in legal.py)
  ../sitemap.xml        all six addresses with their language pairs"""
import re, json, html, pathlib, datetime
from pages import COST, COMP
from legal import LEGAL
B = pathlib.Path(__file__).resolve().parent; P = B.parent
U = 'https://concepts.felipesayao.studio/signature-space/'
STUDIO = 'https://felipesayao.studio/#studio'; ME = U + '#felipe'
TODAY = datetime.date.today().isoformat()
SITE = {"@type": "WebSite", "@id": "https://concepts.felipesayao.studio/#website", "name": "Signature Space by Felipe Sayao Studio", "url": "https://concepts.felipesayao.studio/", "publisher": {"@id": STUDIO}, "inLanguage": ["en", "de"]}
strip = lambda t: html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<br\s*/?>', ' ', t))).strip()
dump = lambda g: json.dumps(g, ensure_ascii=False, separators=(',', ':'))
qa = lambda pairs: [{"@type": "Question", "name": strip(q), "acceptedAnswer": {"@type": "Answer", "text": strip(x)}} for q, x in pairs]

# flags of the language button: it shows the language it leads to
FLAG = {'DE': '<svg viewBox="0 0 45 30" aria-hidden="true"><path d="M0 0h45v10H0z"/><path fill="#d00" d="M0 10h45v10H0z"/><path fill="#ffce00" d="M0 20h45v10H0z"/></svg>',
  'EN': '<svg viewBox="7.5 0 45 30" aria-hidden="true"><clipPath id="uk"><path d="M30 15h30v15zv15H0zH0V0zV0h30z"/></clipPath><path fill="#012169" d="M0 0h60v30H0z"/><path stroke="#fff" stroke-width="6" d="m0 0 60 30m0-30L0 30"/><path stroke="#c8102e" stroke-width="4" clip-path="url(#uk)" d="m0 0 60 30m0-30L0 30"/><path stroke="#fff" stroke-width="10" d="M30 0v30M0 15h60"/><path stroke="#c8102e" stroke-width="6" d="M30 0v30M0 15h60"/></svg>'}

def swap(s, a, b, n=1):
    assert s.count(a) == n, f'{s.count(a)}x, expected {n}: {a[:80]}'
    return s.replace(a, b)

def faq_ld(s):
    pairs = re.findall(r'<summary data-i="q\d+">(.*?)</summary><p data-i="a\d+">(.*?)</p>', s)
    i = s.index('<script type="application/ld+json">') + 35; j = s.index('</script>', i)
    g = json.loads(s[i:j]); f = next(x for x in g['@graph'] if x['@type'] == 'FAQPage'); f['mainEntity'] = qa(pairs)
    w = next(x for x in g['@graph'] if x['@type'] == 'WebPage'); w['dateModified'] = TODAY; w['isPartOf'] = SITE
    return s[:i] + dump(g) + s[j:]

# ---------- English page
en = faq_ld((P / 'index.html').read_text()); (P / 'index.html').write_text(en)

# ---------- German page
de = json.loads((B / 'de.json').read_text()); s = en; used = set()
def inner(m):
    k = m.group(3); used.add(k)
    if k not in de: raise SystemExit('no German text for ' + k)
    return m.group(1) + de[k] + '</' + m.group(2) + '>'
# an element with data-i holds text and inline tags only, never another element of its own kind (except span)
s = re.sub(r'(<([a-z0-9]+)\b[^>]*\bdata-i="([^"]+)"[^>]*>)(?:.*?)</\2>', inner, s)
s = re.sub(r'placeholder="[^"]*" data-ip="([^"]+)"', lambda m: f'placeholder="{de[m[1]]}" data-ip="{m[1]}"', s)
s = re.sub(r'alt="[^"]*" data-ia="([^"]+)"', lambda m: f'alt="{de[m[1]]}" data-ia="{m[1]}"', s)
T = 'Virtueller Rundgang fürs Hotel aus Ihren Fotos · Signature Space'
D = 'Ein virtueller Rundgang für Ihre Hotel-Website aus Ihren eigenen Fotos: Scroll-Film oder 3D, geliefert als fertiger Abschnitt mit Design, Text und Buchungsknopf.'
OT = 'Signature Space: Ihre Hotelzimmer als Scroll-Film'
OD = 'Ein geführter Scroll-Film durch Ihr Hotel, gebaut aus Ihren eigenen Fotos und geliefert als fertiger Abschnitt im Look Ihrer Website.'
s = swap(s, '<html lang="en">', '<html lang="de">')
s = re.sub(r'<title>.*?</title>', f'<title>{T}</title>', s, count=1)
s = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m[1] + D, s, count=1)
s = re.sub(r'(<meta (?:property="og:title"|name="twitter:title") content=")[^"]*', lambda m: m[1] + OT, s)
s = re.sub(r'(<meta (?:property="og:description"|name="twitter:description") content=")[^"]*', lambda m: m[1] + OD, s)
s = swap(s, f'<link rel="canonical" href="{U}">', f'<link rel="canonical" href="{U}de/">')
s = swap(s, f'<meta property="og:url" content="{U}">', f'<meta property="og:url" content="{U}de/">')
s = swap(s, f'<meta property="og:image" content="{U}og-en.jpg">', f'<meta property="og:image" content="{U}og-de.jpg">')
s = swap(s, f'<meta name="twitter:image" content="{U}og-en.jpg">', f'<meta name="twitter:image" content="{U}og-de.jpg">')
s = re.sub(r'(og:image:alt" content=")[^"]*', lambda m: m[1] + 'Eine Suite mit Steinkamin und Glaswand zu verschneiten Gipfeln, mit der Zeile: Ihre Zimmer als Film, durch den Ihre Gäste scrollen.', s)
s = swap(s, '<meta property="og:locale" content="en_GB"><meta property="og:locale:alternate" content="de_DE">', '<meta property="og:locale" content="de_DE"><meta property="og:locale:alternate" content="en_GB">')
s = re.sub(r'<script>/\* links from before.*?</script>\n', '', s, count=1)
s = swap(s, '<a class="lang" id="lang" href="de/" hreflang="de" lang="de" aria-label="Deutsch">' + FLAG['DE'] + 'DE</a>', '<a class="lang" id="lang" href="../" hreflang="en" lang="en" aria-label="English">' + FLAG['EN'] + 'EN</a>')
for a, b in [('Scroll film: Firn', 'Scroll-Film: Firn'), ('Open the full Firn site in a new tab', 'Die ganze Firn-Seite in neuem Tab öffnen'),
  ('Firn, a chalet hotel at blue hour under two snowy summits', 'Firn, ein Chalet-Hotel zur blauen Stunde unter zwei verschneiten Gipfeln'), ('Chapters', 'Kapitel'),
  ('The seven stops of the walk', 'Die sieben Stationen des Rundgangs'), ('Open the 3D walk-through', 'Den 3D-Rundgang öffnen'), ('Previous month', 'Vorheriger Monat'),
  ('Next month', 'Nächster Monat'), ('Firn Suite 3D walk-through', '3D-Rundgang durch die Firn Suite'), ('Close the 3D view', '3D-Ansicht schließen')]:
    s = swap(s, f'aria-label="{a}"', f'aria-label="{b}"')
s = swap(s, "fr.title='Firn Suite 3D walk-through'", "fr.title='3D-Rundgang durch die Firn Suite'")
# first state of the card on the film and of the sticky bar (the script writes the same text)
s = swap(s, 'id="hk">01 · Arrive<', 'id="hk">01 · Ankommen<'); s = swap(s, 'id="hh">The road ends in the snow.<', 'id="hh">Die Straße endet im Schnee.<')
s = swap(s, 'rel="noopener">Check dates</a>', 'rel="noopener">Termine prüfen</a>')
s = swap(s, '<b>One chapter of your house as a film, free</b><small>From your own photos. I reply within two working days.</small>', '<b>Ihr Haus als Film: ein Kapitel gratis</b><small>Aus Ihren Fotos. Antwort in zwei Werktagen.</small>')
s = swap(s, '<a class="btn" href="#form">Get my free preview</a>', '<a class="btn" href="#form">Vorschau anfragen</a>')
# structured data
i = s.index('<script type="application/ld+json">') + 35; j = s.index('</script>', i); g = json.loads(s[i:j]); W, S, _, _, F = g['@graph']
W.update({'@id': U + 'de/#page', 'url': U + 'de/', 'name': T, 'inLanguage': 'de', 'description': D, 'primaryImageOfPage': U + 'og-de.jpg'}); W['about']['@id'] = U + 'de/#service'
S.update({'@id': U + 'de/#service', 'image': U + 'og-de.jpg', 'serviceType': ['Virtueller Rundgang für Hotels', 'Hotel-Webdesign'], 'alternateName': 'Scroll-Film für Hotel-Websites', 'areaServed': 'Europa',
  'description': 'Ein geführter virtueller Rundgang durch ein Hotel als Scroll-Film, gebaut aus vorhandenen Fotos und Filmen. Geliefert als fertiger Abschnitt in der Website des Hotels: Creative Direction, Design im Look des Hotels, Texte, Entwicklung und ein Buchungsknopf in jedem Kapitel. Lässt sich in jedes Website-System und jedes CMS einbauen. Auf Wunsch mit einem begehbaren 3D-Raum.'})
S['audience']['name'] = 'Hotels und Ferienhäuser'
S['offers'][0]['description'] = 'Ein fertiger Website-Abschnitt im Look des Hotels, mit einem Scroll-Film aus bis zu 4 Kapiteln und einem Buchungsknopf pro Kapitel. Creative Direction, Design, Texte und Entwicklung enthalten. Dazu Care ab 149 € pro Monat.'
S['offers'][1]['description'] = 'Alles aus Film, der fertige Abschnitt inklusive, plus ein begehbarer 3D-Raum mit bis zu 8 Detailpunkten. Dazu Care Plus ab 299 € pro Monat.'
for o in S['offers']: o['url'] = U + 'de/#options'
F['@id'] = U + 'de/#faq'; s = s[:i] + dump(g) + s[j:]
s = faq_ld(s)
# one folder deeper
s = s.replace('../firn/', '../../firn/')
s = swap(s, '"section-780.webp"', '"../section-de-780.webp"'); s = swap(s, '"section-1440.webp"', '"../section-de-1440.webp"')
for f in ('favicon.svg', 'apple-touch-icon.png', 'felipe-bar.webp'): s = swap(s, f'"{f}"', f'"../{f}"')
for p in (COST, COMP): s = s.replace(f'"{p["en"]["slug"]}"', f'"{p["de"]["slug"]}"')
(P / 'de').mkdir(exist_ok=True); (P / 'de/index.html').write_text(s)
extra = set(de) - used - {'fWebP', 'timgAlt', 'dvAlt'}
if extra: print('German keys not on the page:', ' '.join(sorted(extra)))

# ---------- guide pages: styles come from the landing page, so they stay one family
css = en[en.index('<style>') + 7:en.index('</style>')]
def take(a, b): i = css.index(a); return css[i:css.index(b, i)]
CSS = take('@font-face', '/* glass:') + take('/* nav */', '/* hero */') + take('/* faq */', '/* preview request */') + take('footer{', 'footer a:hover') + '''footer a:hover{color:var(--snow)}
section{scroll-margin-top:60px}
.top{background:var(--ink2);color:var(--snow);position:relative;overflow:hidden;padding:138px 0 78px}
.top:before{content:"";position:absolute;inset:0;background:url(@firn/i/poster.webp) center/cover;opacity:.3;filter:saturate(.8)}
.top:after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(15,24,29,.6),rgba(15,24,29,.35) 40%,#0f181d 98%)}
.top .wrap{position:relative;z-index:1}
.top h1{font-size:clamp(40px,5.2vw,76px);margin:16px 0 24px;max-width:16ch}
.top .sub{font-size:clamp(18px,1.45vw,21px);max-width:700px;color:rgba(233,237,240,.88);font-weight:300}
.top .stamp{margin-top:20px;font-size:14px;color:rgba(233,237,240,.72)}
.top .ctas{display:flex;flex-wrap:wrap;gap:12px;margin-top:30px}
.top .cap a{text-decoration:none}
section.s{padding:96px 0 0}section.s:last-of-type{padding-bottom:96px}
.eyebrow{color:var(--slate);margin-bottom:18px}
section.s h2{max-width:20ch}
.lead{font-size:20px;font-weight:300;color:var(--mute);max-width:660px;margin-top:20px}
.note{font-size:14px;color:var(--mute);margin-top:20px;max-width:760px}
.txt{margin-top:26px;max-width:700px;display:grid;gap:16px;font-size:18px;font-weight:350}
.tb{width:100%;border-collapse:collapse;margin-top:44px;background:#fff;border-radius:var(--r);overflow:hidden;box-shadow:0 0 0 1px var(--line);font-size:16px;line-height:1.45}
.tb th,.tb td{text-align:left;vertical-align:top;padding:20px 22px;font-weight:350}
.tb thead th{font-size:12px;letter-spacing:.14em;text-transform:uppercase;font-weight:500;color:var(--slate);padding-bottom:14px}
.tb tbody tr{border-top:1px solid var(--line)}
.tb tbody th{min-width:180px}
.tb b{display:block;font-weight:500;font-size:18px}
.tb small{display:block;font-size:14px;color:var(--mute);margin-top:2px}
.tb .p{white-space:nowrap;font-weight:500;font-variant-numeric:tabular-nums}
.tb.cmp .p{white-space:normal}
.tb .own{background:rgba(227,154,78,.09)}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:36px 40px;margin-top:48px}
.grid>div{border-top:1px solid var(--ink);padding-top:20px}
.grid h3{font-size:22px;margin-bottom:8px}
.grid p,.ask dd{color:var(--mute);font-weight:300}
.ask{margin:44px 0 0;border-top:1px solid var(--line)}
.ask>div{display:grid;grid-template-columns:1fr 1.3fr;gap:10px 48px;padding:22px 0;border-bottom:1px solid var(--line)}
.ask dt{font-size:20px}.ask dd{margin:0}
.more{display:inline-block;margin-top:34px;font-weight:500}
.end{background:var(--ink2) url(@firn/i/valley-1200.webp) center/cover;color:var(--snow);position:relative}
.end:before{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(15,24,29,.86),rgba(15,24,29,.94))}
.end .wrap{position:relative;padding:96px 0;display:grid;grid-template-columns:1.3fr 1fr;gap:48px;align-items:end}
.end p.l{font-size:20px;font-weight:300;color:rgba(233,237,240,.8);max-width:560px;margin:20px 0 30px}
.me{display:flex;gap:16px;align-items:center}
.me img{border-radius:50%}.me b{display:block;font-weight:500}.me small{color:rgba(233,237,240,.75);font-size:14px}
@media(max-width:900px){.grid{grid-template-columns:1fr 1fr}.end .wrap{grid-template-columns:1fr}}
@media(max-width:820px){
 .tb,.tb tbody,.tb tr,.tb td,.tb tbody th{display:block}.tb thead{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}
 .tb{background:none;box-shadow:none;border-radius:0;overflow:visible}
 .tb tbody tr{background:#fff;border:0;border-radius:var(--r);box-shadow:0 0 0 1px var(--line);padding:22px 22px 10px;margin-bottom:14px}
 .tb .own{background:#fdf3e8}
 .tb td,.tb tbody th{padding:0 0 12px}.tb td:before{content:attr(data-l);display:block;font-size:12px;letter-spacing:.12em;text-transform:uppercase;font-weight:500;color:var(--slate);margin-bottom:2px}
}
@media(max-width:600px){.top{padding:112px 0 56px}section.s{padding-top:72px}section.s:last-of-type{padding-bottom:72px}.grid{grid-template-columns:1fr;gap:28px}.ask>div{grid-template-columns:1fr}.end .wrap{padding:72px 0}}
'''
X = {'en': dict(nav=['See it', 'Options', 'How it works', 'Free preview'], faq='Questions about', priv='Privacy', cta='Request a free preview scene', see='Scroll the film',
      eh='See your own house as a <em class="s">film</em>.', ep='Send me your website. I build one chapter from your public photos and send you a private link. No cost, no obligation.', eb='Get my free preview', call='Book a call ↗', other='DE', oname='Deutsch', home='Signature Space'),
     'de': dict(nav=['Ansehen', 'Optionen', 'Ablauf', 'Gratis-Vorschau'], priv='Datenschutz', cta='Kostenlose Vorschau-Szene anfragen', see='Den Film ansehen',
      eh='Sehen Sie Ihr eigenes Haus als <em class="s">Film</em>.', ep='Schicken Sie mir Ihre Website. Ich baue ein Kapitel aus Ihren öffentlichen Fotos und sende Ihnen einen privaten Link. Kostenlos und unverbindlich.', eb='Vorschau anfragen', call='Termin buchen ↗', other='EN', oname='English', home='Signature Space')}
PH = en[en.index('<script>\n/* ---------- analytics'):en.index('</body>')]
PH = PH.replace("['top','film','inside','options','how','reviews','trustS','faq','preview'].forEach(id=>{const el=document.getElementById(id);if(el)io.observe(el)})", "document.querySelectorAll('section[id]').forEach(el=>io.observe(el))")

# ---------- sticky bar for the other pages: the landing page's own bar, with links back to its form and the section names of these pages
BAR = en[en.index('<div class="sbar"'):en.index('<footer>')].strip()
STAR = '<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>' + re.search(r'<path id="st"[^>]*/>', en)[0] + '</defs></svg>'
i = en.index("(function(){const sb=document.getElementById('sbar')"); BJS = en[i:en.index('\n', en.index('.observe(prev)})();', i))]
BJS = re.sub(r"kind=\{[^}]*\}", "kind={prices:'options',included:'section',market:'film',why:'film',compare:'options',choose:'options',ask:'faq',faq:'faq',legal:'film',privacy:'film'}", BJS)
BJS = swap(BJS, "document.getElementById('preview')", "document.getElementById('end')")
BDE = {'<b>One chapter of your house as a film, free</b><small>From your own photos. I reply within two working days.</small>': '<b>Ihr Haus als Film: ein Kapitel gratis</b><small>Aus Ihren Fotos. Antwort in zwei Werktagen.</small>', 'Get my free preview</a>': 'Vorschau anfragen</a>', '54 reviews': de['sbR']}
def bar(root, home, lang, hide=True):
    b, j = BAR, BJS.replace("'#form'", f"'{home}#form'")
    b = swap(swap(b, 'href="#form"', f'href="{home}#form"'), '"felipe-bar.webp"', f'"{root}felipe-bar.webp"')
    if lang == 'de':
        for x, y in BDE.items(): b = swap(b, x, y)
    if not hide: j = swap(j, 'atForm=e[0].isIntersecting', 'atForm=false')
    return STAR + '\n' + b + '\n<script>' + j + '</script>\n'

def table(t):
    own = lambda r: ' class="own"' if 'Signature Space' in r[0] or t['cls'] == 'num' and 'Film</b>' in r[0] else ''
    pc = {'num': (1, 2, 3, 4), 'src': (1,), 'cmp': (len(t['head']) - 1,)}[t['cls']]
    h = f'<table class="tb {t["cls"]}"><thead><tr>' + ''.join(f'<th scope="col">{x}</th>' for x in t['head']) + '</tr></thead><tbody>\n'
    for r in t['rows']:
        h += f'<tr{own(r) if t["cls"] != "num" else ""}><th scope="row">{r[0]}</th>' + ''.join(f'<td data-l="{t["head"][i]}"{" class=p" if i in pc else ""}>{c}</td>' for i, c in enumerate(r) if i) + '</tr>\n'
    return h + '</tbody></table>'

def guide(kind, lang):
    d = {'cost': COST, 'comparison': COMP}[kind]; p, o = d[lang], d['de' if lang == 'en' else 'en']; x = X[lang]
    root = '../' if lang == 'en' else '../../'; firn = root + '../firn'; home = '../'
    url = U + ('de/' if lang == 'de' else '') + p['slug']; eu, du = U + d['en']['slug'], U + 'de/' + d['de']['slug']
    sib = {'cost': COST, 'comparison': COMP}[p['more'][0]][lang]['slug']; costl = '../' + COST[lang]['slug']
    other = '../de/' + o['slug'] if lang == 'en' else '../../' + o['slug']
    body = ''
    for q in p['secs']:
        body += f'<section class="s" id="{q["id"]}">\n <div class="wrap">\n  <p class="cap eyebrow">{q["k"]}</p>\n  <h2>{q["h"]}</h2>\n'
        if 'lead' in q: body += f'  <p class="lead">{q["lead"]}</p>\n'
        if 'table' in q: body += table(q['table']) + '\n'
        if 'grid' in q: body += '  <div class="grid">\n' + ''.join(f'   <div><h3>{a}</h3><p>{b}</p></div>\n' for a, b in q['grid']) + '  </div>\n'
        if 'steps' in q: body += '  <dl class="ask">\n' + ''.join(f'   <div><dt>{a}</dt><dd>{b}</dd></div>\n' for a, b in q['steps']) + '  </dl>\n'
        if 'text' in q: body += '  <div class="txt">' + ''.join(f'<p>{t}</p>' for t in q['text']) + '</div>\n'
        if 'note' in q: body += f'  <p class="note">{q["note"].replace("@cost", costl)}</p>\n'
        body += ' </div>\n</section>\n'
    body += f'<section class="s" id="faq">\n <div class="wrap">\n  <p class="cap eyebrow">FAQ</p>\n  <h2>{p["faqH"]}</h2>\n  <div class="faq">\n' + ''.join(f'   <details><summary>{q}</summary><p>{t}</p></details>\n' for q, t in p['faq']) + f'  </div>\n  <a class="more" href="../{sib}">{p["more"][1]} →</a>\n </div>\n</section>\n'
    src = (P / ('de/index.html' if lang == 'de' else 'index.html')).read_text(); i = src.index('<script type="application/ld+json">') + 35
    node = {n['@type']: n for n in json.loads(src[i:src.index('</script>', i)])['@graph']}  # service, person and studio: the same facts as on the landing page
    ld = {"@context": "https://schema.org", "@graph": [
      {"@type": "WebPage", "@id": url + '#page', "url": url, "name": p['title'], "headline": strip(p['h1']), "inLanguage": lang, "description": p['desc'], "dateModified": TODAY, "isPartOf": SITE,
       "author": {"@id": ME}, "publisher": {"@id": STUDIO}, "about": {"@id": U + ('de/' if lang == 'de' else '') + '#service'}, "breadcrumb": {"@id": url + '#crumbs'}, "primaryImageOfPage": U + f'og-{lang}.jpg'},
      {"@type": "BreadcrumbList", "@id": url + '#crumbs', "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Signature Space", "item": U + ('de/' if lang == 'de' else '')}, {"@type": "ListItem", "position": 2, "name": p['crumb'], "item": url}]},
      node['Service'], node['Person'], node['ProfessionalService'],
      {"@type": "FAQPage", "@id": url + '#faq', "mainEntity": qa(p['faq'])}]}
    e = html.escape; n = x['nav']
    out = f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{p['title']}</title>
<meta name="description" content="{e(p['desc'])}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="{eu}">
<link rel="alternate" hreflang="de" href="{du}">
<link rel="alternate" hreflang="x-default" href="{eu}">
<meta name="author" content="Felipe Sayao">
<meta name="theme-color" content="#0f181d">
<link rel="icon" href="{root}favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{root}apple-touch-icon.png">
<meta property="og:type" content="article"><meta property="og:site_name" content="Felipe Sayao Studio">
<meta property="og:title" content="{e(strip(p['h1']))}"><meta property="og:description" content="{e(p['desc'])}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{U}og-{lang}.jpg">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:locale" content="{'en_GB' if lang == 'en' else 'de_DE'}"><meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="{firn}/fonts/jost-latin.woff2" as="font" type="font/woff2" crossorigin>
<script type="application/ld+json">{dump(ld)}</script>
<style>
{CSS.replace('../firn', firn).replace('@firn', firn)}</style>
</head>
<body>

<header class="nav" id="nav">
 <a class="brand" href="{home}"><b>Felipe Sayao Studio</b><span>Signature Space</span></a>
 <nav>
  <a class="l" href="{home}#film">{n[0]}</a>
  <a class="l" href="{home}#options">{n[1]}</a>
  <a class="l" href="{home}#how">{n[2]}</a>
  <a class="lang" id="lang" href="{other}" hreflang="{'de' if lang == 'en' else 'en'}" lang="{'de' if lang == 'en' else 'en'}" aria-label="{x['oname']}">{FLAG[x['other']]}{x['other']}</a>
  <a class="btn" href="{home}#preview">{n[3]}</a>
 </nav>
</header>

<main>
<section class="top" id="top">
 <div class="wrap">
  <p class="cap">{p['k']}</p>
  <h1>{p['h1']}</h1>
  <p class="sub">{p['sub']}</p>
  <div class="ctas"><a class="btn" href="{home}#preview">{x['cta']}</a><a class="btn ghost" href="{home}#film">{x['see']}</a></div>
  <p class="stamp">{p['stamp']}</p>
 </div>
</section>
{body}</main>
<section class="end" id="end">
 <div class="wrap">
  <div><h2>{x['eh']}</h2><p class="l">{x['ep']}</p><a class="btn" href="{home}#preview">{x['eb']}</a></div>
  <div class="me"><img src="{firn}/i/felipe.webp" width="64" height="64" alt="Felipe Sayao" loading="lazy"><div><b>Felipe Sayao</b><small>Creative Alchemist &amp; Director</small><br><a href="https://calendar.app.google/KugJdBdkAysxdA6m8" target="_blank" rel="noopener">{x['call']}</a></div></div>
 </div>
</section>
<footer>
 <div class="wrap">
  <span>© 2026 Felipe Sayao Studio · Kleve, Germany</span>
  <nav><a href="{home}">Signature Space</a><a href="https://felipesayao.studio/" target="_blank" rel="noopener">felipesayao.studio</a><a href="../legal/">Impressum</a><a href="../legal/#privacy">{x['priv']}</a><a href="mailto:hello@felipesayao.studio">hello@felipesayao.studio</a></nav>
 </div>
</footer>
<script>(()=>{{const n=document.getElementById('nav'),t=document.getElementById('top'),f=()=>n.classList.toggle('solid',scrollY>t.offsetHeight-70);addEventListener('scroll',f,{{passive:true}});f()}})()</script>
{bar(root, home, lang)}{PH}</body>
</html>
'''
    f = P / ('de' if lang == 'de' else '') / p['slug'] / 'index.html'; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(out)
    return eu, du

pairs = [(U, U + 'de/'), guide('cost', 'en'), guide('comparison', 'en')]; guide('cost', 'de'); guide('comparison', 'de')

# ---------- legal page, English and German: kept out of search and the sitemap
def cut(s, a, b, new): i = s.index(a); return s[:i] + new + s[s.index(b, i):]
def legal(lang):
    src = P / COST['en']['slug'] if lang == 'en' else P / 'de' / COST['de']['slug']; g = (src / 'index.html').read_text(); L = LEGAL[lang]
    pre = U if lang == 'en' else U + 'de/'; root = '../' if lang == 'en' else '../../'
    g = re.sub(r'(<meta name="robots" content=")[^"]*', r'\1noindex, follow', g, count=1)
    g = re.sub(r'<title>.*?</title>', f"<title>{L['title']}</title>", g, count=1); g = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m[1] + L['desc'], g, count=1)
    g = re.sub(r'<link rel="alternate"[^>]*>\n', '', g); g = g.replace(pre + COST[lang]['slug'], pre + 'legal/'); g = cut(g, '<meta property="og:type"', '<link rel="preload"', '')
    g = cut(g, '<script type="application/ld+json">', '<style>', '')
    g = swap(g, '</style>', '.lg{padding:64px 0 90px}.lg h2{font-size:clamp(30px,3.4vw,44px);margin:0 0 22px;max-width:none}.lg h2:not(:first-child){margin-top:64px;scroll-margin-top:90px}.lg h3{margin:34px 0 8px}.lg p{max-width:760px;margin-bottom:12px}.lg address{font-style:normal;margin-bottom:14px}.top.lt{padding:128px 0 44px}.top.lt h1{margin-bottom:12px}footer{padding-bottom:130px}</style>')
    g = cut(g, '<section class="top"', '</main>', f'<section class="top lt" id="top">\n <div class="wrap">\n  <p class="cap">{L["k"]}</p>\n  <h1>{L["h1"]}</h1>\n  <p class="stamp">{L["stamp"]}</p>\n </div>\n</section>\n<section class="lg" id="legal">\n <div class="wrap">\n{L["body"]}\n </div>\n</section>\n')
    g = cut(g, '<section class="end"', '<footer>', ''); g = swap(g, '<footer>', '<footer id="end">')
    g = re.sub(r'(<a class="lang" id="lang" href=")[^"]*', lambda m: m[1] + ('../de/legal/' if lang == 'en' else '../../legal/'), g, count=1)
    g = cut(g, STAR, '<script>\n/* ---------- analytics', bar(root, '../', lang, hide=False))
    d = P / ('legal' if lang == 'en' else 'de/legal'); d.mkdir(exist_ok=True); (d / 'index.html').write_text(g)
legal('en'); legal('de')

# ---------- sitemap
x = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
for a, b in pairs:
    for l in (a, b):
        x += f' <url>\n  <loc>{l}</loc>\n  <lastmod>{TODAY}</lastmod>\n' + ''.join(f'  <xhtml:link rel="alternate" hreflang="{h}" href="{v}"/>\n' for h, v in (('en', a), ('de', b), ('x-default', a))) + ' </url>\n'
(P.parent / 'sitemap.xml').write_text(x + '</urlset>\n')
print('built', TODAY)
