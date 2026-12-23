# The courier

| File | Body | Opener | Total triangles |
| --- | ---: | ---: | ---: |
| courier.glb | 5,806 | 180 | 5,986 |
| courier-far.glb | 810 | 180 | 990 |

Both use the same embedded 1024 × 1024 base colour PNG. The body has three connected components before UV splits. The figure is continuous from boots to beret. The cape and satchel are separate. Only the original opener retains vertex colours.

Both files match all 27 reference action names, durations and original keys. The four turnaround views omit the opener so the hands are visible. The motion views include it.

**Limitations**  
The original blade path crosses the beret in glide and can clip the hair or clothes in other motions. The far mesh gives up some curl and fingertip definition. The double-sided cape shows the emblem on its underside, too.

Rebuild with `node blender.mjs make.py` from the courier folder.
