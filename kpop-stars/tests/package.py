"""Checks KpopStars.package and the roster against the installed game."""
import os, struct, sys, xml.etree.ElementTree as ET
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
import build as K, sims4mod as S
data = open(os.path.join(K.DIST, 'KpopStars.package'), 'rb').read()
entries = list(S.read_index(data)); res = {e[:3]: S.read_resource(data, e) for e in entries}
assert len(res) == len(entries) and all(len(res[e[:3]]) == e[5] for e in entries)
groups, stars = K.read_stars()
for s in stars:
    png = res[S.ICON, 0, K.fnv64('KpopStars_Portrait_%s_%s' % (s['last'], s['name']))]
    assert png[:8] == b'\x89PNG\r\n\x1a\n' and struct.unpack('>II', png[16:24]) == (128, 128)
tuning = [ET.fromstring(v) for k, v in res.items() if k[0] in (S.T_INTERACTION, S.T_CATEGORY)]
assert sorted(r.get('c') for r in tuning) == ['KpopStarsAddGroup', 'KpopStarsAddStar', 'PieMenuCategory']
ids = {r.get('c'): r.get('s') for r in tuning}
assert all(S.child(r, 'category').text == ids['PieMenuCategory'] for r in tuning if r.get('c') != 'PieMenuCategory')
stbl = next(v for k, v in res.items() if k[0] == S.T_STBL)
assert stbl[:4] == b'STBL' and all(t in stbl for t in (b'Add a Whole Group...', b'Add One Star...', b'K-pop Stars'))
game = open(S.SIM + 'SimulationPreload.package', 'rb').read(); index = {(e[0], e[2]) for e in S.read_index(game)}
assert all((0x0354796A, t) in index for t in K.SKIN_TONES), 'missing skin tone'
print('PASS package: %d portraits, %d resources' % (len(stars), len(res)))
