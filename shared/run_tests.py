"""run_tests.py <mod folder> <name>: runs a mod's two test files at the same time against its dist folder."""
import os, subprocess, sys, tempfile
import sims4mod as S

folder, name = sys.argv[1:]
package = subprocess.Popen([sys.executable, os.path.join(folder, 'tests/package.py')])
with tempfile.TemporaryDirectory() as home:
    S.unpack_library(home)
    try:
        S.game_python(os.path.join(folder, 'tests/behaviour.py'), os.path.join(folder, 'dist', name, name + '.ts4script'), home=home)
        behaviour = 0
    except subprocess.CalledProcessError:
        behaviour = 1
sys.exit(package.wait() or behaviour)
