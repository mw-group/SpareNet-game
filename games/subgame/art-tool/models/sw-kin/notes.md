# The Household

| Mesh | Triangles |
| --- | ---: |
| body | 544 |
| headA / headB / headC | 168 / 152 / 164 |
| skirt | 84 |
| knotR / knotL | 46 each |
| stumpR / stumpL | 16 each |
| table / chair | 556 / 136 |

**sw-kin** has 888 triangles at most on screen and 1236 across nine swappable meshes. Heights range from 1.755 to 1.772 m. **sw-table** has 692 triangles. Each named mesh is one connected shell before UV splits, nine in the character file and two in the furniture file. The cloth turns up into the plates and cups at their feet.

Both files embed the identical 512 × 512 JPEG. Repeated settings, linen panels and chair rails reuse painted regions. The sheet uses unit emission. The foreground silhouette uses the supplied sw-body in its ready pose, shaded charcoal for scale.

## Playback

Choose one head, optional skirt and either knot or stump at each cuff. A half-knot ends at its partner's eight-vertex seam. The stump closes a free wrist. The unfiltered GLB contains all alternatives.

Number neighbours clockwise from above, starting at Blender −Y. Offset idle by +72k/n frames. Start walk in sync and rotate the group toward local +X at 2.7 m/s. Keep root fixed. The sheet sets the chair in a gap at 180/n degrees from the first dancer. If the ring revolves past a stationary chair, hide the chair for the small radii to avoid a leg collision.

Decoded all eight clips at eighth-frame intervals, including between bake keys. Worst knot centre error was 0.84 mm, boundary gap 0.86 mm and planted shoe drift 0.82 mm.

## Artist's note

The cap and side whiskers still look angular in close profile. The woven hands read best together. The half-knot shows its flat join when viewed alone. I used slight limb stretch in the IK solve to keep the shared hands locked.

Rebuild with `node blender.mjs make.py`. Add `-- audit import` for the full geometry pass and Blender reimport.
