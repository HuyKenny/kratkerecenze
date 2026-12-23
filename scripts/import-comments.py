#!/usr/bin/env python3
"""One-off: approved WordPress comments → .export/comments.sql (gitignored, contains e-mails) for `wrangler d1 execute`. IDs are kept."""
import importlib.util, json, re, html
s = importlib.util.spec_from_file_location('e', 'scripts/export-wp.py'); e = importlib.util.module_from_spec(s); s.loader.exec_module(e)
C, _ = e.get('wp/v2/comments', per_page=100, context='edit', status='approve'); H, _ = e.get('wp/v2/comments', per_page=100, context='edit', status='hold'); hold = {c['id'] for c in H}; C += H; stars = json.load(open('.export/stars.json')); idx = json.load(open('src/data/posts-index.json'))
q = lambda v: 'NULL' if v is None else str(v) if isinstance(v, int) else "'" + str(v).replace("'", "''") + "'"
def txt(c):
    t = c['content'].get('raw') or c['content']['rendered']; t = re.sub(r'<br\s*/?>|</p>', '\n', t)
    return re.sub(r'\n{3,}', '\n\n', html.unescape(re.sub(r'<[^>]+>', '', t)).replace('\r', '')).strip()
by = {c['id']: c for c in C}; out = []; red = 0
def top(c):
    while c['parent'] and c['parent'] in by: c = by[c['parent']]
    return c['id']
for c in C:
    if str(c['post']) not in idx: print('SKIP', c['id'], c['post']); continue
    r = int(bool(c['author'])); red += r; m = c.get('meta') or {}; t = top(c); p = 0 if t == c['id'] else t
    out.append('INSERT OR IGNORE INTO kr_comments (id,post,parent,jmeno,email,text,hvezdy,stav,redakce,ano,ne,datum) VALUES (' + ','.join(map(q, [c['id'], c['post'], p, 'Redakce' if r else c['author_name'], '' if r else (c.get('author_email') or '').lower(), txt(c), None if p else stars.get(str(c['id'])), 'ceka' if c['id'] in hold else 'ok', r, int(m.get('kr_hlas_ano') or 0), int(m.get('kr_hlas_ne') or 0), c['date_gmt'] + 'Z'])) + ');')
open('.export/comments.sql', 'w').write('\n'.join(out) + '\n'); print(len(C), '->', len(out), 'redakce', red, 'html left', sum('<' in txt(c) for c in C), 'nested', sum(1 for c in C if c['parent']))
