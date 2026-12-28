# Low tide · man1a

5,596 triangles, 2,800 geometric vertices and 1 connected shell including hair and fingers. The rest surface is closed with no intersecting nonadjacent triangles. Height is 1.756348 m, matching the source span. The old soles were 6.84 mm above zero. The new soles sit at zero.

One embedded 1024 × 1024 quality-99 JPEG supplies the base colour of `wax`. The 40 UV islands occupy 81.1% of the atlas with a minimum gap of 11.0 pixels. Normals and UVs are present. Maximum joint influences per vertex are 4.

## GLB comparison

Read both files after export. The single mesh `soft` and material `wax` match. All 14 joint names, node transforms, parent links and inverse bind matrices match.

`hips`, `chest`, `head`, `tail`, `armL`, `foreL`, `handL`, `armR`, `foreR`, `handR`, `legL`, `shinL`, `legR`, `shinR`

All 13 sampled actions match by name, start, end and channel. The time and value arrays are byte-identical. Times below are seconds on the original timeline.

| Motion | Source end | Export end | Keyed span in both |
| --- | ---: | ---: | ---: |
| block | 0.875000 | 0.875000 | 0.875000 |
| cheer | 1.125000 | 1.125000 | 1.083333 |
| clap | 1.291667 | 1.291667 | 1.291667 |
| dive | 1.291667 | 1.291667 | 1.291667 |
| glad | 1.625000 | 1.625000 | 1.625000 |
| idle | 3.291667 | 3.291667 | 3.291667 |
| pass | 0.791667 | 0.791667 | 0.791667 |
| ready | 2.041667 | 2.041667 | 2.041667 |
| run | 0.625000 | 0.625000 | 0.583333 |
| sad | 1.875000 | 1.875000 | 1.875000 |
| serve | 1.458333 | 1.458333 | 1.458333 |
| set | 0.791667 | 0.791667 | 0.791667 |
| spike | 1.125000 | 1.125000 | 1.083333 |

## Remaining compromises

The shoulders narrow at full overhead reach. At 24 Hz I saw the hand or forearm clip the hair or head in `glad`, `serve` and `spike`. The smile stays fixed even in sad. Toe separation is painted.

## Rebuild

Run `node blender.mjs make.py` here. The build uses the reference rig and the generated portrait, then reimports the GLB for the unlit sheet. The turnaround and portrait prompts are in `concept.txt`.
