# Rumble · Saturday matinee

5,986 triangles · 1024 × 1024 JPEG · two connected components. The badger, clothes, ears, fingers and tail form one continuous surface. The gold frames form the other.

Height 1.402737 m. The soles sit at zero. Each vertex uses at most 3 bone weights. The single colour texture includes lighting, fur, seams and embroidery.
The UV layout uses 73.3% of the image. The minimum gap between island bounding boxes is 9 px.

## Comparison after export

Read both GLBs and compared their nodes, skin, inverse bind matrices and sampled animation data. All match exactly.

Both files contain mesh `soft` and material `wax`. The same 16 bones appear in the same joint order.

`hips`, `chest`, `head`, `earL`, `earR`, `armL`, `foreL`, `handL`, `armR`, `foreR`, `handR`, `tail`, `legL`, `shinL`, `legR`, `shinR`.

Each action starts at 0.041667 s in both files. The table shows elapsed time from first to last key and the final timestamp used for playback.

| Action | club0 duration (s) | lh-rumble duration (s) | Last key in both (s) | Match |
| --- | ---: | ---: | ---: | --- |
| cheer | 1.000000 | 1.000000 | 1.041667 | Yes |
| clap | 1.250000 | 1.250000 | 1.291667 | Yes |
| glad | 1.666667 | 1.666667 | 1.708333 | Yes |
| idle | 3.250000 | 3.250000 | 3.291667 | Yes |
| ready | 3.000000 | 3.000000 | 3.041667 | Yes |
| sad | 2.583333 | 2.583333 | 2.625000 | Yes |
| throw | 2.250000 | 2.250000 | 2.291667 | Yes |

## Limitations

The raised arms clip the cheek fur and the temples of the glasses in the tightest cheer poses. A sleeve can intersect the shirt at the armpit during ready and throw. The painted smile stays fixed when the head dips in sad.

## Rebuild

Run `node blender.mjs make.py` from the project folder. Use `node blender.mjs make.py -- ref` for the reference turnaround.
