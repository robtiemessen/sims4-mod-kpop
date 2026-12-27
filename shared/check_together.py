"""Checks that both mods can be installed at once: no resource may exist in both."""
import os
import sims4mod as S

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
keys = []
for folder, name in (('kpop-fandom', 'KpopFandom'), ('kpop-stars', 'KpopStars')):
    with open(os.path.join(ROOT, folder, 'dist', name, name + '.package'), 'rb') as f:
        keys.append({e[:3] for e in S.read_index(f.read())})
assert all(keys) and not keys[0] & keys[1], 'the mods clash'
print('PASS both mods can be installed together')
