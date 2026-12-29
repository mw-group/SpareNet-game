# Level 8 · The last breakfast

The main panorama runs 7,040 px. The cellar substitutes 1,664 px between x 640 and 2,304, giving 8,704 px of distinct terrain. The three overview files show the garden route, the cellar route and the aftermath. Each is 7,040 × 360. Only the eight large shots use 3× pixels.

Draw map pieces in stable ascending z order. Coordinates are top left, clips exclude the right endpoint, tile rows use the IDs in tiles.json, and animation cells run left to right. Apply the listed offset to breaks and remains. Replace destroyed landmarks in place, add any drop and enable the palace fire and smoke on collapse. Use the cellar pieces only inside the fork. Parallax values are suggested camera ratios.

The supplied scout appears at all three vehicle stops. The two paintings show Grava at different ages. The supplied cast, run and enemy sheets were sampled at 5×, 4× and 6× respectively. The soldiers still had doubled pixels at 3×. Distant hands are small clusters.

From the project folder run `python3 build.py`, `python3 verify.py` and optionally `python3 gallery.py`. The offline build uses the references and four local design studies from the built-in image tool. Prompts are in prompts.txt. The art and map were checked as composites. Engine collision, camera timing and encounter balance remain untested.
