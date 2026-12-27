# The Mud Bed

All 24 GLBs embed the same 1024 × 1024 JPEG. One opaque unlit material `set` on mesh `hard`. Units are metres.

Shell counts include the main surface and ignore UV splits. Only the three hollow designs have open ground edges. The 60 cm mound height includes its 14 cm sprout.

|Asset|Near triangles|Far triangles|Near shells|Far shells|
|---|---:|---:|---:|---:|
|sw-nest-large|300|60|1|1|
|sw-nest-middle|300|60|1|1|
|sw-nest-small|300|60|1|1|
|sw-mound|180|30|1|1|
|sw-tuft-a|46|8|1|1|
|sw-tuft-b|46|8|1|1|
|sw-root-thick|216|40|1|1|
|sw-root-fine|112|24|7|6|
|sw-lampfoot|140|28|1|1|
|sw-sunklead-a|60|12|1|1|
|sw-sunklead-b|60|12|1|1|
|sw-footstone|190|30|1|1|

## Where the change shows

The tuft blades merge at distance. Their silhouettes average about 76% intersection over union in 13 sampled views. The lampfoot also slips just below 85% in some views. The far round weight loses its open eye.

I kept six separate, capped strands for the far fine roots. The shortest seventh strand drops out at 45 m. The branch tips, folded blades and sprout narrow below 4 cm.

Rebuild with `node blender.mjs make.py`. The sheet uses reimported GLBs. The scale figure and surrounding ground and wall only appear in the two scene views.
