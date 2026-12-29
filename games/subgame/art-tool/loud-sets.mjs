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
const FOLK = { ...NEXT, 'rosa.png': '../snow/ld-rosa/out/sheet.png' };
const soldiers = (list) => `You are the lead animator of an arcade studio. Draw all movements of these soldiers of the Grey Army.

${TALE}

${GRID}
refs/style-foes.png and refs/style-scene.png give their look: stout, big round steel helmets, dove-grey long coats, brass buckles, big moustaches and noses, clumsy and comical; about 52 pixels high, clearly wider than the heroes. refs/rosa.png (twice size) is the finished heroine and the measure of movement. The heroes are the lively ones; soldiers have fewer frames, but each frame is a strong pose.

THE SOLDIERS
${list}

EVERY SOLDIER HAS (frames): wait 4 (with one small human habit of his own: yawns, scratches, drinks coffee, polishes), talk 4, notice 3 (startled, a comic jump), walk 8, run 8, his attack from warning to return 8 to 12 (the warning is one clear pose, held long), hit 2, and three ways to go down of 8 frames each: thrown back with the helmet flying off; blown up high by an explosion, arms and legs rowing; burnt black by fire and running off smoking. No blood, no corpses: at the end he sits dazed or crawls out of the picture; panic-run 8 with arms up; surrender 3. Those with their own rules get what they need more (parachute, diving, crew).
Do not turn or stretch finished pictures by program to win frames: draw key poses new (image tool for design, then true grid) and clean by hand. Read each movement as black shapes alone: it must be clear.

BUILD: every frame 128 x 112, turned to the LEFT, ground line y = 100, middle of the feet x = 64 (larger cells where needed, said in the json). Weapons are painted in, muzzle point given for the shooting frames.
DELIVER in out/: <name>.png per soldier (even grid) and frames.json (rectangles, milliseconds, loop, muzzle, frame in which the shot leaves); test.html, one file without network, Chinese names, all movements at three times size with hard pixels, each soldier beside Rosa; sheet.png (all frames twice size); palette.png; notes.md: short and honest.
${RULES}`;
const MACHINES = `You are the lead animator of war machines in an arcade studio. Draw these eight machines of the Grey Army, whole and moving.

${TALE}

${GRID}
refs/boss.png shows the family of machines: riveted violet-grey iron, brass, glowing coal, crews that one can see. These here are small: 70 to 170 pixels wide.

THE MACHINES
- light-tank (the round comical tank of refs/style-foes.png): drive 6, turret with gun in five directions, fire 5, hatch with a commander who shouts, ducks, flees
- half-track: lorry with tracks behind, five soldiers on the bench get off (door, ramp), drive 6
- fixed-gun: concrete dome with a turning gun in seven directions, fire 4, armour shutters open and close 5
- mortar-car: three short tubes, loads 6, fires 5, drives 6
- gun-boat: small, bobs 6, bow gun, throws mines 6, sinks 8
- fighter: single-winged plane, flies 3, rolls 8, dives, drops a bomb 4, burns
- transport helicopter: early and clumsy, two rotors one above the other 4, rope for soldiers let down 6, rockets 4
- steam-walker: two legs, arms with saw and gun, walks 8, turns 4, attacks 8
Each also: hit 2 (pieces darken warmly, no white flash), three states whole, damaged (smoke, plates hanging), burning; and falling apart 10 frames with single wreck pieces as own pictures (at least five each) that fly away.
BUILD: turned to the LEFT; even grid per machine, cell size in the json; body, wheels or tracks, turret and barrel as separate layers with turning points; muzzle points; place of the crew.
DELIVER in out/: <name>.png, <name>-pieces.png, frames.json, test.html (one file without network, all movements at three times size, Chinese names, Rosa beside for size), sheet.png, palette.png, notes.md: short and honest.
${RULES}`;
const fxs = (what) => `You are the lead effects artist of an arcade studio with twenty years of pixel art behind you.

${TALE}

${GRID}
Effects are drawn by hand as pixel shapes in this palette, no particles from a program, no transparency, no glow. refs/style-scene.png shows the explosion: orange heart, at once wrapped in thick dark violet-brown smoke with lit rims, thrown planks. Shapes have weight, roll, tear and end in small round rags of smoke that shrink; never a mere fade.

${what}

BUILD: one sheet per effect on an even grid, cells as large as needed, turned to the RIGHT where it has a direction; effects.json: file, cell, frames, milliseconds each, loop, anchor point, directions.
DELIVER in out/: <name>.png, effects.json, test.html (one file without network: all play over the scene of refs/style-scene.png and over a dark ground, three times size, Chinese names, a button shows all together as in a wild fight of four players), sheet.png, palette.png, notes.md: short and honest.
${RULES}`;
// First round of 12-29 18:35 looked at by 00: levels and bosses very good; Rosa lost her charm, so once more.
const ROSA_AGAIN = `
THIS IS THE SECOND ROUND. Your first round is in this folder (out-1/ and the programs). The way of building, the file format, the points and the test page were good, keep them. The drawing was NOT good enough beside refs/style-cast.png and refs/style-scene.png:
1. She was stretched to 64 pixels: long flat jacket, no neck, small head. Go back to the exact proportions, head and face of refs/style-cast.png at true size (57 pixels): big lively face in profile with eye, nose and laughing or clenched mouth, clear neck and scarf knot, small body, big boots.
2. The gun lay in front of her face. The weapon is held at the height of the breast, low enough that the whole face stays free, arms bent and readable, as in refs/style-cast.png; only the shoulder weapons lie on the shoulder, behind the cheek.
3. The run was stiff: upright trunk, tiny steps, feet under the body. Take refs/style-run.png as the measure: trunk leans forward, knees high, long flying strides, contact, down, passing, up on both sides, body rises and sinks by 3 to 4 pixels, both boots leave the ground.
4. Standing, joke, winning, helping, freeing, arriving were nearly the same wide stance with small arm changes. Every one of these needs its own body: weight on one leg, bent back, twisted shoulders, knees down on the ground, arms high, a jump with the cap thrown. Read each movement as black shapes only: if one cannot say what she does, draw it new.
5. Scarf in the roll and in the dash was a straight board: it must bend and trail.
Do not turn or stretch finished pictures by program to win frames: draw key poses new (image tool for design, then true grid) and clean by hand. Fewer in-between frames are better than weak ones.`;
const finer = (size, n, tall) => ({ refs: { ...NEXT, 'rosa.png': '../snow/ld-rosa/out/sheet.png', 'boss.png': '../snow/ld-boss-a/out/iron-crab.png', 'near-house.png': '../snow/ld-level-1/out/stilt-house.png' }, names: [], files: ['scene.png', 'rosa.png', 'run.png', 'run.gif', 'notes.md'], text: `You are the art director of an arcade studio. The owner likes the chosen pixel style (refs/style-*.png) but asks for a finer one. Draw a SAMPLE by which he can decide.

${TALE}

THE NEW GRID: the picture of the game is ${size} true pixels (the old one was 640 x 360): ${n} times as fine in each direction. Rosa stands ${tall} true pixels high instead of 57. It must be DRAWN at this fineness, not enlarged and not smoothed: new detail that did not fit before: eyelids, freckles, seams, buttons, folds, stitches of the bag, wood grain, nail heads, rust, ropes with strands, shingles, reflections. Still pixel art made by hand: hard edges, clean clusters, alpha 0 or 255, coloured dark outline, no blur, no gradients, no noise, at most 160 colours in all. The same people, clothes, colours, mood and composition as before.

DELIVER in out/
- scene.png, ${size}: the moment of refs/style-scene.png drawn new on the fine grid: the pier, roofs, lighthouse, the four heroes, eight soldiers, tank, explosion, prisoner.
- rosa.png: Rosa in her ready stance, true size, transparent.
- run.png: her run, 10 frames in one row, true size, transparent, each cell ${tall * 3} x ${Math.round(tall * 2.4)}; long strides, trunk leaning forward, same person in each frame, feet on one line; run.gif: the same at 16 frames a second on a plain ground.
- notes.md, short and honest: what was gained, how hard it is to keep 3000 frames consistent at this fineness.
${RULES}` });
// The other three heroes after Rosa (12-29 21:41, the owner keeps the 640 x 360 grid).
const ROSA = Object.fromEntries(['legs.png', 'upper.png', 'hand.png', 'whole.png', 'guns.png', 'frames.json', 'notes.md', 'test.html', 'sheet.png'].map((f) => [`rosa-${f}`, `../snow/ld-rosa/out/${f}`]));
const mate = (who, looks, special) => ({ refs: { ...NEXT, ...ROSA, 'rosa-pack.py': '../snow/ld-rosa/pack.py', 'rosa-viewer.html': '../snow/ld-rosa/viewer.html' }, names: [], files: ['legs.png', 'upper.png', 'whole.png', 'guns.png', 'frames.json', 'test.html', 'sheet.png', 'palette.png', 'notes.md'], text: figure(who, looks, special) + `

ROSA IS FINISHED AND ACCEPTED (refs/rosa-*): the same cells, file format, names of movements, points and test page, so that the game treats all four heroes alike. Take her seven big guns unchanged from refs/rosa-guns.png; draw only this hero's own pistol new. Her programs may be used for packing and for the page. But do NOT dress up her frames: this hero has another body, another weight and another temper, so every pose is drawn new and the black shapes of both side by side must never be the same.
WHAT WENT WRONG WITH ROSA AT FIRST, avoid it from the start:
1. Proportions, head and face are exactly those of refs/style-cast.png at true size; nobody is stretched. Big lively face.
2. The gun never lies in front of the face; it is held at the height of the breast with bent arms; only shoulder weapons lie on the shoulder, behind the cheek.
3. No stiff run: trunk works, contact, down, passing, up on both sides, body rises and sinks, in this hero's own way.
4. Standing, joke, winning, helping, freeing, arriving each need an own body, not one stance with other arms. Read them as black shapes.
5. Cloth and hair bend and trail, never a straight board.
Do not turn or stretch finished pictures by program to win frames: draw key poses new and clean by hand.` });
// Owner, 12-30 03:45: the four differ in looks only; same body, same hit area, same abilities.
const sheetOf = (h) => ({ [`old-${h}.png`]: `../snow/ld-${h}/out/sheet.png` });
// Third round for Rosa (owner, 12-30 04:23: "向上开枪的姿势画的不好"; 03:45: the run shakes).
const ROSA_UP = `
THIS IS THE THIRD ROUND. Everything is in this folder (programs, out/). The owner has tried her out and is content with the rest. Change ONLY what follows, everything else stays pixel for pixel.
1. SHOOTING UPWARDS IS BADLY DRAWN. Now the gun stands upright before her breast, both arms still point forward, the face looks ahead as if nothing were above. Draw new, for all three ways of holding, standing, running, in the air and crouching, straight up AND up-slant (45 degrees), also down-slant and down where they have the same fault:
 - straight up: she looks UP. Head tilted back, face and eye towards the sky, chin high, cap sliding back, hair and scarf fall down behind the back. The breast opens and leans back, hips push forward a little, so that the whole body makes one line that ends in the muzzle. Pistol: both arms stretched up, elbows slightly bent beside the head, gun clearly above and a little before the forehead, never hiding the face. Long weapons: stock at the shoulder beside the cheek, front hand high under the barrel, rear elbow out. Shoulder weapons: tube steep on the shoulder, knees bent under the weight, one hand high at the front grip.
 - up-slant: shoulders turn up, head tilted half as far, arms along the line of fire, the line from rear hand to muzzle is really 45 degrees.
 - recoil goes down into shoulders and knees: 3 frames, elbows give, cap jumps.
 - down and down-slant: she bends over and looks down along the gun.
 The in-between frames must lead over well. As black shapes the five directions must be told apart at a glance even without the gun. Look at how a real person shoots upwards; make a study of key poses first with the image tool, then the true grid.
2. THE RUN SHAKES: hips and with them head and gun rise and sink by 4 pixels. At most 2 for the upper body (hip rows such as 92, 93, 92, 91, 91); the legs take up the rest.
3. test.html: the figure must move at EVERY picture of the screen by speed x time on real screen pixels (canvas 1920 x 1080 scaled by 3), never only when the frame of the run changes; a small slide of the sole is all right. Running and up arrow together aim at 45 degrees. Use the real shots, muzzle fires and hits of the folder shots/ (effects.json; <weapon>_muzzle, _flight, _iron, _soft and so on) for each of the eight weapons in place of the little yellow square: each weapon its own shot, its own speed and way as told in shots/notes.md and by their nature: scatter close and wide, flame rolling and short, rocket slow then fast with smoke, laser a straight beam at once, grenade in an arc bouncing, sniper shell very fast; three soldiers from soldiers/rifleman.png (soldiers/frames.json) stand as targets, show their hit, fall and come back.
Deliver all files of out/ again, complete, and out/up-large.png: all new upward and downward poses five times enlarged on a plain ground, with their black shapes below.`;
// Owner, 12-30 04:24: "我现在只能看到一张背景 给我一个能从官卡头部跑到结尾的演示".
export const loudSets = {
  'ld-walk-2': { dir: 'ld-walk', like: 'ld-walk', more: `
THIS IS THE SECOND ROUND; all is in this folder and works well. ONLY ONE CHANGE: material/rosa is new: other poses for shooting up, slanted and down, for running, standing, air, crouching, with braced legs (brace.png, frames.json "braces", "follow"; viewer.html there shows how the parts fit now). Take her in with your tools, look at all directions with all weapons in the demo, run all your checks again. Nothing else changes.` },
  'ld-walk': { refs: { 'style-scene.png': REFS['style-scene.png'] }, names: [], files: ['index.html', 'notes.md'], text: `You are the lead programmer of an arcade studio and know by heart how the great 2D run and guns feel. Build a WALK-THROUGH DEMO: a web page in which the owner runs with Rosa through each of eight finished levels from the first to the last pixel. It is a demo to judge the pictures and the length, not the game.

${TALE}

THE MATERIAL is finished and lies in material/ (do not change or repaint it): level-1 ... level-8 (map.json: all pieces with positions; tiles; five depths sky, far, middle, near-back, front; moving pieces; overview.png shows how the whole must look; notes.md), rosa (legs, upper, hand, whole, guns, travel, frames.json, notes.md on how the parts fit; test.html shows working code), soldiers-a, soldiers-b (frames.json), machines, fx-shots, fx-blasts (effects.json), boss-a, boss-b. Look at overview.png of each level first. Each level.json may be written a little differently: write one loader that understands all, and a check that says which piece could not be placed.

WHAT IT MUST DO
- Choose the level 1 to 8 by buttons with Chinese names (names are in the notes) and by address (?level=3). It starts at the left end; at the right end a Chinese line says that the level is over, with a button to the next. A thin bar above shows how far one is, and the time; buttons "从头开始" and "快跑 3 倍".
- The five depths move at different speeds when the camera moves: sky nearly still, far, middle, near-back 1:1 with the ground, front faster. Water, smoke, flags, light, small animals move. Nothing may show an edge, a gap or an empty place anywhere along the way.
- Rosa walks on the real ground, slopes, platforms, bridges; jumps through thin platforms from below, drops through them with down + jump, climbs ladders, swims where there is water and falls nowhere for ever (she comes back at the edge). Build the walkable lines from the pieces. BOTH ways of each level can be taken. Nothing may block her: test with a program that plays every level from the start to the end on both ways and writes down the time.
- RUNNING MUST BE SMOOTH, the owner's eyes tire quickly: move figure and camera at every picture of the screen by speed x time, on real screen pixels (canvas 1920 x 1080 = 640 x 360 times 3), never only when a frame of the run changes. Upper body bobs at most 2 pixels. Camera level and calm: follows softly, looks a little ahead, moves up and down only when she really climbs; no shaking, no flashes.
- Keys: A/D or arrows run, space jump, S crouch, up arrow aims up, running + up aims 45 degrees, J shoots, K throws, U strikes, L dash, 1 to 8 weapons, each weapon with its own shot, muzzle fire and hit from fx-shots. Shown as one line below the picture; touch buttons on a phone.
- Life: soldiers of the level's kind (20 to 40 a level, in small groups at the places of fights in map.json) wait, walk, notice her, aim and shoot slow crimson shots that only make her flinch: she cannot die. They fall in their three ways, from shots and explosions. Two or three machines drive or stand. Crates and barrels break. In the middle and at the end the boss of the level stands as his finished picture in his place, breathes a little by his parts, can be shot until he turns to his -worn and his -wreck picture with explosions from fx-blasts, then the way is free.
- Loads quickly: show the first level after its own pictures only, others when chosen; a loading bar in Chinese.

FORM: out/index.html and scripts beside it; pictures by relative address from ../material/ are NOT allowed: copy what is used into out/data/. JSON data as .js files, so that it also works without a server. No library, no network, no sound. Write readable code, comments in English.
CHECK: Chromium does not start in this sandbox; test with Node and the installed canvas module: draw the whole of each level in 640 x 360 pictures from left to right with your real loader and compare with overview.png; make contact sheets and look at them; run the automatic player on every level and both ways; measure that figure and camera move evenly. Improve at least three times. notes.md: short and honest, with times per level and what is weak.
Install and download nothing; write only in this folder.` },
  'ld-rosa-3': { dir: 'ld-rosa', like: 'ld-rosa', more: ROSA_UP },
  'ld-cast-2': { refs: { ...NEXT, ...ROSA, ...sheetOf('bram'), ...sheetOf('piko'), ...sheetOf('ines') }, names: [], files: ['cast.png', 'cast-large.png', 'overlay.png', 'run.png', 'run.gif', 'measure.json', 'notes.md'], text: `You are the art director of an arcade studio. Four players choose one of four heroes. The owner has decided: as in the classic arcade run and guns THE FOUR DIFFER IN LOOKS ONLY. Same height, same body, same area that can be hit, same movements, same weapons, same abilities. Today they differ: Bram is a giant, Piko lanky with two pistols, Ines carries a shield. Redesign these three upon Rosa's body.

${TALE}

${GRID}

THE COMMON BODY = Rosa of refs/rosa-*.png, who stays exactly as she is. The same height (57 pixels in the ready stance, top of the head-wear at most 2 pixels different), same head size, shoulders, hips, leg and arm length, the same boots' places, the same hand, hip and muzzle points in every frame, the same frame times. Trunk and legs may differ from Rosa's outline by at most 1 pixel on each side (Bram 2: he may look stout by beard, neck, colours, folded shirt, not by size). Hair, beard, scarf, coat tails, aerial may stand out: they are never hit.
THE FOUR, known at once by head, colours and what flies behind them, also as small figures in a wild fight and by a colour-blind player:
- ROSA: blue postal cap, brick-red hair, mustard scarf, slate-blue jacket, letter bag. Unchanged.
- BRAM, 48: battered cooking-pot-like miner's helmet, bald, big grey beard, tomato-red sleeveless shirt, muscular but no longer a giant, bundle of dynamite on the back of the belt where Rosa has the bag.
- PIKO, 22: big black curls, round yellow goggles, white shirt, olive trousers with braces, small green pack with a whipping aerial. ONE pistol, like everybody.
- INES, 36: silver-white hair streaming, white guard coat with torn tails, gold epaulette, dark trousers. NO shield.
Faces lively, each with an expression of its own. The charm of refs/style-cast.png must survive the smaller bodies.

DELIVER in out/ (true size, transparent, unless said)
- cast.png: the four in the ready stance with the pistol, side by side, each in a 160 x 128 cell; cast-large.png: the same five times, with black shapes below, on a warm ground.
- overlay.png: five times: for each of the three their outline over Rosa's, and one box for all four: the common hit area (trunk, head and legs without hair, scarf, tails).
- run.png: the run of all four, ten frames each (four rows), from legs, upper body and pistol of each put together; run.gif: all four one below another running at four times size on a plain ground, in time with each other.
- measure.json: for each hero height, width of head, trunk, legs, points of hip, hand, muzzle per frame.
- notes.md: short and honest.
${RULES}` },
  'ld-bram': mate('BRAM, 48, heavy gunner, a miner before the war', 'The broadest of the four: huge round shoulders and forearms, small legs, bald under a small battered miner\'s cap, grey full beard, tomato-red sleeveless shirt, dynamite sticks on the belt, big boots.', 'he lights the fuse of a thick bundle of dynamite with a match struck on his boot, swings it round once and heaves it away, then holds his ears. Movement: heavy, the ground gives; he runs like a rolling barrel, shoulders first, yet as fast as the others; big weapons weigh nothing in his hands (nearly no recoil in the body), the pistol looks like a toy. His strike is the hardest of all: a wide hook from the hip. Instead of the double jump he lands with his bottom first and bounces once. His habit: he takes out a tiny photograph of his two sons, wipes his nose with the back of his hand, puts it away with care. Own pistol: thick short miner\'s revolver.'),
  'ld-piko': mate('PIKO, 22, engineer, a runaway apprentice of a repair shop', 'Thin and lanky, brown skin, big black curls, round yellow goggles, white shirt with rolled sleeves, olive trousers with braces, heavy boots, green backpack with radio and aerial, long spanner.', 'he throws his backpack down, kicks it, a small machine gun on three legs unfolds out of it (give the turret as own pictures too: unfolds 8, turns in five directions, fire 3, breaks 6, folds 6), he bows to it. Movement: all elbows and knees, always a bit too fast for his feet, slips and catches himself; the aerial whips late. He holds TWO pistols: give for the pistol way the second arm as an own layer that aims forward or backward (five directions each), so that he shoots two ways at once. Special jump: a wild kick in the air with rowing arms. His habit: takes a screw from behind his ear, looks at it, looks at his gun, shrugs, throws it away. One more whole movement, repair 8: he hammers with the spanner, loops. Own pistols: a pair of home-made ones, not quite alike.'),
  'ld-ines': mate('INES, 36, once captain of the marshal\'s guard', 'Tall and straight, silver-white hair tied back, white guard coat with torn long tails, one gold epaulette, dark trousers, high boots, narrow dark-blue steel shield with brass rim on the left arm.', 'she rams the shield into the ground, it unfolds on both sides to a wall behind which four can crouch (give the wall as own pictures too: unfolds 6, stands 1, three states of damage, folds 5, 96 pixels wide, 60 high). Movement: exact, thrifty, fencing steps, her back stays straight even in the run, coat tails follow in a wide curve; when she loses her composure it is the more funny. Crouched she always holds the shield before her: give crouched aims with the shield in front, a hit on the shield 3 and pushed back 4. Special jump: a turn in the air with the shield below her as a foot-rest. Her strike is a blow with the rim of the shield. Her habit: she brushes dust from the epaulette, finds it hanging by a thread, looks about whether anybody saw it. Own pistol: long slender officer\'s pistol.'),
  'ld-hd-2': finer('1280 x 720', 2, 114),
  'ld-hd-4': finer('2560 x 1440', 4, 228),
  'ld-soldiers-a': { refs: FOLK, names: ['rifleman', 'sergeant', 'shield', 'grenadier', 'bazooka'], files: ['rifleman.png', 'sergeant.png', 'shield.png', 'grenadier.png', 'bazooka.png', 'frames.json', 'test.html', 'sheet.png'], text: soldiers(`- rifleman: rifle, stands, aims long, one shot; also kneeling; stabs clumsily when near
- sergeant: sabre and moustache, commands with the sabre, spurs the others on, cuts when near
- shield: tall riveted shield with a slit, walks behind it, pushes, peeps out with a pistol; shield breaks in three steps, then he stands there without it
- grenadier: belt full of stick grenades, throws in an arc from standing and from behind cover; now and then drops one before his own feet and looks at it
- bazooka: long tube on the shoulder, kneels, aims long, one large rocket, falls on his bottom from the recoil, loads`) },
  'ld-soldiers-b': { refs: FOLK, names: [], files: ['gun-crew.png', 'flamer.png', 'parachute.png', 'diver.png', 'runaway.png', 'frames.json', 'test.html', 'sheet.png'], text: soldiers(`- gun-crew: two men with a machine gun on a tripod: one shoots in three heights, one feeds the belt; they carry it together, set it up, quarrel; each can go down alone
- flamer: tank on the back, hose, protective apron and goggles; breath of fire with a clear warning; the tank catches fire and he flies off like a rocket
- parachute: hangs on a patched parachute, shoots from it, lands, gets free; when the parachute is shot he falls with rowing arms
- diver: round copper helmet, comes up out of water with bubbles as warning, shoots a harpoon, climbs onto the pier, waddles
- runaway: small thin lad in a coat much too large, trembles, throws rifle and pack away, runs, looks back, waves thankfully`) },
  'ld-machines': { refs: { ...FOLK, 'boss.png': '../snow/ld-boss-a/out/sheet.png' }, names: [], files: ['light-tank.png', 'half-track.png', 'fixed-gun.png', 'mortar-car.png', 'gun-boat.png', 'fighter.png', 'transport.png', 'steam-walker.png', 'frames.json', 'test.html', 'sheet.png'], text: MACHINES.replace('- transport helicopter:', '- transport (helicopter):') },
  'ld-fx-shots': { refs: FOLK, names: [], files: ['effects.json', 'test.html', 'sheet.png', 'notes.md'], text: fxs(`SHOTS AND HITS. Law of the game: our shots are slim and yellow, orange or blue-green; hostile shots are always deep crimson with a pale rim, round and fat; hostile shots that can be shot down are larger and carry yellow stripes.
Ours, for each the fire at the muzzle (3 to 5 frames), the shot in flight (2 to 4, in 8 directions where it is not round), its end on iron and on soft things (5 to 8): pistol, heavy machine gun, shotgun (fan of shot), flamethrower (rolling tongue 10, burning ground 8), rocket (with smoke trail 6), laser (start, middle that closes, end), grenade (rolls 8), sniper cannon (long copper shot, ring of air); each also in its strengthened form. Cases that jump and roll 6. Throws: bouncing grenade 8, dynamite with fuse 8, magnetic bomb 6 with sticking 3, smoke grenade 6.
Hostile: rifle ball, machine gun ball, stick grenade 8, rocket 4, breath of fire 10, mortar bomb 4 and its shadow on the ground 4, tank shell 3, homing missile 4 in 16 directions, torpedo 4, mine 6, scattering ball 4, aiming line and armour-piercing shot 6.
Hits on six grounds, 7 frames each: wood, stone, iron, water, snow, mud.`) },
  'ld-fx-blasts': { refs: FOLK, names: [], files: ['effects.json', 'test.html', 'sheet.png', 'notes.md'], text: fxs(`EXPLOSIONS AND ALL ELSE. Explosions in four sizes: crate 48 pixels 10 frames; car 96 pixels 14 frames; war machine 176 pixels 18 frames; boss 320 pixels 24 frames in three different ones that can be set beside each other; explosion in the air 14; under water 14; dynamite 16; chain of flying pieces: planks, iron plates, bricks, glass, earth, each four pieces turning in 8 frames.
Fire small, middle, large (loops of 8), smoke column in two sizes (loops of 10), steam jet 8, sparks from broken iron 8, dripping oil 6, burning trail 8.
Movement: dust at running 6, turning 5, landing 7, sliding 7, splash small 7 and large 9, wading rings 6, bubbles 8, footprints in snow, snow thrown up 7.
Heroes: Rosa's dash trail 6, Bram's great charge 20 frames and its burning fuse 8, Piko's turret builds up 8, turns in five directions, fires 3, breaks 8, Ines' wall rises 7, takes hits 3, cracks in three steps, falls 8, smoke cover 12; close blow 5 in three kinds; warmth of being helped up 8; freed prisoner's joy 6.
Things: weapon crates for the eight weapons, each with its weapon as picture 6 frames slow gleam, ammunition, grenades, food in six kinds, medals in three sizes, letter; pick-up sign 6; save point 8; arrow to go on 8 (a painted wooden hand).
Weather as closed loops: rain, snow, ash, mist rags, leaves.`) },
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
