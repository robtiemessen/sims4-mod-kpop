"""Structural checks on the built KpopFandom.package, compared with the installed game."""
import os, re, struct, sys, zipfile
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import build as B, sims4mod as S

with open(os.path.join(B.DIST, 'KpopFandom.package'), 'rb') as f: data = f.read()
entries = list(S.read_index(data)); res = {e[:3]: S.read_resource(data, e) for e in entries}
assert len(res) == len(entries) and all(len(res[e[:3]]) == e[5] for e in entries)
tuning = {k: ET.fromstring(v) for k, v in res.items() if k[0] not in (S.T_SIMDATA, S.T_STBL)}

# strings: decode each table and make sure every key we use resolves
tables = [v for k, v in res.items() if k[0] == S.T_STBL]; assert len(tables) == 18
raw = tables[0]; count = struct.unpack_from('<Q', raw, 7)[0]; strings, o = {}, 21
for _ in range(count):
    key, _f, n = struct.unpack_from('<IBH', raw, o); strings[key] = raw[o + 7:o + 7 + n].decode(); o += 7 + n
assert o == len(raw)
for (t, g, i), root in tuning.items():
    assert int(root.get('s')) == i
    for e in root:
        if e.get('n') in ('display_name', '_display_name', 'buff_name', 'buff_description', 'trait_description', 'display_name_gender_neutral'):
            assert int(e.text, 16) in strings, (root.get('n'), e.get('n'))

# SimData must agree with the XML it accompanies
templates, simdata, used = S.load_templates(B.TEMPLATES, B.SIMDATA); checked = 0
for (t, g, i), body in res.items():
    if t != S.T_SIMDATA: continue
    root = tuning[next(k for k in tuning if k[2] == i and k[0] in (S.T_BUFF, S.T_TRAIT))]
    sd = S.SimData(body); src = B.BUFF_TEMPLATE if root.tag and root.get('i') == 'buff' else None
    for col in ('buff_name', 'buff_description', 'display_name', 'trait_description', 'mood_type', 'mood_weight', 'icon'):
        e = S.child(root, col)
        if col not in sd.columns or e is None: continue
        kind, off = sd.columns[col]
        if col == 'icon': got, want = struct.unpack_from('<Q', body, off)[0], int(e.text.split(':')[2], 16)
        elif kind == 0x12: got, want = struct.unpack_from('<Q', body, off)[0], int(e.text)
        else: got, want = struct.unpack_from('<I', body, off)[0], int(e.text, 0)
        assert got == want, (root.get('n'), col, hex(got), hex(want)); checked += 1
    assert body.endswith(root.get('n').encode() + b'\0')

# the scripts' ids and the package's ids must match, and nothing may override an EA tuning
with zipfile.ZipFile(os.path.join(B.DIST, 'KpopFandom.ts4script')) as z:
    assert z.testzip() is None and all(z.read(n)[:4] == b'\x42\x0d\x0d\x0a' for n in z.namelist())
for root in tuning.values(): assert (root.get('i'), int(root.get('s'))) not in used
# every EA id our interactions refer to exists in the installed game
ea = {i for _, i in used}; ours = {k[2] for k in tuning}
known = {t.text for x in templates.values() for t in x.iter('T') if t.text}
for root in tuning.values():
    for e in root.iter('T'):
        if e.text and e.text not in known and re.fullmatch(r'\d{5,}', e.text): assert int(e.text) in ea | ours, (root.get('n'), e.get('n'), e.text)
soc = [r for r in tuning.values() if r.get('c') in B.SOCIAL]
assert len(soc) == 3 and not any(t.get('t') == 'trait' for r in soc for t in S.child(r, 'test_globals'))
print('PASS package: %d resources, %d strings, %d SimData values match' % (len(res), len(strings), checked))
