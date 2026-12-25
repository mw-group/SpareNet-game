# Windbend: how pictures, models and sounds are made

- **Roads and land**: `content/tracks.ts` holds six plans (kept by the platform, not in the built game), `track.ts` turns them into a line of marks. `node make-world.mjs` writes
  `blender/world.json`, then `python3 blender/land.py` makes `assets/land-*.glb` and `set-*.json` (what
  stands beside the road, and where). After any change to a plan run both, then `python3 make-maps.py` (the small maps).
- **Scenery, bikes, riders**: `blender/props.py` and `blender/bikes.py`, with the shared helpers in `art-tool/blender`.
  `/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P blender/props.py -- lamp shed --look <folder>`
  makes only the named ones and a picture of each. Afterwards `python3 blender/pack.py assets/<name>.glb` makes the files
  light (a third of the size, one draw for each model); files that are packed already stay as they are.
- **What loads when**: only the cape comes with the title; the other roads are fetched when they are chosen (`LATER` and
  `fetchLand` in `view.ts`).
- **Painted pictures** (plates, buttons, cup, emblem, dust, spray, the six posters, cover): `art-tool/manifests/windbend.json`,
  drawn with `node games/subgame/art-tool/draw.mjs --game windbend --limit 8 --wait`.
- `soft.png` is a round dot that fades out (shadows, light under the lamps); `waves.png` is the water pattern.
- **Music and sounds**: brief in `art-tool/sound/briefs/windbend.json`; `sound/make.py` makes them again. Engine, wind, tyre,
  gravel and rain are WAV loops, because an MP3 has a gap at its ends.
- **Fonts**: after every change of words `node tools/fonts.mjs games/subgame/windbend`.

Checks without pictures: `check-races.mjs` (the computer's riders on every road), `check-people.mjs` (stand-ins for people of
three skills against each strength; run it after every change to `rules.ts` or `rival.ts`). An easy race should be won by
"usual", a middling one be close, and a fast one be lost by "good" while the riding aid is on.
