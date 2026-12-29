# Marksman · CV COP 3

| File | Triangles | Loose shells | Embedded maps |
| --- | ---: | ---: | --- |
| cv-cop-3.glb | 38,016 | 123 | body and head, 3 × 4096² each |
| cv-cop-3-far.glb | 8,919 | 58 | body, 3 × 1024² |

Shells count connected surfaces after welding exact UV and material splits. The main surface runs from the soles through the fingers to the crown (21,220 triangles). Hardware, straps, pockets and laces account for the separate pieces. The figure is 1.78 m to the crown and 1.800 m over the headset. Both exports use metres and Y up.

The maps are sRGB base color, +Y tangent normal and packed linear occlusion / roughness / metallic in RGB. All are JPEG quality 95. Wear uses high-surface curvature and finite-distance contact shading.

## Rig check

`verify.py` compared the exported binary files with `refs/cv-moves.glb`. Both match all 40 joint names, hierarchy, rest transforms and inverse bind matrices. All 42 action names and durations match on the master. The largest duration difference is 0 seconds. The channel targets, times and values also match sample for sample. The far file has no animations.

## Review

Two frames per action were inspected with a temporary rifle on `hold.R`. The rifle appears only in previews. The bottom rows show run-f, crouch-f, rifle-fire, rifle-reload, work, out-back, glad and stand-1 in reading order.

Across 3,054 frames at 60 Hz, the deepest measured strap or webbing vertex inside the vest was 12.6 mm. This nearest-surface check does not certify every 4 mm clearance or every layer contact.

The inner elbow and trouser seat still compress in extreme poses. Eye detail relies on the color projection.
