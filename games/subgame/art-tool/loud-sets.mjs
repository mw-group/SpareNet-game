// Orders for the pictures of the 2D run and gun "loudhour" (owner, 12-29 17:57; style A, dense pixel art, chosen 18:32).
// Text approved by the owner: models/loudhour/DESIGN.md. Run: node snow.mjs <set>
const REFS = Object.fromEntries(['scene', 'cast', 'foes', 'run'].map((f) => [`style-${f}.png`, `../snow/ld-pixel/out/${f}.png`]));
const GRID = `THE PIXEL GRID (no exceptions)
- Everything is drawn at true size: the game picture is 640 x 360 pixels and is enlarged three times by the game. Rosa in her ready stance is 57 pixels high, exactly as in refs/style-cast.png (that picture is enlarged five times). Deliver files at TRUE size, never enlarged; the pictures in refs/ are
  enlarged three times (cast: five times, run: four times), reduce them with nearest neighbour to see the real pixels.
- One pixel size everywhere, hard edges, alpha only 0 or 255, no gradients, no blur, no half-transparent rims, no stray single pixels. A coloured dark outline (deep violet-brown), never pure black.
- One palette for the whole game: take it from refs/style-*.png, at most 96 colours in all and 24 for one figure. If refs/palette.png is there use exactly that; write the one you use as out/palette.png.
- Light from the upper left, warm; shades turn to violet.
- Painting with the built-in image tool gives false pixels: use it for design and key poses, then bring the result onto the true grid with your own program (cell by cell, palette, outline) and repair by hand-written pixel work until it is clean. Check with a script: number of colours, alpha values, no enlarged blocks.`;
const RULES = `RULES
- Original. Nothing may resemble characters, vehicles, logos or lettering of a known game. No real flags, emblems, uniforms or politicians. No words, letters or numbers. No blood.
- No white flash: brightest is pale yellow, at most two frames, small.
- Count hands, fingers, legs, wheels, weapons in every picture.
- Install and download nothing, use no network, write only in this folder; python3 with numpy and Pillow and ffmpeg are there. Keep the programs that build everything again.
- Look at everything enlarged and as contact sheets, criticise it as a strict art director, improve at least three times. Quality before speed.`;
const TALE = `THE GAME
A 2D sideways run and gun for four players online, eight levels: crowded, funny, rich in hand-made movement, huge war machines that fall apart. A plain war: four fighters of the resistance push through General Grava's Grey Army, from a poor fishing harbour to the marshal's palace. refs/style-*.png show the chosen style: match it exactly, as if the same hand went on.`;

