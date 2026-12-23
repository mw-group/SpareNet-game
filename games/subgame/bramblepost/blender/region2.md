# Slatemoor, the models

Made by `region2.py` (things), `foes2.py` (foes), `people2.py` (people and goat); `region2_view.py` puts them together for one
picture. All numbers here are as the pieces stand **in the game** (x already turned round). Files: `assets/m2-*.glb`.

## Solids, in the form of SHAPES

```ts
  'm2-house-a': [['box', 0, 0, 3.65, 2.65, -1, 2.5], ['roof', 0, 0, 3.9, 3.05, 2.4, 2.45, 5], ['box', -3.95, -0.5, 0.28, 1, -0.5, 0.9]],
  'm2-house-b': [['box', 0, 0, 5.05, 2.75, -1, 2.5], ['roof', 0, 0, 5.3, 3.15, 2.4, 2.45, 5.2], ['box', -5.35, -0.5, 0.28, 1, -0.5, 0.9]],
  // Three steps with ledges of 1.3 and 1.2 m; the top is 4.6 x 4.6 m, only the lamp post stands in its corner.
  'm2-winder': [['box', 0, 0, 4.2, 3.9, -1, 5.32], ['box', 0, 0, 2.95, 2.95, 5.3, 11.4], ['box', 0, 0, 3.2, 3.2, 11.4, 11.61], ['box', 0, 0, 2.05, 2.05, 11.6, 17.3], ['box', 0, 0, 2.3, 2.3, 17.3, 17.51], ['round', 1.75, -1.75, 0.15, 0, 17.5, 20.5],
    ['round', 5.4, 4.8, 0.3, 0, -1, 1.5], ['round', -5.4, 4.8, 0.3, 0, -1, 1.5], ['round', 5.4, -4.8, 0.3, 0, -1, 1.5], ['round', -5.4, -4.8, 0.3, 0, -1, 1.5]],
  'm2-mouth': [['box', 3, -1.6, 1.4, 2.1, -1, 4], ['box', -3, -1.8, 1.4, 2.1, -1, 4.6], ['box', 0, -2, 2.6, 1.9, 3.5, 5.4], ['box', -0.6, -2.6, 1.5, 1.3, 5.4, 6.3], ['box', 0, -0.9, 1.6, 0.15, -1, 3.6], ['box', 4.6, 0, 1, 1.4, -1, 1.7], ['box', -4.7, -0.2, 1, 1.4, -1, 1.9]],
  'm2-tub': [['box', 0, 0, 0.68, 1, -0.2, 1.27]], 'm2-tub-full': [['box', 0, 0, 0.68, 1, -0.2, 1.5]],
  'm2-crane': [['box', 0, 0, 1, 1, -1, 0.35], ['round', 0, 0, 0.18, 0, 0, 4.9]], 'm2-saw': [['box', 0, 0, 1.4, 0.55, -0.3, 1.2]],
  // One box for each metre of the bridge, 0.33 m is the highest step between two; then the two parapets.
  'm2-arch': Array.from({ length: 12 }, (_, i) => i - 5.5).flatMap((z): Shape[] => { const y = 1.98 - (z / 6) ** 2, low = Math.abs(z) < 3.6 ? y - 0.6 : -1.3; return [['box', 0, z, 1.25, 0.5, low, y], ['box', 1.42, z, 0.18, 0.5, low, y + 0.55], ['box', -1.42, z, 0.18, 0.5, low, y + 0.55]]; }),
  'm2-gatepost': [['box', 1.5, 0, 0.35, 0.65, -1, 4.4], ['box', -1.5, 0, 0.35, 0.65, -1, 4.4], ['box', 0, 0, 2.3, 0.75, 4.35, 4.95]],
  'm2-slab-a': [['box', -0.06, -0.93, 0.82, 0.33, -0.5, 3.95], ['box', 0.40, -0.31, 1.05, 0.33, -0.5, 2.99], ['box', -0.27, 0.31, 1.05, 0.33, -0.5, 4.20], ['box', -0.17, 0.93, 0.82, 0.33, -0.5, 3.25]],
  'm2-slab-b': [['box', 0.08, -0.62, 0.61, 0.33, -0.5, 2.12], ['box', -0.27, 0.00, 0.77, 0.33, -0.5, 2.20], ['box', 0.15, 0.62, 0.61, 0.33, -0.5, 1.75]],
  'm2-slab-c': [['box', 0.39, -1.55, 1.03, 0.33, -0.5, 5.99], ['box', -0.73, -0.93, 1.45, 0.33, -0.5, 5.03], ['box', 0.21, -0.31, 1.86, 0.33, -0.5, 6.60], ['box', 0.55, 0.31, 1.86, 0.33, -0.5, 6.60], ['box', -0.67, 0.93, 1.45, 0.33, -0.5, 6.16], ['box', 0.01, 1.55, 1.03, 0.33, -0.5, 6.11]],
  'm2-heap': [['round', 0, 0, 3.7, 0, -0.6, 0.6], ['round', 0, 0, 2.6, 0, 0.6, 1.4], ['round', 0, 0, 1.4, 0, 1.4, 2.3]], 'm2-peat': [['round', 0, 0, 0.78, 0, -0.3, 1.1]],
  'm2-lamp': [['box', 0, 0, 0.4, 0.4, -0.5, 0.3], ['round', 0, 0, 0.1, 0, 0.3, 2.6]], 'm2-gorse': [['round', 0, 0, 0.8, 0, -0.3, 0.9]], 'm2-bent': [['round', 0, 0, 0.22, 0, -0.4, 1.6]],
  'm2-wall-long': [['box', 0, 0, 3.05, 0.55, -1, 3.2]], 'm2-wall-low': [['box', 0, 0, 2.55, 0.55, -1, 1.3]], 'm2-wall-end': [['box', 0, 0, 1.65, 0.55, -1, 4.4]], 'm2-pier': [['box', 0, 0, 0.55, 0.55, -1, 4.4]],
  'm2-trough': [['box', 0, 0, 0.87, 3, -0.2, 0.3], ['box', 1.05, 0, 0.18, 3, -0.2, 0.95], ['box', -1.05, 0, 0.18, 3, -0.2, 0.95]],
  'm2-sluice': [['box', 1.1, 0, 0.18, 0.25, -0.2, 3.2], ['box', -1.1, 0, 0.18, 0.25, -0.2, 3.2], ['box', 0, 0, 1.5, 0.28, 2.82, 3.18], ['box', -1.55, 0.35, 0.25, 0.15, 0, 2.2]], 'm2-board': [['box', 0, 0, 0.9, 0.1, 0.15, 1.65]],
  'm2-pump': [['box', 0, 0, 1.7, 2.7, -0.5, 0.9], ['round', 0, 1.5, 1.1, 0, 0.9, 2.8], ['round', 0, -1.9, 0.55, 0, 0.9, 2.2], ['box', 0, -0.1, 0.7, 0.2, 0.9, 4.4]],
```

