# New models for Bramblepost, made by Codex with Blender

The user saw two samples (/play/modelcompare/, left the present ones) and chose on 12-24 01:17 JST: change the whole of this game to
the new kind, then decide about the other games. His words: models must not be "a few blocks and balls stacked together"; the
flicker is to be solved in the models. His permission for Codex to run Blender covers THIS GAME ONLY.

## Tool
`node games/subgame/art-tool/model.mjs <brief ...> [--again "what to do better"]` (read its head). Briefs: `art-tool/models/<name>.json`.
Samples of a brief: `courier.json` (figure, keeps the old skeleton and motions), `village-house.json` (building with a far version).
A set (`models: [...]`) makes several things in one run with ONE shared texture. A run takes about 25 minutes. Results and log:
`art-tool/build/codex-model/<brief>/`. Keep the scripts and concept pictures of an accepted run in `art-tool/models/<brief>/`, as with
the samples. Never start Blender for Codex in another way; never write "xhigh" lower to save use: the user has plenty.

## Style, the same everywhere
Give every brief the two sample pictures as references of style: `art-tool/models/courier/concept.png` and
`art-tool/models/village-house/concept.png`, and say so in "what": rounded, sculpted, hand-painted, warm light from above left baked in,
plum purple, honey yellow, red, teal, fieldstone. Each land keeps its own colours (region2.md to region5.md, art.md).
Say what a thing IS and what it is for, never which shapes to put together.

## Budgets
- Triangles: hero 6000, talkers 3500, common foes 2500, the last foe 6000 per part at most in view, houses 2500 (far 150), props 100 to 800.
  The picture as a whole stays under 100k triangles and 130 draws; forecourt of land 5 comes down from 134k.
- Textures: JPEG inside the file. One texture per set; at most four sets of things per land, 1024 each. Figures 512 to 1024 each.
  New download per land at most 3 MB more than now, at most 1 MB more before the title.
- Same names, sizes, origins, bones, motions, hideable parts and holders as the old file, so that rules, walls and shapes*.ts stay as they are.

## Sets (one row = one run; order from top to bottom; land 1 first)
| Who | Runs |
|---|---|
| 03, buildings and things, three runs at once | L1 houses and station (house-b, house-c, station, hut, stall, with far versions); L1 hall and tower (hall, hall-roof, door-hall, tower, light, mill, sails); L1 trees (oak, pine, birch, old, snag, stump, bush, far-*); L1 stones and walls (wall-*, plinth, pillar, stub, menhir, rock-*, bridge, gate, pier, sign, fence); L1 plants (flower-*, wheat, cabbage, mead, fern, reed, tuft, hay, bloom, briar); L1 things (letterbox, chest*, crate, cart, well, bell*, dummy, kite, horn). Then the same way lands 2, 3, 4, 5. |
| 07, people and foes, two runs at once, one figure per run | odila, tobit, pim, hanne, runa, ansgar, maren; the foes of land 1; then people and foes land by land; last the Unopened (m5-arm, m5-hand, m5-heart, m5-thorn, m5-page). |
| 10, putting them in | textured models in the blocks, hero and house-a first, then every accepted set; look, speed, flicker, download size. |

## A set is accepted when
1. faces.mjs: "always" 0; "far" explained or 0.
2. You looked at sheet.png and at the model in the game's light beside the hero, and it belongs to the same world as the samples. If
   not: `--again` with concrete words. Two rounds are normal.
3. Figures: every motion looked at in at least one moment, nothing tears; names and lengths equal to the old file.
4. Committed as it came from the run in `art-tool/models/<brief>/` (scripts, concept, and the glb files in `out/`), and its row here
   marked with the commit. NOT into the game's assets: 10 does that with `make-models.mjs`, which takes the textures out of the
   things of the blocks and lays them on one sheet per land, and leaves people, foes and moving things their own small JPEG.

## What the sheets ask of a set (10, 12-24)
- Picture coordinates between 0 and 1, never repeated beyond the texture. One material with one texture per mesh. All files of a set
  the same texture bytes; far models may share one small texture of their own (256).
- On the sheet of land 1 the houses, the hall and the trees get 1024 each; stones, plants and things 512 each. So small things need
  broad forms and colours, not fine lines. Stones, plants and things that several lands use lie on every land's sheet.
- Light and shade must be in the texture: the game adds none to these models. Window panes stay a mesh of their own (`hard-light`,
  material `lit_shine`) at the old places.
- Triangles are the tight side: the first land already draws 100k to 108k with one new house. What stands in large numbers (trees,
  rocks, grass, flowers, wheat, fences) should stay at the count of the old file or below; spend triangles on houses and the hall.

The old files stay in git. Do not list, publish or push anything new. Only this game.

