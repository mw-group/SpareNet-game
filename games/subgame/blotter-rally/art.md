# Blotter Rally: how pictures, models and sounds are made

- **Roads and land**: `content/tracks.ts` holds six plans (kept by the platform, not in the built game), `track.ts` turns them into a line of marks and adds the rulers over the felt
  (short cuts) and the star stickers. `node --experimental-strip-types make-world.mjs` writes `blender/world.json`, then
  `cd blender && python3 land.py [track]` makes `assets/land-*.glb` (desk, room, road, shade) and `set-*.json` (what stands
  where, from `things.py`). After any change to a plan run both, then `python3 make-maps.py` (the small maps).
- **Things on the desk, karts and drivers**: `blender/props.py` and `blender/karts.py`, with the shared helpers in `art-tool/blender`.
  `/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P props.py -- mug jar --look <folder>` makes only the
  named ones and a picture of each. Afterwards `python3 pack.py ../assets/<name>.glb` makes the files light.
- **What loads when**: only the cutting mat comes with the title; the other tracks are fetched when they are chosen (`LATER`
  and `fetchLand` in `view.ts`).
- **Painted pictures** (things, plate, buttons, cup, posters, cover): `art-tool/manifests/blotter-rally.json`, drawn with
  `node games/subgame/art-tool/draw.mjs --game blotter-rally --limit 8 --wait`.
- **Music and sounds**: brief in `art-tool/sound/briefs/blotter-rally.json`; `sound/make.py` makes them again. Motor, skid and
  rough ground are WAV loops, because an MP3 has a gap at its ends.
- **Fonts**: after every change of words `node tools/fonts.mjs games/subgame/blotter-rally`.

Checks without pictures: `check-races.mjs` (the computer's drivers on every track), `check-people.mjs` (stand-ins for people of
three skills against each strength; run it after every change to `rules.ts` or `rival.ts`). With the steering help an easy race
is won by nearly everybody, a middling one ends around place three, a hard one around place five for "good".
