# The high pass, the models

Made by `region4.py` (things), `foes4.py` (foes), `people4.py`; all together: `view.py -- 4 <picture>`. All numbers are as the pieces
stand **in the game**. Files: `assets/m4-*.glb`.

**Ice.** Only `m4-fall` is slick, and only it (with `m4-icicles` and the foes) is clear, blue and shining. Snow is dull white, rock a warm grey.

**Roofs.** The chalets turn their gable to the front, so their ridge runs along **z**. `SHAPES` knows only a ridge along x. Below it is written
as `'ridge'`: the same solid as `'roof'` turned by 90 degrees (`a` is half the width in x, `b` half the length in z).

## Solids, in the form of SHAPES

```ts
  // Door under the balcony; the balcony is 1.2 m deep at 2.5 m, its rail 1 m high.
  'm4-house-a': [['box', 0, 0, 2.75, 2.35, -1, 2.4], ['box', 0, 0, 2.84, 2.44, 2.4, 4.6], ['ridge', 0, 0, 3.5, 3.05, 4.2, 4.5, 7.05], ['box', 0, 2.95, 2.7, 0.6, 2.34, 2.5], ['box', 0, 3.47, 2.75, 0.08, 2.5, 3.48], ['box', 1.22, -0.92, 0.38, 0.4, 5, 7.8], ['box', -3.02, -0.5, 0.3, 0.55, -0.2, 0.85]],
  // The oven stands at -x.
  'm4-house-b': [['box', 0, 0, 3.45, 2.65, -1, 2.4], ['box', 0, 0, 3.54, 2.74, 2.4, 4.6], ['ridge', 0, 0, 4.2, 3.35, 4.2, 4.5, 7.55], ['box', 0, 3.25, 3.4, 0.6, 2.34, 2.5], ['box', 0, 3.77, 3.45, 0.08, 2.5, 3.48], ['box', 1.53, -1.04, 0.38, 0.4, 5.5, 8.3], ['round', -4.3, -0.2, 1.25, 0, -0.6, 1.4], ['round', -4.3, -0.3, 0.3, 0, 1.4, 3.35]],
  // Stone to 5.3 m with a ledge of 1.1 m all round, a hall open to front and back (4.4 m wide, 3.2 m high), a flat roof of 4.9 x 7.6 m at 12.2 m.
  'm4-station': [['box', 0, 0, 4.55, 4.05, -1, 5], ['box', 0, 0, 5.25, 4.75, 4.9, 5.35], ['box', 3.25, 0, 0.28, 3.1, 5.3, 9.5], ['box', -3.25, 0, 0.28, 3.1, 5.3, 9.5], ...[1, -1].flatMap((s): Shape[] => [['box', 2.6 * s, 2.9, 0.4, 0.2, 5.3, 9.5], ['box', 2.6 * s, -2.9, 0.4, 0.2, 5.3, 9.5]]),
    ['box', 0, 0, 4, 3.6, 8.9, 9.9], ['box', 0, 0, 3.3, 3.6, 9.9, 10.9], ['box', 0, 0, 2.7, 3.6, 10.9, 11.9], ['box', 0, 0, 2.45, 3.8, 11.9, 12.22]],
  // Hangs from its grip, which is the origin: a flat roof to stand on at -1.3 m, inside a floor at -3.47 m, open at both ends.
  'm4-cabin': [['box', 0, 0, 0.95, 1.25, -1.46, -1.3], ['box', 0, 0, 0.9, 1.2, -3.63, -3.47], ['box', 0.86, 0, 0.07, 1.15, -3.5, -2.5], ['box', -0.86, 0, 0.07, 1.15, -3.5, -2.5]],
  // A platform of 3 x 3 m at 6.2 m; the cable lies at 9.6 m, 1.7 m to each side.
  'm4-mast': [['box', 0, 0, 1.05, 1.05, -0.8, 5.9], ['box', 0, 0, 1.5, 1.5, 5.9, 6.2], ['box', 0, 0, 0.6, 0.6, 6.2, 9.2], ['box', 0, 0, 2, 0.3, 9.12, 9.62]],
  'm4-lever-base': [['box', 0, 0, 0.48, 0.55, -0.1, 1]],
  'm4-wall-long': [['box', 0, 0, 3.04, 0.54, -1, 3.35]], 'm4-wall-low': [['box', 0, 0, 2.54, 0.54, -1, 1.45]], 'm4-wall-end': [['box', 0, 0, 1.64, 0.54, -1, 4.55]], 'm4-pillar': [['box', 0, 0, 0.6, 0.6, -1, 4], ['box', 0, 0, 0.75, 0.75, 4, 4.46]],
  // Room for a cabin: 3.4 m wide, 5 m high; the cable runs through at 4.7 m under the lintel.
  'm4-gate': [['box', 2.5, 0, 0.85, 0.85, -1, 5.2], ['box', -2.5, 0, 0.85, 0.85, -1, 5.2], ['box', 0, 0, 3.6, 0.85, 5.1, 5.9]],
  // SLICK up to 8.9 m; the snow on top is not.
  'm4-fall': [['box', 0, 0, 2.7, 0.75, -0.6, 8.9], ['box', 0, 0, 2.85, 0.85, 8.9, 9.3]],
  'm4-rock-a': [['round', -0.16, -0.08, 1.6, 0, -1, 0.12], ['round', -0.08, -0.19, 1.32, 0, 0.12, 1.23], ['round', 0.18, -0.02, 1.06, 0, 1.23, 2.6]],
  'm4-rock-b': [['round', -0.05, 0.33, 2.71, 0, -1, 0.16], ['round', 0.35, 0.18, 2.3, 0, 0.16, 1.32], ['round', -0.04, -0.24, 2.64, 0, 1.32, 2.47], ['round', -0.34, -0.31, 2.22, 0, 2.48, 3.63], ['round', 0.13, 0.07, 1.95, 0, 3.63, 4.79], ['round', 0.3, 0.35, 2.27, 0, 4.79, 6.2]],
  'm4-rock-c': [['round', 0.13, -0.11, 0.91, 0, -1, -0.07], ['round', -0.05, 0.04, 0.94, 0, -0.07, 1.1]],
  'm4-cairn': [['round', 0, 0, 0.5, 0, -0.1, 1]], 'm4-flags': [['round', 3, 0, 0.09, 0, -0.4, 2.7], ['round', -3, 0, 0.09, 0, -0.4, 2.7]], 'm4-whirl': [['round', 0, 0, 0.42, 0, -0.2, 0.3], ['round', 0, 0, 0.1, 0, 0.3, 3]],
  'm4-sled': [['box', 0, 0, 0.5, 1, 0, 0.8]], 'm4-snowman': [['round', 0, 0, 0.5, 0, -0.1, 1.9]], 'm4-fence': [['box', 0, 0, 2, 0.12, -0.2, 1.1]], 'm4-fir': [['round', 0, 0, 0.26, 0, -0.4, 5]],
```

