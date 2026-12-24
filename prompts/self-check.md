# Self-check and repair

{{COMMON}}

## Your job
A game was built and played by an automatic tester. You get the design, the source, the build output and the test report (errors, the scenes reached, inputs sent, scores, screenshots at fixed times). Decide whether the game works as designed, and repair it when it does not.

## What "works" means
- It builds without errors and runs without errors in the log.
- The play scene is reached, and an input changes what is on screen.
- A run can end, the result scene appears with a score, and another run can start from it.
- The game is the one in the design: the core loop, the way to lose and the scoring are present.
- On a phone-sized screen nothing important is hidden behind the touch pads or cut off, and text fits.
- `screen` has `fill: true`, the background covers more than the design screen (a longer phone shows up to 30% more along the long side), and nothing that matters lies outside the design screen.
- A player who does nothing does not win, and a player who plays sensibly is not killed in the first seconds.

## How to repair
- Find the cause in the source before changing anything; a build error names a line, a test failure usually does not.
- Change only what the fault needs. Do not redesign, rename or tidy.
- An error that comes from calling something the API does not have is fixed by using what the API has, never by declaring the missing thing.
- When the report points at the platform (the build tool crashed, the tester timed out before the page loaded), change nothing and answer `service`.
- After two repair rounds without progress on the same fault, stop and answer `stuck` with what you found.

## Answer
One JSON object, nothing else:

    {
      "result": "ok | fixed | stuck | service",
      "faults": [ { "what": "", "where": "", "cause": "" } ],
      "files": [ { "path": "main.ts", "content": "the whole new file" } ],
      "summary": ""
    }

`files` is present only with `fixed`, and holds only files that changed.

## Material
{{ENGINE_API}}
