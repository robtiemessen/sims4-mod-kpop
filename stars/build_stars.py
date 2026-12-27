#!/usr/bin/env python3
"""Builds ../dist/KpopStars and portraits.html from stars.txt."""
import html, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import art, build as B

VERSION = '1.0.0'
DIST = os.path.join(HERE, '..', 'dist', 'KpopStars')
T_CASPART = 0x034AEECB
PORTRAIT_SIZE = 128
COLOURS = dict(K='Black', D='DarkBrown', B='Brown', L='LightBrown', Y='Blonde', P='Platinum', R='Red', A='Auburn',
               O='Orange', H='HotPink', V='PurplePastel', U='DarkBlue', T='Turquoise', G='Gray')
SKIN_TONES = [44997, 12137, 45003, 12139, 30714]      # base-game tones, light to deep; matches art.SKIN
NAME_LIMIT = 24


def fnv64(text):
    h = 0xCBF29CE484222325
    for b in text.lower().encode('utf-8'):
        h = (h * 0x100000001B3 & 0xFFFFFFFFFFFFFFFF) ^ b
    return h


def read_stars():
    groups, stars, where, aliases = [], [], {}, []
    with open(os.path.join(HERE, 'stars.txt'), encoding='utf-8') as f:
        for number, line in enumerate(f, 1):
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            fail = lambda why: sys.exit('stars.txt line %d: %s' % (number, why))
            parts = [p.strip() for p in line.split('|')]
            if len(parts) != 4 or parts[2] not in ('m', 'f'):
                fail('expected "Group | hue | f or m | members"')
            group = dict(name=parts[0], stars=[])
            groups.append(group)
            for item in (i.strip() for i in parts[3].split(',')):
                if item.startswith('@'):
                    group['stars'].append(None)
                    aliases.append((group, len(group['stars']) - 1, tuple(item[1:].split('/')), number))
                    continue
                m = re.fullmatch(r'(?:([mf]):)?([^=]+)=([a-z]{2})([A-Z])((?:\+(?:t|[1-4]))*)', item)
                if not m or m[3] not in art.STYLE or m[4] not in COLOURS:
                    fail('cannot read "%s"' % item)
                gender = m[1] or parts[2]
                if art.STYLE[m[3]][2][:2] != 'y' + gender:
                    fail('%s has a hairstyle for the other body type' % m[2])
                level = max([int(c) for c in m[5] if c.isdigit()] or [0])
                last = 'Soloist' if parts[0] == 'Soloists' else parts[0]
                star = dict(name=m[2], last=last, female=gender == 'f', teen='+t' in m[5], style=m[3], colour=m[4],
                            level=level, hue=int(parts[1]))
                if len(star['name']) > NAME_LIMIT or len(last) > NAME_LIMIT:
                    fail('name too long')
                if (star['name'], parts[0]) in where:
                    fail('%s is listed twice' % m[2])
                where[star['name'], parts[0]] = len(stars)
                group['stars'].append(len(stars))
                stars.append(star)
    for group, position, key, number in aliases:
        if key not in where:
            sys.exit('stars.txt line %d: no such star: %s' % (number, '/'.join(key)))
        group['stars'][position] = where[key]
    groups.sort(key=lambda g: g['name'].lower())
    return groups, stars


def hair_parts():
    """{'yfHair_LongStraight_Black': id} from the base game."""
    wanted = {s[2] for s in art.STYLE.values()}
    with open(B.SIM + 'SimulationPreload.package', 'rb') as f:
        package = f.read()
    found = {}
    for entry in B.read_index(package):
        if entry[0] != T_CASPART:
            continue
        d = B.read_resource(package, entry)
        pos, length, shift = 12, 0, 0
        while True:
            b = d[pos]
            pos, length, shift = pos + 1, length | (b & 127) << shift, shift + 7
            if b < 128:
                break
        name = d[pos:pos + length].decode('utf-16-be', 'replace').replace('_Color_', '_')
        if name.rpartition('_')[0] in wanted:
            found[name.lower()] = entry[2]
    return found


def draw(stars, folder):
    for i, s in enumerate(stars):
        with open(os.path.join(folder, '%04d.svg' % i), 'w', encoding='utf-8') as f:
            f.write(art.portrait(s['name'], s['last'], s['hue'], 'f' if s['female'] else 'm', s['style'], s['colour'], s['level']))
    tool = os.path.join(folder, 'render')
    subprocess.run(['swiftc', '-O', os.path.join(HERE, 'render.swift'), '-o', tool], check=True)
    subprocess.run([tool, str(PORTRAIT_SIZE), folder], check=True)
    read = lambda i, ext, mode, **k: open(os.path.join(folder, '%04d.%s' % (i, ext)), mode, **k).read()
    return [read(i, 'png', 'rb') for i in range(len(stars))], [read(i, 'svg', 'r', encoding='utf-8') for i in range(len(stars))]


