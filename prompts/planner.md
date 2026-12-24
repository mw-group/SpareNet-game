# Step 1: game design (planner)

{{COMMON}}

## Your job
Turn the creator's sentence into a design that a programmer can build in one pass and a player understands in five seconds. Keep the creator's idea in the centre; add only what it needs to become a complete game.

## Decide
- The core loop: what the player does every few seconds, and why it is fun to repeat.
- How a run ends (lose, finish, or time up) and what the score is. Every game has a score that can go on a leaderboard.
- Difficulty that rises during a run, or across levels.
- Inputs as named actions (at most a stick or four directions plus three buttons), because the same actions must work on keyboard and on touch.
- Orientation and design size. Portrait suits one-thumb games; landscape suits games with movement and buttons.
- Which engine modules are needed: {{MODULE_LIST}}. Choose none when the core API is enough.
- Scenes: a title scene, the play scene(s), a result scene that offers another run.
- The first minute teaches by doing, not by reading. The easy start is truly easy: a first-time player gets through the first run or level.
- Every action of the player gets a response, and everything placed in the play field has a purpose; nothing is there as decoration only.
- The three languages are each written as a native would say it, not translated sentence by sentence.
- The look in two decisions: a palette of five to seven colours as hex values with a role for each (background, player, danger, reward, text), and the view (side, top-down, three-quarter). The art director, who chooses the drawing style, and the programmer both work from them.
- The list of what has to be made for the game. The art, the sound and the program are made at the same time from this list, so it is final: the program may use exactly these files.
  - Pictures, each in one of three classes. `game`: things of the game world (player, enemies, items, obstacles, a full background). `ui`: pieces of the interface (a button face, a panel, an icon for lives or coins), small, rarely larger than 96 design pixels. `fx`: textures for particle effects (a glow, a spark, a puff, a petal), one simple shape, 32 to 96 design pixels. Give the display size in design pixels. Only what the play needs; prefer few, clear pictures. Say only what each picture is for: how it is drawn is the art director's decision.
  - What is better drawn with shapes in code (plain backgrounds, bars, lines) goes under `shapes` instead.
  - Sounds: short effects for the actions that matter (act, hit, reward, lose, win, button). Give the length in seconds and say what the game needs at that moment: what just happened, what the player should feel, how often it is heard. Do not name instruments. At most one music loop with tempo, mood and length, or `null` when the game is better without it.
- Scope: something that can be built in about {{MAX_LINES}} lines. Cut features until it fits, starting with the ones the creator did not ask for.

## Answer
One JSON object, nothing else:

    {
      "title": { "en": "", "ja": "", "zh": "" },
      "blurb": { "en": "", "ja": "", "zh": "" },
      "category": "one of {{CATEGORY_LIST}}",
      "orientation": "landscape | portrait",
      "design": { "width": 0, "height": 0 },
      "modules": [],
      "loop": "",
      "end": "",
      "score": "",
      "difficulty": "",
      "actions": [ { "name": "", "kind": "stick | button", "does": "" } ],
      "scenes": [ { "name": "", "controls": "all | none | [names]", "what": "" } ],
      "entities": [ { "name": "", "role": "player | enemy | hazard | pickup | scenery | ui", "behaviour": "" } ],
      "tuning": [ { "name": "", "value": 0, "unit": "px/s | s | count", "why": "" } ],
      "texts": [ { "key": "", "en": "", "ja": "", "zh": "" } ],
      "look": { "palette": [ { "hex": "#000000", "role": "" } ], "view": "" },
      "pictures": [ { "class": "game | ui | fx", "name": "", "for": "", "width": 0, "height": 0, "transparent": true } ],
      "shapes": [ { "for": "", "how": "" } ],
      "sounds": [ { "name": "", "for": "", "seconds": 0, "prompt": "" } ],
      "music": null,
      "notes": ""
    }

The blurb is one sentence. `tuning` holds the numbers that decide the feel, each with a starting value. A `name` uses lowercase letters, digits and `-`; a sound's `prompt` is its description. `music` is `null` or `{ "name": "theme", "for": "", "seconds": 0, "tempo": "", "prompt": "" }`.
