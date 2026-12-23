# play: tries any built game without knowing it

```
node games/subgame/art-tool/play/play.mjs dist/<id> [--size 390x844] [--lang zh-CN] [--out folder] [--seconds 120] [--seed 1] [--speed 3]
```

Needs Node 22 or newer and an installed Chrome or Chromium (another place: env `CHROME=/path`). No packages, no window, no sound, no
network: every host but its own is shut. It uses a browser profile of its own in the temporary folder and removes it afterwards.

| Option | Meaning |
|---|---|
| `--size` | Window. Shorter side below 600: a phone with touch, otherwise keys and mouse. A phone is turned when the game wants it the other way. |
| `--lang` | Language of the browser: `zh-CN`, `ja-JP`, `en-US`. |
| `--out` | Folder for `report.json` and the pictures; default `play-<id>` where it is called. |
| `--seconds` | How long it looks for the end of a run. The whole visit takes at most about 80 s more. |
| `--seed` | Same seed, same choices. Real time still differs a little between two runs. |
| `--speed` | Pace of the game's clock while playing. Use `1` for games that follow music. |

Exit code: **0** no fault seen, **1** at least one fault, **2** the tester itself failed (no Chrome, wrong folder, wrong option).

## The report

`report.json` holds `lines`, each `{ id, result, text }`, with `result` one of `ok`, `fault`, `not known`. **Exit code 0 does not mean that all is
well: read the lines that say `not known`.** `ok` is only written for something that was seen.

| id | ok | fault | not known |
|---|---|---|---|
| `load` | first scene reached | not reached within 60 s, or errors on the way | |
| `size` | at most 5 MB (packed) before the title | more | sounds are counted apart |
| `title` | something is drawn | one empty colour | |
| `start` | a press or key led into play | 24 of them did not | one scene only, and no sign |
| `input` | input changed picture or screen more than waiting did | the picture stood still whatever was pressed | the picture moves by itself |
| `end` | a run ended and its result was seen | it ended and no result came, or everything stood still | no end within the time |
| `again` | another run began | nothing pressed led on | no result seen |
| `scenes` | all declared scenes reached | | which were not |
| `actions` | all actions of player 1 used | | which were not |
| `texts` | all standing texts inside the picture, clear of the touch controls | which are cut or covered | |
| `hero` | actor tagged `hero`, `player` or `me` stayed in the picture | out of it for more than 5 s | no such tag |
| `errors` | none, and no file missing | what, and how often | |

Always `not known`, listed under `notTested`: fun, sound, a real phone, gamepad, online play, draw calls (see `measure.mjs`).

For a full picture call it twice, once with `--size 390x844` and once with `--size 1280x800`, and once in each language for the texts.

## What helps it (for whoever writes a game)

- `ctx.platform.event('level_start')` when a run begins, `level_end`, `level_complete`, `level_fail` or `game_over` when it ends, or a scene named
  `result` or `over`. Without them an end is only noticed when a button like "again" appears.
- Buttons through the skin, `onTap` or a tag `button`. A game that looks after its own buttons is played by the words on the screen.
- The hero tagged `hero`.

Random play wins no puzzles: a hard game may well end with `end: not known`. Then `--seconds 300`, another `--seed`, or a person.

## Files

`play.mjs` server, play and report; `page.js` runs inside the page and reads the runtime; `chrome.mjs` starts Chrome and talks to it.
