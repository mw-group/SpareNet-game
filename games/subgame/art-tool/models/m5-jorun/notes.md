# Jorun, the last courier

- 3,498 triangles in one skinned mesh, 434,384 bytes total.
- Two closed shells before UV splits. The figure includes the braid, coat, hands and boots. The satchel and letters form the second shell.
- One 1024 × 1024 base colour JPEG, 247,612 bytes. Minimum UV island gap is 9 pixels.
- All 18 bones and 162 animation channels match the reference. Loop lengths are idle 4 s, talk 2.75 s and wave 1.25 s.

At close range the nape still shows a few facets. At 512 pixels the finer strands merge and the horn stamps lose definition. The braid moves with the head and chest, with little independent swing.

Rebuild with `node blender.mjs make.py` in the project folder.
