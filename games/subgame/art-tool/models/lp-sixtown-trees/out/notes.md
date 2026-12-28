# Six Town · Scenery

| File | Triangles / limit | Shells | Shortest edge (mm) |
|---|---:|---:|---:|
| tree0 | 984 / 990 | 1 | 12.0 |
| tree1 | 936 / 990 | 1 | 10.3 |
| tree2 | 912 / 990 | 1 | 16.7 |
| tree3 | 1008 / 1070 | 1 | 12.9 |
| tree4 | 784 / 830 | 3 | 16.3 |
| tree5 | 1330 / 1610 | 1 | 11.9 |
| cloud | 1152 / 1170 | 1 | 14.0 |

Shells are counted after welding equal positions. The mushrooms are three separate shells. The cottage has one body and six inset panes. They close into one shell across the material boundary. All files pass the closure, winding, intersection, 5 mm clearance and UV overlap checks.

## Atlas

All seven files embed the same 1024 × 1024 JPEG at quality 98. Each unlit material uses only base colour. UV charts have 10 px gutters. The apple and cherry trees share their bark chart.

JPEG SHA-256  e07ef68dafd11821ce2835d8ab93773b911975a3e6f69d497e32217a7c91f4dc

## Read-back comparison

The script compared original and exported GLBs. Identity means an origin of (0, 0, 0), no rotation and unit scale in both. Front is Blender −Y, exported as glTF +Z.

| File | Object / mesh / material | Names | Transform |
|---|---|---|---|
| tree0 | `soft` / `soft` / `wax` | match | identity |
| tree1 | `soft` / `soft` / `wax` | match | identity |
| tree2 | `soft` / `soft` / `wax` | match | identity |
| tree3 | `soft` / `soft` / `wax` | match | identity |
| tree4 | `soft` / `soft` / `wax` | match | identity |
| tree5 | `hard` / `hard` / `solid` | match | identity |
| tree5 | `hard-light` / `hard.001` / `lit_shine` | match | identity |
| cloud | `soft` / `soft` / `wax` | match | identity |

Blender XYZ bounds in metres apply to both versions. Δ measures the largest difference before rounding.

| File · object | Minimum XYZ | Maximum XYZ | Δ mm |
|---|---|---|---:|
| tree0 · soft | -0.35784 -0.29015 -0.08191 | 0.34897 0.34661 0.93930 | 0.0000 |
| tree1 · soft | -0.32352 -0.14700 -0.14348 | 0.32362 0.14592 0.88501 | 0.0000 |
| tree2 · soft | -0.38463 -0.35255 -0.07265 | 0.38470 0.34948 0.93537 | 0.0000 |
| tree3 · soft | -0.36336 -0.34591 -0.15718 | 0.36372 0.36377 0.91963 | 0.0000 |
| tree4 · soft | -0.32355 -0.34776 -0.10512 | 0.35978 0.37054 0.71211 | 0.0000 |
| tree5 · hard | -0.39075 -0.34400 0 | 0.39075 0.35885 0.88400 | 0.0000 |
| tree5 · hard-light | -0.31800 -0.29200 0.22200 | 0.31800 0.29200 0.35200 | 0.0003 |
| cloud · soft | -1.43588 -0.61358 -0.52630 | 1.50010 0.82545 0.71892 | 0.0000 |

## Art review

The roots and stem bases continue below zero as in the originals. The sheet shows the visible part above ground. The apples still show some facets up close, and the smallest blossoms lose their gold centres at phone scale.

## Rebuild

`node blender.mjs make.py` rebuilds and checks the set. `tmp/turn.png` shows all six views, and `tmp/distance.png` shows a 10 m perspective view.
