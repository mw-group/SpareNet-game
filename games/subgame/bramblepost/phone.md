# Bramblepost on phones

What a region may cost, and what helped in the other 3D games of the site. Written by the one who builds region 4; measured numbers of the
regions stand at the end.

## Limits, landscape 844 x 390, CPU slowed 4 times

| | aim | not more than |
|---|---|---|
| draws in one frame | 90 | 130 |
| triangles in one frame | 70 000 | 110 000 |
| script in one frame | 8 ms | 11 ms |
| a single long frame while walking | 40 ms | 80 ms |

The engine alone takes about 6 ms of the script at this speed. Draws and triangles can be trusted; the time swings by a quarter between runs.

## What costs most, in this order

1. **Many small things.** Every `stage.add` that is visible is a draw, and a file with three materials is three draws. A file of several materials
   worked into a model (`g.model(name, [{ kind: 'glb', name }])`) is one.
2. **Figures with bones** are always drawn, also behind the eye, and moved on the processor. Hide them by distance. No more than six awake at a time.
3. **Changing the model of a thing** costs much more than moving it. For what changes often keep one hidden thing for each state.
4. **Writing the same value again** (`visible`, `scale`) is not free either: `show()` in scene.ts writes only what changes.

## Rules for a region

- What does not move belongs into BUILT or `nature`: it is then drawn with its cell. Only what moves, turns or changes gets a thing of its own.
- A thing of its own is shown by distance **and** by `s.seen(x, z, r)`: small things to 80 m, large ones to 170 m.
- Several still things at one place that come and go together are one model: benches with their bags, snow on a roof, crates before a door.
- Long thin things (ropes, tracks, nets) are one model for the whole region, not one for each piece.
- Every house and every tree needs a far form of 20 to 60 triangles. Trees of one wood stand close, with open land between the woods.
- `plant`: not more than one plant for each 3 square metres; a plant that is common has 60 triangles or fewer, one of 200 stays seldom.
- See-through paint (fog banks, puffs, glass) covers the picture again and again. Not more than four of them near the eye.
- Nothing is built while one walks that takes longer than 10 ms: the cells and the turf are built one at a time already.

## Numbers

