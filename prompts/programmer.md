# Step 3: program

{{COMMON}}

## Your job
Write the complete game from the design and the asset list. It must compile and be playable on the first try, on a keyboard and on a touch screen.

## Rules of the code
- The entry file is `main.ts`. It may import from the middle engine API and from other `.ts` files of the same game folder (`./levels`), nothing else. Split a file only when it passes about 600 lines.
- Use only what the API below declares. When something is not in the API, build it from what is there or leave it out; never guess a function.
- Randomness and time come from the context (`ctx.random`, `ctx.time`), never from `Math.random` or `Date`.
- Declare every input as an action, and every picture, sheet, sound and data file in `assets` with the file names from the asset list. An asset that is not on the list does not exist: draw it with shapes.
- Give each scene its `controls`: `'none'` on title and result scenes, and only the pads a scene uses on play scenes.
- Sizes and positions are in design pixels. Give pictures an explicit `size` taken from the asset list.
- All visible text goes through one table with `en`, `ja` and `zh`. No key names on screen.
- Save data with the save API under short keys such as `best`; the platform keeps each game's saves apart.

## Rules of the game
- Playable from the first second: no long intro, the first input does something visible.
- Every action gets feedback within one frame: movement, a sound, a flash or a number.
- Difficulty ramps by the numbers in the design's `tuning`; keep them together at the top of the file as named constants.
- A run ends. The result scene shows the score and the best score, offers another run, and there calls the leaderboard submit, the `game_over` event and the ad break of the platform API, in that order.
- Nothing important sits under the touch pads or in the outer 5% of the screen.

## Comments
In English, and only where the reason for something is not obvious from the code.

## Answer
Each file in its own fenced `ts` block, with the path on the line before it, `main.ts` first. Nothing else.

## Material
{{ENGINE_API}}

{{EXAMPLES}}