const figure = (who, looks, special) => `You are the lead animator of an arcade studio with twenty years of pixel art behind you. Draw all movements of ONE hero.

${TALE}

THE HERO: ${who}. ${looks} Exactly the one in refs/style-cast.png and refs/style-run.png: same face, hair, clothes, proportions and colours in EVERY frame.

${GRID}

HOW IT IS BUILT
- Every frame 160 x 128, figure turned to the right, ground line at y = 116, the point between the feet at x = 72. The game mirrors for the left.
- Legs and upper body are separate sheets that lie on each other, so that the hero runs and shoots in all directions at once. For each frame of the legs give the point of the hips (x, y), for each upper body its own hip point: laid on each other they must fit without gap or step, also at the seam of jacket, bag and belt.
- The hands hold NO painted gun in the upper bodies: they hold a grip, and the guns are pictures of their own (below) with grip point and muzzle point; for each upper frame give hand point, angle and whether the gun lies before or behind the front hand. Give the front hand as its own small layer where fingers must cover the grip.
- Weight and timing: anticipation, strong key pose, follow-through; clothes, hair, bag and scarf come later than the body, each at its own time. Uneven frame times are welcome: give milliseconds for every frame.

THE MOVEMENTS (frames)
Legs: stand 1, run 10, start 2, stop 3, turn 3, jump-up 3, air 2, fall 2, land 3, crouch-in 2, crouch 1, crouch-walk 8.
Upper body, three ways of holding: pistol (one or two hands on a short weapon), long (rifle, machine gun, shotgun, flame, laser), shoulder (rocket, heavy launcher); in each: calm-breath 6, and for the five directions forward, up-slant, up, down-slant, down: aim 1, fire 3 with recoil that suits the weight. Between two neighbouring directions one in-between frame. The same forward aim and fire also crouched.
Upper body others: throw 6 (standing), throw-crouch 5, strike 6 (close blow, quick and hard), pick-up 4.
Whole body: idle-joke 14 (a small funny habit that shows the character), double-jump or special jump 8, ladder 8, hang-and-climb-over 7, swim 8, ride 4 (sitting in an open vehicle, breathing), get-in 6, hurt 4, down 9 (thrown back, falls, funny, not cruel), lying 6 (alive, calls for help with one arm), helped-up 7, help-other 6, free-prisoner 7, arrive 8, win 14, lose 6, special 10: ${special}
GUNS as own pictures, side view, seen from the right: pistol of this hero, heavy machine gun, shotgun, flamethrower, rocket launcher, laser rifle, grenade launcher, sniper cannon; each clearly different in outline at 30 to 48 pixels length; grip point, second hand point, muzzle point, holding way.

DELIVER in out/
- legs.png, upper.png, hand.png, whole.png, guns.png: sheets on an even grid; frames.json: for every movement file, frame rectangles, milliseconds, loop, hip, hand, angle, gun before/behind, muzzle.
- test.html, one file without network (pictures inside as data): a small pier in this style; the owner moves the hero with arrows or A/D, jumps with space, crouches with S, aims in eight directions with the arrow keys, J fires, K throws, L special, U strike, 1 to 8 change the gun; buttons for touching, too; below it all movements one after another at three times size with their names in Chinese. Pictures always enlarged with hard pixels.
- strips/<movement>.gif at four times size on a plain ground, each movement put together with the pistol.
- sheet.png: all frames at twice size.
- notes.md: short and honest; which frames are weakest.
CHECKS before you end: open the test page's pictures frame by frame at eight times size; same height of the head, same number of buttons, same bag, no jumping hips, no gap at the seam, feet do not slide at 150 pixels a second when running; write what you measured.
${RULES}`;

const level = (n, what) => `You are the lead background artist of an arcade studio. Build all pictures of level ${n}.

${TALE}

${GRID}
The plane of play is rich and strong in contrast; what lies behind gets paler and simpler with distance, so that heroes, foes and shots are found at once. Everything that carries feet has a clear upper edge.

THE LEVEL
${what}

PIECES (each its own PNG at true size in out/)
- Five depths: sky (1280 x 360, closes left and right), far (1920 wide, closes), middle (2560 wide, closes), near-back (what stands directly behind the play, 3200 wide), front (dark large shapes that pass before the camera, few, with much free space, with transparency).
- Ground and platforms: a set on a 16-pixel grid with edges, corners, ends, slopes, thin platforms one can jump through, ladders, damaged forms, underside; tiles-<kind>.png with tiles.json.
- Large single buildings and landmarks of the plane of play, at least ten, each in the states whole and destroyed where I say so.
- At least 24 things: cover, crates and barrels (whole, breaking in 6 frames, remains), lamps, wire, signs without writing, the prisoner's post, the save point.
- Moving pieces as sheets with an even grid: water, smoke, flags, light, small animals: at least eight, 6 to 12 frames each, closed loops.
- map.json: the whole level as a list of pieces with positions, about 7000 pixels long, with both ways, places of prisoners, vehicle, fights, middle boss, boss ground; and overview.png: the whole level put together from the pieces by your program at true size, without gaps.
- shots/1.png to 8.png: eight places of the level at 640 x 360 with heroes and foes from refs/ standing in the right size, and the same enlarged three times as shots/1-large.png and so on.
- notes.md: short and honest.
${RULES}`;

