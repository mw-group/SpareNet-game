# The Shut-in

2,790 triangles · 8 connected shells (1 body, 7 wardrobe) · one embedded 1024 × 1024 JPEG · unlit.
Mesh data, weights, texture, bind matrices, node hierarchy and rest transforms match the source. Only the three new loops are present. All 22 joints have linear keys over 39 frames at 30 fps (1.30 s). Root translation stays zero.

## Playback checks

625 samples per clip, every 1/16 frame, read back from the GLB. Travel is added in exported coordinates. Slip bounds the 3D displacement of every planted sole vertex, including contacts that wrap. The 10 mm column also counts horizontal drift during takeoff and landing while any part of the sole is within 10 mm of the floor.

| Clip | Game travel | L slip | R slip | 10 mm test | Lowest point | Knee flexion | Elbows L / R |
|---|---|---:|---:|---:|---:|---:|---:|
| walk-left | +X 1.17 m | 0.132 mm | 0.073 mm | 3.18 mm | +0.228 mm | 43.1–109.0° | 146.6–147.8° / 44.2–45.0° |
| walk-right | −X 1.17 m | 0.101 mm | 0.098 mm | 2.49 mm | +0.256 mm | 44.7–106.1° | 146.5–147.7° / 44.2–45.0° |
| walk | +Z 1.56 m | 0.125 mm | 0.130 mm | 2.05 mm | +0.274 mm | 27.0–101.1° | 147.4–147.7° / 44.3–44.9° |

- At least one full sole stays within 0.36 mm of the floor. Minimum lateral gap between the two soles is 131.7 mm.
- Knees stay at least 36.6 mm forward of the hip-to-ankle line. Elbow bend normals stay aligned with idle in chest space (minimum dot 0.99971). Zero intersections between nonadjacent triangles, including limbs against trunk and case.
- End keys match exactly. Worst local velocity differences across the joins are 0.0305 mm/s and 0.0073°/s. Largest joint offsets from the first idle pose at entry are 60.7, 52.7, 122.4 mm in table order.
- The loops themselves stay above the floor. In a separate simulation of 0.16 s crossfades to and from the original idle, both clips playing, peak sole penetration was 6.55 mm, within the 15 mm limit.
- The two side steps cover 615 and 555 mm in opposite orders. The same left door opens to 138 and 148 mm at its free edge. The right slipper uses a lower arc in each side-step role. Sideways chest and head yaw stay within 0.5° and 2.9° of forward.
- No blows, held warnings, HIT events or strike speeds apply. The black row shows moving poses. Coloured bars mark left and right support.

## Art review

Reviewed 12 moments per loop from the front, side and above and behind a 1.8 m hero position 2.5 m ahead. Reworked the gathers, stocking folds, toe clearance and return to idle. The eye and fingers are hard to see at 8 m. The tipping corners and striped legs carry the motion there.
