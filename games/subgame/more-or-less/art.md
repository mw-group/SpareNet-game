# More or Less a Cat · だいたいネコ · 大概是猫

A mint green fridge door in a friendly kitchen; everything hangs on it: white paper to draw on, magnets, cards. Eight house cats
that look more or less like something else (toast, pear, teapot, cactus, cloud, sock, potato, pumpkin).

- **Pictures**: `art-tool/manifests/more-or-less.json`, drawn with `node games/subgame/art-tool/draw.mjs --game more-or-less --limit 8 --wait`.
- **Drawings of the computer** (title and playing alone): lines of numbers in `doodles.ts`; the sheet reaches from -100 to 100 and -75 to 75.
- **Words**: `deck.ts`, one line for each. After any change of words `node check-match.mjs` and
  `node tools/fonts.mjs games/subgame/more-or-less`. What players type is shown in the device's own font.
- **Sounds**: brief in `art-tool/sound/briefs/more-or-less.json`; `sounds.ts` is written by `art-tool/sound/install.mjs`.
- **Colours**: ink #2f3b46, cream #fffaf0, red #e5554a, teal #2f8f86, gold #f3b52f, mint #b9e0d2.
- **Privacy**: strokes and guesses travel only between the players of a room; a nearly right guess is not shown to others. Saved on the
  device: own name, own cat, the rules chosen last, the best result alone.
