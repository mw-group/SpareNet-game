# Nils

- 3,494 triangles, 1.39 m, 424,500 bytes.
- One `body` mesh and material. Two closed shells before UV splits. Nils is continuous from soles to bobble. The hazel stick is weighted entirely to `root`.
- One embedded 1024 × 1024 base color JPEG, 244,738 bytes. The 24 UV islands have at least 10 pixels between them.
- The 18 joints, inverse binds and all 162 animation channels match the reference. Idle runs 4 s, talk 2.75 s and wave 1.25 s.

The brim and fingertips still look a little angular up close. At 512 px the smallest fold marks on the letter soften.

Rebuild with `node blender.mjs make.py` from the model folder.
