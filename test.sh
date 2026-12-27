#!/bin/sh
# Runs both test files at the same time against dist/. Build first.
cd "$(dirname "$0")" || exit 1
python3 tests/package.py & p=$!
python3 - <<'PY'
import os, sys, tempfile, zipfile
sys.path.insert(0, '.')
import build as B
with tempfile.TemporaryDirectory() as home:
    with zipfile.ZipFile(B.SIM + 'Gameplay/base.zip') as z:
        for n in z.namelist():
            if n.startswith('lib/') and not n.endswith('/'):
                out = os.path.join(home, 'lib/python3.7', n[4:]); os.makedirs(os.path.dirname(out), exist_ok=True)
                with open(out, 'wb') as f: f.write(z.read(n))
    B.game_python('tests/behaviour.py', os.path.join(B.DIST, 'KpopFandom.ts4script'), home=home)
PY
b=$?
wait $p && [ $b -eq 0 ]
