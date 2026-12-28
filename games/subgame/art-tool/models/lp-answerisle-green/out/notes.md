# Island orchard

All 11 exports use the same embedded 1024 × 1024 JPEG at quality 98. The build compared the image bytes in each GLB. Repeated tufts and wood sections reuse paint on the atlas. Distinct paint regions have at least 12 pixels between their UVs.

## Reference comparison

The build read each finished GLB and its namesake in `refs/`. Object and mesh names, material names and origins match in every pair. The two box corners below are common to both files at the precision shown, in metres in glTF X, Y, Z order. Y is up. Error is the largest relative difference in width, height or depth.

| Model | Triangles / limit | Shells | Mesh / material | Origin | Minimum | Maximum | Error |
|---|---|---|---|---|---|---|---|
| leaf0 | 678 / 680 | 1 | soft / wax | 0, 0, 0 | -1.0752, -0.2593, -0.9463 | 1.0537, 2.8496, 0.9629 | 0.0000% |
| leaf1 | 678 / 680 | 1 | soft / wax | 0, 0, 0 | -1.0752, -0.2593, -0.9463 | 1.0537, 2.8496, 0.9629 | 0.0000% |
| leaf2 | 678 / 680 | 1 | soft / wax | 0, 0, 0 | -1.0752, -0.2593, -0.9463 | 1.0537, 2.8496, 0.9629 | 0.0000% |
| leaf3 | 668 / 680 | 1 | soft / wax | 0, 0, 0 | -0.9238, -0.2817, -0.2764 | 0.8867, 2.3081, 0.3193 | 0.0000% |
| bush0 | 330 / 360 | 1 | soft / wax | 0, 0, 0 | -0.6802, -0.0635, -0.4414 | 0.6689, 0.7754, 0.6641 | 0.0000% |
| bush1 | 330 / 360 | 1 | soft / wax | 0, 0, 0 | -0.6802, -0.0635, -0.4414 | 0.6689, 0.7754, 0.6641 | 0.0000% |
| bush2 | 330 / 360 | 1 | soft / wax | 0, 0, 0 | -0.6802, -0.0635, -0.4414 | 0.6689, 0.7754, 0.6641 | 0.0000% |
| bush3 | 330 / 360 | 1 | soft / wax | 0, 0, 0 | -0.6802, -0.0635, -0.4414 | 0.6689, 0.7754, 0.6641 | 0.0000% |
| pine0 | 596 / 600 | 1 | soft / wax | 0, 0, 0 | -1.1279, -0.2808, -0.5581 | 1.0532, 3.0522, 0.7690 | 0.0000% |
| pine3 | 728 / 730 | 1 | soft / wax | 0, 0, 0 | -1.1196, -0.2563, -0.5674 | 1.0396, 3.0874, 0.7559 | 0.0000% |
| fruit | 498 / 550 | 1 | soft / wax | 0, 0, 0 | -0.7290, -0.2202, -0.6069 | 0.7163, 1.7070, 0.6016 | 0.0000% |

After welding identical positions across UV seams, each model has one closed surface. The checks found no intersecting nonadjacent faces or gaps under 5 mm between disjoint triangles. Each export has normals and one UV set. The sheet shows the above-ground portion of the unlit models. The roots below ground remain in the files.

## Finish

The fruit tree keeps its plain green crown. Its reference has no visible fruit. Up close, the repeated flower pairs on the bushes and the angles of the winter twigs are the details I would refine further.

Rebuild and run the checks with `node blender.mjs make.py` in the project folder.