No solids: lever, bullwheel, sails, sock, icicles, drift, tuft, star, far forms. Leaves for the eye: `'m4-fir': [1.4, 1, 6]`.

## Parts that move

| Part | Belongs to | Where | How |
|---|---|---|---|
| `m4-bullwheel` | `m4-station` | 0, 8.6, 0 | lies flat, turns round y, radius 1.5; so the cable leaves the hall at x 1.5 and -1.5 |
| `m4-sock` | `m4-station` | -1.9, 15.3, -3.3 | the ring is the origin; it blows towards -x in the game, turn it round y with the wind |
| `m4-cabin` | the cable | its grip is the origin | hangs straight, may swing a few degrees round z |
| `m4-lever` | `m4-lever-base` | 0, 1, 0 | swings round x, 25 degrees to each side; gold, so it can be used |
| `m4-whirl-sails` | `m4-whirl` | 0, 3, 0 | lies flat, turns round y: stands where the wind rises, the faster the stronger |

The cable itself is not a model: a thin dark line, `#4c5563`, 0.05 m.

## Windows (middle, width x height), quiet panes

- `m4-house-a`: (-1.13, 1.35, 2.37) 0.75 x 0.75; (1.3 and -1.3, 3.55, 2.46), (0, 3.55, -2.46 to the back) 0.7 x 0.8
- `m4-house-b`: (-1.43, 1.35, 2.67) 0.75 x 0.75; (1.63 and -1.63, 3.55, 2.76), (0, 3.55, -2.76 to the back) 0.7 x 0.8
- `m4-station`: (-1.7, 2.2, 4.07), (4.57 and -4.57, 2.2, 1.8 and -1.8 to the sides) 1.0 x 1.1

Far forms: `m4-far-house-a`, `m4-far-house-b`, `m4-far-station`, `m4-far-mast`, `m4-far-fall`, `m4-far-fir`.

## People and foes

- `m4-halvar`, `m4-signe`, `m4-tove`: `idle`, `talk`, `wave`. `m4-snowman` is Tove's postman and holds up a letter.
- `m4-boar`: `idle`, `walk`, `run`, `charge`, `dazed` (loops), `notice`, `wind-charge` 1.0, `rest` 1.4, `hit`. The warning scrapes the snow twice with one foot
  and ends in the first pose of `charge`. `charge` is a loop of 0.36 s, about 3.2 m; let it run as long as the boar goes. `rest` begins with braking.
  1.2 m high at the shoulder, 1.8 m with the ice, 2.6 m long; the tusks are 1.45 m before the middle.
- `m4-owl`: `idle`, `walk`, `fly`, `dazed` (loops), `notice`, `wind-throw` 0.9, `throw` (all from flying, `throw` ends flying), `wind-dive` 0.8, `dive`, `rest` (ends
  standing), `hit`. Wings 3 m. As with the gull the game lifts it: in `fly` the body stays 0.6 m over the origin. Bone `mouth`; the page leaves 0.08 s
  after the start of `throw`.
- `m4-page`: 0.8 m long, flies along +z, its middle is the origin; turn it round z.
