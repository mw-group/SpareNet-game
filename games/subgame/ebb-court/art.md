# Ebb Court: how pictures, models and sounds are made

- **Players and scenery**: `blender/people.py` (six players in both team colours, `man0a` to `man5b`) and `blender/props.py`, with
  the shared helpers in `art-tool/blender`. `/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P
  blender/props.py -- palm hut --look <folder>` makes only the named ones and a picture of each. After making
  players run `python3 ../windbend/blender/pack.py assets/man*.glb` (a third of the size); not the scenery, which is lit in the game.
- **The bank and the sea**: `dune` in `props.py` is flat where the court lies and falls gently to the shore. `Tide` in `view.ts`
  lifts the sea along that slope as the score grows. The slope stands in both files (`ground` in `view.ts`): change them together.
- **Painted pictures** (boards, buttons, emblem, the three places, sand, clouds, cup, cover): `art-tool/manifests/ebb-court.json`,
  drawn with `node games/subgame/art-tool/draw.mjs --game ebb-court --limit 8 --wait`; the names in use are in `look.ts`.
- **Music and sounds**: brief in `art-tool/sound/briefs/ebb-court.json`; `sound/make.py` makes them again. The sea is a WAV loop.
- **Fonts**: after every change of words `node tools/fonts.mjs games/subgame/ebb-court`.

Checks without pictures: `check-match.mjs` (the computer against itself) and `check-people.mjs` (stand-ins for people of several
skills against each strength; run it after every change to `match.ts` or `bot.ts`). With the helping hand a match against level 0
should be won by "usual", level 1 be close, and level 2 mostly lost. The game itself always plays level 2 (`STRENGTH` in `bot.ts`).
