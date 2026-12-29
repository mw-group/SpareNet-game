# Level 1 · Dawn harbour

Run `python3 build.py` from the project root, then `python3 check.py --proof`. Pillow, NumPy, the supplied references and the two saved design studies are sufficient. The built-in image tool supplied the studies. The scripts sample them on an integer grid, repair outlines and draw the remaining scenery, states and motion. The 96 swatches come from the supplied scene.

`map.json` uses top-left pixel coordinates. Draw in z order with actors before z 23. Tile runs advance right by 16 pixels per ID. Use `surfaces` and `ladders` for collision. The bridge has a height per plank. Replace a broken landmark at its existing origin, omit matching `whole_only` pieces and disable its owned surfaces and ladders. The panorama and shots use fixed registration. Layer scroll factors are suggestions for the engine.

`animations.json` uses zero-based inclusive ranges. The boat has an intact pose, six sailing frames and a damaged pose. Align break strips and remains at the stated anchor on the base of the intact prop.

The cast comes from the supplied pose sheets. Rosa’s crouched silhouette was 57 pixels tall, so I fitted it to 64. Gloves, grips and shields hide some fingers. The enlarged pose review and cast counts cannot verify hidden digits. No engine playtest was performed.
