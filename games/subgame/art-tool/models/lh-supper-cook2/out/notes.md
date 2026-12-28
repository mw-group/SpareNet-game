# Spotted seal · galley cook

4,936 triangles, 1 closed shell after welding UV splits, 1.137695 m tall in rest pose. Maximum of 3 weights per corner.

One embedded 1024 × 1024 JPEG at quality 98 supplies base colour. The 34 UV islands cover 61.9% of the atlas with a minimum gap of 8.80 pixels. The light, fur, embroidery and contact shadows are baked into the colour.

## File comparison

Read back `refs/cook2.glb` and `out/lh-supper-cook2.glb`. The mesh `soft`, material `wax`, ten joint names, hierarchy, rest transforms and inverse bind matrices match.

Both skins use `hips`, `chest`, `head`, `armL`, `foreL`, `armR`, `foreR`, `tail`, `legL`, `legR`.

All seven animation names, target channels, interpolation modes, sample times and transform values match exactly. Durations below are the last key time minus the first, in seconds.

| Motion | Reference | Export | Key range in both files |
| --- | ---: | ---: | ---: |
| chop | 0.458333 | 0.458333 | 0.000000 – 0.458333 |
| glad | 0.791667 | 0.791667 | 0.000000 – 0.791667 |
| haul | 0.541667 | 0.541667 | 0.000000 – 0.541667 |
| hold | 3.041667 | 3.041667 | 0.000000 – 3.041667 |
| idle | 3.041667 | 3.041667 | 0.000000 – 3.041667 |
| scrub | 0.625000 | 0.625000 | 0.000000 – 0.625000 |
| walk | 0.541667 | 0.541667 | 0.000000 – 0.541667 |

## Remaining compromises

The smile reads best from the front. The tongue looks thin in strict profile. The baked shoulder spots stretch slightly when the cook raises both arms.
