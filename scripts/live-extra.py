#!/usr/bin/env python3
"""Second pass over the live site: things REST does not return.
 - VideoObject nodes of the JSON-LD graph → src/data/videa.json
 - reader stars per comment id → .export/stars.json (comment meta is not exposed in REST)
 - Pretty Links (all, also those nobody links to) → src/data/pretty-links.json
"""
import importlib.util, json, re, urllib.request
from concurrent.futures import ThreadPoolExecutor

s = importlib.util.spec_from_file_location('e', 'scripts/export-wp.py')
e = importlib.util.module_from_spec(s)
s.loader.exec_module(e)

links, _ = e.get('pretty-links/v1/links', per_page=200)
links = [x for x in links if not x['deleted_at']]
json.dump([{'slug': x['slug'], 'url': x['url'], 'code': int(x['redirect_type']), 'name': x['name'], 'clicks': x['clicks']} for x in links],
          open('src/data/pretty-links.json', 'w'), ensure_ascii=False, indent=1)
print('pretty links', len(links))

live = json.load(open('seed/live-meta.json'))
com, _ = e.get('wp/v2/comments', per_page=100, context='edit', status='approve')
paths = {p['id']: p['path'] for p in (json.load(open(f)) for f in __import__('glob').glob('src/content/recenze/*.json'))}
want = {p for p, v in live.items() if 'VideoObject' in v.get('ld', [])} | {paths[c['post']] for c in com if c['post'] in paths}


def get(p):
    r = urllib.request.Request('https://kratkerecenze.cz' + p, headers={'User-Agent': 'Mozilla/5.0 Chrome/142.0'})
    return p, urllib.request.urlopen(r, timeout=60).read().decode('utf-8', 'replace')


vid, stars = {}, {}
with ThreadPoolExecutor(6) as ex:
    for p, h in ex.map(get, sorted(want)):
        for b in re.findall(r'<script[^>]+ld\+json[^>]*>(.*?)</script>', h, re.S):
            v = [g for g in json.loads(b).get('@graph', []) if g.get('@type') == 'VideoObject']
            if v:
                vid[p] = v
        for i, blok in re.findall(r'id="(?:div-)?(?:comment|zkusenost)-(\d+)"(.*?)(?=id="(?:div-)?(?:comment|zkusenost)-\d+"|</ol>)', h, re.S):
            m = re.search(r'aria-label="[^"]*?(\d)(?:,\d)? z 5', blok) or re.search(r'(\d) z 5', blok)
            if m:
                stars[i] = int(m.group(1))
json.dump(vid, open('src/data/videa.json', 'w'), ensure_ascii=False, indent=1)
json.dump(stars, open('.export/stars.json', 'w'))
print('video pages', len(vid), 'comments', len(com), 'stars', stars)
