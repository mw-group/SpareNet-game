# Heavy attacks

3,754 body triangles, 1 connected shell, one 1024 × 1024 JPEG. The mesh, skin weights and atlas are unchanged. The 32 bones include four unweighted cloth joints. The three props appear only in the renders.

## Playback checks

Sampled the exported linear tracks at all keys and at 240 Hz. Slip measures the planted forefoot in world space after adding uniform game travel. Turn is the largest local rotation in any 1/30 s interval. Floor depth includes the visible weapon.

| Action | Seconds | Keys per track | Slip (mm) | Floor depth (mm) | Knee bend | Elbow bend | Turn |
|---|---:|---:|---:|---:|---:|---:|---:|
| shears-heavy | 1.20 | 164 | 1.62 | 1.25 | 48.9–129.6° | 28.9–124.4° | 52.6° |
| minute-hand-heavy | 1.95 | 252 | 2.46 | 4.81 | 24.3–107.3° | 22.2–141.4° | 42.2° |
| casting-spike-heavy | 0.96 | 122 | 0.36 | 0.22 | 43.1–79.7° | 14.6–126.8° | 57.6° |

The root stays fixed. All three actions return to their supplied first poses with less than 0.01 mm joint error and zero endpoint velocity. There are no loops. All four holds are static on every bone.

- **Shears** holds from 0.14 to 0.24 s. The tip sweeps from -60.0° to +99.8° in the hit window, reaching 1.53 m forward at 0.52 s. The radius shortens at both sides of the sweep. Peak tip speed occurs at 0.537 s.
- **Minute hand** holds from 0.44 to 0.60 s and 1.12 to 1.36 s. The 180° rise takes 0.52 s with at most 0.07° deviation from constant angular speed. The tip starts 24 mm above the floor. It reaches 2.80 m forward at 0.90 m height at 0.92 s and rises to 3.11 m by 1.04 s. Peak tip speed occurs at 0.979 s. Maximum left grip error against the 240 mm offset is 1.11 mm.
- **Casting spike** holds from 0.18 to 0.32 s. The open grip at 0.42 s is within 0.001 mm of the target, 0.25 m right, 0.55 m forward and 1.50 m high. The spike is hidden until the 0.86 s pickup.

The triangle checks found no blade or pommel crossing the body. The cloth joint segments cleared the body in the ray tests.

## Limitations

The fixed mitten mesh makes the spike release subtle even with the fingers bone open. The greatsword fists sit above the rear hip so the full vertical blade clears the floor. The original skin folds into itself around the armpits in tight poses, including the supplied great-ready.

The timed overarm throw takes precedence over the conflicting double-push description. The game supplies both steps, the turn after the knife pass and the projectile.
