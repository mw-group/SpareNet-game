# Island Air Mail

All 13 GLBs share one embedded 1024 × 1024 sRGB JPEG at quality 100. Each uses one opaque `solid` material with the image on Base Color and `KHR_materials_unlit`. Distinct atlas panels have at least 12 px between them. Symmetric faces and repeating parts reuse the same paint.

## Export checks

The builder reread each GLB and its namesake in `refs/`. Boxes below are measured from vertices in glTF X, Y, Z order, in metres. The error is the largest difference across the six box faces. Origin checks include the local translation, rotation and scale. “Names” covers the object, mesh and material (`hull`, `hull`, `solid`).

| File | Tris / limit | Shells | Box from min to max | Max error (mm) | Origin | Names |
|---|---:|---:|---|---:|---|---|
| bit-clover-nose.glb | 250 / 250 | 1 | (-0.5601, -0.6094, -1.1001) → (0.5601, 0.6094, 1.3999) | 0.0000 | match | match |
| bit-clover-tail.glb | 370 / 370 | 1 | (-1.3198, -0.3999, -1.3428) → (1.3198, 1.3599, 0.9600) | 0.0000 | match | match |
| bit-clover-wing.glb | 160 / 170 | 1 | (-2.3999, -0.0879, -0.7251) → (2.3999, 0.2466, 0.7251) | 0.0000 | match | match |
| bit-pepper-nose.glb | 250 / 250 | 1 | (-0.4399, -0.4521, -1.1001) → (0.4399, 0.4521, 1.3999) | 0.0000 | match | match |
| bit-pepper-tail.glb | 370 / 370 | 1 | (-1.1001, -0.3599, -1.1191) → (1.1001, 1.1440, 0.7998) | 0.0000 | match | match |
| bit-pepper-wing.glb | 160 / 170 | 1 | (-1.8999, -0.0728, -0.6748) → (1.8999, 0.1812, 0.6748) | 0.0000 | match | match |
| bit-walnut-nose.glb | 250 / 250 | 1 | (-1.1499, -1.1797, -1.8999) → (1.1499, 1.1797, 2.2002) | 0.0000 | match | match |
| bit-walnut-tail.glb | 420 / 440 | 1 | (-2.4604, -0.8501, -2.4619) → (2.5347, 2.0400, 1.7598) | 0.0000 | match | match |
| bit-walnut-wing.glb | 160 / 170 | 1 | (-3.8999, -0.1406, -1.2002) → (3.8999, 0.3120, 1.2002) | 0.0000 | match | match |
| bit-wheel.glb | 288 / 290 | 1 | (-0.0801, -0.2998, -0.2998) → (0.1646, 0.8081, 0.2998) | 0.0000 | match | match |
| prop2.glb | 356 / 360 | 1 | (-0.1201, -0.9468, -0.0498) → (0.1201, 0.9468, 0.0498) | 0.0000 | match | match |
| prop3.glb | 486 / 490 | 1 | (-1.0015, -0.6074, -0.0498) → (0.9956, 1.1470, 0.0498) | 0.0000 | match | match |
| prop4.glb | 486 / 490 | 1 | (-0.8311, -0.5098, -0.0498) → (0.8252, 0.9473, 0.0498) | 0.0000 | match | match |

After joining identical positions across UV seams, each model has one closed shell, consistent winding and no intersections between disjoint triangles. The shortest mesh edge in the set is 14.27 mm. Disjoint triangles also passed a 10 mm clearance test. All files have normals and UVs. None contains vertex colours, lights, cameras, morphs or Draco compression.

The three propellers have their shaft centres at the local origin. The reference for `prop4` has three blades and ivory tips. This version keeps both.

## Limitations

The intake recesses and bolt heads lose depth when viewed edge-on. The finest tread marks and rivets soften at a distance. The wheel and strut are a fixed crash fragment.

## Rebuild

Run `node blender.mjs make.py` here. The script generates the paint, builds the meshes, writes the files, checks them and renders the sheet. Use `node blender.mjs make.py -- refs` to see the originals. The `-- verify` option tests reimport in Blender.

Shared JPEG SHA-256

`4f56f2cf958ab29519ddd144ebb821a7373b5aabc02a245006c80ca3cdc0d788`
