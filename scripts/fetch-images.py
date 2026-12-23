#!/usr/bin/env python3
"""Download used uploads to public/wp-content/uploads (same URLs as WP) + WebP variants in public/img/v/<path>-<w>.webp."""
import json, os, time, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
from PIL import Image

W = (480, 960)
IM = json.load(open('.export/images.json'))


def dl(p):
    f = 'public' + p
    if os.path.exists(f):
        return p, True
    err = ''
    for _ in range(3):
        try:
            u = 'https://kratkerecenze.cz' + urllib.parse.quote(urllib.parse.unquote(p))
            r = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 Chrome/142.0', 'Accept': '*/*'})
            b = urllib.request.urlopen(r, timeout=40).read()
            os.makedirs(os.path.dirname(f), exist_ok=True)
            open(f, 'wb').write(b)
            return p, True
        except Exception as ex:
            err = str(ex)
            time.sleep(1.5)
    return p, err


def var(p):
    f = 'public' + p
    try:
        im = Image.open(f)
        w, h = im.size
        if getattr(im, 'is_animated', False):
            return p, {'w': w, 'h': h, 'v': []}
        rgb = im.convert('RGBA' if im.mode in ('RGBA', 'LA', 'P') else 'RGB')
        v = []
        for x in W:
            if x < w or x == W[0]:
                y = min(x, w)
                v.append(x)
                o = 'public/img/v' + os.path.splitext(p)[0].replace('/wp-content/uploads', '') + f'-{x}.webp'
                if not os.path.exists(o):
                    os.makedirs(os.path.dirname(o), exist_ok=True)
                    rgb.resize((y, max(1, round(h * y / w))), Image.LANCZOS).save(o, 'WEBP', quality=76, method=4)
        # originals keep URL and format, just not absurdly heavy
        if os.path.getsize(f) > 350_000 and max(w, h) > 1600:
            fmt = im.format
            r = Image.open(f)
            r.thumbnail((1600, 1600))
            r.save(f, fmt, quality=80, optimize=True)
            w, h = r.size
        return p, {'w': w, 'h': h, 'v': v}
    except Exception as ex:
        return p, {'err': str(ex)}


if __name__ == '__main__':
    with ThreadPoolExecutor(8) as ex:
        R = list(ex.map(dl, IM))
    bad = [r for r in R if r[1] is not True]
    print('failed', len(bad), bad[:20], flush=True)
    with ProcessPoolExecutor(3) as ex:
        V = dict(ex.map(var, [p for p, ok in R if ok is True], chunksize=8))
    json.dump(V, open('src/data/obrazky.json', 'w'), indent=0)
    print('ok', len(V), [x for x in V.items() if 'err' in x[1]][:20])
