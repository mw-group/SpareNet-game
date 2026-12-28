# Blotter

3,438 triangles · one 1024 × 1024 RGB JPEG · 3 weights maximum per vertex  
11.0 px minimum UV gap · 60.5% atlas coverage before padding

One continuous welded shell. Counted per mesh, `body` has 1 shell and `cart-light` has 4 inserts (display, two headlamps and aerial tip). Their boundary positions and weights match. The wheels stay external.

## Comparison with `refs/kart-bolt.glb`

- Bone names match in both files — `cart`, `body`, `head`, `armL`, `armR`.
- Mesh names match in both files — `body`, `cart-light`.
- Both use `solid` and `lit_shine` for those meshes. The hierarchy, rest transforms, inverse bind matrices, animation channels, interpolation and all sample times and values match.
- Both span 0.229980 to 1.734863 m vertically in the rest pose, including the same clearance for the wheels.

| Action | kart-bolt length (s) | lh-blotter length (s) | First to last key (s), both |
|---|---:|---:|---:|
| air | 0.375000 | 0.375000 | 0.000000 – 0.375000 |
| cheer | 1.083333 | 1.083333 | 0.041667 – 1.125000 |
| hit | 1.416667 | 1.416667 | 0.041667 – 1.458333 |
| idle | 2.750000 | 2.750000 | 0.041667 – 2.791667 |
| lean | 1.250000 | 1.250000 | 0.041667 – 1.291667 |

## Art review

The hands lift less than I'd like in `cheer`. I blended the glove weights toward the kart to avoid clipping the head and steering wheel.
