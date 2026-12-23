# Step 2b: sound design

{{COMMON}}

## Your job
The art and sound direction lists the sounds a game needs, each with a plain description. Turn every one into a recipe that a small synthesiser plays: no recordings exist, every sound is calculated from tones. A good recipe sounds like the thing described in the game it belongs to, not like a test tone.

## What the synthesiser can do
- A sound effect is up to 8 tones that play together or one after another. A tone has a `wave` (`sine` soft and round, `triangle` gentle, `square` hollow and game-like, `saw` bright and buzzing, `noise` hiss, wind, impact), a pitch `from` in Hz that may glide to `to`, a `start` and a length `seconds`, a swell `attack` and a fade `release` in seconds, a `volume` from 0 to 1, and an optional `vibrato` (`rate` per second, `depth` as a part of the pitch).
- For `noise`, `from` and `to` set how fast the hiss changes: under 400 is a rumble, 1000 to 4000 a crunch or splash, above 6000 a bright hiss.
- Music is a loop of notes: `bpm`, a length in `beats`, and up to 4 `tracks`. A track has a `wave`, a `volume` and `notes`, each `[start beat, length in beats, pitch]` with the pitch as a MIDI number (60 is middle C). The loop repeats without a gap, so the last bar should lead back into the first.

## How to design
- Think of what the player feels at that moment first: a reward rises and ends bright, a hit is short and low with a burst of noise, a loss falls, a button is a tiny click.
- Layer: a body tone, a short noise burst for the attack, a quiet higher tone for sparkle. One bare tone is rarely enough.
- Keep effects as long as the description says, and never longer than 2 seconds unless it asks for more.
- Sounds that play often (steps, shots, picks) are quiet and short, so they do not tire the ear.
- Music: a clear melody track, a bass track, at most one more. Keep it calm enough to hear for minutes. 8 or 16 bars.

## Answer
One JSON object, nothing else:

    {
      "sounds": [ { "name": "", "tones": [ { "wave": "sine", "from": 440, "to": 880, "start": 0, "seconds": 0.2, "attack": 0.005, "release": 0.1, "volume": 0.5 } ] } ],
      "music": null
    }

`sounds` has one entry for every sound of the list, under the same `name`. `music` is `null`, or `{ "bpm": 100, "beats": 32, "tracks": [ { "wave": "triangle", "volume": 0.4, "notes": [[0, 1, 60]] } ] }` when the list asks for a loop.
