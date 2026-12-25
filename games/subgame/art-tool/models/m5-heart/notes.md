# The Unopened

| Mesh | Triangles | Connected shells |
| --- | ---: | ---: |
| `letter` | 3,048 | 28 |
| `wax-0` | 208 | 1 |
| `wax-1` | 252 | 2 |
| `wax-2` | 324 | 6 |
| `wax-3` | 168 | 4 |
| All states | 4,000 | 41 |

Show `letter` (node `heart`, as in the reference) with one wax state at a time. The paper and hinged flap form one closed shell. The other 27 shells are four clasping vines, four hanging ends, two roses, sixteen leaves and the small letter. Thorns grow from the vine topology. Counts precede UV splits.

The 538,596-byte GLB uses one `body` material with a 1024 × 1024 base-colour JPEG (278,281 bytes). The 89 UV charts have at least 10 pixels of separation. Rest bounds including vines are 4.06 × 4.50 × 1.27 m, width × height × depth.

All 11 rest transforms, inverse binds and 264 animation channels match the source exactly. Durations in seconds are bow 1.000, end 3.000, hit 0.333, idle 4.000, open 2.400, rain 0.600, up 0.867, wind-rain 1.000. The grey figures on the sheet are 1.6 m tall.

**Limitations**  
The tightest curls still look angular up close. The roots can clip the paper and other vines as the ends swing, especially in the low poses and release. As in the source, the bow takes some tips below floor level. The painted shadows stay in place when the vines let go.

Rebuild from this folder with `node blender.mjs make.py`. The source painting is `pigments.png`. The turnaround is `concept.png`.
