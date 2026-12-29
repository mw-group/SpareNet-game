# Canyon station

Open [preview.html](preview.html) beside the PNGs. Space pauses playback and the arrow keys step through frames. The player adds a 0.64 s dissolve between one-shot replays. Turn off Smooth to see individual frames. The distance check uses a 70° horizontal field of view with a square, front-facing image. The backgrounds are graded crops of the supplied concepts.

## Placement

- Read the four columns left to right, starting at the top. Stop at `frames`. The JSON gives cell dimensions, top-left-relative anchors and full quad widths in metres. Use straight alpha with normal blending. Each cell has its own RGB edge extension.
- Align blast and splinters at the grenade. Lay blast-ground flat. Place four smoke pieces 1 m apart, offset by four frames each, for 4 m of opaque cover with softer edges beyond. Start and end meet loop frame 1. The floor fire is calibrated for 0.8 m tongues on a 1.21 m quad. Match fire-end to loop frame 1.
- Stun-veil covers the screen. Its size of 1 denotes the full viewport. Use its alpha to mix a blurred scene copy into the sharp scene before drawing the tint. A PNG alone cannot blur the world behind it.

## Limits

Lighting comes from the upper left. Overlapping smoke can repeat at the crest. The finest glints, chips and sparks lose contrast at long range, especially on sunlit concrete. Keep gameplay silhouettes at their model scale. The sheets contain effects only.

Rebuild with `python3 make.py` in the parent folder. Python, NumPy, Pillow and the local references are sufficient. The ten light and density maps in `work/` are disposable.
