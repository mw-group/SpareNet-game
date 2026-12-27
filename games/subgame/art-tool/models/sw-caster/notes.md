# The Caster

| Piece | Triangles | Connected shells |
| --- | ---: | ---: |
| caster-head | 1208 | 1 |
| caster-body | 2652 | 1 |
| caster-arms | 884 | 2 |
| caster-legs | 1120 | 1 |
| Total | 5864 | 5 |

One unlit 768 × 768 JPEG, 79.8% UV coverage. The gloves are separate shells. All 32 joints and inverse binds match the hero. No animations are embedded.

## Fit

Checked all 16 combinations at rest and sampled all 190 clips eight times each. Maximum edge stretch was 1.963×. The coat carries the cape so the hood can still fit the old collar.

| Contact | Peak mm | Clip | Samples over 40 mm¹ |
| --- | ---: | --- | ---: |
| Leg outside coat, ray estimate | 36.9 | great-backstab | 0 |
| Upper arm into coat | 39.7 | coat-stand-light1 | 0 |
| Forearm into coat | 39.8 | great-run | 0 |
| Shoulder into hood | 32.7 | axe-heavy | 0 |
| Flask into coat | 0.0 | — | 0 |
| Leg and coat, both directions | 78.3 | climb-off | 58 |

¹ The flask limit is 5 mm. The leg test casts rays along the nearest cloth normal to estimate outward protrusion. The broader test includes folded linings and cloth pressing into the legs. In `pole-light2` the latter peaked at 33.0 mm. See `tmp/audit.csv`.

**Remaining issue.** The rear panels still bunch in deep bends and the side linings can part in a long stride. Some contacts exceed the earlier 20 mm target, and sampling can miss brief clipping or exposure from other angles.

The fine line around black silhouettes on black is only on the sheet.

Rebuild with `node blender.mjs make.py audit`, `python3 -B sheet.py` and `python3 -B verify.py`. Keep `skin.json`, `concept.png` and `refs/` with the scripts.
