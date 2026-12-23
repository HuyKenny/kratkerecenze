#!/usr/bin/env python3
"""Comments API test against LOCAL `wrangler pages dev` (local D1, .dev.vars). Never run against production: writes and deletes comments."""
import json, re, sys, urllib.request, urllib.error, subprocess
B = 'http://127.0.0.1:8791'; O = {'origin': B, 'content-type': 'application/json'}; ck = ''; bad = 0
PW = re.search(r'ADMIN_PASSWORD=(.*)', open('.dev.vars').read()).group(1)
def r(u, b=None, ip='10.0.0.1', h=None):
    global ck
    q = urllib.request.Request(B + '/api/' + u, None if b is None else json.dumps(b).encode(), {**(O if b is not None else {}), 'cookie': ck, 'x-test-ip': ip, **(h or {})})
    try: x = urllib.request.urlopen(q, timeout=15)
    except urllib.error.HTTPError as e: x = e
    if x.headers.get('set-cookie'): ck = x.headers['set-cookie'].split(';')[0]
    return x.status, json.loads(x.read())
def ok(n, c, i=''):
    global bad; bad += not c; print('ok ' if c else 'BAD', n, i if not c else '')
def sql(q): subprocess.run(['../zlevnilo/node_modules/.bin/wrangler', 'd1', 'execute', 'slozpc-community', '--local', '--command', q], capture_output=True, timeout=50, stdin=subprocess.DEVNULL)
P = 2402; K = dict(post=P, parent=0, jmeno='Tester', email='tester@example.com', text='Dobrá zkušenost, <b>vše</b> <script>alert(1)</script> v pořádku.', hvezdy=4, kr_poznamka='', trvani=9000, token='x')
sql("DELETE FROM kr_limit")
s, d = r('komentare?post=%d' % P); ok('list', s == 200 and len(d['komentare']) == 2, d); ok('no e-mails in public list', 'email' not in json.dumps(d) and '@' not in json.dumps(d))
ok('honeypot filled', r('komentar', {**K, 'kr_poznamka': 'x'})[0] == 403); ok('honeypot missing', r('komentar', {k: v for k, v in K.items() if k != 'kr_poznamka'})[0] == 403)
ok('too fast', r('komentar', {**K, 'trvani': 3000})[0] == 403); ok('foreign origin', r('komentar', K, h={'origin': 'https://evil.example'})[0] == 403); ok('form content type', r('komentar', K, h={'content-type': 'text/plain'})[0] == 403)
ok('unknown post', r('komentar', {**K, 'post': 1})[0] == 403); ok('bad e-mail', r('komentar', {**K, 'email': 'x'})[0] == 422); ok('two links', r('komentar', {**K, 'text': 'http://a.cz a http://b.cz'})[0] == 422)
ok('reply to missing', r('komentar', {**K, 'parent': 999999})[0] == 403)
s, d = r('komentar', K); ok('first comment waits', s == 200 and d['stav'] == 'ceka', d); ok('hidden from public', len(r('komentare?post=%d' % P)[1]['komentare']) == 2)
s, d = r('komentar', K); ok('rate limit 2/10 min', s == 429, (s, d)); sql("DELETE FROM kr_limit")
ok('admin locked', r('sprava/seznam')[0] == 401); ok('admin write locked', r('sprava/smazat', {'id': 32})[0] == 401); ok('wrong password', r('sprava/prihlasit', {'heslo': 'x'})[0] == 401)
ok('forged cookie', r('sprava/seznam', h={'cookie': 'kr_sprava=9999999999.' + 'a' * 64})[0] == 401)
ok('login', r('sprava/prihlasit', {'heslo': PW})[0] == 200); s, d = r('sprava/seznam'); i = d['komentare'][0]['id']; ok('pending listed', s == 200 and d['komentare'][0]['jmeno'] == 'Tester')
ok('approve', r('sprava/stav', {'id': i, 'stav': 'ok'})[0] == 200); L = r('komentare?post=%d' % P)[1]['komentare']; ok('public after approval, text kept verbatim', L[-1]['text'] == K['text'], L[-1])
s, d = r('komentar', {**K, 'text': 'Druhý komentář od stejného člověka.', 'parent': i, 'hvezdy': 5}); ok('known person goes live, reply has no stars', d.get('stav') == 'ok' and d['komentar']['hvezdy'] is None, d); j = d.get('komentar', {}).get('id')
ok('reply to reply refused', r('komentar', {**K, 'parent': j})[0] == 403); ok('editorial reply', r('sprava/odpovedet', {'id': i, 'text': 'Děkujeme.'})[0] == 200)
ok('vote', r('hlas', {'id': i, 'hlas': 1})[1].get('ano') == 1); ok('double vote ignored', r('hlas', {'id': i, 'hlas': 1})[1] == {'ano': 1, 'ne': 0, 'novy': False}); ok('bad vote', r('hlas', {'id': i, 'hlas': 5})[0] == 400)
ok('delete with replies', r('sprava/smazat', {'id': i})[0] == 200 and len(r('komentare?post=%d' % P)[1]['komentare']) == 2)
sql("DELETE FROM kr_limit"); c = [r('sprava/prihlasit', {'heslo': 'x'})[0] for _ in range(6)]; ok('login attempts limited', c == [401] * 5 + [429], c); sql("DELETE FROM kr_limit")
print('FAILED' if bad else 'ALL OK', bad); sys.exit(bool(bad))