No solids: rail, wheel, flame, heather, cotton, sluice wheel, beam, all far forms. Leaves for the eye: `'m2-bent': [1.4, 2.8, 5]`, their
middle lies 2 m to -x of the trunk.

## Parts that move

| Part | Belongs to | Where | How |
|---|---|---|---|
| `m2-wheel` | `m2-winder` | 0, 14.3, 3.2 | turns round z, radius 2.8; touches nothing |
| `m2-flame` | `m2-lamp` | 0, 0, 0 | shown when the lamp burns; the light is at 0, 2.5, 0.4 |
| `m2-sluice-wheel` | `m2-sluice` | -1.55, 1.55, 0.6 | turns round z; gold, so it can be used |
| `m2-board` | `m2-sluice` | 0, 0, 0 | lift by up to 1.4 m |
| `m2-beam` | `m2-pump` | 0, 4.3, -0.1 | rocks round x, 12 degrees to each side; slowly |

Water in `m2-trough` lies at 0.55 m, 1.74 m wide. `m2-rail` and `m2-trough` are 6 m long along z and are set end to end.

## Windows (middle, width x height), quiet panes

- `m2-house-a`: (-1.62, 1.45, 2.65) and (0, 1.45, -2.65 to the back), 0.7 x 0.75
- `m2-house-b`: (-1.25, 1.45, 2.75), (-3.6, 1.45, 2.75), (0, 1.45, -2.75 to the back), 0.7 x 0.75
- `m2-winder`: (2.6 and -2.6, 2.3, 3.75), (4.05 and -4.05, 2.3, 0 to the sides), 0.8 x 1.2; its lamp at (1.75, 19.7, -1.75)

## Far forms

`m2-far-house-a`, `m2-far-house-b`, `m2-far-bent`, `m2-far-slab` (for slab c), `m2-far-winder` (with its wheel).

## People and foes

- `m2-berthe`, `m2-ebba`, `m2-nils`, `m2-orlo`: `idle`, `talk`, `wave` as in `people.py`.
- `m2-goat`: `idle`, `graze`, `walk`, `run` (loops), `talk` (0.9 s, bleats), `hop` (0.65 s).
- `m2-crab`: `idle`, `walk`, `dazed` (loops), `notice`, `wind-sweep` 0.85, `sweep`, `wind-stomp` 1.05, `stomp`, `rest`, `hit`. The part `shield` is every
  slate on its back and chest; without it the soft pink back is bare. About 2.9 m wide, 1.2 m high without and 2.5 m with the slates.
  The sweep starts at -x in the file, +x in the game, and reaches about 2.6 m; the stomp lands about 1.9 m before the middle.
- `m2-lantern`: `idle`, `walk`, `dazed` (loops), `notice`, `wind-throw` 0.9, `throw`, `rest`, `hit`. It floats by itself: the light hangs at 1.35 m
  over the foot of the file, dazed it sinks to 0.7 m. Bone `mouth`; the light leaves 0.08 s after the start of `throw`.
- `m2-spark`: the thrown light, 0.17 m, its middle is the origin.
