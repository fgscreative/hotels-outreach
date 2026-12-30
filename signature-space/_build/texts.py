#!/usr/bin/env python3
"""Every text of the Signature Space pages, English and German, as one list. For the text editor and for pushing its edits.
  python3 texts.py json              prints all texts with id, page, section and both languages
  python3 texts.py apply edits.json  writes edited texts into index.html, de.json, ui.json, pages.json and legal.json; then run build.py
An edit is {"id", "en" and/or "de", "was": {"en", "de"}}. "was" is the text the edit started from: if the source has moved on, the edit is refused.
Marks in the texts: *italic accent*  **bold**  ~small line~  [[link]] (the address stays)  new line = line break."""
import re, json, html, sys, pathlib
B = pathlib.Path(__file__).resolve().parent; INDEX = B.parent / 'index.html'
LIT = r"'(?:[^'\\]|\\.)*'|\"(?:[^\"\\]|\\.)*\""
unq = lambda t: re.sub(r'\\(.)', r'\1', t[1:-1])
def quo(v, q): return q + v.replace('\\', '\\\\').replace(q, '\\' + q).replace('</', '<\\/') + q

# ---------- strings inside the scripts of index.html
def spans(s, name, lang, key=''):
    a, m, z = {'HC': ('const HC={en:[', '\nde:[', ']]};'), 'MSG': ('const MSG={en:[', '\nde:[', ']};'), 'B': (' B={en:{', '\n de:{', ']}},')}[name]
    i = s.index(a); assert s.count(a) == 1; j = s.index(m, i); k = s.index(z, j)
    i, j = (i + len(a), j) if lang == 'en' else (j + len(m), k)
    if key: i = s.index(key, i, j) + len(key); j = s.index(']', i)
    return [(i + x.start(), i + x.end()) for x in re.finditer(LIT, s[i:j])]
def region(s, name, lang, key=''): return [unq(s[a:b]) for a, b in spans(s, name, lang, key)]
EXPR = r"((?:'(?:[^'\\]|\\.)*'|esc\(\w\)|\+|\bfirst\b)+)"
VARS = {'first': '{name}', 'esc(h)': '{hotel}', 'esc(m)': '{email}'}
def tern(s, pre, lang):  # pre?'German':'English'
    m = re.search(re.escape(pre) + EXPR + ':' + EXPR, s); assert m and s.count(pre) == 1, pre
    return m.span(1 if lang == 'de' else 2)
def expr_get(t): return ''.join(unq(x) if x[0] == "'" else VARS[x] for x in re.findall(r"'(?:[^'\\]|\\.)*'|esc\(\w\)|first", t))
def expr_set(v):
    back = {b: a for a, b in VARS.items()}
    return '+'.join(back.get(x) or quo(x, "'") for x in re.split(r'(\{(?:name|hotel|email)\})', v) if x)

# ---------- marks <-> HTML
def marks(h):
    t = h.replace('</b><small>', '</b>\n<small>')
    t = re.sub(r'<br\s*/?>', '\n', t); t = re.sub(r'<em class="s">|</em>', '*', t); t = re.sub(r'</?b>', '**', t); t = re.sub(r'</?small>', '~', t)
    t = re.sub(r'<a [^>]*>', '[[', t).replace('</a>', ']]'); assert not re.search(r'</?[a-z]', t), t
    return html.unescape(t)
def unmark(t, old):
    links = re.findall(r'<a [^>]*>', old); t = html.escape(t, False)
    if t.count('[[') != len(links) or t.count(']]') != len(links): raise ValueError(f'needs {len(links)} link(s) in [[ ]]')
    if t.count('**') % 2 or t.replace('**', '').count('*') % 2 or t.count('~') % 2: raise ValueError('a * or ~ is missing its partner')
    t = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', t, flags=re.S); t = re.sub(r'\*(.+?)\*', r'<em class="s">\1</em>', t, flags=re.S); t = re.sub(r'~(.+?)~', r'<small>\1</small>', t, flags=re.S)
    it = iter(links); t = re.sub(r'\[\[', lambda m: next(it), t).replace(']]', '</a>')
    return t.replace('</b>\n<small>', '</b><small>').replace('\n', '<br>')

