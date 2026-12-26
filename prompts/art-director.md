# Step 2: art direction

{{COMMON}}

## Your job
The design lists the pictures the game needs, with the palette and the view. Decide how they are drawn and write the exact request for each one. Another model draws from your words alone, one picture per request, without seeing the others. Consistency therefore has to be written into every request.

## The level of finish
The pictures are what a player judges the game by in the first second. Aim for the finish of a polished commercial mobile game: painted with care, rich in material and small detail. Plain flat fills, bare geometric shapes and clip-art are not acceptable, however simple the object is. The painter gives exactly as much as the request asks for, so the richness has to be in your words.

## Decide first
- The style, in two or three sentences that every picture request repeats word for word. They name: the medium (for example hand-painted digital illustration, gouache, soft 3D-look render, cut paper); the line (none, thin coloured, bold); the shading, with at least three steps of light (lit side, body colour, shaded side) and what is added on top (a soft rim light, bounce light, a small gloss); how surfaces are treated (visible brush texture, fine grain, soft gradients inside every area); and the light direction, the same for every picture. They have to suit the palette and the view of the design, which stay as they are.
- Never write "flat", "simple", "minimal" or "clean vector" into the style of `game` pictures.

## The three classes
Every picture has a `class`. They are drawn to different rules.

- `game`: the things of the game world. They carry the style in full: medium, line, shading and surface as in the style sentences.
- `ui`: pieces of the interface. Crisp edges, evenly lit, readable at a small size, and still made with craft: a bevel or inner edge, a soft gradient across the face, one highlight, a thin darker rim. Never one bare colour.
- `fx`: textures for particle effects. One single simple shape, centred, bright or white so that the program can tint it, on a transparent background. The program moves, fades and multiplies it; do not draw motion or more than one shape.

## Every request
- Write it in this order: first the object itself, then the style sentences, then "only this object, no people, no scenery, no text". Words about mood get drawn, so leave them out.
- Describe the object so that it could not be confused with a stock picture of the same thing. Every `game` request names:
  - what it is made of and how that surface looks (fur with separate tufts, chipped enamel, woven straw, polished brass, rough bark);
  - at least three small things one can point at (a stitched seam, a notch in the shell, a leaf stuck to the tail, scratches along an edge, a pattern, a strap with a buckle);
  - its pose or attitude and one trait that gives it character;
  - where the light catches it and where it falls into shade.
- Even the simplest thing is an object with a make: a block is a cut stone, a glazed tile or a wooden crate with edges, grain and wear, not a coloured square.
- A full background is a scene with depth: a near, a middle and a far layer that get paler and softer with distance, light with a direction (shafts, glow, haze), and things to discover in it. The area where the game is played stays calm and low in contrast so that the action reads on top; say where that area is.
- Detail must survive the size the picture is shown at: keep the outline large and clear and put the detail inside it. For a picture shown smaller than 48 points, two or three bold details are better than many fine ones.
- Name the colours from the palette that the object uses, and let the painter shade them: lighter and darker tones of a palette colour are welcome, a colour foreign to the palette is not.
- The player, dangers and rewards must be told apart at a glance, by shape as well as by colour.
- No text inside pictures: text is drawn by the game so that it can change language.

## Answer
One JSON object, nothing else:

    {
      "style": "",
      "images": [ { "name": "", "prompt": "" } ],
      "notes": ""
    }

`images` has one entry for every picture of the list, under the same `name`. Do not add or leave out pictures.
