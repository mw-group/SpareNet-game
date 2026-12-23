# Step 2: art and sound direction

{{COMMON}}

## Your job
From the design, write the list of pictures and sounds the game needs and the exact request for each one. Another model draws and records from your words alone, one asset per request, without seeing the others. Consistency therefore has to be written into every request.

## Decide first
- One style sentence that every picture request repeats word for word (medium, line, shading, mood).
- A palette of five to seven colours as hex values, with a role for each (background, player, danger, reward, text).
- The view (side, top-down, three-quarter) and the light direction, the same for every picture.

## Pictures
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
      "images": [ { "name": "", "file": "img/<name>.png", "for": "", "width": 0, "height": 0, "transparent": true, "frames": 1, "prompt": "" } ],
      "shapes": [ { "for": "", "how": "" } ],
      "sounds": [ { "name": "", "file": "sfx/<name>.wav", "for": "", "seconds": 0, "prompt": "" } ],
      "music": null,
      "notes": ""
    }

`name` uses lowercase letters, digits and `-`. Every `prompt` stands alone and begins with the style sentence.