# ---------- sources
class Src:
    def __init__(self):
        self.html = INDEX.read_text(); self.j = {n: json.loads((B / f'{n}.json').read_text()) for n in ('de', 'ui', 'pages', 'legal')}
    def save(self):
        INDEX.write_text(self.html)
        for n, o in self.j.items(): (B / f'{n}.json').write_text(json.dumps(o, ensure_ascii=False, indent=1) + '\n')

def rx(p, count=1):  # texts in index.html between group 1 and what follows
    def g(s): m = re.findall(p, s.html, re.S); assert len(m) >= 1, p; return m[0][1]
    def w(s, v): s.html, n = re.subn(p, lambda m: m[1] + v, s.html, flags=re.S); assert n >= 1
    return g, w
def dk(k): return (lambda s: s.j['de'][k]), (lambda s, v: s.j['de'].__setitem__(k, v))
def path(n, *p):
    def at(s):
        o = s.j[n]
        for k in p[:-1]: o = o[k]
        return o
    return (lambda s: at(s)[p[-1]]), (lambda s, v: at(s).__setitem__(p[-1], v))
def js(f, get=unq, put=None):
    def g(s): a, b = f(s.html); return get(s.html[a:b])
    def w(s, v): a, b = f(s.html); s.html = s.html[:a] + (put(v) if put else quo(v, s.html[a])) + s.html[b:]
    return g, w
def ld(f):  # structured data of the English page
    def cut(s): i = s.index('<script type="application/ld+json">') + 35; return i, s.index('</script>', i)
    svc = lambda g: next(x for x in g['@graph'] if x['@type'] == 'Service')
    def g(s): i, j = cut(s.html); return f(svc(json.loads(s.html[i:j])))['description']
    def w(s, v):
        i, j = cut(s.html); o = json.loads(s.html[i:j]); f(svc(o))['description'] = v
        s.html = s.html[:i] + json.dumps(o, ensure_ascii=False, separators=(',', ':')) + s.html[j:]
    return g, w
def esc_pair(p, q=True): g, w = p; return (lambda s: html.unescape(g(s))), (lambda s, v: w(s, html.escape(v, q)))

