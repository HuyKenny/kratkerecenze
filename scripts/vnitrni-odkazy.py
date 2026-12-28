#!/usr/bin/env python3
"""Contextual internal links: first mention of another reviewed brand in a paragraph → link to its review (max 4 new per page).
Dry run prints every suggestion with context; --apply writes them into src/content. Skip bad ones in SKIP (target name) or BLOK (page slug fragment, target name)."""
import glob, json, re, sys
MAX = 4
SKIP = {'Půjčka.cz', 'Apollo Games', 'Štěstí.cz', 'Vodafone', 'Wolt', 'Revolut', 'Chance', 'Od Karla', 'Samsung Galaxy A40', 'SpinyDnes.cz', 'Twisto', 'Kakapo.cz'}
# mentioned only as a payment method, in a plain list or with another meaning
BLOK = {('realme-gt-7', 'AliExpress'), ('iprice', 'Samsung Galaxy S24'), ('asko', 'Home Credit'), ('sparkys', 'Cofidis'), ('mpujcka', 'Raiffeisenbank'), ('pujcka-cz', 'Raiffeisenbank'), ('apollo', 'Pandora.cz'), ('bonami', 'Cofidis'), ('istyle', 'Cofidis'), ('istyle', 'Home Credit'), ('marimex', 'Home Credit'), ('mironet', 'Home Credit'), ('fortuna', 'Raiffeisenbank'), ('fortuna', 'Air Bank'), ('fortuna', 'mBank'),
        ('apple-music', 'PlayStation 5'), ('samsung-990', 'PlayStation 5'), ('zonky', 'Air Bank'), ('surfshark', 'HBO Max'), ('unlocator', 'HBO Max'), ('spinydnes', 'GrandWin'), ('spinydnes', 'Magic Planet'), ('spinydnes', 'MerkurXtip'), ('raiffeisenbank-ucet-bonus', 'Raiffeisenbank')}
ALIAS = {'Zalando': 'Zaland(?:o|a|u|em)', 'Notino.cz': 'Notin(?:o|a|u|em)', 'Xiaomi Smart Band 9': 'Smart Band 9', 'Česká spořitelna': None, 'Temu': 'Temu', 'Raiffeisenbank': 'Raiffeisenbank', 'Allegro.cz': 'Allegr(?:o|a|u|em)', 'Tipsport': 'Tipsport(?:u|em)?', 'Fortuna': 'Fortun(?:a|y|u|ě|ou)', 'Provident': 'Provident(?:u|em)?', 'Slevomat': 'Slevomat(?:u|em)?', 'Oneplay': 'Oneplay', 'Prima+': r'Prima\+', 'Rohlik.cz': 'Rohlík(?:u|em)?(?:\\.cz)?', 'Sephora': 'Sephor(?:a|y|u|ou|ě)', 'Douglas.cz': 'Douglas(?:u|em)?', 'Sportisimo.cz': 'Sportisim(?:o|a|u|em)', 'Pandora.cz': 'Pandor(?:a|y|u|ou|ě)', 'Knihy Dobrovský': '(?:Knihy|Knihách|Knih) Dobrovsk(?:ý|ého|ém)|knihkupectví(?:m)? Dobrovský'}
R = [(f, json.load(open(f))) for d in ('recenze', 'blog') for f in sorted(glob.glob(f'src/content/{d}/*.json'))]
M = json.load(open('src/data/meta.json'))
ok = lambda p: M.get(p, {}).get('status') == 200 and 'noindex' not in M[p]['robots']
cil = []
for f, r in R:
    n = r.get('nazev')
    if not n or n in SKIP or not ok(r['path']) or ALIAS.get(n, '') is None: continue
    base = re.sub(r'\.(cz|com|net|sk)$', '', n); pat = ALIAS.get(n) or re.escape(base) + (r'(?:\.(?:cz|com|net))?')
    if len(base) < 4 or '(' in n: continue
    cil.append((n, r['path'], re.compile(rf'(?<![\w.@/-])(?:{pat})(?![\w@/-]|\.\w)')))
cil.sort(key=lambda x: -len(x[0]))
inl = {}; new = 0
for f, r in R:
    if not ok(r['path']) and '/blog/' not in r['path']: continue
    b, n = r['body'], 0; have = set(re.findall(r'href="(?:https://kratkerecenze\.cz)?(/[^"#?]+)', b))
    for name, path, rx in cil:
        if n >= MAX or path == r['path'] or path in have or any(k in r['path'] and name == t for k, t in BLOK): continue
        if r.get('nazev') and (name.split()[0] == r['nazev'].split()[0]): continue
        for m in re.finditer(r'<(p|li)\b[^>]*>(.*?)</\1>', b, re.S):
            parts = re.split(r'(<a\b.*?</a>|<[^>]+>)', m[2], flags=re.S); done = False
            for i, s in enumerate(parts):
                h = None if s.startswith('<') else rx.search(s)
                if h:
                    if '--apply' not in sys.argv: print(f"{r['path'][:44]} → {name} | …{s[max(0, h.start()-50):h.start()]}[{h[0]}]{s[h.end():h.end()+40]}".replace('\n', ' '))
                    parts[i] = s[:h.start()] + f'<a href="{path}">{h[0]}</a>' + s[h.end():]; done = True; break
            if done: b = b[:m.start(2)] + ''.join(parts) + b[m.end(2):]; n += 1; new += 1; inl[path] = inl.get(path, 0) + 1; have.add(path); break
    if n and '--apply' in sys.argv:
        raw = open(f).read(); r['body'] = b; ind = re.match(r'\{\n( *)', raw)
        open(f, 'w').write(json.dumps(r, ensure_ascii=False, indent=len(ind[1]) if ind else None) + ('\n' if raw.endswith('\n') else ''))
print('new links', new, 'targets', len(inl), 'of', len(cil))
