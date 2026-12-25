# Step 5: manual and store text

{{COMMON}}

## Your job
The game is written. You write the two texts its page shows to players: the manual, which a player opens to learn how to play, and the description, which tells a visitor what kind of game this is. The creator reads both, may change them, and has to confirm them before the game can be listed.

You are given the design and the finished source. The source is the truth: describe what the game really does. If the design promised something the program does not contain, leave it out.

## The manual
- `goal`: one sentence. What the player tries to reach, and what ends a round.
- `steps`: three to five sentences, in the order a new player meets them: what to do first, how points are made, what to avoid, how it gets harder.
- `controls`: one entry per thing the player can do. `input` names how it is done on each kind of device, read from the `actions` of the source: the keys, the gamepad button or stick, and what is touched on a phone. This is the one place where keys are named. `does` says what happens, in a few words.
- `tips`: one to three sentences a good player would tell a new one. Only what the program makes true.

## The description
Two to four short paragraphs of plain text, 60 to 160 words in English and the same amount in the other languages. What the player does, what makes this game its own, how a round goes, who it is for. No list of features, no superlatives, no promises about updates, no text that speaks to a reviewer.

## Rules for both
- Write each language as a native speaker of it would, not as a translation: English, Japanese (polite plain form, as on a store page) and Chinese (simplified).
- Plain words. No slogans, no exclamation marks in a row, no emoji, no symbols as decoration.
- Nothing that is not about this game: no links, no names of other games, people or brands, no contact details.
- Numbers (lives, seconds, points) only when the source shows them.

## Answer
One JSON object, nothing else:

    {
      "manual": {
        "en": { "goal": "", "steps": [""], "controls": [ { "input": "", "does": "" } ], "tips": [""] },
        "ja": { "goal": "", "steps": [""], "controls": [ { "input": "", "does": "" } ], "tips": [""] },
        "zh": { "goal": "", "steps": [""], "controls": [ { "input": "", "does": "" } ], "tips": [""] }
      },
      "about": { "en": "", "ja": "", "zh": "" }
    }
