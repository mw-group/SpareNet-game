# The drowned coast, the models

Made by `region3.py` (things), `foes3.py` (foes), `people3.py`; all together: `view.py -- 3 <picture>`. All numbers are as the pieces
stand **in the game**. Files: `assets/m3-*.glb`.

**The tide.** Whatever the sea reaches is painted wet and green up to 1.6 m over the foot of the model. So if the feet stand on the sea bed at
height 0, high water lies at about 1.4 m, and decks (3 m) and jetty (2.2 m) stay dry.

## Solids, in the form of SHAPES

```ts
  // Deck at 3 m, 2 m free before the door; the ladder is a hold at the front.
  'm3-house-a': [['box', 0, 0, 3.6, 3.4, 2.8, 3], ['box', 0, 0, 2.74, 2.04, 3, 5.5], ['roof', 0, 0, 3.05, 2.4, 5.4, 5.45, 7.6], ['box', -3, 3.45, 0.4, 0.1, -1, 3], ...[-3.3, 0, 3.3].flatMap((x): Shape[] => [['round', x, 3, 0.17, 0, -2, 2.9], ['round', x, -3, 0.17, 0, -2, 2.9]])],
  'm3-house-b': [['box', 0, 0, 4.5, 3.5, 2.8, 3], ['box', 0, 0, 3.64, 2.14, 3, 5.4], ['roof', 0, 0, 3.95, 2.5, 5.3, 5.35, 7.5], ['box', -3.9, 3.55, 0.4, 0.1, -1, 3], ...[-4.2, 0, 4.2].flatMap((x): Shape[] => [['round', x, 3.1, 0.17, 0, -2, 2.9], ['round', x, -3.1, 0.17, 0, -2, 2.9]])],
  // The tower leans by 6 degrees to -x; the boxes follow it in steps. Ledges of 1 and 1.2 m, open bell room, flat top 4.4 x 4.4 m.
  'm3-seamark': [['box', 0, 0, 3.65, 3.65, -3, 1.6], ['box', -0.37, 0, 3.45, 3.45, 1.6, 5.2], ['box', -0.56, 0, 4, 4, 5.1, 5.45], ['box', -0.73, 0, 2.6, 2.6, 5.4, 8.4], ['box', -1.05, 0, 2.6, 2.6, 8.4, 11.4], ['box', -1.21, 0, 3, 3, 11.3, 11.65],
    ['box', 0.22, 1.6, 0.32, 0.3, 11.6, 14.8], ['box', 0.22, -1.6, 0.32, 0.3, 11.6, 14.8], ['box', -2.98, 1.6, 0.32, 0.3, 11.6, 14.8], ['box', -2.98, -1.6, 0.32, 0.3, 11.6, 14.8], ['box', -1.57, 0, 2.2, 2.2, 14.75, 15.15]],
  'm3-jetty': [['box', 0, 0, 1.1, 4, 2.04, 2.2], ...[-3, 0, 3].flatMap((z): Shape[] => [['round', 1, z, 0.15, 0, -2, 2.6], ['round', -1, z, 0.15, 0, -2, 2.6]])],
  'm3-rowboat': [['box', 0, 0, 0.75, 1.9, -0.2, 0.7]], 'm3-wreck': [['box', -2.4, -0.4, 0.7, 3.8, -0.5, 2.2], ['box', 0.2, 0, 0.3, 4.6, -0.5, 0.1]], 'm3-net': [['box', 0, 0, 1.9, 0.12, -0.5, 2.25]],
  'm3-wall-long': [['box', 0, 0, 3.04, 0.54, -1, 3.2]], 'm3-wall-low': [['box', 0, 0, 2.54, 0.54, -1, 1.3]], 'm3-wall-end': [['box', 0, 0, 1.64, 0.54, -1, 4.4]],
  // The way through is 2.6 m wide and 3.8 m high.
  'm3-gate': [['box', 2.3, 0, 1.02, 0.7, -1, 3.8], ['box', -2.3, 0, 1.02, 0.7, -1, 3.8], ['box', 0, 0, 3.4, 0.7, 3.8, 4.9], ['box', 0, 0, 1.7, 0.65, 4.85, 5.85]],
  'm3-shutter': [['box', 0, 0, 1.3, 0.2, -1.3, 1.3]], 'm3-tidepost': [['box', 0, 0, 0.35, 0.35, -0.6, 0.2], ['round', 0, 0, 0.18, 0, 0.2, 3.3]], 'm3-buoy': [['round', 0, 0, 0.6, 0, -0.6, 0.3]], 'm3-trap': [['box', 0, 0, 0.45, 0.65, -0.2, 0.62]],
  'm3-stack-a': [['round', -0.20, -0.10, 1.74, 0, -1.20, -0.10], ['round', -0.10, -0.24, 1.43, 0, -0.10, 1.00], ['round', 0.23, -0.03, 1.16, 0, 1.00, 2.10], ['round', 0.04, 0.22, 1.39, 0, 2.10, 3.20]],
  'm3-stack-b': [['round', -0.06, 0.40, 2.81, 0, -1.20, 0.07], ['round', 0.42, 0.22, 2.30, 0, 0.07, 1.33], ['round', -0.05, -0.29, 2.79, 0, 1.33, 2.60], ['round', -0.41, -0.37, 2.26, 0, 2.60, 3.87], ['round', 0.15, 0.09, 1.92, 0, 3.87, 5.13], ['round', 0.37, 0.42, 2.38, 0, 5.13, 6.40]],
  'm3-stack-c': [['round', 0.16, -0.14, 0.97, 0, -1.20, 0.05], ['round', -0.07, 0.05, 1.04, 0, 0.05, 1.30]],
  'm3-snail': [['round', 0, 0, 0.7, 0, -0.2, 1]], 'm3-drift': [['box', 0, 0, 1.6, 0.22, -0.2, 0.38]], 'm3-pine': [['round', -0.1, 0, 0.3, 0, -0.4, 4]],
```

