# The Striker

2,748 triangles total. The body and apron share one closed shell of 2,500 triangles. The hammer is the second closed shell at 248. Both use one embedded 1024 × 1024 greyscale JPEG with 40 UV islands, 10 px spacing and 80.7% coverage.

The lower board swings on its original bone. A narrow strip under the belt closes the hinge. I flipped one triangle diagonal at each instep to stop a fold crossing at toe-off. The boot vertices, weights and motion stayed fixed.

The 24-bone rig and three loops match the earlier export. At 30 fps the blow lands 1.50 m ahead on frame 30 and holds through 42. Offset the partner by 39 frames. Planted-foot drift measured under 1 mm.

I kept the cloth rim subdued to avoid shine in profile. The shins lose some definition against black at 10 m. The distance panels use proportional orthographic scales.

Rebuild with `node blender.mjs make.py` and check with `python3 verify.py`.
