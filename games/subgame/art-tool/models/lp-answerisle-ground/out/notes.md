# Island ground set

All 15 GLBs share a byte-identical **1024 × 1024 JPEG** at quality 98. The atlas has 12 px between distinct painted regions. Repeated leaves and flowers reuse UVs. Colour comes from the unlit base texture alone.

## Export checks

Each row compares the exported GLB with its file in `refs/`. A pass covers the object and mesh name `hard`, material `solid`, identity transform at the same origin, and all six box limits. Dimensions are Blender X × Y × Z in metres. Error is the largest relative change on any axis. Shell counts join vertices split only at UV seams.

| File | Triangles / cap | Shells | Dimensions (m) | Error | Match |
|---|---:|---:|---|---:|---|
| posy0 | 330 / 330 | 6 | 0.858 × 0.808 × 0.275 | 0.00% | pass |
| posy1 | 330 / 330 | 6 | 1.053 × 0.523 × 0.312 | 0.00% | pass |
| posy2 | 272 / 280 | 13 | 1.122 × 0.998 × 0.220 | 0.00% | pass |
| posy3 | 168 / 170 | 4 | 0.722 × 0.404 × 0.487 | 0.00% | pass |
| tuft0 | 277 / 280 | 3 | 0.604 × 0.475 × 0.384 | 0.00% | pass |
| tuft1 | 277 / 280 | 3 | 0.604 × 0.475 × 0.384 | 0.00% | pass |
| tuft2 | 147 / 170 | 1 | 0.604 × 0.367 × 0.384 | 0.00% | pass |
| tuft3 | 147 / 170 | 1 | 0.604 × 0.367 × 0.384 | 0.00% | pass |
| edge0 | 150 / 160 | 3 | 0.933 × 0.312 × 0.302 | 0.00% | pass |
| edge1 | 150 / 160 | 3 | 0.938 × 0.295 × 0.305 | 0.00% | pass |
| edge2 | 150 / 160 | 3 | 0.910 × 0.278 × 0.292 | 0.00% | pass |
| edge3 | 150 / 160 | 3 | 0.907 × 0.271 × 0.288 | 0.00% | pass |
| bed0 | 238 / 240 | 1 | 1.340 × 1.340 × 0.276 | 0.00% | pass |
| bed1 | 238 / 240 | 1 | 1.340 × 1.340 × 0.276 | 0.00% | pass |
| reed | 380 / 380 | 11 | 0.829 × 0.493 × 1.469 | 0.00% | pass |

Blender 5.1 reimported all files. Each has one mesh, normals and one UV set. The shortest edge measures 19.9 mm. Triangle checks found no crossings or gaps under 5 mm between disjoint faces pointing the same way. Roots and bed skirts end open at or below ground level. The sheet adds ground shadows for presentation.

**What still shows** — The winter berries have faceted outlines up close. The smaller petal veins and seed speckles fade at 12 m.

Atlas SHA-256 `ef3d24c6f13259721a7025b3efb66accd674149dd8344455ed894fed0b079918`
