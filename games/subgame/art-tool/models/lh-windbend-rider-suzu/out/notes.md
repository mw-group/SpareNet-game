# Suzu · Windbend

3,998 triangles (3,976 on frame and 22 on frame-light). One embedded 1024 × 1024 JPEG at quality 98, with 10 px between UV charts. Baked color includes occlusion and reflections.

19 loose shells after welding positions within each mesh. The rider is a single continuous shell. The machine has 15 solid shells and 3 lenses that meet their housings along shared boundaries. Welding across both objects gives 16 shells.

## GLB comparison

Read both files after export. Mesh names match (frame, frame-light). Material names match (solid, lit_shine, wax). The source's unused wax slot remains unused. The 15 joints match in name and order, including all local rest transforms and inverse bind matrices. At most 2 joint influences per vertex.

frame, fork, hubF, hubR, hips, spine, head, armL, foreL, armR, foreR, thighL, shinL, thighR, shinR

The wheel hubs retain their original locations. The combined vertical bounds match at 0.291016–1.752441 m, including the space below the bike for the separate wheels.

Motion names, channels, sample times, interpolation and transform values match exactly. Times below run from the first keyed sample to the last, in seconds.

| Motion | Reference range | Export range | Reference length | Export length |
| --- | ---: | ---: | ---: | ---: |
| air | 0.000000–0.375000 | 0.000000–0.375000 | 0.375000 | 0.375000 |
| cheer | 0.000000–1.041667 | 0.000000–1.041667 | 1.041667 | 1.041667 |
| fall | 0.041667–2.125000 | 0.041667–2.125000 | 2.083333 | 2.083333 |
| lean | 0.041667–1.291667 | 0.041667–1.291667 | 1.250000 | 1.250000 |
| stunt | 0.041667–0.958333 | 0.041667–0.958333 | 0.916667 | 0.916667 |
| wait | 0.000000–3.041667 | 0.000000–3.041667 | 3.041667 | 3.041667 |

## What I would improve

The inside knees crease sharply in the stunt, and the elbows compress in the fall. The glove fingers share a curled silhouette with painted separations. The source wait and stunt poses leave gaps at the grips.
