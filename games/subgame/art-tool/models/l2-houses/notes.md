# Slatemoor

Each GLB embeds the same 1024 × 1024 JPEG, with 5 px of painted padding on each side of each trim. All use mesh `hard` and material `set`. The sheet shows the models at ground level.

| Model | Triangles | Shells |
|---|---:|---:|
| m2-house-a | 1,876 | 16 |
| m2-house-a-far | 118 | 1 |
| m2-house-b | 2,489 | 21 |
| m2-house-b-far | 138 | 1 |
| m2-winder | 2,716 | 2 |
| m2-winder-far | 188 | 1 |
| m2-wheel | 404 | 1 |
| m2-wheel-far | 70 | 1 |
| m2-pump | 1,196 | 2 |
| m2-pump-far | 110 | 1 |
| m2-beam | 248 | 1 |

Shells count connected surfaces after welding coincident positions across UV and normal splits. Each distant model has one closed shell. Near foundations are open underneath.

The longhouse reference omitted the stable door and bench. I put the stable entrance left of the house door and the bench between the front windows.

The far wheel loses the curve of its spokes and the pump loses its separate outlet. The slate pattern repeats most visibly on the longhouse. I checked the switch in still renders. It still needs a moving-camera check in the game.

The paintings foundry joinery quarry lie here as JPEG. The scripts read PNG: before a rebuild turn them back with `sips -s format png x.jpg --out x.png`.