The upper layers of the stacks reach out over the lower ones by up to half a metre: if climbing stops there, use the widest radius for all layers.
No solids: bell, shells, dune grass, weed, far forms. Leaves for the eye: `'m3-pine': [2.3, 4.4, 5.8]`.

## Parts that move

| Part | Belongs to | Where | How |
|---|---|---|---|
| `m3-bell` | `m3-seamark` | -1.54, 14.6, 0 | swings round z; gold |
| `m3-shutter` | rooms of the toll house | its hub is the origin, radius 1.35; put it at 1.35 m over the floor | rolls aside: turn round z and move along x, one turn = 8.5 m |
| `m3-buoy`, `m3-rowboat` | the water | origin at the waterline (boat: 0.2 m deeper) | rise and fall with the tide |

`m3-weed` stands up under water; at low water draw it at a third of its height. `m3-tidepost` has a ring at 1.6 m: high water.

## Windows (middle, width x height), quiet panes

- `m3-house-a`: (-1.22, 4.4, 2.03), (0, 4.4, -2.03 to the back), 0.8 x 0.8
- `m3-house-b`: (-1.62, 4.4, 2.13), (0, 4.4, -2.13 to the back), 0.8 x 0.8

Far forms: `m3-far-house-a`, `m3-far-house-b`, `m3-far-pine`, `m3-far-seamark`.

## People and foes

- `m3-femke`, `m3-joost`, `m3-mirre`: `idle`, `talk`, `wave`.
- `m3-crab`: `idle`, `walk`, `hide`, `dazed` (loops), `notice`, `wind-sweep` 0.85, `sweep`, `rest`, `hit`. The part `shield` is the lid; it moves with the bone
  `lid`, and in `hide` it is shut. The box is old green, not red, because red boxes mean rest. The big pincer that sweeps is at -x in the
  game. About 1.8 m high, 2.2 m wide.
- `m3-gull`: `idle`, `walk` (on the ground), `fly`, `dazed` (loops), `notice` and `wind-dive` 0.8 (both begin from flying), `dive`, `rest` (ends standing), `hit`. In
  `fly` the feet are drawn up but the body stays 0.8 m over the origin; the game lifts it. Wings 2.9 m.

## Added while the land was built

- `m3-oar`: one oar, origin in the rowlock, blade towards +z; used twice, turned by look3.ts. The rowlocks of `m3-rowboat` are at (±0.84, 0.84, 0.1).
- `m3-room`: a vaulted room of the toll house, open in front (+z); `m3-shutter` closes it and rolls aside by 2.72 m.
- `m3-wheel`: the wheel in a room, gold because it is used. `m3-tidepost`: the post that calls the sea, gold cap.
- `m3-stake`: a leaning stake, `m3-roll`: a rolled net on the ground.
- The solids of all of them are in shapes3.ts.
