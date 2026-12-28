# Bathhouse guest

6,460 triangles in 1 closed shell. The mesh has 3,230 welded vertices and 3,795 vertices after UV splits. The sandals and towel match the reference heights of 0.014374 m and 1.474000 m.

One 1024 × 1024 JPEG supplies the base colour of `wax`. The 23 UV islands cover about 86% of the square with at least 9 pixels between islands. Each vertex has at most 4 bone weights.

## File comparison

Both `refs/man0.glb` and `lh-bathhouse.glb` contain the mesh `soft` on `man0`. All 14 joint names, parent relationships, rest transforms and inverse bind matrices match. Both files use the following joint order.

**hips**, **chest**, **head**, **tail**, **armL**, **foreL**, **handL**, **armR**, **foreR**, **handR**, **legL**, **shinL**, **legR**, **shinR**

All 12 sampled motions match by name and length. I also compared the channel definitions and sample buffers byte for byte. Times below are seconds.

| Motion | Reference | Export |
| --- | ---: | ---: |
| back | 0.791667 | 0.791667 |
| cheer | 1.041667 | 1.041667 |
| chop | 0.875000 | 0.875000 |
| clap | 1.291667 | 1.291667 |
| fore | 0.875000 | 0.875000 |
| glad | 1.541667 | 1.541667 |
| idle | 3.291667 | 3.291667 |
| ready | 2.375000 | 2.375000 |
| run | 0.458333 | 0.458333 |
| sad | 1.708333 | 1.708333 |
| serve | 1.291667 | 1.291667 |
| smash | 1.041667 | 1.041667 |

## Limitations

I sized the `handL` grip for a 28 mm handle along the front-to-back axis. There was no bat file to test against. The curled fingers share a web, and the smile stays fixed even during `sad`. The sleeves overlap at deep bends, and the raised arms can clip the head in `cheer`, `glad` and `smash`.

Rebuild with `node blender.mjs make.py` from the model directory. The sheet shows the reimported GLB in Workbench flat texture mode.
