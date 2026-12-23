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
      "notes": ""
    }

The blurb is one sentence. `tuning` holds the numbers that decide the feel, each with a starting value.
