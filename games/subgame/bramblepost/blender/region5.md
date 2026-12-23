# The heart of the brambles, the models

Made by `region5.py` (things) and `people5.py` (Jorun); all together: `view.py -- 5 <picture>`. All numbers are as the pieces stand
**in the game**. Files: `assets/m5-*.glb`. The Unopened is not made yet: it waits for its moves.

**Colours.** Cream paper, wine red, dull brass. Bright gold is only the wax of `m5-letter`. Slick are the three `m5-root-*`, nothing else.

**Heights.** The gate has three steps; its passage lies at 0.48 m. Put the hall behind it (`m5-floor`, its top is y 0) at 0.48 m as well.

## Solids, in the form of SHAPES

```ts
  // The gate is 4 m wide and 7.4 m high. Ledges: the wings at 6.9 m, the cornice at 7.95 m and at 11.6 m, a flat top of 4 x 4.6 m at 13.3 m.
  'm5-front': [...[1, -1].flatMap((s): Shape[] => [['box', 6 * s, 0, 2.74, 2.05, -1, 6.4], ['box', 6.1 * s, 0, 3.1, 2.4, 6.3, 6.88], ['box', 2.75 * s, 0, 0.79, 2.34, -1, 7.4]]), ['box', 0, 0, 3.8, 2.6, 7.35, 7.95], ['box', 0, 0, 3.24, 2.14, 7.9, 11.3], ['box', 0, 0, 3.7, 2.6, 11.2, 11.6],
    ['box', 0, 0, 3.05, 2.2, 11.6, 12.1], ['box', 0, 0, 2.5, 2.2, 12.1, 12.6], ['box', 0, 0, 2, 2.3, 12.6, 13.32], ['box', 0, -0.05, 1.98, 2.25, -0.7, 0.48], ['box', 0, 2.6, 2.2, 0.4, -0.3, 0.48], ['box', 0, 3.1, 2.6, 0.4, -0.3, 0.18]],
  'm5-wall-long': [['box', 0, 0, 3.05, 0.6, -1, 3.41]], 'm5-wall-low': [['box', 0, 0, 2.55, 0.6, -1, 1.51]], 'm5-wall-end': [['box', 0, 0, 1.65, 0.6, -1, 4.61]],
  // A ledge at 3.4 m, 0.3 m deep on both sides of the upper wall.
  'm5-wall-high': [['box', 0, 0, 3.05, 0.7, -1, 3.41], ['box', 0, 0, 3.04, 0.44, 3.4, 6.8], ['box', 0, 0, 3.05, 0.65, 6.8, 7.1]],
  'm5-pillar': [['round', 0, 0, 0.75, 0, -1, 0.3], ['round', 0, 0, 0.5, 0, 0.3, 3.8], ['round', 0, 0, 0.75, 0, 3.8, 4.4]],
  // 3 m wide, 4.2 m high.
  'm5-arch': [['box', 2.25, 0, 0.79, 0.76, -1, 4.2], ['box', -2.25, 0, 0.79, 0.76, -1, 4.2], ['box', 0, 0, 3.05, 0.76, 4.2, 4.8], ['box', 0, 0, 3.2, 0.9, 4.8, 5.1]],
  'm5-floor': [['box', 0, 0, 3, 3, -0.45, 0]],
  // Boards at 3.4 m; its back (z 0) goes against a wall, the rail is towards +z.
  'm5-gallery': [['box', 0, 1.1, 3, 1.1, 3.2, 3.4], ['box', 0, 2.12, 3, 0.1, 3.4, 4.39]],
  // Goes up towards -z: foot at z 2, top step 3.4 m at z -1.8.
  'm5-stairs': [...Array.from({ length: 10 }, (_, i): Shape => ['box', 0, 1.8 - 0.4 * i, 1.5, 0.21, -0.9, 0.34 + 0.34 * i]), ['box', 1.62, 0, 0.12, 2.1, -0.6, 0.5], ['box', -1.62, 0, 0.12, 2.1, -0.6, 0.5]],
  'm5-shelf': [['box', 0, 0, 2.1, 0.52, 0, 4.29]], 'm5-shelf-low': [['box', 0, 0, 1.6, 0.52, 0, 1.89]],
  'm5-desk': [['box', 0, 0, 1.5, 0.65, 0, 0.99], ['box', -0.1, 1, 0.3, 0.27, 0, 0.52]],
  'm5-chute': [['round', 0, 0, 0.48, 0, 2, 5.4], ['round', 0, 0, 0.85, 0, 5.6, 6.25], ['round', -0.18, 0.8, 0.5, 0, 0.85, 2.1]],
  'm5-trolley': [['box', 0, 0, 0.5, 0.78, 0, 0.97]],
  // To walk over.
  'm5-heap-a': [['round', 0, 0, 1.05, 0, -0.2, 0.1], ['round', 0, 0, 0.75, 0, -0.2, 0.3], ['round', 0, 0, 0.45, 0, -0.2, 0.45]],
  'm5-heap-b': [['round', 0, 0, 2.1, 0, -0.2, 0.3], ['round', 0, 0, 1.6, 0, -0.2, 0.65], ['round', 0, 0, 1.15, 0, -0.2, 0.95], ['round', 0, 0, 0.6, 0, -0.2, 1.2]],
  'm5-tree': [['round', 0, 0, 0.26, 0, -0.4, 3.4]],
  // SLICK, all three. Upright rounds along the vines, root-c is one closed wall. root-a leaves a way 7 m wide and 5 m high.
  'm5-root-a': [['round', 4.8, 0.15, 0.93, 0, -1.51, 2.91], ['round', 4.42, 0.25, 0.9, 0, 1.91, 5.69], ['round', 3.13, 0.03, 0.87, 0, 4.72, 6.28], ['round', 2.2, -0.1, 0.87, 0, 5.32, 6.88], ['round', 1.27, -0.23, 0.87, 0, 5.92, 7.48], ['round', 0.4, -0.26, 0.83, 0, 6.37, 7.46], ['round', -0.4, -0.19, 0.83, 0, 6.19, 7.28], ['round', -1.2, -0.11, 0.83, 0, 6.02, 7.11], ['round', -2, -0.04, 0.83, 0, 4.96, 6.93], ['round', -3.4, 0.2, 0.8, 0, 3.16, 5.84], ['round', -4.7, 0.3, 0.76, 0, 0.18, 4.02], ['round', -5.1, 0.1, 0.73, 0, -1.4, 1], ['round', 5.48, 0.73, 0.41, 0, -1.23, -0.21], ['round', 5.24, 0.39, 0.41, 0, -0.67, 0.35], ['round', 5, 0.05, 0.41, 0, -0.11, 0.91], ['round', 4.76, -0.29, 0.41, 0, 0.45, 1.47], ['round', 4.52, -0.63, 0.41, 0, 1.01, 2.64], ['round', 4.4, -0.16, 0.4, 0, 2.21, 3.27], ['round', 4.4, 0.26, 0.4, 0, 2.83, 3.89], ['round', 4.4, 0.69, 0.4, 0, 3.46, 4.81], ['round', 3.93, 0.51, 0.38, 0, 4.39, 5.11], ['round', 3.61, 0.26, 0.38, 0, 4.69, 5.41], ['round', 3.3, 0, 0.38, 0, 4.99, 5.71], ['round', 2.99, -0.26, 0.38, 0, 5.29, 6.01], ['round', 2.67, -0.51, 0.38, 0, 5.59, 6.31], ['round', 2.36, -0.77, 0.38, 0, 5.89, 6.72], ['round', 1.68, -0.63, 0.36, 0, 6.32, 6.85], ['round', 1.34, -0.46, 0.36, 0, 6.44, 6.97], ['round', 0.99, -0.28, 0.36, 0, 6.57, 7.09], ['round', 0.65, -0.1, 0.36, 0, 6.69, 7.21], ['round', 0.31, 0.08, 0.36, 0, 6.81, 7.33], ['round', -0.04, 0.26, 0.36, 0, 6.93, 7.46], ['round', -0.38, 0.43, 0.36, 0, 7.05, 7.58], ['round', -0.73, 0.61, 0.36, 0, 7.18, 7.7], ['round', -1.06, 0.61, 0.35, 0, 7.07, 7.69], ['round', -1.37, 0.42, 0.35, 0, 6.83, 7.45], ['round', -1.68, 0.23, 0.35, 0, 6.6, 7.22], ['round', -1.99, 0.04, 0.35, 0, 6.36, 6.98], ['round', -2.31, -0.14, 0.35, 0, 6.12, 6.74], ['round', -2.62, -0.33, 0.35, 0, 5.88, 6.5], ['round', -2.93, -0.52, 0.35, 0, 5.65, 6.27], ['round', -3.24, -0.71, 0.35, 0, 5.05, 6.03], ['round', -3.79, -0.44, 0.33, 0, 4.67, 5.41], ['round', -4.04, -0.19, 0.33, 0, 4.3, 5.04], ['round', -4.3, 0.05, 0.33, 0, 3.93, 4.67], ['round', -4.56, 0.29, 0.33, 0, 3.56, 4.3], ['round', -4.81, 0.54, 0.33, 0, 3.19, 3.93], ['round', -5.07, 0.78, 0.33, 0, 2.39, 3.55], ['round', -5.05, 0.47, 0.32, 0, 1.96, 2.74], ['round', -4.95, 0.19, 0.32, 0, 1.53, 2.31], ['round', -4.85, -0.09, 0.32, 0, 1.09, 1.87], ['round', -4.75, -0.38, 0.32, 0, 0.66, 1.44], ['round', -4.65, -0.66, 0.32, 0, -0.12, 1.01], ['round', -4.97, -0.72, 0.3, 0, -0.82, 0.22], ['round', -5.47, -0.62, 0.3, 0, -1.17, -0.48]],
  'm5-root-b': [['round', -0.25, 1.84, 0.59, 0, -1.33, -0.36], ['round', -0.74, 1.53, 0.59, 0, -1.01, -0.04], ['round', -1.24, 1.22, 0.59, 0, -0.69, 0.56], ['round', -1.53, 0.26, 0.54, 0, -0.03, 0.88], ['round', -1.56, -0.27, 0.54, 0, 0.29, 1.48], ['round', -1, -0.98, 0.48, 0, 0.95, 1.8], ['round', -0.62, -1.28, 0.48, 0, 1.27, 2.4], ['round', 0.19, -1.24, 0.43, 0, 1.93, 2.72], ['round', 0.6, -1.11, 0.43, 0, 2.25, 3.32], ['round', 0.98, -0.5, 0.37, 0, 2.91, 3.64], ['round', 1.09, -0.14, 0.37, 0, 3.23, 4.24], ['round', 0.84, 0.43, 0.32, 0, 3.89, 4.56], ['round', 0.64, 0.69, 0.32, 0, 4.21, 5.16], ['round', 0.12, 0.79, 0.27, 0, 4.87, 5.48], ['round', -0.15, 0.77, 0.27, 0, 5.19, 6.08], ['round', -0.45, 0.46, 0.21, 0, 5.85, 6.4], ['round', -0.56, 0.26, 0.21, 0, 6.17, 6.92], ['round', -0.52, -0.01, 0.16, 0, 6.75, 7.4], ['round', -0.39, -0.24, 0.16, 0, 7.23, 7.84], ['round', -0.22, -0.3, 0.1, 0, 7.73, 8.08], ['round', -0.12, -0.3, 0.1, 0, 7.97, 8.32], ['round', -0.03, -0.3, 0.1, 0, 8.21, 8.56]],
  'm5-root-c': [['box', 0, 0, 3.5, 0.6, -1, 4.2]],
```

