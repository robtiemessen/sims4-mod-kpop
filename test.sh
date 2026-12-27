#!/bin/sh
# Runs every check for both mods at the same time. Build first.
cd "$(dirname "$0")" || exit 1
python3 shared/run_tests.py kpop-fandom KpopFandom & a=$!
python3 shared/run_tests.py kpop-stars KpopStars & b=$!
python3 shared/check_together.py; c=$?
wait $a; a=$?
wait $b; b=$?
[ $a -eq 0 ] && [ $b -eq 0 ] && [ $c -eq 0 ]
