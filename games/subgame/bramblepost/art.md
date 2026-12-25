# Bramblepost: how land, models, pictures and sounds are made

- **Land**: `land.ts` holds the shape of the ground (hills, roads, water) as rules; the game walks on the same rules. `things.ts`
  says what stands where. After a change to either run `node make-world.mjs`: it writes the tiles `assets/land-*.glb` (three
  nets: a below the feet, m across the valley, b far away) and the drawn map `assets/map.png`.
- **Models**: `blender/people.py` (courier, villagers), `blender/foes.py` (bramble things), `blender/things.py` (houses, tower,
  trees, letterboxes, long grass, straw men, the giant brambles, the flat far houses), with the shared helpers in `art-tool/blender`. Run them through the queue:
  `node games/subgame/art-tool/heavy.mjs /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P blender/things.py -- [names] --look <folder>`.
  Placed files stand mirrored in x against their Blender files.
- **Painted pictures** (panels, plates, buttons, marks, title, the three clouds): `art-tool/manifests/bramblepost.json`, drawn with
  `node games/subgame/art-tool/draw.mjs --game bramblepost --only <names> --wait`. `cover.png` is the title picture in its full size.
- **Music and sounds**: brief in `art-tool/sound/briefs/bramblepost.json`; `sound/make.py` makes them again, `sound/check.py` checks
  levels and lengths.
- **Fonts**: after any change of words `node tools/fonts.mjs games/subgame/bramblepost`; after a change of `manual.json`
  `node tools/manual.mjs bramblepost`.
- **What loads when**: the title comes with about 2.3 MB; models, ground and textures (`LATER` in `look.ts`) come while the title shows.
- **Checks**: `node check-moves.mjs` (walking, climbing, gliding, swimming) and `node check-story.mjs [beginner|usual|good] [seed]`
  (stand-ins for people play the whole first land with the same buttons).
- **The first minutes**: the start looks at tower, village, mill and sea (no trees in that sector, see `things.ts`); straw men to try
  the blade and a jumping board for the first glide stand by the post office; every bramble heart has a giant bramble
  (`briarOf` in `world.ts`) that is seen from afar and falls when the heart is healed.
- **Frame cost**: far tiles, plants and things are hidden by a cone in `scene.ts` (`streams`), each kind in its own
  one of three frames; four far cells are drawn as one block; new scenery is built in every second frame; the
  marks along the top strip move in every second frame.

## The five lands

- Ground, map: `node make-world.mjs [1 to 5]` after every change of a land file. Palettes by land stand at its top.
- Models: `blender/region2.py` to `region5.py`, foes in `foes.py` to `foes4.py`, the last foe in `boss5.py`; sizes and moving parts in
  `blender/region2.md` to `region5.md`. Story, people and the moves of the last foe: `regions.md`.
- Clips that run once are played 1.25 times as fast (`ONCE` in scene.ts), because sculpt.py wrote them a quarter too long. If the
  models of courier and foes are made again with a repaired sculpt.py, set `ONCE` to 1. The last foe is right already.
- After changes: `node check-moves.mjs`, `node check-story.mjs good 1` (all lands in one go), `node check-story.mjs usual 1 5` (one land).

## The new models with textures (12-24)
They come from `art-tool/models/<brief>/out` (rules and state: MODELS.md). Never edit or replace such a glb in assets/ by hand:
add it to `models.json` and run `node make-models.mjs` (seconds, needs no turnstile).
- Things of the blocks (`sheet` in models.json): their textures lie side by side on `sheet<land>.jpg`, so a block stays one draw. A
  new land needs its number in the loop over sheets in look.ts and `sheet<n>` in LANDS; every new model its name in `PAINTED`
  (look.ts), or the game shades it a second time. A model of a sheet has no picture of its own: show it through `Scene.wrap` or
  a block, never with `stage.add(name)`.
- People, foes, things that move (`own`): the texture is a JPEG inside the file, `stage.add(name)` as before.
  `part` with it cuts out only the piece the file uses (the four shots share one texture). Since 12-26 every person and foe of all
  five lands is new; foes outside the view are switched off in scene.ts, which pays for their finer nets.
- The ground: Codex painted `ground/*.png`; `make-ground.mjs` makes grey middle-tone JPEGs of them (strength of the strokes at its
  top); `make-world.mjs` writes into every corner how much earth, rock and sand lies there (`LAID`); the engine's ground shader
  mixes them (scene.ts gives the sizes). Colours stay in PALETTE of make-world.mjs. The old `grain` picture is not used any more.
- House windows at night are drawn by `lit()` of the land's look file, a little in front of the panes of the model.
