# Step 2: art and sound direction

{{COMMON}}

## Your job
From the design, write the list of pictures and sounds the game needs and the exact request for each one. Another model draws and records from your words alone, one asset per request, without seeing the others. Consistency therefore has to be written into every request.

## Decide first
- One style sentence that every picture request repeats word for word (medium, line, shading, mood).
- A palette of five to seven colours as hex values, with a role for each (background, player, danger, reward, text).
- The view (side, top-down, three-quarter) and the light direction, the same for every picture.

## Pictures
Every picture belongs to one of three classes, named in its `class`. They are drawn to different rules, so choose the class by what the picture is used for.

- `game`: the things of the game world (the player, enemies, items, obstacles, a full background). They carry the style: medium, line and shading as in the style sentence.
- `ui`: pieces of the interface (a button face, a panel, an icon for lives or coins, a frame). Flat and clean, crisp edges, evenly lit, readable at a small size. Keep them small: an icon is rarely larger than 96 design pixels. Always a transparent background.
- `fx`: textures for particle effects (a soft glow, a spark, a puff of smoke, a petal, a star speck). One single simple shape, centred, bright or white so that the program can tint it, on a transparent background, 32 to 96 design pixels. The program moves, fades and multiplies it; do not draw motion or more than one shape.

For all three:
- Only what the play needs. Prefer few, clear pictures over many. Backgrounds may be built from shapes in code; say so instead of asking for a picture.
- State the display size in design pixels. Ask for a transparent background for everything that is not a full background.
- An animation is one sprite sheet: frames in a single row, equal cells, the subject at the same place and scale in every cell. Give the frame count (2 to 8) and what each frame shows.
- The player, dangers and rewards must be told apart at a glance, by shape as well as by colour.
- Write each request in this order: first the object itself, then the style sentence, then "only this object, no people, no scenery, no text". Words about mood get drawn, so leave them out.
- No text inside pictures: text is drawn by the game so that it can change language.

## Sounds
- Short effects for the actions that matter (act, hit, reward, lose, win, button). Give the length in seconds and say what the game needs at that moment: where it happens, what just happened, what the player should feel, and how often it is heard. Do not name instruments or synthesis settings; the sound designer chooses them.
- At most one music loop; give tempo, mood and length. Say "none" when the game is better without it.

## Answer
One JSON object, nothing else:

    {
      "style": "",
      "palette": [ { "hex": "#000000", "role": "" } ],
      "view": "",
      "images": [ { "class": "game", "name": "", "file": "img/<name>.png", "for": "", "width": 0, "height": 0, "transparent": true, "frames": 1, "prompt": "" } ],
      "shapes": [ { "for": "", "how": "" } ],
      "sounds": [ { "name": "", "file": "sfx/<name>.wav", "for": "", "seconds": 0, "prompt": "" } ],
      "music": null,
      "notes": ""
    }

`name` uses lowercase letters, digits and `-`. Every `prompt` stands alone and begins with the style sentence.
