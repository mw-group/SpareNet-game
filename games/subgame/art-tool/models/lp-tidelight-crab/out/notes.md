# Tidelight crab

- 1,200 triangles, 1 closed shell and no detached parts. The rest pose measures 2.370 m across and 1.142116 m high.
- One 1024 × 1024 JPEG base colour map, quality 97. The 16 UV islands cover 71.5% of the atlas with at least 12 px between them.
- The `soft` mesh uses `wax` and at most 4 weights per vertex. The shadows and highlights are baked into the colour.

## GLB comparison

Comparing `refs/crab.glb` with `out/lp-tidelight-crab.glb` confirmed that both use `soft` for the mesh and object, `wax` for the material and `crab` for the armature. All eight bone names and local rest transforms match exactly.

`body`, `eyes`, `clawL`, `legsL0`, `legsL1`, `clawR`, `legsR0`, `legsR1`

| Action | Reference keys | Export keys | Duration in both |
| --- | --- | --- | --- |
| `snap` | 0.041667–0.625000 s | 0.041667–0.625000 s | 0.583333 s |
| `walk` | 0.041667–0.625000 s | 0.041667–0.625000 s | 0.583333 s |

Both actions have 15 samples at 24 fps. All source keys match. The exported skin passed intersection checks at rest and at 57 times per action.

The reference faces Blender +Y. To face −Y, the mesh and inverse binds have a 180° turn baked in. The `crab` node carries the same turn to preserve all local bone transforms and keys. The `soft` node has an identity transform.

## Remaining compromise

The near claw hides much of the face in a level profile. The sheet shows that view from slightly above. The original body motion briefly lifts all six feet during `snap`.

Rebuild with `node blender.mjs make.py`.