LIVE = 'https://concepts.felipesayao.studio/signature-space/'
TAG = {'h1': 'Headline', 'h2': 'Headline', 'h3': 'Small headline', 'h4': 'Small headline', 'p': 'Text', 'li': 'List line', 'summary': 'Question', 'small': 'Small print', 'blockquote': 'Review', 'figcaption': 'Caption', 'button': 'Button', 'a': 'Button or link', 'b': 'Price or title', 'strong': 'Strong line', 'span': 'Label', 'div': 'Label'}
def slots(s):
    out = []
    def add(id, page, sec, label, en, de, kind='html', anchor='', note=''): out.append(dict(id=id, page=page, sec=sec, label=label, rw={'en': en, 'de': de}, kind=kind, anchor=anchor, note=note))
    H = s.html; META = r'(<meta (?:property|name)="{}" content=")([^"]*)'
    # search result and share texts
    S = 'Google result and link preview'
    add('lp_title', 'lp', S, 'Page title in Google', esc_pair(rx(r'(<title>)(.*?)(?=</title>)'), False), dk('mT'), 'plain', note='Google shows about 60 characters.')
    add('lp_desc', 'lp', S, 'Description in Google', esc_pair(rx(META.format('description'))), dk('mD'), 'plain', note='Google shows about 155 characters.')
    add('lp_ogt', 'lp', S, 'Title when the link is shared', esc_pair(rx(META.format('(?:og|twitter):title'))), dk('mOT'), 'plain')
    add('lp_ogd', 'lp', S, 'Text when the link is shared', esc_pair(rx(META.format('(?:og|twitter):description'))), dk('mOD'), 'plain')
    add('lp_oga', 'lp', S, 'Description of the share image', esc_pair(rx(META.format('og:image:alt'))), dk('mAlt'), 'plain')
    add('lp_ldS', 'lp', S, 'Offer, as search engines read it', ld(lambda x: x), dk('ldS'), 'plain')
    add('lp_ldF', 'lp', S, 'Film, as search engines read it', ld(lambda x: x['offers'][0]), dk('ldF'), 'plain')
    add('lp_ldE', 'lp', S, 'Explore, as search engines read it', ld(lambda x: x['offers'][1]), dk('ldE'), 'plain')
    # landing page, in page order
    names = {'top': 'First screen', 'film': 'The film', 'inside': 'Step inside in 3D', 'deliver': 'What you get', 'options': 'Two options', 'how': 'How it works', 'reviews': 'Client reviews', 'trustS': 'My promise', 'faq': 'Questions', 'preview': 'Free preview and form'}
    sec, anc, seen, qn = 'Menu', '', set(), 0
    for m in re.finditer(r'<section\b([^>]*)>|<footer>|<([a-z0-9]+)\b([^>]*)\bdata-i="([^"]+)"[^>]*>(.*?)</\2>|(placeholder|alt)="[^"]*" data-i[pa]="([^"]+)"', H, re.S):
        if m[0] == '<footer>': sec, anc = 'Footer', ''; continue
        if m[0].startswith('<section'):
            i = re.search(r'id="(\w+)"', m[1]); sec, anc = (names[i[1]], i[1]) if i else ('In both options', 'options'); continue
        if m[7]:
            k = m[7]; add('lp_' + k, 'lp', sec, 'Example in the website field' if m[6] == 'placeholder' else 'Image description', esc_pair(rx(r'(' + m[6] + r'=")([^"]*)(?=" data-i[pa]="' + k + '")')), dk(k), 'plain', anc); continue
        t, k = m[2], m[4]
        if k in seen or k == 'sbR': continue
        seen.add(k); label = TAG[t]; note = ''
        if re.fullmatch(r'q\d+', k): qn += 1; label = f'Question {qn}'
        elif re.fullmatch(r'a\d+', k): label = f'Answer {qn}'
        elif 'cap' in m[3] and t == 'p': label = 'Small line above'
        elif 'btn' in m[3]: label = 'Button'
        if t == 'blockquote': note = 'A real review. Change only typos or the translation.'
        if k in ('p1', 'p2'): note = 'This price is also in other texts and in the data for Google. Change it here and I change the rest with it.'
        if len(re.findall(f'data-i="{k}"', H)) > 1: note = 'Shown in several places. All of them change together.'
        add('lp_' + k, 'lp', sec, label, rx(r'(<' + t + r'\b[^>]*\bdata-i="' + k + r'"[^>]*>)(.*?)(?=</' + t + '>)'), dk(k), 'html', anc, note)
    # texts in the scripts
    def reg(name, key, i): return {l: js(lambda h, l=l: spans(h, name, l, key)[i]) for l in ('en', 'de')}
    for c in range(4):
        for i, l in enumerate(('small line', 'headline', 'button')):
            r = reg('HC', '', c * 3 + i); add(f'hc_{c}_{i}', 'lp', 'Card on the film (first screen)', f'Chapter {c + 1}, {l}', r['en'], r['de'], 'plain', 'top')
    for i, l in enumerate(('Fields are missing', 'Email app opens', 'While sending', 'Sent')):
        r = reg('MSG', '', i); add(f'msg_{i}', 'lp', 'Messages of the form and calendar', l, r['en'], r['de'], 'plain', 'preview')
    def tr(id, pre, label, kind='html', note=''):
        r = {l: js(lambda h, l=l: tern(h, pre, l), expr_get, expr_set) for l in ('en', 'de')}; add(id, 'lp', 'Messages of the form and calendar', label, r['en'], r['de'], kind, 'preview', note)
    keep = 'Keep the words in { }: the visitor\'s own details go there.'
    tr('fd_h', 'fdH.textContent=L?', 'After sending, headline', 'plain', keep); tr('fd_p', 'fdP.innerHTML=L?', 'After sending, text', 'html', keep); tr('fd_a', 'fdAgain.textContent=L?', 'After sending, button', 'plain')
    tr('cal_0', "day.textContent=lang==='de'?", 'Calendar without open times', 'plain'); tr('cal_1', "class=\"ld\">'+(lang==='de'?", 'Calendar is loading', 'plain'); tr('cal_2', "[data-i=calN]').innerHTML=lang==='de'?", 'Under the real calendar')
    # shared by all pages
    bar = {'film': 'at the film', 'space': 'at the 3D space', 'section': 'at the finished section', 'options': 'at the options', 'faq': 'at the questions'}
    for k, w in bar.items():
        for i, l in enumerate(('title', 'line', 'button', 'short title on phones', 'short button on phones')):
            r = reg('B', k + ':[', i); add(f'bar_{k}_{i}', 'all', 'Sticky bar, ' + w, l[0].upper() + l[1:], r['en'], r['de'], 'plain')
    add('lp_sbR', 'all', 'Sticky bar, ' + bar['faq'], 'Reviews, always shown', rx(r'(<span data-i="sbR"[^>]*>)(.*?)(?=</span>)'), dk('sbR'))
    two = lambda n, *p: (path(n, 'en', *p), path(n, 'de', *p))
    for i in range(4): add(f'ui_nav_{i}', 'all', 'Menu of the price, comparison and legal page', f'Menu point {i + 1}', *two('ui', 'nav', i))
    for k, l, a in (('cta', 'First button at the top', ''), ('see', 'Second button at the top', ''), ('eh', 'Headline of the last box', 'end'), ('ep', 'Text of the last box', 'end'), ('eb', 'Button of the last box', 'end'), ('call', 'Link to book a call', 'end'), ('priv', 'Privacy link in the footer', '')):
        add('ui_' + k, 'all', 'Shared texts of the price and comparison page', l, *two('ui', k))
    # guide pages
    for g in ('cost', 'comparison'):
        P = s.j['pages'][g]['en']
        def put(sec, label, *p, kind='html', anchor='', note=''): add('_'.join(map(str, (g,) + p)), g, sec, label, path('pages', g, 'en', *p), path('pages', g, 'de', *p), kind, anchor, note)
        put('Google result', 'Page title in Google', 'title', kind='plain', note='Google shows about 60 characters.'); put('Google result', 'Description in Google', 'desc', kind='plain', note='Google shows about 155 characters.'); put('Google result', 'Short name of the page', 'crumb', kind='plain')
        for k, l in (('k', 'Small line above'), ('h1', 'Headline'), ('sub', 'Text'), ('stamp', 'Date line')): put('Top of the page', l, k)
        for n, q in enumerate(P['secs']):
            name = html.unescape(re.sub('<[^>]+>', '', q['h'])).rstrip('.'); z = dict(anchor=q['id'])
            put(name, 'Small line above', 'secs', n, 'k', **z); put(name, 'Headline', 'secs', n, 'h', **z)
            if 'lead' in q: put(name, 'Text', 'secs', n, 'lead', **z)
            if 'table' in q:
                hd = q['table']['head']; cell = lambda x: marks(x).split('\n')[0].strip('*').replace('[[', '').replace(']]', '')
                for c, x in enumerate(hd): put(name, f'Table, heading of column {c + 1}', 'secs', n, 'table', 'head', c, **z)
                for r, row in enumerate(q['table']['rows']):
                    for c, x in enumerate(row): put(name, f'Table, {cell(row[0])}' + (f': {cell(hd[c])}' if c else ''), 'secs', n, 'table', 'rows', r, c, **z)
            for k in ('grid', 'steps'):
                for r, x in enumerate(q.get(k, [])): put(name, f'Point {r + 1}', 'secs', n, k, r, 0, **z); put(name, f'Point {r + 1}, text', 'secs', n, k, r, 1, **z)
            for r, x in enumerate(q.get('text', [])): put(name, f'Paragraph {r + 1}', 'secs', n, 'text', r, **z)
            if 'note' in q: put(name, 'Small print', 'secs', n, 'note', **z)
        put('Questions', 'Headline', 'faqH', anchor='faq')
        for r, x in enumerate(P['faq']): put('Questions', f'Question {r + 1}', 'faq', r, 0, anchor='faq'); put('Questions', f'Answer {r + 1}', 'faq', r, 1, anchor='faq')
        put('Questions', 'Link to the other page', 'more', 1, anchor='faq')
    # legal page
    lg = lambda *p: two('legal', *p); S = 'Top of the page'
    add('legal_title', 'legal', S, 'Page title', *lg('title'), 'plain'); add('legal_desc', 'legal', S, 'Description', *lg('desc'), 'plain')
    for k, l in (('k', 'Small line above'), ('h1', 'Headline'), ('stamp', 'Date line')): add('legal_' + k, 'legal', S, l, *lg(k))
    S = ''
    for i, (t, a, x) in enumerate(s.j['legal']['en']['body']):
        if t == 'h2': S = x; anc = 'privacy' if 'privacy' in a else ''
        add(f'legal_body_{i}', 'legal', S, {'h2': 'Headline', 'h3': 'Small headline', 'address': 'Address', 'p': 'Text'}[t], *lg('body', i, 2), 'html', anc, 'Legal text: have changes checked.' if t in ('p', 'address') else '')
    assert len({x['id'] for x in out}) == len(out)
    return out

