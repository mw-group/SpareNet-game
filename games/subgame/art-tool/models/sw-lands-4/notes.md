# Dropfields and Pillar

| File | Triangles | Closed shells | Embedded JPEG |
|---|---:|---:|---|
| sw-crest-a.glb | 260 | 4 | drop.jpg |
| sw-crest-a-far.glb | 80 | 4 | drop.jpg |
| sw-crest-b.glb | 260 | 4 | drop.jpg |
| sw-crest-b-far.glb | 70 | 4 | drop.jpg |
| sw-bracing.glb | 420 | 11 | shaft.jpg |
| sw-bracing-far.glb | 140 | 11 | shaft.jpg |

Both atlases are 1024 × 1024. Each file contains one unlit material `set` and one mesh `hard`. Each full timber shares a closed surface with its footing. Four timbers have lost their upper sections.

## JPEG verification

The image buffer extracted from each GLB matched its assigned source file byte for byte. SHA-256 values apply to both the source and each listed copy.

- `drop.jpg` in all four crest files  
  `3d621c8492ccafb751393e070300027723deeb2047d238702938c4b2b5f16f3b`
- `shaft.jpg` in both bracing files  
  `00cd75e8e304343bdb3796b0c73a51829055bbfa7981705503e09a3699c101a4`

## Distance checks

| Pair | Lowest silhouette overlap | Mean brightness near / far |
|---|---:|---:|
| Crest A | 86.19% | 79.8 / 77.9 |
| Crest B | 85.77% | 75.6 / 73.8 |
| Bracing | 85.70% | 69.3 / 67.2 |

Overlap is intersection over union of orthographic silhouettes from the exported geometry, sampled at 1,261 directions per pair in 5° increments. Brightness is unlit luma out of 255 averaged over eight azimuths. The sheet uses the far crests for the 60 m view.

The far bed loses some of the arch and the stone feet become angular wedges. These are the changes I notice most. The far models also run slightly darker. I could not check the 45 m switch in the live game.

## Rebuild

Run `node blender.mjs make.py`, then `python3 sheet.py` and `python3 audit.py 5` from the workspace. The sheet and audit read the GLBs directly.