const BOSS = {
  a: [['sea-dog', 'level 1 middle: small gunboat with a snapping bow, too much funnel, a nervous crew'], ['iron-crab', 'level 1 end, fills most of the picture: a landing battleship that crawls out of the water onto the beach; on each side a steel claw that crushes boats; deck with turrets that one can climb; a fishing boat still hangs on its bow'], ['twin-car', 'level 2 middle: long armoured car with two cabs, front and back quarrel about the way'], ['gate-breaker', 'level 2 end: siege tank as high as three floors with a battering ram as its head; each floor has other guns; it drives through houses'], ['walkers', 'level 3 middle: a pair of steam walking machines, one fat, one thin'], ['mud-turtle', 'level 3 end: floating fortress that rises from under the swamp factory, armoured back with a ring of mortars, floodgates, reed and mud on it'], ['roof-twins', 'level 4 middle: two stout machine gunner brothers on a railway roof with a double gun on a trolley'], ['black-plough', 'level 4 end: armoured snow plough engine that catches up from behind and eats the wagons; jaws of ploughshares, furnace that can be seen']],
  b: [['warden-digger', 'level 5 middle: the prison warden in a bucket excavator with a cage'], ['hundred-feet', 'level 5 end: drilling machine of twenty steel segments that bores in and out of the rock; head with three turning drills; one segment drawn so that it can be repeated and turned, and the tail'], ['red-kestrel', 'level 6 middle: ace pilot in a triplane with absurdly many guns, long scarf, moustache'], ['still-cloud', 'level 6 end: flagship airship, below the patched gas body hangs a gun castle upside down; engines that can be torn off'], ['light-gun', 'level 7 middle: railway gun with searchlights on a city track'], ['four-generals', 'level 7 end: one war machine with four turrets, in each a different general (fat, thin, tiny, very old) who all want to steer'], ['guard-captain', 'level 8 middle: captain of the marshal\'s guard, once second to Ines: tall, black lacquered breastplate, sabre and tower shield, fights on foot'], ['iron-crown', 'level 8 end: land battleship as wide as two pictures, tracks, main gun, claw and ram from earlier machines, bridge like a crown'], ['marshal', 'last fight: Marshal Grava, large, vain, moustache like a sabre, medals down to the knees, in a walking machine made from the bridge; also out of it with raised hands']],
};
const bosses = (list) => `You are the lead designer of war machines in an arcade studio. Draw the designs of these bosses. Later each is taken apart and animated, so think like an engineer: what turns, slides, opens, breaks.

${TALE}

${GRID}
Size on the picture of 640 x 360: middle bosses 90 to 200 pixels wide, end bosses 260 to 560 pixels wide (the two that are wider than that are said so). Put Rosa (57 pixels) beside each.

THE BOSSES
${list.map(([n, w]) => `- ${n}: ${w}`).join('\n')}
Each has its own outline that is known at once as a black shape, a face-like expression without being a cartoon animal, funny human details (washing line, coffee pot, a frightened stoker), and weak points that can be seen without a word: warm brass or glowing coal colour.

DELIVER in out/ for each boss
- <name>.png: side view, turned to the left (it comes from the right), whole, true size, transparent.
- <name>-worn.png and <name>-wreck.png: the same machine half destroyed and nearly falling apart (for people: angry and beaten).
- <name>-parts.png and <name>-parts.json: the machine taken apart: every moving or breaking piece alone, complete also where another covered it, with turning point, position and order; put together by your program they give exactly <name>.png.
- <name>-shot.png: 640 x 360, the moment of its strongest attack in its place, with heroes from refs/ fighting, and enlarged three times <name>-shot-large.png.
- sheet.png: all with Rosa on one sheet; black shapes below. notes.md: for each boss attacks, warning before the attack, what breaks in which order; what is still weak.
${RULES}`;
const bossFiles = (l) => [...l.flatMap(([n]) => [`${n}.png`, `${n}-worn.png`, `${n}-wreck.png`, `${n}-parts.png`, `${n}-parts.json`, `${n}-shot-large.png`]), 'sheet.png', 'notes.md'];

