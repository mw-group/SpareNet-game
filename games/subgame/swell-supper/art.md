# 满船开饭 / なみなみ食堂 / Swell Supper

The galley of an old harbour ferry. 1 to 4 cooks, 15 kitchens, rounds of 3 to 4 minutes. The ship leans slowly, and what stands on a smooth white counter slides.

## Pictures (Codex)
`../art-tool/manifests/swell-supper.json`: plates of enamel and brass, navy canvas with a rope, paper slips, foods, dishes, icons, the harbour of the title. Draw again: `node ../art-tool/draw.mjs --game swell-supper --only <names> --redo --wait`. How each one is cut into nine parts stands in `skin.ts`.

## Models (Blender, no window)
- `blender/cooks.py`: otter, puffin, seal, turtle with idle, walk, hold, haul, chop, scrub, glad.
- `blender/galley.py`: boards, pots, crates, plates and every food in each state (`fish-raw`, `fish-cut` …). One unit is one cell, the foot is at y = 0.
- After Blender run `python3 ../art-tool/blender/pack.py assets/<file>.glb …`. Both jobs go through `node ../art-tool/heavy.mjs …`.
- Hull, deck, waves, railing and counters are built in `kitchen.ts`.

## Sounds (Codex, computed)
`../art-tool/sound/briefs/swell-supper.json` → `sound/make.py`; `sounds.ts` is written by `install.mjs`. Events of `rules.ts` play the sound of the same name.

## How it works
- `rules.ts`: the world in whole numbers and plain data, 20 steps a second, no pictures. `helper.ts`: the computer's cook and the teacher of the first dish. `check-galley.mjs`: helpers alone cook every kitchen; run it after changing `levels.ts`.
- `link.ts`: online one page leads. It judges who was first and shares the whole world 15 times a second; the others send presses and show their own at once. When the leader is silent for 2.6 s the next page takes over.
- The camera never moves. Only the ship, its lamps and the things on the counters lean.
