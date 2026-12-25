# The paper owl

- 2,654 triangles in one skinned mesh, 378,384 bytes in the GLB
- Two connected shells before UV and material splits. The crown, thorns and leaves form one. The owl, wings, tail and feet form the other.
- One embedded 512 × 512 base colour JPEG, 168,082 bytes. The 25 UV islands have at least 9 pixels between them.
- The rest pose stands 1.569 m high with a 3.191 m wingspan.
- All 11 actions match the reference durations, sample times and values. The beak tip follows `mouth` with a softer blend into the cheeks.

The innermost wing folds still look angular in profile. At 12 m the little ink marks disappear before the seal and stamp frames do.

Rebuild with `node blender.mjs make.py`. The built-in image tool made `turnaround.png` from `concept-prompt.txt`. The bake uses this painting and the new mesh.
