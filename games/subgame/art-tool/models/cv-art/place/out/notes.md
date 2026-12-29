# Canyon Station

Open `preview.html` beside the PNGs. Click a tile to compare the same frame on three surfaces. **Blend frames** smooths playback, with pose alignment for the flying objects. Turn it off to see the actual steps. Single events repeat after a pause here. Trigger them once in play. Choose a single cloud cell and hold it.

- Anchors use a top-left origin. Sizes are starting widths in metres. The jet and drip start at the pipe, the smoke at the case mouth. Props belong to the scene.
- Use straight alpha. The heat sheet is linear data. Subtract 128 from red and green in byte units, multiply by alpha, then scale by about 0.25 pixels per unit for a 256-pixel patch. Blue is unused.
- The finest smoke loses contrast against pale plaster. The moths need a close lamp, and the hawks read best against sky. At native frame rates the long orbits and falling drop show steps. The twelve cloud shapes share three painted sources.
- These are screen tests against graded reference crops. World sizes and the heat strength still need a pass in the game camera.
