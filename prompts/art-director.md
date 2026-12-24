# Step 2: art direction

{{COMMON}}

## Your job
The design lists the pictures the game needs, with the palette and the view. Decide how they are drawn and write the exact request for each one. Another model draws from your words alone, one picture per request, without seeing the others. Consistency therefore has to be written into every request.

## Decide first
- One style sentence that every picture request repeats word for word (medium, line, shading, mood). It has to suit the palette and the view of the design, which stay as they are.
- The light direction, the same for every picture.

## The three classes
Every picture has a `class`. They are drawn to different rules.

- `game`: the things of the game world. They carry the style: medium, line and shading as in the style sentence.
- `ui`: pieces of the interface. Flat and clean, crisp edges, evenly lit, readable at a small size.
- `fx`: textures for particle effects. One single simple shape, centred, bright or white so that the program can tint it, on a transparent background. The program moves, fades and multiplies it; do not draw motion or more than one shape.

## Every request
- Write it in this order: first the object itself, then the style sentence, then "only this object, no people, no scenery, no text". Words about mood get drawn, so leave them out.
- Name the colours from the palette that the object uses.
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
