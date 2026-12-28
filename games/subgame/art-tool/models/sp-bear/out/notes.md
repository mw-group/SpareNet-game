# Cocoa · snowball bear

5,160 triangles in two skinned meshes. One embedded 1024 × 1024 JPEG base colour atlas at quality 98, with a 10 px minimum chart gutter. Unlit, four influences at most.

By position, `body` is one connected shell (4,632 triangles). `team` has two (528 triangles), the rolled scarf and the wool bobble. All three meet edge to edge with matching weights. Welding across materials gives one closed surface. No overlapping liner under the clothes. The teal keeper joins the back of the collar. The neutral wool is ready for a team multiplier.

## Motion checks

Read back both GLBs. All 42 joint names, rest transforms, inverse bind matrices, channels and sampled values match. No missing or extra bones or clips. The timing columns are in seconds.

| Action | sp-moves | sp-bear |
|---|---:|---:|
| idle | 2.400 | 2.400 |
| walk | 0.800 | 0.800 |
| run | 0.500 | 0.500 |
| knead | 1.200 | 1.200 |
| carry | 2.000 | 2.000 |
| carry-run | 0.500 | 0.500 |
| aim | 1.000 | 1.000 |
| throw | 0.700 | 0.700 |
| throw-big | 1.300 | 1.300 |
| hit | 0.500 | 0.500 |
| fall-back | 1.100 | 1.100 |
| fall-front | 1.100 | 1.100 |
| up | 1.000 | 1.000 |
| up-front | 1.000 | 1.000 |
| dizzy | 2.000 | 2.000 |
| dodge | 0.600 | 0.600 |
| slide | 1.000 | 1.000 |
| glad | 2.400 | 2.400 |
| glad-2 | 2.000 | 2.000 |
| sad | 2.800 | 2.800 |
| sad-2 | 2.600 | 2.600 |

Matched joints — root, hips, spine, chest, neck, head, jaw, brow.L, lid.L, ear1.L, ear2.L, brow.R, lid.R, ear1.R, ear2.R, shoulder.L, arm1.L, arm2.L, hand.L, fingers.L, thumb.L, shoulder.R, arm1.R, arm2.R, hand.R, fingers.R, thumb.R, hold.R, leg1.L, leg2.L, foot.L, toe.L, leg1.R, leg2.R, foot.R, toe.R, tail1, tail2, tail3, mouth.L, mouth.R, tongue.

Rest mesh check found zero intersecting triangle pairs. Across 876 sampled frames the largest estimated overlap between regions was 19.87 mm in `sad-2` at sample 66 (hand.R against head).

## Reservations

I still see compression at the wrists and where the chin meets the scarf. The vertex test estimates contact between regions at the sampled frames. It cannot rule out local folding within a region or contact between samples.
