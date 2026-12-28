# Ines

5,422 triangles in 1 connected, closed shell after welding UV splits. Height 1.564941 m. One embedded 1024 × 1024 JPEG supplies the base colour. All highlights and shadows are painted into it.

## GLB comparison

Read back both files. Both have the mesh `body` and material `wax`. Both use the same seven bones (hips, chest, head, armL, armR, legL, legR). Parentage, rest transforms and inverse bind matrices match. The ten actions match in name, channel targets, interpolation, sample times and values. The lengths below run from time zero to the last sample, in seconds.

| Action | Reference | Delivered |
| --- | ---: | ---: |
| cheer | 1.791667 | 1.791667 |
| fish | 3.791667 | 3.791667 |
| pick | 0.625000 | 0.625000 |
| reel | 1.041667 | 1.041667 |
| sit | 4.041667 | 4.041667 |
| stand | 3.791667 | 3.791667 |
| talk | 2.541667 | 2.541667 |
| walk | 0.708333 | 0.708333 |
| wave | 2.541667 | 2.541667 |
| work | 1.125000 | 1.125000 |

## Art notes

I interpreted the tan front panel as a gardener’s apron pocket and repeated the gold flower clip in its embroidery. The fingers still read as a group from behind. I’d like a softer bend at the shoulders when both arms go up.

Rebuild with `node blender.mjs make.py` from the project folder. The script bakes the texture, exports the skinned mesh, preserves the reference animation samples, reads back the GLB and renders the sheet.

## Export checks

The closest of the 59 UV islands are 9.06 pixels apart. No same-facing surfaces within 4 mm were detected in the rest mesh. I found no intersections between non-adjacent triangles in 538 playback frames checked at 24 fps.