const NEXT = { ...REFS, 'level-1.png': '../snow/ld-level-1/out/overview.png', 'palette.png': '../snow/ld-level-1/out/palette.png', 'level-1-shot.png': '../snow/ld-level-1/out/shots/2-large.png' };
const place = (n, what) => ({ refs: NEXT, names: [], files: ['sky.png', 'far.png', 'middle.png', 'near-back.png', 'front.png', 'map.json', 'overview.png', 'shots/1-large.png', 'palette.png', 'notes.md'], text: level(n, what + `
refs/level-1.png is the finished first level: the same richness, the same quality, but another place, another time of day and other colours, so that a picture from this level is never taken for another level. New landmarks, not the same props again. What is seen once in the sky (sun, moon) must not repeat along the level: give it as a piece of its own.`) });
// First round of 12-29 18:35 looked at by 00: levels and bosses very good; Rosa lost her charm, so once more.
const ROSA_AGAIN = `
THIS IS THE SECOND ROUND. Your first round is in this folder (out-1/ and the programs). The way of building, the file format, the points and the test page were good, keep them. The drawing was NOT good enough beside refs/style-cast.png and refs/style-scene.png:
1. She was stretched to 64 pixels: long flat jacket, no neck, small head. Go back to the exact proportions, head and face of refs/style-cast.png at true size (57 pixels): big lively face in profile with eye, nose and laughing or clenched mouth, clear neck and scarf knot, small body, big boots.
2. The gun lay in front of her face. The weapon is held at the height of the breast, low enough that the whole face stays free, arms bent and readable, as in refs/style-cast.png; only the shoulder weapons lie on the shoulder, behind the cheek.
3. The run was stiff: upright trunk, tiny steps, feet under the body. Take refs/style-run.png as the measure: trunk leans forward, knees high, long flying strides, contact, down, passing, up on both sides, body rises and sinks by 3 to 4 pixels, both boots leave the ground.
4. Standing, joke, winning, helping, freeing, arriving were nearly the same wide stance with small arm changes. Every one of these needs its own body: weight on one leg, bent back, twisted shoulders, knees down on the ground, arms high, a jump with the cap thrown. Read each movement as black shapes only: if one cannot say what she does, draw it new.
5. Scarf in the roll and in the dash was a straight board: it must bend and trail.
Do not turn or stretch finished pictures by program to win frames: draw key poses new (image tool for design, then true grid) and clean by hand. Fewer in-between frames are better than weak ones.`;
export const loudSets = {
  'ld-rosa-2': { dir: 'ld-rosa', like: 'ld-rosa', more: ROSA_AGAIN },
  'ld-level-2': place(2, 'The old city of a southern province at noon: street fighting. Blue sky, hard short shade, ochre and white walls, blue shutters, tiled domes. From left to right: broken city gate with a tram stop; market lane with cloth awnings, melons, carpets, pottery; the fork: ABOVE over flat roofs, awnings that spring, pigeon lofts and a half-fallen stair tower; BELOW through wine cellars with great barrels, a cistern and rats; both meet in the arcade square with a fountain; a street of houses that the siege tank breaks (three houses in whole, half and ruined); the wide parade square with a triumphal arch and grandstand as boss ground. Vehicle: a small tank (own sheet: whole, driving 6 frames, turret apart in five directions, damaged).'),
  'ld-level-3': place(3, 'A mangrove swamp in the rain, grey-green light, mist, warm lamps. From left to right: river landing with a broken bridge; roots like arches; a stilt village of fishermen; the fork: ABOVE along rope walks and platforms in the crowns with watch towers; BELOW wading through mud between roots, sunken boats and reeds; both meet at a wire fence with camouflage nets; the secret weapon factory (halls half under water, conveyor with shells, pipes, chimney-free steam vents, crane rail, floodgate with changing water level); a round basin as boss ground. Vehicle: a walking machine on high legs with a gun (own sheet: whole, walking 8 frames, damaged). Rain, drops on leaves, rings on the water, fireflies.'),
  'ld-level-4': place(4, 'A moving train in snowy mountains at dusk: violet snow, orange last light, lit windows. The whole level is the train, driving to the left past the scenery, so the back layers must close for endless scrolling. Wagons as pieces with inside and outside: snow-covered station platform at the start; guard wagon, coal wagon, flat wagon with tanks under canvas, passenger wagon with velvet seats, kitchen wagon, ammunition wagon, open gun wagon, prison wagon, sleeping wagon of a general, engine; the fork: ABOVE over the roofs with signals, tunnels and wires to duck from; BELOW through the wagons with doors and luggage racks. Viaduct, tunnel, a broken bridge that the train jumps, a lake of ice. Boss ground: six open wagons that can be destroyed one after another from behind. Vehicle: a snow motorbike with skis (own sheet). Snowfall, steam, sparks on the rails.'),
  'ld-level-5': place(5, 'A deep mine under the ground: warm lamps and glowing iron against blue-green rock and crystals. From left to right: shaft tower and lift cage; galleries with wooden props; the fork: ABOVE on mine-cart rails over ravines with switches and falling track; BELOW down a lift shaft with ladders, buckets and water wheels; both meet at an underground lake with a chain ferry; the prison galleries with cells cut into the rock; the smelting hall with ladles, slag and casting moulds; a round cave with many drilled holes as boss ground. Vehicle: a mine cart with a machine gun (own sheet). Drips, sparks, dust, bats, crystals that shimmer slowly.'),
  'ld-level-6': place(6, 'High above the clouds at early morning: pale gold, mint and rose, sea of clouds below. The level leads over a fleet of airships: from left to right: a mooring mast on a mountain top; the first small airship with nets on its skin; swinging bridges and anchor chains; the fork: ABOVE over the bulging outer skins that give way under the feet, with fins and gun nests; BELOW inside the hulls: engine room, mess with hammocks, bomb hall with open floor; both meet on a flying aeroplane platform with parked triplanes; a stretch of pure flying; the flagship from outside as boss ground with loose pieces of deck. Vehicle: a biplane for two (own sheet: whole, rolling 8 frames, damaged). Propellers, flags, wisps of cloud, birds left behind.'),
  'ld-level-7': place(7, 'The capital at night during the storming: dark blue, searchlights, fires, thousands of small lamps of the people in the windows. From left to right: trenches and barbed wire before the city wall; breach in the wall; the avenue with burning tram, barricades of furniture, statues with sandbags; the fork: ABOVE over slate roofs, a glass arcade, a clock tower with turning wheels; BELOW along the avenue, the underground tram station and a flooded passage; both meet at the opera house; the river bridge half blown up; the great square with the marshal on horseback in bronze as boss ground. Behind walk many rebels with lamps (moving pieces). Vehicle: a heavy tank for two (own sheet: whole, driving, turret, damaged). Searchlight beams are plain flat shapes that swing slowly, never blinking.'),
  'ld-level-8': place(8, 'The marshal\'s palace from deep night until sunrise, the longest level, about 9000 pixels, four parts of different colour: (1) palace garden turned into trenches: clipped hedges, marble gods with helmets, fountains, cold moonlight; four doors, one for each hero; (2) the banquet hall: chandeliers, a table fifty metres long, portraits of the marshal only (faces invented), red carpet, wine red and gold; (3) the underground dock where the land battleship is built: scaffolds, chains, furnaces, orange and blue-black, and the inside of the ship with four boilers; (4) the great square before the palace at sunrise, broken walls, people behind the fences, warm gold: ground of the last fight. The fork: garden wall and winter garden above, wine cellar and servants\' corridor below. Destroyed states: two chandeliers, the great stair, the palace front. Vehicles of earlier levels stand ready at three places.'),
  'ld-rosa': { refs: REFS, names: [], files: ['legs.png', 'upper.png', 'whole.png', 'guns.png', 'frames.json', 'test.html', 'sheet.png', 'palette.png', 'notes.md'], text: figure('ROSA, 27, scout, a postwoman before the war', 'Small, quick, brick-red hair under a blue postal cap, long mustard scarf with two ends, slate-blue jacket, leather messenger bag on the back hip, brown boots, short machine pistol.', 'she leans low and shoots forward like an arrow through foes and shots, scarf straight behind her, three frames of a stretched body, then a sliding stop. Her special jump is a somersault in the air. Her habit: she takes a letter from the bag, reads, grins, puts it back.') },
  'ld-level-1': { refs: REFS, names: [], files: ['sky.png', 'far.png', 'middle.png', 'near-back.png', 'front.png', 'map.json', 'overview.png', 'shots/1-large.png', 'palette.png', 'notes.md'], text: level(1, 'A poor fishing harbour at dawn turned into a battlefield. From left to right: a beach with a landing boat and shallow water; the first crooked houses on piles; the fork: ABOVE over roofs, washing lines, drying squid, a rope bridge; BELOW under the pier through piles, wading in water, with hanging nets and mussels; both meet at the fish hall (large open building with ice, scales, hooks); the boat yard with a half-built ship; the lighthouse with a shell hole; the long stone mole with cranes where the battleship comes ashore. Warm low sun in mist, green-blue water, warships far away. Vehicle: an armed fishing boat (own sheet: whole, moving 6 frames, damaged). Destroyed states: two houses, the rope bridge, the fish hall roof, one crane.') },
  'ld-boss-a': { refs: REFS, names: [], files: bossFiles(BOSS.a), text: bosses(BOSS.a) },
  'ld-boss-b': { refs: REFS, names: [], files: bossFiles(BOSS.b), text: bosses(BOSS.b) },
};
