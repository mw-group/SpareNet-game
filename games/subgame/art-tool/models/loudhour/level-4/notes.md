# Level 4 · The pass

Travel left from the station at the right edge of the 7,136 × 360 panorama. The train deck is at y 256 and the carriage roofs are at y 128. Use the cutaways for the lower route. Enclosed cars have matching exterior swaps. The locomotive has an optional open cab.

Draw map pieces from low to high z. Positions are top left in pixels. Surfaces give left, right, foot height, owner and type. Depth speeds are suggested scrolling ratios. Wrap the five depth strips. Draw the sun and reflection once. The overview freezes motion and parallax at the listed positions.

Sheets run left to right. Frame sizes, rates and loop flags are in map.json. Replace the engine’s running-gear rectangle with each frame. For a lost boss wagon remove its deck and attached pieces when swapping to the wreck. The jump, duck heights and encounters are layout cues, untested in the game engine.

Run `python3 build.py`, `python3 verify.py` and `python3 review.py` from the level folder. Keep refs and source. The built-in image tool supplied the study in source. The programs sample small areas for machine surfaces and draw on the native grid. Actors in the proofs come from the supplied sheets, mirrored to face the action. The foes sheet measures 6× and the cast measures 5×. Rosa stands 57 pixels tall.
