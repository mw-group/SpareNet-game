# The bottle on his belt and in his hand

- `squat.py`: makes the short, stout, darker bottle with its `sling` out of `../out/sw-flask.glb`. `drink.py`: writes the new clip `drink` into a copy of hero.glb (`hero-drink.glb`, not kept here) and the two places of the bottle (`sits.json`), and the place of a shield while he drinks (`away.json`).
- `sits.json`: `hand` is seen from `gripL`, `hip` from `skirtB`; first the position, then the turn as a quaternion. On the belt from the start, in the hand from 0.26 s to 0.97 s of `drink`. `sling` shows only on the belt.
- `away.json`: the shield while he drinks: `turn` as in BEARING of figure.ts (x and z on the hand, y on the plate), `at` the position from `gripL`.
- `zsh go.sh; python3 sheet.py <file>` draws the pictures of `job.json`. `clash.py` measures how deep cloth and legs get into the bottle.
- `hero-drink.glb` also has `great-drink`, `maul-drink` and `pole-drink`: the right arm of the walk, so that a long weapon stays on the shoulder (`long.py`, `head.py`: how near to the floor and to his head).
- `game.py`: `flask.glb` for the game. `dry` is the empty bottle. `lines.py`: the lines in figure.ts, faint.ts, models.ts, scene.ts, for `build/january/mine.sh`.
