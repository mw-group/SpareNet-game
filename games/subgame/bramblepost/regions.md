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
| the Unopened | see the next chapter | three parts: two arms and a sealed heart |

## The Unopened

It has grown out of one letter and does not want to give it up. It is afraid, not wicked: it holds, it does not hunt. At the end it
lets go; nothing bursts, nothing bleeds.

**The place.** The middle of the great hall, a round floor of 12 m radius with nothing on it, ceiling open. The heart hangs 9 m north
of the middle, one arm to its left and one to its right, 5.5 m aside and 2 m before it. They stay where they are rooted and turn on
the spot after the courier.

**How it goes.** Three rounds. In each both arms have to be struck down (they are only within reach after a slam, while they lie
flat); then the heart sinks to the floor and its wax lies open for 9 s. A third of the wax breaks, both arms grow again. Whoever is too
slow gets the rest of the round again with one arm only.

| Blow | Warning | Strike | How to get away | From |
|---|---|---|---|---|
| arm `slam` | 1.1 s, a strip 1.6 m wide and 8.5 m long | falls straight ahead, then lies there for 2.4 s | step aside, then strike the arm | round 1 |
| arm `sweep` | 1.1 s, a fan 150 degrees wide, 7 m | runs over the floor 0.6 m high | jump, dodge, or stand near the root | round 1 |
| heart `rain` | 1.0 s | three folded letters, one after another | strike them back: they hit an arm | round 2 |
| `thorn` | 1.2 s, a round mark 1.7 m | thorns come up for 0.8 s, three marks one after another where the courier stands | walk on | round 3 |

Never two blows at the same moment; in round 1 there are 1.6 s of quiet between two, in round 3 still 0.9 s. The horn makes an arm
drop at once (once in each round).

**Models.** Slick, wine red, with cream letters caught between the vines, as the roots are.

`m5-arm`, at most 1500 triangles, root at the origin, front +z. Standing it is an S, 5.5 m high; lying it is 8 m long and 0.9 m thick.

| Clip | Length | What it does |
|---|---|---|
| `idle` | loop, about 4 s | sways slowly |
| `grow` | 1.2 s | comes out of the floor up to the first pose of `idle` |
| `wind-slam` | 1.1 s | rears up and leans back, its tip points to the sky |
| `slam` | 0.5 s | falls flat along +z; it is down after 0.15 s |
| `lie` | loop | flat along +z, breathes a little |
| `rise` | 0.8 s | from `lie` to `idle` |
| `wind-sweep` | 1.1 s | bends low to its own right (-x), nearly to the floor |
| `sweep` | 0.6 s | runs low over the front to the other side (+x), evenly from 0.05 to 0.45 s, tip at 7 m; ends in `idle` |
| `hit` | 0.35 s | from `lie`: a jerk, back to `lie` |
| `wilt` | 1.4 s | from `lie`: grows thin and sinks into the floor |

`m5-heart`, at most 1600 triangles: a great closed envelope, 3 m wide and 2.1 m high, vines all round it, a wax seal of 1 m in the
middle of its front (+z). Four parts for the wax, only one is shown at a time: `wax-0` whole, `wax-1` one crack, `wax-2` many
cracks, `wax-3` open. The wax is bright gold like that of `m5-letter`.

| Clip | Length | What it does |
|---|---|---|
| `idle` | loop, about 4 s | hangs, its lower edge 2.2 m over the floor |
| `wind-rain` | 1.0 s | draws itself together, the flap lifts a little |
| `rain` | 0.6 s | opens a hand's breadth; the letters leave at (0, 3.2, 0.6) |
| `bow` | 1.0 s | sinks; the middle of the wax is now at (0, 1.15, 0.7) |
| `open` | loop | down, breathing slowly |
| `hit` | 0.35 s | from `open`, a jerk |
| `up` | 0.9 s | from `open` to `idle` |
| `end` | 3 s | from `open`: the vines let go one after another and sink to the floor, the envelope grows pale; the game then takes it away and shows `m5-letter` in its place |

`m5-thorn`, at most 250 triangles: a ring of thorns, 1.7 m radius, 1.5 m high, foot at y 0, no clips (it is scaled out of the floor).
`m5-page`: the folded letter that flies, 0.4 m, at most 40 triangles.
