# Snowball Meadow

Open **preview.html** locally with the PNGs alongside it. Use the lower navigation to change scenes and language. In Result, switch between Victory and Defeat. On Computer use Space to throw and K to knead. Press the ring to step the charge, or drag the phone stick. The roster uses cutouts from the supplied lineup. Controls demonstrate UI states only. There is no network, audio, game simulation or continuous animation.

The listed sizes are the exported 2× pixel sizes. Use half size as a starting point. The 15 stretchable pieces give margins in source pixels, ordered left, top, right, bottom. Place text on the face above the button seam. Move it down 11 display pixels for the pressed keys. For **throw-power**, hide at zero, then read 12 frames of 256 × 256, four across from the upper left. Multiply **team-arrow** and **bar-fill** by the desired colour.

Transparent PNGs use straight alpha, neighbouring edge colour in clear pixels and at least six clear pixels per side. Backgrounds and the repeating knit are full bleed. Keep sprites separate or extrude their edges in an atlas.

Run `python3 make.py` one folder up. The build uses Pillow and NumPy, the saved built-in image-tool paintings and prompt records in `paint/`, and the local lineup and preview template. Shared materials, cutouts, tint variants and press states are assembled from these originals. Regenerating the paintings is unnecessary. The 1920 × 1080 backgrounds are resized from the tool's smaller landscape originals.
