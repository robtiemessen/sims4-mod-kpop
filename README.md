<p align="center"><img src="docs/logo.png" alt="K-pop Mods, unofficial, for The Sims 4" width="760"></p>

# K-pop mods for The Sims 4

Two separate mods that work alone or together:
- **K-pop Fandom**: pick a favourite group and bias, stream, fan chant, collect photocards. Described below.
- **[K-pop Stars](stars/README.md)**: create 470 stars from 76 groups as Sims, each with a cartoon portrait.

Unofficial and fan-made. They contain no music, photos or artist logos, and are not affiliated with EA or any artist or label.

## Screenshots
These show the portrait gallery that comes with K-pop Stars (`stars/portraits.html`). The same portraits are used in the
mod's menus. In-game screenshots will follow once the mods have been tried in the game.

![Cartoon portraits of BTS, BLACKPINK, Stray Kids and aespa](docs/groups.png)

![The searchable portrait gallery](docs/gallery.png)

## Install K-pop Fandom
1. Quit the game.
2. Copy the folder `dist/KpopFandom` into `Documents/Electronic Arts/The Sims 4/Mods`. Do not nest it deeper.
3. In the game: Game Options > Other > turn on **Enable Custom Content and Mods** and **Script Mods Allowed**, then restart.

## Play
- Click your own Sim > **K-pop**: pick a favourite group and bias, stream, practise the fan chant, admire photocards.
- Click another Sim > Friendly > Interests: gush about your bias, debate the best group, ask about their favourite.
- Create a Sim: the **K-pop Stan** trait (Hobbies).
- About every three days, a group your household follows may announce a comeback.
- Cheats (Cmd+Shift+C): `kpop.status`, `kpop.comeback`.

## Change the groups
Edit `groups.txt`, then run `python3 build.py` and `./test.sh`, and copy `dist/KpopFandom` again.
Run the build again after a big game patch too.

## Troubleshooting
Errors go to `Mods/KpopFandom/KpopFandom_log.txt`. To uninstall, delete `Mods/KpopFandom`.

## Status
Both mods pass their automated checks but have not yet been tried in the running game. Back up your saves first.

## License
The code and drawings are under the [MIT License](LICENSE). It does not cover material belonging to others: The Sims 4 and
the game data the tuning is adapted from belong to Electronic Arts, and artist and group names belong to their owners.
The stars mod uses real names for fan play only; its portraits are invented cartoons, not likenesses.
