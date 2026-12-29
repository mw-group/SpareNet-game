# Snowball Meadow

Open `preview.html` alongside the PNGs. Snow is on the left and dusk on the right. One-shots rest briefly between plays. Turn off **Blend loops** for exact frame playback. The preview aligns the falling flakes between frames when blending is on. The contact print follows the order in `effects.json`, with four successive moments per row.

Anchors use the top left as (0, 0). Widths in metres refer to the whole square and are starting values for a 5–7 m camera. Use straight alpha and normal blending to keep the cool shadows on bright snow. Fire stands upright. The hole is already foreshortened for a camera-facing plane. Only the far snowfall tiles.

The six-second snow loops have 16 samples. Individual steps show most on the near crystals when frame blending is off. Very bright snow can still swallow the tip of a steam curl or the smallest glint. The branch impact assumes a fixed drop of about 1.3 m. Scale and placement still need a check in the game.

Rebuild offline with `python3 make.py` from the parent folder. Keep `paint/`, `refs/field.png` and `preview.template.html` with the script.
