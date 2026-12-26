# The Office of Measures

| File | Triangles | Loose shells | Embedded base colour |
| --- | ---: | ---: | --- |
| sw-rule.glb | 492 | 1 | 512 × 512 JPEG |
| sw-plumb.glb | 516 | 4 | 512 × 512 JPEG |
| sw-dial.glb | 420 | 1 | 512 × 512 JPEG |

Each file has its own unlit texture. Shell counts ignore UV splits. The dial grip and strap join the back plate.

Show either `held` (328 triangles, two shells) at the right grip or `line` and `bob` together (103 and 85 triangles, one shell each) at the hero root. Their five matching end vertices share the bob weight. The lead body and steel point measure 20 cm together, with the eye above.

The ten links start at the hero’s bind-pose fist. For straight glTF chains, divide each desired axial stretch by the previous link’s stretch to get local Y scale. Start at 1 and undo the final stretch on the bob. For bends, set joint world matrices before converting to local space.

The held coil still shows corners in close-up. Its five turns use a triangular profile to leave room for the five-sided attack line. The sheet approximates the 5 m view at 155 pixels per metre.

Rebuild from this directory with `node blender.mjs make.py`.