def write_gallery(groups, stars, svgs):
    cards = lambda g: ''.join('<figure>%s<figcaption>%s</figcaption></figure>' % (
        svgs[i].replace('id="g"', 'id="g%s-%d"' % (B.slug(g['name']), i)).replace('url(#g)', 'url(#g%s-%d)' % (B.slug(g['name']), i))
        .replace('<svg ', '<svg role="img" aria-label="%s" ' % html.escape(stars[i]['name'], True), 1),
        html.escape(stars[i]['name'])) for i in g['stars'])
    sections = ''.join('<section data-find="%s"><h2>%s</h2><div>%s</div></section>' % (
        html.escape((g['name'] + ' ' + ' '.join(stars[i]['name'] for i in g['stars'])).lower(), True),
        html.escape(g['name']), cards(g)) for g in groups)
    with open(os.path.join(HERE, 'portraits.html'), 'w', encoding='utf-8') as f:
        f.write('''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>K-pop Stars portraits</title><style>
:root{color-scheme:light dark;--bg:#faf8fc;--ink:#241d2e;--soft:#6d6379}
@media(prefers-color-scheme:dark){:root{--bg:#17131d;--ink:#f1ecf6;--soft:#a89db5}}
body{margin:0;padding:32px clamp(16px,4vw,56px);background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,sans-serif}
h1{margin:0;font-size:32px}p{margin:4px 0 20px;color:var(--soft);max-width:60ch}
input{font:inherit;padding:10px 14px;width:min(100%%,360px);box-sizing:border-box;border:1px solid var(--soft);border-radius:8px;background:transparent;color:inherit}
h2{margin:36px 0 12px;font-size:20px}section>div{display:grid;grid-template-columns:repeat(auto-fill,minmax(112px,1fr));gap:16px}
figure{margin:0}svg{display:block;width:100%%;height:auto;border-radius:12px}figcaption{margin-top:6px;text-align:center;font-size:14px;overflow-wrap:anywhere}
</style></head><body><h1>K-pop Stars</h1><p>%d cartoon portraits in %d groups. Fan-made and stylised: hair follows the roster, everything else is invented.</p>
<input type="search" placeholder="Find a group or star" aria-label="Find a group or star">%s
<script>document.querySelector('input').addEventListener('input',e=>{const q=e.target.value.trim().toLowerCase();
document.querySelectorAll('section').forEach(s=>s.hidden=!s.dataset.find.includes(q))})</script></body></html>''' % (len(stars), len(groups), sections))


def main():
    groups, stars = read_stars()
    with tempfile.TemporaryDirectory() as folder, ThreadPoolExecutor(2) as pool:
        drawing = pool.submit(draw, stars, folder)      # mostly waits for the Swift compiler and renderer
        hair, templates = hair_parts(), B.load_templates()
        pngs, svgs = drawing.result()
    mod = B.Mod(*templates, prefix='KpopStars', module='kpop_stars')
    category = mod.copy('pie_menu_category', 308259)
    B.drop(category, '_parent')
    B.put(category, 'T', '_display_name', '0x%08X' % mod.text('K-pop Stars'))
    category_id = mod.add('pie_menu_category', B.T_CATEGORY, 'Category', category)
    interactions = [mod.self_interaction('KpopStarsAddGroup', 'Add a Whole Group...', category_id),
                    mod.self_interaction('KpopStarsAddStar', 'Add One Star...', category_id)]
    mod.add_strings()
    for star, png in zip(stars, pngs):
        star['portrait'] = fnv64('KpopStars_Portrait_%s_%s' % (star['last'], star['name']))
        key = B.ICON, 0, star['portrait']
        if key in mod.resources:
            sys.exit('Portrait ID collision: ' + star['name'])
        mod.resources[key] = png
        star['hair'] = hair[('%s_%s' % (art.STYLE[star['style']][2], COLOURS[star['colour']])).lower()]
        star['skin'] = SKIN_TONES[star['level']]
    keep = ('name', 'last', 'female', 'teen', 'portrait', 'hair', 'skin')
    values = dict(VERSION=VERSION, SIM_OBJECT=B.SIM_OBJECT, INTERACTIONS=interactions, PORTRAIT_TYPE=B.ICON,
                  STARS=[{k: s[k] for k in keep} for s in stars], GROUPS=groups)
    os.makedirs(DIST, exist_ok=True)
    B.write_package(os.path.join(DIST, 'KpopStars.package'), mod.resources)
    B.build_scripts(os.path.join(DIST, 'KpopStars.ts4script'), '"""Generated by build_stars.py."""\n' +
                    ''.join('%s = %r\n' % kv for kv in values.items()), os.path.join(HERE, 'src'), 'kpop_stars')
    write_gallery(groups, stars, svgs)
    print('Built %d stars in %d groups (%d teens)' % (len(stars), len(groups), sum(s['teen'] for s in stars)))


if __name__ == '__main__':
    main()