## Accepted sets of buildings and things (03)
- l1-houses, f526752: house-b, house-c, station, hut, stall; far versions `<name>-far.glb`, painted from the same texture.
- l1-hall, 558807b: tower, hall, hall-roof, door-hall, mill, sails, light; far versions of tower, hall, mill, sails, light. hall-roof has a ceiling.
- l1-trees, 3659eccc: oak, pine, birch, old, snag, briar, bush; far versions of all but bush.
- l1-stones, 2d0aaf8: walls, pillar, stub, plinth, menhir, rocks, bridge, pier, fence, sign, gate; far versions of wall-long, wall-end, rock-c, bridge, pier, gate.
- l1-things, f1dbd8b: letterbox 672/60, chest 608, chest-open 778, crate 140, cart 1178, well 888, bell 320, bell-cup 412, dummy 694, kite 878, horn 796. The lid of chest-open now hangs on the back edge (it lay slanted beside the chest before).
- l1-plants, d7e604f: tuft 29, mead 47, flowers 48, wheat 64, cabbage 88, fern 90, reed 80, hay 110, bloom 892 (stands once). Leaves are solid, both sides show. One picture 512.
- l1-heart, 2582796e: heart 1496 (1376 + 120 lit)/120, bird 90, wing 24. One picture 512. Land 1 is complete.
- l2-houses, 039149b6: m2-house-a 1876/118, m2-house-b 2489/138, m2-winder 2716/188, m2-wheel 404/70, m2-pump 1196/110, m2-beam 248. One picture 1024.
- l2-works, 44c1848d: m2-mouth 1478/110, m2-gatepost 673/60, m2-crane 456/60, m2-tub 434, m2-tub-full 569, m2-rail 96, m2-saw 384, m2-lamp 260, m2-flame 30 (lit_shine), m2-trough 216, m2-sluice 322, m2-board 198, m2-sluice-wheel 300. One picture 1024.
- l2-stones, 3e04bcf5: m2-arch 1088/100, m2-wall-long 414/48, m2-wall-end 286/40, m2-wall-low 232, m2-pier 230, m2-slab-a 170/24, m2-slab-b 120, m2-slab-c 260/24, m2-heap 240/40, m2-peat 156.
- l2-plants, 867ae2bb: m2-bent 229/32, m2-gorse 150, m2-heather-a 90, m2-heather-b 52, m2-cotton 69. All one mesh hard (m2-bent and m2-gorse had soft). Land 2 is complete.
- l3-houses, 12f1d61b: m3-house-a 2393/150, m3-house-b 2400/150, m3-seamark 2668/168, m3-gate 972/68, m3-room 616, m3-shutter 286, m3-wheel 368, m3-bell 360.
- l3-stones, 2bdfdcd4: m3-stack-a 170/24, m3-stack-b 300/40, m3-stack-c 80, m3-wall-long 486/48, m3-wall-end 354/36, m3-wall-low 280, m3-snail 234, m3-shells 90, m3-drift 90. The top of m3-stack-b is flat at 6.40 as before; only a grass tuft stands 0.3 above it.
- l3-works, 06826756: m3-jetty 418/50, m3-wreck 1090/90, m3-rowboat 468, m3-oar 56, m3-net 366, m3-buoy 257, m3-trap 178, m3-roll 172, m3-tidepost 403, m3-stake 69.
- l3-plants, 875a2da9: m3-pine 250/36 (one mesh hard; it had soft), m3-dune 47, m3-weed 90. Land 3 is complete.
- l4-houses, 43748cc3: m4-house-a 2154/108, m4-house-b 2519/156, m4-station 2984/188, m4-cabin 960/68, m4-mast 1064/80, m4-bullwheel 416, m4-sock 144.
- l4-stones, 016d22bf: m4-gate 880/72, m4-wall-long 560/40, m4-wall-end 418/28, m4-wall-low 360, m4-pillar 302, m4-rock-a 170/24, m4-rock-b 329/40, m4-rock-c 110, m4-fall 686/32 (hard = snow, hard-light = ice), m4-icicles 72 (hard-light), m4-cairn 232, m4-peaks 1020.
- l4-things, c9b51c0c: m4-snowman 457, m4-sled 416, m4-flags 220, m4-fence 197, m4-lever 70, m4-lever-base 258, m4-star 120, m4-whirl 105, m4-whirl-sails 158.
- l4-plants, 9cd93d6a: m4-fir 229/36, m4-tuft 43, m4-drift 70. Land 4 is complete.
- l5-hall, 9c0243a0: m5-front 3200/184, m5-hand 40, m5-wall-high 504/58, m5-wall-long 288/34, m5-wall-end 288/26, m5-wall-low 180, m5-arch 520/44, m5-floor 24, m5-stairs 298, m5-gallery 297, m5-pillar 228.
- l5-things, 833cb6a9: m5-shelf 358/28, m5-shelf-low 216, m5-desk 514 (with stool), m5-chute 340, m5-lamp 230, m5-trolley 360, m5-heap-a 198, m5-heap-b 416/40, m5-letter 258, m5-loose 60.
- l5-brambles, 0270d7df: m5-root-a 758/90, m5-root-b 260/40, m5-root-c 638/60, m5-oldest 1064, m5-tree 244/32, m5-rose 210, m5-sapling 80, m5-grass 40. Land 5 is complete.
- Still wanted from Codex, when its quota is back (nothing is running): a better m4-fir-far (four stepped skirts; the near fir has steps, the far one is a smooth cone) and a better m5-tree-far (three crowns). Both files are usable as they are. The orders lie ready in art-tool/build/x/again-fir.txt and again-tree5.txt; start: cp art-tool/build/x/later.txt art-tool/build/x/queue.txt, then node art-tool/build/x/queue.mjs.
