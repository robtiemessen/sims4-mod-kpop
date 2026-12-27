# K-pop Fandom (The Sims 4)

Turns your Sims into K-pop fans. This is one of [two separate mods](../README.md); it works without the other.

## Install
1. Quit the game.
2. Copy the folder `dist/KpopFandom` into `Documents/Electronic Arts/The Sims 4/Mods`. Do not nest it deeper.
3. In the game: Game Options > Other > turn on **Enable Custom Content and Mods** and **Script Mods Allowed**, then restart.

To check it loaded, open the cheat box (Cmd+Shift+C) and type `kpop.status`.

## Play
- Click your own Sim > **K-pop**: pick a favourite group and bias, stream, practise the fan chant, admire photocards.
- Click another Sim > Friendly > Interests: gush about your bias, debate the best group, ask about their favourite.
- Create a Sim: the **K-pop Stan** trait (Hobbies).
- About every three days, a group your household follows may announce a comeback. `kpop.comeback` triggers one.

## Change the groups
Edit `groups.txt`, then run `python3 build.py` and `../test.sh`, and copy `dist/KpopFandom` again.
Run the build again after a big game patch too.

## Troubleshooting
Errors go to `Mods/KpopFandom/KpopFandom_log.txt`. To uninstall, delete `Mods/KpopFandom`.
