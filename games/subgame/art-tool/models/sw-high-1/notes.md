# The High Pan · VII

All sixteen GLBs use the same embedded 1024 × 1024 JPEG. Each has one unlit material `set` and one mesh `hard`. Shells are connected surfaces counted after welding coincident positions at UV seams.

| Asset | Near tris | Far tris | Near shells | Far shells | Lowest overlap |
|---|---:|---:|---:|---:|---:|
| sw-winch | 696 | 60 | 5 | 1 | 85% |
| sw-basket | 220 | 44 | 1 | 1 | 92% |
| sw-high-door | 156 | 36 | 1 | 1 | 89% |
| sw-high-leaf | 52 | 12 | 1 | 1 | 94% |
| sw-ring | 136 | 28 | 2 | 2 | 67% |
| sw-broom | 82 | 18 | 1 | 1 | 85% |
| sw-rimrail | 68 | 16 | 1 | 1 | 88% |
| sw-rimgap | 104 | 22 | 3 | 3 | 93% |

Overlap is rounded silhouette intersection over union in six orthographic views, sampled at 600 × 600. Rail ends are intentionally open. The wall, floor, scale figures and vertical ties appear only in the sheet.

## Limitations

The 28-triangle ring keeps a hole, but the outline falls short of 85%. Its plate and link remain separate. The far gap also keeps the slab and two rail ends separate. The far winch loses the spaces inside the trestles. Some brightness change remains on the timber. I have not verified the switch at 45 m in the game engine.

The high latch, stud heads and fourteen turns are painted. The grip turns inwards for clearance. The linen and spare boards remain in the atlas.
