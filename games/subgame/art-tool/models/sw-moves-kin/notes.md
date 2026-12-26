# The Household · Second shape

**62 new clips** at 30 fps, baked from the two-link IK rig with linear keys and extra samples through contact. Root stays at zero. The reference nodes, meshes, skin, inverse binds, material and embedded 512 × 512 JPEG are unchanged. The original idle and walk clips remain in `refs/sw-kin.glb`.

1,236 triangles across 9 loose shells after welding UV splits. Up to 888 triangles are visible with one head, both knots and the skirt. Choose one of headA, headB or headC. Use knotL and knotR for the linked hands and retain them through death. The stump variants are alternatives at a broken wrist.

## Playback

Place each actor facing out at radius `0.75 / sin(π/n)` metres. Start at Blender −Y and add 360°/n towards the wearer's left (+X). Start clips together. Left meets the next actor's right. Play `ringback` from `ring` at 1.650 s. Turn the group +370° and −370° respectively during the two hit intervals. `open` loops on the knees. `killed` returns to that loop, `rise` leaves it and `3-die` starts standing.

**Idle transition.** The reference staggers idle phases, so identical first frames leave 74.7–121.6 mm gaps. I kept the idle pose on all 17 non-knot joints and centred the two knots on the shared seam. Blend with shared hand targets.

**Charge.** The front dancer counters 4 m at 8 m/s from 0.60 to 1.10 s. For a rigidly translating circle, each other heading needs game-side foot IK. During stance add `8 (t − t₀) (actorForward − travelForward)` metres to that ankle in world space, using unit directions. Ease offsets through flight. These targets tested within 0.001 mm of their plants across all headings. The table below reports the baked front dancer.

| Foot | Stance in seconds | t₀ |
| --- | --- | --- |
| L | 0.60000–0.64167 | 0.60000 |
| R | 0.76667–0.85000 | 0.80833 |
| L | 0.93333–1.01667 | 0.97500 |

## Fling placement

Use floor-level GLB **(X, Z)** metres from table centre. Hold faces +Z. Positive yaw turns towards +X. Lead’s left grips link’s right, and link’s left grips hold’s right.

| Time (s) | Lead | Link | Hold | Lead and link yaw |
| ---: | ---: | ---: | ---: | ---: |
| 0.00 | (-1.4220, 1.1600) | (0.0000, 1.1600) | (1.4220, 1.1600) | 0.000° |
| 0.55 | (-1.4220, 1.1600) | (0.0000, 1.1600) | (1.4220, 1.1600) | 0.000° |
| 0.80 | (-1.4568, 1.2526) | (-0.0174, 1.2063) | (1.4220, 1.1600) | 1.842° |
| 0.91 | (-1.1359, 2.7584) | (0.1430, 1.9592) | (1.4220, 1.1600) | 32.000° |
| 1.02 | (0.0125, 3.8286) | (0.7172, 2.4943) | (1.4220, 1.1600) | 62.158° |
| 1.50 | (-1.4220, 1.1600) | (0.0000, 1.1600) | (1.4220, 1.1600) | 0.000° |
| 1.90 | (-1.4220, 1.1600) | (0.0000, 1.1600) | (1.4220, 1.1600) | 0.000° |

Evaluate the following continuously between the marks to keep both joins closed. S is smoothstep with its time parameter clamped to [0, 1].

```
S(a,b) = u² (3 − 2u),  u = clamp((t − a) / (b − a), 0, 1)
θ = 64° × (S(0.772,1.048) − S(1.106,1.500))
d = 1.422 + 0.087 × (S(0.750,0.920) − S(1.110,1.500))
hold = (1.422, 1.160)
link = hold + d × (−cos θ, sin θ)
lead = hold + 2d × (−cos θ, sin θ)
```

## Checks on the GLB

Decoded 40,214 poses at 240 Hz with the exported joint hierarchy and inverse binds. For shared hands I checked both the centres and all eight corresponding vertices of each seam. Feet use the entire flat sole after the game's travel is applied.

| Actors | Worst joined gap (mm) | Planted slip (mm) | Lowest vertex (mm) | Limb through torso (frames) |
| --- | ---: | ---: | ---: | ---: |
| 6 | 2.998 | 0.533 | -3.145 | 0 |
| 5 | 3.318 | 0.533 | -3.145 | 0 |
| 4 | 3.449 | 0.533 | -3.145 | 0 |
| 3 | 4.172 | 0.533 | -3.145 | 0 |
| fling | 2.837 | 0.645 | -2.807 | 0 |

Tested the skinned sleeve, hand and leg triangles against the trunk at all 5,081 whole-frame poses, excluding the shared shoulder and hip transitions. Floor includes the optional skirt. Elbow flexion spans 2.7° to 128.3° and knee flexion 3.2° to 133.3°. Minimum signed forward knee bend was 8.30 mm. The closest any hinge came to straight was 10.63 mm from the shoulder–wrist or hip–ankle line. Largest change of bend direction in 1/240 s was 24.9°. No pole reversals.

Returning clips have 0.0000 mm maximum endpoint drift and 0.0000 maximum difference in first and last local channel slopes. The reverse turn and kneeling cuts agree within 0.0002 mm. The count stays still from 2.10 to 3.00 s with 0.0000 mm maximum drift. All six beats remain in every count.

### Peak speed

Times below are midpoints of 1/240 s intervals in the game frame. Each cell gives **seconds / m/s** for the joined knot, the free right knot for fling, or the chest for the incoming thrust. Count variants share the same strike.

| Action | Hit (s) | Six | Five | Four | Three |
| --- | --- | ---: | ---: | ---: | ---: |
| ring | 0.95–1.60 | 0.9729 / 17.06 | 0.9729 / 14.91 | 0.9729 / 12.84 | 0.9688 / 10.95 |
| ringback | 0.80–1.35 | 0.8229 / 19.09 | 0.8229 / 16.39 | 0.8229 / 13.74 | 0.8229 / 11.19 |
| close | 1.15–1.30 | 1.2479 / 10.19 | 1.2479 / 10.19 | 1.2479 / 10.09 | 1.2479 / 9.97 |
| count2 | 3.00–3.16 | 3.0604 / 7.32 | 3.0604 / 7.32 | 3.0604 / 7.32 | 3.0604 / 7.32 |
| killed | 0.60–1.05 | 0.6271 / 2.83 | 0.6271 / 2.83 | 0.6271 / 2.83 | 0.6271 / 2.83 |

Fling peaks at **0.8896 s / 24.11 m/s** inside 0.80–1.02 s.

## Artist's note

The tight three-person ring still pulls the sleeves long. Peak IK chain length is 1.186× bind for arms and 1.085× for legs. Without eye or jaw controls, head and neck motion carry the glances and the cry. The skirt creases sharply in the final sit.

Rebuild with `node blender.mjs make.py`. For three-view inspection use `node blender.mjs make.py -- strips 6-ring 3-die` with any clip names. The last view looks over a 1.8 m player's shoulder at 2.5 m. The sheet uses the embedded colour only.
