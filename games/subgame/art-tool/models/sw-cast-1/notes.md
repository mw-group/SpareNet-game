# The Cold Foundry

28 GLBs share one byte-identical 1024 × 1024 JPEG, an unlit material named `set` and a mesh named `hard`. Pairs below give near / far. Shells count connected surfaces, including the five dust decals. Overlap is the lowest silhouette intersection over union across nine sampled views, excluding edge-on flats and the open ends of the chain.

| Part | Triangles | Limits | Shells | Overlap |
|---|---:|---:|---:|---:|
| sw-six-1 | 600 / 72 | 600 / 72 | 6 / 6 | 72% |
| sw-six-2 | 500 / 72 | 500 / 72 | 6 / 6 | 75% |
| sw-six-3 | 340 / 60 | 340 / 60 | 6 / 6 | 82% |
| sw-six-4 | 216 / 60 | 220 / 60 | 6 / 6 | 85% |
| sw-six-5 | 120 / 60 | 120 / 60 | 6 / 6 | 86% |
| sw-six-gap | 130 / 50 | 130 / 50 | 10 / 5 | 78% |
| sw-rack | 96 / 20 | 96 / 20 | 1 / 3 | 60% |
| sw-ladle | 228 / 44 | 230 / 44 | 1 / 1 | 91% |
| sw-chain | 148 / 8 | 150 / 8 | 5 / 1 | 49% |
| sw-trim | 92 / 16 | 110 / 16 | 1 / 3 | 86% |
| sw-basin | 100 / 28 | 120 / 28 | 1 / 1 | 97% |
| sw-block | 82 / 16 | 90 / 16 | 1 / 1 | 87% |
| sw-molds | 148 / 28 | 150 / 28 | 1 / 1 | 86% |
| sw-groove | 8 / 8 | 24 / 8 | 2 / 2 | 100% |

## Changes and limits

- The 2 m chain repeat has three whole links and two matching halves. Each end has two open triangular sections. In the hall the first complete link threads the ladle eye.
- The original 8-triangle distant chain is still a solid-looking strip. Its end profile differs from the open links. Switch the entire hanging length together to avoid gaps.
- Overlap stays below 85% on several pairs. The distant chairs lose the openings and the road slabs lose depth. The distant rack drops two brackets and both posts. The gap loses the dust outline.
- The lane stones share a continuous low relief. The second bend is soft up close. The mould partitions are painted.

The sheet uses reimported GLBs. The 1.8 m figures and backdrops belong to the two display scenes. Rebuild with `node blender.mjs make.py`. Paintings and prompts are in `paint/`.

The paintings paint/iron paint/lane paint/lane2 paint/lane3 paint/lead paint/paper paint/stone paint/turnaround lie here as JPEG. The scripts read PNG: before a rebuild turn them back with `sips -s format png x.jpg --out x.png`.
