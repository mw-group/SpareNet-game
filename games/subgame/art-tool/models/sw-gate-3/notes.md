# Weighing Gate · Pass furnishings

All 22 files embed the same 1024 × 1024 JPEG. Each contains one unlit, double-sided material `set` on one mesh `hard`. Shells are connected components before splitting UVs and normals.

Part | Near tris | Far tris | Near shells | Far shells | Lowest overlap
--- | ---: | ---: | ---: | ---: | ---:
sw-sign | 86 | 12 | 4 | 3 | 62%
sw-chest | 126 | 12 | 2 | 1 | 87%
sw-ladder | 72 | 8 | 7 | 4 | 47%
sw-rail | 96 | 12 | 1 | 6 | 56%
sw-basket | 192 | 24 | 7 | 7 | 81%
sw-bridge | 148 | 20 | 12 | 5 | 65%
sw-pan | 388 | 38 | 5 | 1 | 94%
sw-gateleaf | 168 | 12 | 1 | 1 | 86%
sw-counter | 192 | 24 | 7 | 1 | 89%
sw-eaves | 80 | 12 | 1 | 3 | 70%
sw-burden | 88 | 12 | 3 | 1 | 71%

Overlap is silhouette intersection divided by union, rounded to the nearest percent, at the worst of nine sampled angles. The four modular pairs have matching open ends within each level of detail. Near UV density by triangle area is at least 100 px/m.

## Remaining compromises

The 50 m switch is most visible on the ladder and rail. The far ladder keeps two rungs. The far sign, ladder, rail, basket, bridge and eaves use open faces or multiple shells to preserve gaps under the triangle caps. Distant ropes flatten to strips. Seven pairs fall below 85% in some views. The bottom of the platform stays open at ground depth.

Up close, the quartered paving repeats around the lead disc. Links are painted on solid bent straps. The amber is baked into the sack opening and casts no light.

Rebuild from the project folder with `node blender.mjs make.py`. The original paintings and built-in image prompts are in `paint/`.

The paintings paint/concept paint/fibre paint/metal paint/stone paint/timber lie here as JPEG. The scripts read PNG: before a rebuild turn them back with `sips -s format png x.jpg --out x.png`.

- `sw-ladder-far.glb` is a copy of `sw-ladder.glb` (72 triangles): the form with 8 triangles had rungs like thorns. After building the set again, copy it again.
