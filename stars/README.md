# K-pop Stars (The Sims 4)

Adds 470 K-pop stars in 76 groups that you can create as Sims, each with a cartoon portrait. Works with or without the
K-pop Fandom mod, and needs no packs. Unofficial fan work.

## Install
Copy `../dist/KpopStars` into `Documents/Electronic Arts/The Sims 4/Mods`, keeping both files together in that one folder.
In the game turn on Game Options > Other > Enable Custom Content and Mods, and Script Mods Allowed, then restart.
To check it loaded, open the cheat box (Cmd+Shift+C) and type `kpopstars.status`.

## Use
Click your own Sim > K-pop Stars:
- **Add a Whole Group...** creates every member. Groups over eight are split into several households.
- **Add One Star...** pick the group, then the star.

New Sims are in Manage Worlds > Manage Households. Save first, and keep a backup of the save the first time.
Stars already in the save are skipped, matched by first and last name (the last name is the group).

## Good to know
- Only name, gender, age group, hair and skin tone are set. Faces, bodies and clothes are the game's random ones: edit them in
  Create a Sim (`cas.fulleditmode`).
- Stars who are under 18, or whose adulthood was not confirmed, are teens. Teens are only added together with an adult from their group.
- The game may remove unplayed Sims when a save passes its Sim limit. These households are marked as played to avoid that.

## Change it
Edit `stars.txt` (the format is explained at the top), then run `python3 build_stars.py` and `./test.sh`.
Building needs Xcode's command line tools. `portraits.html` shows every portrait.
