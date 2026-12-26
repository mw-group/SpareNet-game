# The Caller

2,194 triangles (2,084 on the character and 110 on the stool). One 512 × 512 JPEG. 3 closed shells after welding UV and normal seams. The body is one shell. The stool and its wedge account for the other two.

All mesh, texture, skin and inverse bind bytes match the reference. Node hierarchy, names, rest transforms and materials are unchanged. The file contains only the eight requested actions. All 24 bones have linear translation, rotation and scale keys at 30 fps. Frame numbers below start at zero.

## Playback checks

I decoded the GLB and checked all 431 frames and 423 intervening half frames. The worst position difference between Blender’s evaluated armature and the decoded keys was 0.0021 mm. The root and stool stay fixed. None of the clips has a step or game travel.

| Action | Seconds | Keys per channel | Slip mm | Below floor mm | Elbow ° | Knee ° | Crossings |
|---|---:|---:|---:|---:|---:|---:|---:|
| notice | 0.60 | 19 | 0.00 | 0.00 | 70.0–77.7 | 92.8–92.8 | 0 |
| call | 4.60 | 139 | 0.00 | 0.00 | 16.2–100.7 | 92.8–92.8 | 0 |
| choke | 1.40 | 43 | 0.00 | 0.00 | 33.9–109.1 | 92.8–92.8 | 0 |
| hurt | 0.40 | 13 | 0.00 | 0.00 | 57.1–77.8 | 92.8–92.8 | 0 |
| open | 2.20 | 67 | 0.00 | 0.00 | 9.6–101.1 | 92.8–92.8 | 0 |
| killed | 1.60 | 49 | 0.00 | 0.00 | 21.9–54.7 | 92.8–92.8 | 0 |
| rise | 0.90 | 28 | 0.00 | 0.00 | 34.3–85.6 | 92.8–92.8 | 0 |
| die | 2.40 | 73 | 9.91 | 1.10 | 68.8–88.0 | 83.0–92.8 | 0 |

Slip is the largest horizontal displacement of a sole vertex within each uninterrupted contact interval, while the lowest point of that foot is within 15 mm of the ground. The feet leave the floor only in die. Joint angles are signed flexion about the transformed bind bend axis, with zero at straight. Neither elbow nor knee reversed. Disjoint triangle tests covered self-intersection, limbs against the trunk and contact with the stool. The final bell rim is 0.33 mm relative to floor level.

The three clips that return to their own starting pose (notice, call and hurt) close exactly. Across translation, scale and quaternion tangent components the largest endpoint velocity mismatch was 1.2e-07 per frame. Other clips are one-shots. Choke starts on call frame 33. Open → killed → rise joins are identical on every channel. All remaining neutral endpoints match the first frame of the supplied idle.

## Timing

- Call reaches full chest scale 1.50 at frame 45. The bell centre peaks at 24.51 m/s from frame 47 to 48, arriving upright at 1.60 s. The two throat pulses travel from the collar to the rim through frame 78. The empty hold lasts to frame 126.
- Killed receives the player’s thrust. The centre of the breast recoils fastest from frame 17 to 18 at 2.36 m/s along the thrust axis. The hold ends at 1.05 s, between frames 31 and 32. The sword belongs to the player, so the measured speed is the caller’s response.

## Art review

The eyes are painted. I used a quick head turn followed by a heavier horn lift for the glance. The raised bell briefly hides much of the face from straight ahead. The upper coat tail stays a little stiff on the floor because both tails share one control.

Rebuild with `node blender.mjs make.py`. The three-view film strips, player view, timing details and silhouette tests are saved in `tmp/`.
