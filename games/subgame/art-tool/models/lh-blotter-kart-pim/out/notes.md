# Pim

3,478 triangles · 3 closed shells · one embedded 1024 × 1024 RGB JPEG · `solid`

Pim, including the gloves and scarf, is one continuous surface. The spool, cockpit and steering wheel form the second shell. The bumper frame is the third. The atlas uses 82.4% of its area with a 9 px minimum gap between islands. At most 3 bones influence a vertex.

## File comparison

The build compared `refs/kart-pim.glb` with `out/lh-blotter-kart-pim.glb` after export. The hierarchy, rest transforms, inverse bind matrices, animation targets, interpolation, sample times and sampled values match exactly.

| Item | Reference | Export |
|---|---|---|
| Bones | `cart`, `body`, `head`, `armL`, `armR` | `cart`, `body`, `head`, `armL`, `armR` |
| Mesh | `body` | `body` |
| Height | 1.6796875 m | 1.6796875 m |

| Action | Reference start–end (s) | Export start–end (s) | Length in both (s) |
|---|---|---|---|
| `air` | 0.00000–0.37500 | 0.00000–0.37500 | 0.37500 |
| `cheer` | 0.04167–1.12500 | 0.04167–1.12500 | 1.08333 |
| `hit` | 0.04167–1.45833 | 0.04167–1.45833 | 1.41667 |
| `idle` | 0.04167–2.79167 | 0.04167–2.79167 | 2.75000 |
| `lean` | 0.04167–1.29167 | 0.04167–1.29167 | 1.25000 |

## What still bothers me

At full lean the gloves slide across the wheel and can clip the rim. The fingertips press into the cap during the cheer. On hard hits the torso can clip the seat and the scarf can clip the cap.

Rebuild from this folder with `node blender.mjs make.py`. The build uses the installed Python 3, NumPy and Pillow to assemble the sheet from Blender renders.
