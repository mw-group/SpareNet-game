# Bramblepost: the lands 2 to 5

A plan, not built yet. The first land goes to the player first; what the player says about the feeling may change it.

## The story in one paragraph

Odila hid a fifth letter. The name on it is her own. Her daughter Jorun, the last courier, wrote it ten years ago from the Great
Sorting Hall: "I cannot carry all this alone. Come." Odila never opened it, and from that one letter the oldest bramble grew. She
gives it to the courier unopened. In every land four letters are waiting, and every one tells a little more of Jorun, who walked
the same road. In the last land the courier finds her: she has sorted letters inside the bramble for ten years and thinks that
nobody ever answered. The last fight opens the way, but only reading the letter aloud, with Odila there, makes the bramble bloom.

## The lands

| | 2 Slatemoor | 3 Drowned coast | 4 High pass | 5 Heart of the brambles |
|---|---|---|---|---|
| Colours | violet heather, blue grey slate, warm lamps | pale sand, turquoise, bleached wood | white, ice blue, red shutters | wine red, cream paper, gold |
| Called by | winding tower with a great wheel | leaning sea-mark tower with a bell, half under water | cable station on the saddle | the Great Sorting Hall in the crown of the oldest bramble |
| New to do | lamps: light a chain of them to drive the fog off | the tide: rises and falls, opens ways | wind: long glides on cable and updraft | all of it, one after another |
| People | Berthe (foreman of the closed mine), Ebba (cuts peat), Nils (goat boy, with goat Pepper), Orlo (old lamp keeper) | Femke (mends nets), Joost (ferryman without a ferry), Mirre (girl who collects bottles) | Halvar (keeps the cable), Signe (bakes in the hut), Tove (child, waits for snow post) | Jorun (last courier), Odila |
| Foes | slate crab, bog lantern | mailbox crab, gull | ice boar, paper owl | all of them, and the Unopened (three parts) |
| Ruin | pump house of the mine: three sluices | drowned toll house: rooms open with the tide | old cable station: move the cabins | the hall itself |
| Built | slate cottage a, b; winding tower; mine mouth; rails, mine cart; peat stack; stone bridge; standing slate | stilt house a, b; boat; net rack; sea-mark tower; toll house walls | chalet a, b; cable station; cabin; mast; frozen fall | hall front, hall inside kit, shelves, letter drift |
| Plants | heather small, large; reeds; bent birch and its far form | sea pine and far form; dune grass; shells | snow fir and far form; snow tuft | paper tree and far form |

Three hearts in each land 2 to 4, with the same giant bramble as in the first land. Land 5 has only one.

## What a model must keep to

- File names `m2-...` to `m5-...`, one land = one set of files, loaded and given back together. Front is +z, 1 unit = 1 m, the foot
  at y 0. **A placed file stands mirrored in x against its Blender file**: give the solids as they stand in the game, in the form of
  `SHAPES` in `things.ts`.
- Everything seen can be climbed: every wall in `SHAPES` is a hold, only what is marked slick is not. **Slick is always the same to
  the eye**: brambles, and in land 4 clear blue ice with a shine. Bare rock and built walls never look like that.
- Breath: no wall higher than 7 m without a ledge of at least 0.7 m depth. The tops of landmarks are flat, at least 3 x 3 m.
- Ruin kits on the measures of the first land: long wall 6 x 1 x 3.4 m, low wall 5 x 1 x 1.5 m, end piece 4.6 m high, pillar 4.4 m
  high. What can be used (sluice, lamp, lever) carries the gold of the bells; nothing else does.
- Triangles: cottage 700 to 900, landmark 1500, person 1300, foe 900, plant 60 to 200, far tree under 40. A far form for whatever is
  higher than 4 m.
- Windows as quiet plates without light: the game lays the evening light over them. Tell the middle and size of each window.

## Clips

People: `idle`, `talk`, `wave`, all loops, as in `people.py`.

Every foe: `idle` and `walk` (loops), `notice` 0.55 s, `rest`, `hit` 0.45 s, `dazed` (loop), and a pair for each blow: `wind-<blow>`
is the warning, `<blow>` the strike. The last pose of the warning is the first pose of the strike. The strike lands 0.05 to 0.2 s
after its start and lasts 0.5 s. The warning must be plain from 8 m away in the outline alone.

| Foe | Blows (length of warning) | Besides |
|---|---|---|
| slate crab | sweep (0.85), stomp (1.05) | armour as a part of its own named `shield`, it breaks off |
| bog lantern | throw (0.9) | floats; a bone `mouth` where the light leaves; the ball as `m2-spark` |
| mailbox crab | sweep (0.85) | `hide` (loop, shut in the box, cannot be hurt), `shield` = the lid |
| gull | dive (0.8) | `fly` (loop) in place of walk |
| ice boar | charge (1.0), the charge itself is a loop | `run` |
| paper owl | throw (0.9), dive (0.8) | `fly` (loop), bone `mouth`, the thrown page as `m4-page` |
| the Unopened | not settled, please wait | three parts: two arms and a sealed heart |
