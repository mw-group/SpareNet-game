# Bramblepost: how land, models, pictures and sounds are made

- **Land**: `land.ts` holds the shape of the ground (hills, roads, water) as rules; the game walks on the same rules. `things.ts`
  says what stands where. After a change to either run `node make-world.mjs`: it writes the tiles `assets/land-*.glb` (near and far
  form) and the drawn map `assets/map.png`.
- **Models**: `blender/people.py` (courier, villagers), `blender/foes.py` (bramble things), `blender/things.py` (houses, tower,
  trees, letterboxes), with the shared helpers in `art-tool/blender`. Run them through the queue:
  `node games/subgame/art-tool/heavy.mjs /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P blender/things.py -- [names] --look <folder>`.
  Placed files stand mirrored in x against their Blender files.
- **Painted pictures** (panels, plates, buttons, marks, title): `art-tool/manifests/bramblepost.json`, drawn with
  `node games/subgame/art-tool/draw.mjs --game bramblepost --only <names> --wait`. `cover.png` is the title picture in its full size.
- **Music and sounds**: brief in `art-tool/sound/briefs/bramblepost.json`; `sound/make.py` makes them again, `sound/check.py` checks
  levels and lengths.
- **Fonts**: after any change of words `node tools/fonts.mjs games/subgame/bramblepost`; after a change of `manual.json`
  `node tools/manual.mjs bramblepost`.
- **What loads when**: the title comes with about 2.3 MB; models, ground and textures (`LATER` in `look.ts`) come while the title shows.
- **Checks**: `node check-moves.mjs` (walking, climbing, gliding, swimming) and `node check-story.mjs [beginner|usual|good] [seed]`
  (stand-ins for people play the whole first land with the same buttons).
- **Frame cost**: far tiles, plants and things are hidden by a cone in `scene.ts` (`streams`), looked at in every third frame; the
  marks along the top strip move in every second frame.
