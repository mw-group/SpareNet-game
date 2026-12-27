# Doorkeeper · table

One 6.00 s loop at 30 fps, with 181 linear keys per bone including the closing pose. His shoulders rise 10.6 mm as he breathes in. The tip of his nose drops 35.7 mm to frame 115, then rises again. The parcel moves at most 0.87 mm.

## Asset

3,392 triangles, one 1024 × 1024 unlit JPEG and 4 connected shells after joining UV seams (keeper, towel, duster, parcel). The original mesh buffers, skin, image and inverse binds match byte for byte. All 32 joints retain their hierarchy and rest transforms. Only the clip changed. The table and bowl are staging boxes in the pictures.

## Checks on the saved GLB

All 181 frames and three intermediate samples per interval gave 721 poses.

| Test | Result |
| --- | --- |
| Root and game travel | Both zero throughout |
| Maximum boot drift from start, left / right | 0.00042 / 0.00029 mm |
| Lowest vertex | 0.30 mm above ground |
| Rear fold under seat | 0.42–0.88 mm above ground |
| Nearest glove vertices to coat, left / right | 0.98–1.07 / 1.55–1.72 mm |
| Knee flexion, left / right | 10.47° / 11.81° |
| Elbow flexion, left / right | 94.48–98.25° / 90.32–94.26° |
| Reversed knee or elbow bends | 0 by signed pole test |
| Nonadjacent triangle crossings, including limbs against trunk, parcel and staging boxes | 0 |
| Loop seam, maximum vertex position and velocity mismatch | 0 mm and 0 mm/s |
| Warning, hit and striking speed | No attack in this loop |

## Review

Three passes of twelve views per angle. I straightened the back, lowered the coat to the ground and adjusted the wrists for lap contact. The left towel still flares out more than I would like because it is weighted entirely to the forearm.