No solids: hand, lamp, letter, loose, sapling, grass, rose, far forms, oldest. Leaves for the eye: `'m5-tree': [1.4, 2.6, 5.4]`.

## Parts that move

| Part | Belongs to | Where | How |
|---|---|---|---|
| `m5-hand` | `m5-front` | 0, 9.6, 2.42 | its axle is the origin, it points up; turn it round z. Use it twice, the hour hand at size 0.7. The clock stands still until the end |
| `m5-lamp` | a ceiling or gallery | its hook is the origin | hangs 2.4 m down, may swing a few degrees |
| `m5-letter` | the last scene | its middle is the origin | Odila's letter, stands upright, 0.66 x 0.44 m, front +z, gold wax, held by two thin vines |

`m5-chute`: letters fall out at (-0.2, 1.1, 1.5) towards +z.

## Windows (middle, width x height), quiet panes

- `m5-front`: (6 and -6, 2.5, 2.06) 1.5 x 2.2
- `m5-wall-high`: (0, 5.1, 0.55 and -0.55) round, 1.9 across

Far forms: `m5-far-front`, `m5-far-tree`. `m5-oldest` is only to be seen from far: stands on y 0, 34 m wide, 47 m high.

## People

- `m5-jorun`: `idle`, `talk`, `wave`. Odila is `odila.glb`.

## The Unopened (boss5.py)

Clips, lengths and measures as in ../regions.md, last chapter. What the game has to know beyond that:

- `m5-arm` (1108 triangles): lying it reaches 8.3 m, its back is 1.1 m high next to the root and 0.7 m further out; standing 6 m. The sweep
  starts at -x and ends at +x; `sweep` begins exactly where `wind-sweep` ends, `slam` where `wind-slam` ends.
- `m5-heart` (964 triangles and at most 134 for the wax): `it.show('wax-0' to 'wax-3', on)`, only one at a time; all four are visible
  until the first call. The four long ends hang down to 0.3 m over the floor and lie flat beside it in `bow` and `open`.
- `end`: the vines let go one by one from 0.3 to 2.4 s and are small on the floor at the end. The envelope does not grow pale by itself.
- `m5-thorn` (200): origin at the floor, a little of it lies below. `m5-page` (36): flies along +z.