def show(x, raw): return marks(raw) if x['kind'] == 'html' else raw
PAGES = [('lp', 'Landing page', '', 'de/'), ('cost', 'Prices compared', 'hotel-virtual-tour-cost/', 'de/virtueller-rundgang-hotel-kosten/'), ('comparison', 'Tours compared', 'hotel-virtual-tour-comparison/', 'de/virtueller-rundgang-hotel-vergleich/'), ('all', 'Bar and shared texts', 'hotel-virtual-tour-cost/', 'de/virtueller-rundgang-hotel-kosten/'), ('legal', 'Legal and privacy', 'legal/', 'de/legal/')]
def export():
    s = Src(); L = slots(s); pages = []
    for id, name, en, de in PAGES:
        secs = []
        for x in (x for x in L if x['page'] == id):
            if not secs or secs[-1]['name'] != x['sec']:
                old = next((y for y in secs if y['name'] == x['sec']), None)
                if old: secs.remove(old); secs.append(old)
                else: secs.append(dict(name=x['sec'], anchor=x['anchor'], items=[]))
            it = dict(id=x['id'], label=x['label'], en=show(x, x['rw']['en'][0](s)), de=show(x, x['rw']['de'][0](s)), kind=x['kind'])
            if x['note']: it['note'] = x['note']
            secs[-1]['items'].append(it)
        card = next((y for y in secs if y['name'].startswith('Card on')), None)
        if card: secs.remove(card); secs.insert([y['name'] for y in secs].index('First screen') + 1, card)
        pages.append(dict(id=id, name=name, en=LIVE + en, de=LIVE + de, sections=secs))
    return dict(pages=pages)

