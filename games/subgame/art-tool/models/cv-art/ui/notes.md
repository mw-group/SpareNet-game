# Dryline · Canyon Station

Open `preview.html` directly. The bottom controls switch scenes and language. In play, try **Change view** and **Sight**. The results screen switches between both endings. Names, scores, prices and the title are sample text. Touch controls illustrate placement.

- The kit contains 119 straight-alpha PNGs and four opaque backgrounds. Use half-size for ordinary 2× sprites. The 1920 × 1080 views and scopes fit the viewport.
- Margins in `kit.json` run left, top, right, bottom in file pixels. Transparent edges carry neighbouring colour. Preserve that RGB on import. Centre and overscan the scopes by 1.2% to hide their six-pixel guards.
- The buy wheel uses eight slices around the recorded pivot. Scale uniformly to keep the arcs circular. The progress sheet has twelve 160 × 160 cells in reading order. Blend adjacent steps and keep the HUD still.
- Run `python3 make.py` from the project with `art/` and `refs/` present. The built-in image tool painted the scenes, metal masters, four emblems and nine inventory pieces. It declined fifteen equipment renders, so those profiles were drawn in code. The build also cuts the controls and pictograms, applies material and light, and checks the PNGs. The original prompts are in `art/*prompts.json`.

Two review passes separated similar weapon shapes, clarified the small controls and fixed transparent edge colour. The preview uses local system fonts. Text widths can vary by platform.
