<p align="center"><img src="docs/logo.png" alt="K-pop Mods, unofficial, for The Sims 4" width="760"></p>

# K-pop mods for The Sims 4

This repository holds **two separate mods**. Install either one, or both: they don't need each other.

| | [K-pop Fandom](kpop-fandom/README.md) | [K-pop Stars](kpop-stars/README.md) |
|---|---|---|
| **What it does** | Your Sims become K-pop fans | Creates K-pop stars as Sims |
| **Highlights** | Favourite group and bias, streaming, fan chants, photocards, comebacks, K-pop Stan trait | 470 stars in 76 groups, each with a cartoon portrait |
| **Copy this folder to `Mods`** | [`kpop-fandom/dist/KpopFandom`](kpop-fandom/dist/KpopFandom) | [`kpop-stars/dist/KpopStars`](kpop-stars/dist/KpopStars) |
| **Instructions** | [Install and play](kpop-fandom/README.md) | [Install and play](kpop-stars/README.md) |

To download, choose **Code > Download ZIP** at the top of this page and unzip it.

![Cartoon portraits from K-pop Stars: BTS, BLACKPINK, Stray Kids and aespa](kpop-stars/screenshots/groups.png)

## Status
Both mods pass their automated checks but have not yet been tried in the running game. Back up your saves first.

## For developers
| Folder | Contents |
|---|---|
| `kpop-fandom/` | The first mod: source, tests and ready-to-install copy |
| `kpop-stars/` | The second mod: source, tests, portraits and ready-to-install copy |
| `shared/` | Build and test code used by both. Players don't need it |

Build a mod with `python3 kpop-fandom/build.py` or `python3 kpop-stars/build.py`, then run `./test.sh` to check both.
This needs a Mac with The Sims 4 installed, because templates and Python come from your copy of the game. If the game is
somewhere other than `/Applications/EA Games`, set `SIMS4_APP` to its path.

## License
Unofficial and fan-made, with no music, photos or artist logos. Not affiliated with EA or any artist or label.

The code and drawings are under the [MIT License](LICENSE). It does not cover material belonging to others: The Sims 4 and
the game data the tuning is adapted from belong to Electronic Arts, and artist and group names belong to their owners.
The stars mod uses real names for fan play only; its portraits are invented cartoons, not likenesses.
