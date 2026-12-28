# Tallow  /  First-person set

Measurements read back from the GLBs. Dimensions are in metres, in glTF X, Y, Z order. Shells are counted per object after welding identical positions across UV seams.

| File | Triangles / limit | Shells | gun + gun-light + hands | Largest size change |
|---|---:|---:|---|---:|
| hold-arc.glb | 5506 / 5600 | 19 | 12 + 5 + 2 | 0.00% |
| hold-coach.glb | 3704 / 3840 | 7 | 4 + 1 + 2 | 0.00% |
| hold-pistol.glb | 2726 / 3260 | 8 | 6 + 1 + 1 | 0.00% |

| Bounds | Minimum | Maximum | Dimensions |
|---|---|---|---|
| arc ref | (-0.3081, -0.5257, -0.8684) | (0.1776, 0.2498, 0.4310) | (0.4858, 0.7755, 1.2994) |
| arc new | (-0.3081, -0.5257, -0.8684) | (0.1776, 0.2498, 0.4310) | (0.4858, 0.7755, 1.2994) |
| coach ref | (-0.3082, -0.5252, -0.7787) | (0.1793, 0.1233, 0.6800) | (0.4874, 0.6485, 1.4587) |
| coach new | (-0.3082, -0.5252, -0.7787) | (0.1793, 0.1233, 0.6800) | (0.4874, 0.6485, 1.4587) |
| pistol ref | (-0.0583, -0.4387, -0.7786) | (0.1779, 0.1120, 0.4120) | (0.2362, 0.5507, 1.1906) |
| pistol new | (-0.0583, -0.4387, -0.7786) | (0.1779, 0.1120, 0.4120) | (0.2362, 0.5507, 1.1906) |

All three pairs match on node, mesh data and material names. Each has the same identity transforms and origin (0, 0, 0) as its source. Muzzles point along +Z in glTF, equivalent to Blender −Y.

| Object | Mesh data | Material |
|---|---|---|
| gun | gun | solid |
| gun-light | gun.001 | lit_shine |
| hands | hands | wax |

One byte-identical 1024 × 1024 JPEG at quality 98, with 12 px between packed regions. Shared patterns include the hands, sleeves, and trigger guards. Each primitive has positions, normals and one UV set. No vertex colors.

JPEG SHA-256  `7567de4b9be6a1015a9aaa8a54a212cc1761a57aec6a2ffcf871244b3d041eec`

The box comparison uses each complete model. To keep the pistol sight substantial at close range, I widened it from 6 to 12 mm. The sight and other individual fittings keep their roles but their local bounds differ slightly.

## Art notes

At very close range the curled fingertips still have angular sides. The smallest dial marks and cuff stitching soften with mipmapping. The light and metal reflections are fixed in the paint.

Rebuild with `node blender.mjs make.py`. Reference renders use `node blender.mjs make.py refs`. Reimport checks use `node blender.mjs make.py imports` and `node blender.mjs make.py clearance`.