def apply(edits):
    s = Src(); L = {x['id']: x for x in slots(s)}; bad = 0; n = 0
    for e in edits:
        x = L.get(e['id'])
        if not x: print('REFUSED', e['id'], 'unknown text'); bad += 1; continue
        for l in ('en', 'de'):
            if l not in e: continue
            get, put = x['rw'][l]; raw = get(s); now = show(x, raw); new = re.sub(r'[ \t]+', ' ', e[l].replace('\r', '')).strip()
            if x['kind'] == 'plain': new = re.sub(r'\s*\n\s*', ' ', new)
            if new == now: continue
            try:
                if not new: raise ValueError('empty text')
                if e.get('was', {}).get(l, now) != now: raise ValueError('the page has changed since this edit: ' + now)
                for v in VARS.values():
                    if now.count(v) != new.count(v): raise ValueError(f'{v} is missing or doubled')
                put(s, unmark(new, raw) if x['kind'] == 'html' else new); assert show(x, get(s)) == new, 'read back differs'
            except (ValueError, AssertionError) as err: print('REFUSED', e['id'], l, err); bad += 1; continue
            n += 1; print(f"{l} {e['id']} ({x['sec']}: {x['label']})\n  - {now}\n  + {new}")
            if re.findall(r'\d[\d.,]*', now) != re.findall(r'\d[\d.,]*', new): print('  ! a number changed: check the other texts, offers in the structured data and llms.txt')
            if '—' in new: print('  ! long dash')
        if ('en' in e) != ('de' in e): print('  ! only one language edited:', e['id'])
    s.save(); print(f'{n} texts written, {bad} refused. Now run build.py'); return bad

if __name__ == '__main__':
    if sys.argv[1:] == ['json']: print(json.dumps(export(), ensure_ascii=False, separators=(',', ':')))
    elif sys.argv[1:2] == ['apply']:
        t = pathlib.Path(sys.argv[2]).read_text()
        # a JSON list of edits, or the editor's saved documents: one JSON object per line, {"id", "data"}
        E = json.loads(t) if t.lstrip()[:1] == '[' else [json.loads(l) for l in t.splitlines() if l.strip()[:1] == '{']
        sys.exit(bool(apply([{**e['data'], 'id': e['id']} if 'data' in e else e for e in E if 'id' in e])))
    else: print(__doc__)
