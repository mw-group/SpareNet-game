# Duty pistol

| Asset | Triangles | Mesh objects | Closed shells |
| --- | ---: | ---: | ---: |
| vm-pistol-duty | 22,010 | 8 | 8 |
| w-pistol-duty | 6,538 | 1 | 8 |

Both files share byte-identical 4096 × 4096 JPEGs at quality 95 for base colour, tangent normal (+Y) and occlusion / roughness / metallic (RGB). The slide has 146 px/cm along its length and the rear plate has 294 px/cm. The 42 UV islands have at least 18 px of separation. The frame, trigger guard and grip form one shell. The seven others are the slide, barrel, trigger, magazine, lamp and two sights.

The high mesh has 66,314 triangles. Surface normals, curvature and ambient occlusion come from that mesh. Procedural paint masks, fine height detail and three original material paintings supply the wear, grip texture and surface variation.

The world origin is in the grip. Both versions have an overall length of 201.9 mm from the lamp rim to the magazine heel. The view origin is the eye. The 49 joints keep the police arm rig’s names and rest transforms. Each weapon vertex follows one joint. The sleeve and glove meshes appear only in the preview.

## Actions

Times are in seconds at 30 fps. Frame numbers start at zero. Magazine out marks clearance of the well. Magazine in marks full seating. Ready marks the return to a firing pose.

| Action | Length | Loop | Magazine out | Magazine in | Ready |
| --- | ---: | :---: | ---: | ---: | ---: |
| idle | 3.000 | yes | — | — | 0.000 (F0) |
| run | 0.600 | yes | — | — | — |
| draw | 0.700 | no | — | — | 0.700 (F21) |
| away | 0.400 | no | — | — | — |
| fire | 0.467 | no | — | — | 0.467 (F14) |
| aim-in | 0.200 | no | — | — | 0.200 (F6) |
| aim-idle | 2.000 | yes | — | — | 0.000 (F0) |
| aim-fire | 0.500 | no | — | — | 0.500 (F15) |
| reload | 2.300 | no | 0.567 (F17) | 1.700 (F51) | 2.300 (F69) |
| reload-empty | 2.533 | no | 0.567 (F17) | 1.700 (F51) | 2.533 (F76) |
| look | 3.000 | no | — | — | 3.000 (F90) |

The empty reload holds the slide open from F2 through F59 and closes it at F61. Both reloads exchange the magazine below the frame and reuse its mesh. The lamp is shown switched off.

## Remaining compromises

The support glove compresses against the firing fingers during the return to a two-handed grip. The world model loses some roundness at the lamp rim in extreme close-up.

Rebuild with `node blender.mjs make.py`. Append `-- reel` to render the full action check into `tmp/`.
