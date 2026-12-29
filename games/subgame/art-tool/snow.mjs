// Lets the installed Codex CLI (subscription, no API) paint what the snowball fight still lacks, one run per set:
//   node games/subgame/art-tool/snow.mjs <set ...>
// Works only in art-tool/build/snow/<set>/; nothing is copied into a game from here. Ordered by the owner 12-29 08:54 (effects, interface, sound).
import { spawn } from 'node:child_process';
import { copyFileSync, createWriteStream, existsSync, mkdirSync, writeFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { serve } from './blender-serve.mjs';
import { loudSets } from './loud-sets.mjs';

const here = dirname(fileURLToPath(import.meta.url)), made = join(here, 'build/codex-model');
const ANIMALS = ['lion', 'tiger', 'bear', 'rabbit', 'cat', 'dog', 'fox', 'cow', 'mouse', 'monkey', 'pig', 'horse'];
const glb = (a) => (a === 'cat' ? 'sp-moves/out/sp-moves.glb' : `sp-${a}/out/sp-${a}.glb`);
const LOOK = { 'lineup.png': 'sp-cat/out/lineup.png', 'moves.png': 'sp-moves/out/sheet.png', 'field.png': 'sp-field/out/sheet.png', 'cover.png': 'sp-cover/out/sheet.png', 'village.png': 'sp-village/out/sheet.png' };

const WORLD = `THE GAME
A cheerful 3D snowball fight of twelve small plush animals, eight players online, four against four, on a snowy meadow in the late sun of a winter afternoon. It must make people laugh
and feel warm. Everything is round, soft and hand-made: plush fur, chunky wool, thick snow, felt, painted wood. Colours: honey sunlight, peach and rose on the snow, lilac and soft blue
shade, tomato red, mustard, teal and pumpkin as accents. The team colours are tomato red and teal. Look at the pictures in refs/ first: what you make must look as if the same hand had made it.
`;
const RULES = `RULES
- Nothing flickers or trembles, no flash, no white-out: the owner's eyes tire easily. Brightness and size change in one smooth way.
- Original design, no resemblance to known films, games or brands. No letters, no words, no numbers in any picture unless asked for. No emoji look, no glossy plastic, no neon, no flat vector icons.
- Straight alpha; transparent pixels carry the colour of their neighbours so that no pale or dark rim shows when the picture is made smaller. Nothing touches its border: 6 pixels free.
- Install and download nothing, use no network, write only in this folder. python3 with numpy and Pillow and ffmpeg are there. Keep make.py, which builds everything again.
- Look at your work: make contact sheets, open them, criticise them as a strict art director, improve at least twice.
`;
const effects = (what, list, w = { world: WORLD, seen: 'Seen from 5 to 7 metres behind and above, on bright snow: white alone disappears there, so every effect carries lilac-blue shade and a warm peach light side and reads by its shape.', pieces: 'lumps of snow, crumbs, puffs, wool stars', tone: 'Shape and timing are funny: squash, plop, one late crumb.', ground: 'a snow ground and a dark one' }) => `You are the lead effects artist of a small studio. Paint a family of moving effects as sheets of frames.

${w.world}
THIS FAMILY
${what} ${w.seen}

THE EFFECTS (name: what; number of frames; seconds)
${list.map(([n, w, f, s]) => `- ${n}: ${w}; ${f} frames; ${s} s`).join('\n')}

HOW TO BUILD
- One PNG with transparency per effect: out/<name>.png, frames in reading order in 4 columns, each frame 256 x 256 (where I say large: 512 x 512).
- Frames are ONE motion, not a row of separate drawings. Best way: paint a few rich pieces with the built-in image tool (${w.pieces}) on a plain ground, cut them out, and let a
  Python program move, grow, turn, break and dissolve them on real paths with weight along a designed curve of time. Dissolve into crumbs, not by mere fading.
- Strong in the first or second frame, then calm. ${w.tone}
${RULES}
DELIVER in out/: the PNG sheets; effects.json: { "<name>": { "file", "columns": 4, "rows", "frames", "width", "height", "seconds", "loop", "anchor": [x, y] in 0..1 where it sits on the world, "size": width in metres, "faces": "camera" | "ground" | "up", "blend": "normal" | "add" } };
preview.html: one page without network that plays all of them at the right speed over ${w.ground}, with names; sheet.jpg: four moments of every effect; notes.md: short and honest, what is still weak.
`;
// Owner, 12-29 11:50 and 11:55: the police and robbers shooter (models/coldvault.py), effects, interface; material only.
const COLD = `THE GAME
A grounded tactical first person shooter, police against robbers, four against four, in an old research station of the 1970s built into the red rock of a dry canyon; in its vault lies seized gold. Late amber
sun and blue shade outside; worn paint, concrete, pipes and tired tube light inside. The mood of the great story shooters around the year 2000. Realistic, not cartoon. No blood. Look at the pictures in refs/ first.
`;
const cold = { world: COLD, seen: 'Seen by the player\'s own eyes from 0.5 to 40 metres, on pale concrete, red rock and dark corridors: it must read on all three.', pieces: 'dust bursts, chips, smoke, sparks, fire', tone: 'It looks like filmed reality with weight: dust has volume and light from one side, chips fall and bounce.', ground: 'pale concrete, red rock and a dark corridor' };
const PLACE = Object.fromEntries(['gate', 'yard', 'lab', 'vault', 'turbine', 'tunnel'].map((c) => [`concept-${c}.jpg`, `cv-grey/out/concept-${c}.jpg`]));
// Owner, 12-29 17:57: a sideways run and gun for four online; first only pictures of the style, he chooses.
const LOUD = `THE GAME
A 2D side-scrolling run and gun for four players online together, eight levels, in the spirit of the great arcade war shooters of the late 1990s: crowded, funny, rich in hand-made movement, huge war machines that fall apart. Seen exactly from the side.
THE STORY: a plain war. On the invented islands of Osseran a general has seized power and rules by fear; the people have risen and four fighters of the resistance push through his army, from a fishing harbour to his palace.
THE FOUR (all adults, all different in outline even as black shapes):
- ROSA, 27, scout of the resistance, a postwoman before the war: small, quick, long mustard scarf, slate-blue jacket, leather messenger bag, short machine pistol.
- BRAM, 48, heavy gunner, a miner before the war: huge and round, bald with a grey beard, dented steel helmet, oxblood vest, sticks of dynamite in the belt, heavy drum-fed gun.
- PIKO, 22, field engineer: thin and tall, wild black curls, round goggles, green overalls, tool roll and a big wrench, field radio with an aerial on the back, two pistols.
- INES, 36, former captain of the palace guard who changed sides: upright, silver-white short hair, torn white uniform coat with one epaulette, a riot shield on the arm, carbine.
THE FOE: the Grey Army: stout soldiers in dove-grey long coats, round steel helmets and brass buckles, clumsy and comical; riveted tanks, half-tracks, gunboats, aeroplanes.
THE SCENE OF THE PICTURES: level 1, a poor fishing harbour at dawn turned into a battlefield: crooked wooden houses on piles, sandbags, barbed wire, nets, drying squid, boats, a lighthouse with a shell hole, smoke over the roofs, a warm low sun through mist, green-blue water; two layers of far hills and warships.
`;
const loud = (hand) => ({ refs: {}, names: [], files: ['scene.png', 'cast.png', 'foes.png', 'run.png', 'notes.md'], text: `You are the art director of a small studio. Show the owner how a game would look in ONE style, so well that he can decide. Others paint the other styles.

${LOUD}
YOUR STYLE
${hand}

PAINT with the built-in image tool, then finish by hand or with Python:
- out/scene.png, 1920 x 1080: a true moment of play, no poster: flat side view, the four heroes about 190 pixels high spread over the picture on two heights (pier and roofs), Rosa runs and shoots, Bram throws dynamite, Piko shoots upward from a ladder, Ines holds bullets off with the shield for a friend; eight grey soldiers, one of them runs away in panic, one small comical tank, an explosion with dark smoke and flying planks, shots as clear small shapes, a caught fisherman tied up waiting for rescue. Heroes and danger must be found at once: ground behind calmer and paler than the plane of play.
- out/cast.png, 2400 x 1200: the four heroes side by side, whole figure, side view turned to the right with the weapon ready, on a plain ground, below them the same four as black shapes, and each one's face large.
- out/foes.png, 2400 x 1200: six of the Grey Order in the same scale: rifleman, sergeant with a sabre, shield bearer, grenade thrower, bazooka man, the small tank.
- out/run.png: Rosa's run as 8 frames in one row, transparent, 320 x 320 each, feet on one line, same person in every frame, right order of legs, scarf that follows; and out/run.gif of it at 12 frames a second on a plain ground. Check it frame by frame; this shows whether the style can be animated.
RULES
- Original. Nothing may resemble the characters, vehicles, logos or lettering of any known game. No real flags, emblems, uniforms, politicians or countries. No words, letters or numbers. No blood. No glaring white flash, no neon.
- Count hands, fingers, legs, weapons. Weapons are held rightly. Look at every picture, criticise it as a strict art director and improve at least twice.
- Install and download nothing, use no network, write only in this folder; python3 with numpy and Pillow and ffmpeg are there.
- out/notes.md, short and honest: what this style does well, what is hard when 3000 frames are to be made in it.
` });
const SETS = {
  ...loudSets,
  'ld-pixel': loud('Dense hand-set pixel art like the finest arcade machines of 1998 to 2003: real square pixels on one single grid (paint at 640 x 360 and enlarge three times without smoothing; the figures about 64 pixels high; cast, foes and run on the same grid), small limited palettes with warm lights and cool violet shades, hand-placed shading, no gradients, no blurred pixels, no mixed pixel sizes. Every plank and barrel has a story.'),
  'ld-ink': loud('A living comic book: brush-and-ink line that swells and thins, flat gouache colour with one shade and dry-brush texture, strong shapes, exaggerated bodies and faces, smoke and splashes drawn as bold ink forms. Backgrounds in loose watercolour without black line. High resolution, no pixels.'),
  'ld-print': loud('A revolutionary poster that moves: linocut and screen print, five inks only (ink blue-black, brick red, mustard, sea green, cream paper), carved white cuts as light, slightly shifted colour plates, grain of paper, big clear shapes. Figures as cut shapes with few inner lines, but lively faces. Not stiff, not a poster: a scene of play. No pixels.'),
  play: { names: ['splat', 'splat-big', 'splat-face', 'splat-wall', 'crumble', 'trail', 'release', 'knead', 'flop', 'dizzy', 'up-shake', 'dodge', 'slide', 'step', 'glad', 'sad'], refs: LOOK, text: effects('What happens between the players: throwing, being hit, falling, laughing.', [
    ['splat', 'an ordinary snowball bursts on a body: a soft plop, lumps and crumbs fly off in a crown and fall', 10, 0.45],
    ['splat-big', 'the ball larger than a head bursts: a great fat star of snow, heavy lumps, then a curtain of powder that sinks (large)', 14, 0.9],
    ['splat-face', 'a full hit in the face, the funniest one: a flat pancake of snow that sticks for a moment, slides down and drops off in two pieces', 12, 0.8],
    ['splat-wall', 'a ball bursts on wood or a snow wall: a flat rosette stays sticking, crumbs trickle', 10, 0.6],
    ['crumble', 'a ball lands in the snow and misses: a small dull puff and a few crumbs rolling', 8, 0.4],
    ['trail', 'behind a flying ball (flies to the right): a short tail of powder and single crumbs; runs round without a seam', 8, 0.4],
    ['release', 'the ball leaves the paw: a small curved puff of the swing from left to right', 6, 0.25],
    ['knead', 'digging and patting: crumbs hop up from between the paws in two soft beats', 12, 1.2],
    ['flop', 'an animal falls flat: a broad round pillow of snow pressed out on all sides, low, with a few lumps hopping (large)', 12, 0.8],
    ['dizzy', 'round the head of a dizzy animal, seen a little from above: three small knitted wool stars and one snowflake of felt circle calmly on an ellipse, the far ones smaller and behind; runs round without a seam', 16, 2.0],
    ['up-shake', 'it gets up and shakes itself: snow flies off the fur in two soft fans', 10, 0.6],
    ['dodge', 'a roll through the snow to the right: a low curling wave and a furrow of crumbs', 10, 0.6],
    ['slide', 'behind a belly slide to the right: two fans of powder like the wake of a boat; runs round without a seam', 12, 0.8],
    ['step', 'a running foot: a tiny scoop of snow thrown back', 6, 0.3],
    ['glad', 'joy of the winners: bits of coloured wool, felt dots and snow crystals are thrown up and tumble down slowly (large)', 16, 1.8],
    ['sad', 'over the losers: one small round grey-lilac cloud of wool forms and lets three snowflakes fall on the head; ends empty', 16, 2.4]]) },
  weather: { names: ['snowfall', 'snowfall-near', 'glitter', 'breath', 'drift', 'branch', 'cocoa', 'fire', 'smoke', 'confetti-flag', 'spawn', 'pick'], refs: LOOK, text: effects('What moves on the meadow by itself, quiet and slow, and three small signs of the play. Those that run round close without a seam.', [
    ['snowfall', 'large soft flakes far away, slowly swaying down; tiles left-right and top-bottom without a seam and runs round (large)', 16, 6],
    ['snowfall-near', 'five or six single near flakes of different crystal, soft edge, sinking and tilting; runs round (large)', 16, 6],
    ['glitter', 'small fine sparkle that appears and goes on sunny snow, a few points at a time, very gentle, never blinking; runs round', 16, 4],
    ['breath', 'warm breath of a panting animal: one round little cloud to the right that curls and is gone', 10, 1.0],
    ['drift', 'a veil of powder blown over the crest of a slope to the right; runs round', 16, 4],
    ['branch', 'a load of snow slips off a fir branch, falls as lumps and dusts (large)', 14, 1.4],
    ['cocoa', 'steam over a mug of cocoa; runs round', 12, 3],
    ['fire', 'the camp fire: calm fat brush-painted flames, honey and pumpkin, that lean and curl; runs round', 16, 2.4],
    ['smoke', 'smoke of a village oven far away, thick round curls; runs round', 16, 6],
    ['confetti-flag', 'a point is won: a small paper popper lets coloured wool threads and felt dots go up once', 14, 1.2],
    ['spawn', 'an animal comes into the game: a heap of snow bulges, bursts open and leaves a round hole that closes (large)', 14, 1.0],
    ['pick', 'a snowball is picked up from the pile: a small ring of crumbs opens round the paw', 8, 0.4]]) },
  ui: { names: ['kit', 'icons', 'logo-ground', 'pads'], refs: LOOK, text: `You are the lead interface artist of a small studio. Make the interface pictures of a game as one family of hand-made things: felt sewn with thick thread, chunky knitting, painted wood, snow lying on upper edges.

${WORLD}
WHAT IS NEEDED (each its own PNG with transparency in out/, twice the size in which it is shown; no words anywhere, the game writes them over it, so middles are calm and even)
- Stretchable pieces, edges stay and the middle is stretched; give the four margins of each in kit.json: button-main (pumpkin felt, 640 x 200), button-main-down, button-plain (cream wool), button-plain-down, button-off, panel (cream felt with a wooden frame and snow on top, 900 x 700), panel-small, title-board (wooden sign with snow, 900 x 220), tab, tab-on, field-input, bar-ground, bar-fill (white wool, coloured by the game), bubble (speech), toast.
- Play screen: score-red and score-teal (boards 420 x 160 with a knitted rim, room for a number), clock-board, crosshair (soft wool ring, readable on snow), throw-power (ring that is filled in 12 steps as one sheet of 4 columns), snowball-slot, snowball-slot-empty, hit-direction (soft curved arrow), name-ground, team-arrow (white, coloured by the game).
- Touch controls, 320 x 320 each, round felt cushions with a picture: pad-throw, pad-throw-big, pad-knead, pad-dodge, pad-slide, pad-stick-ground, pad-stick-knob.
- Icons, 192 x 192 each, sewn felt, readable at 32 pixels: play, friends, room, random, settings, sound, sound-off, music, music-off, language, back, close, ok, no, crown, medal-gold, medal-silver, medal-bronze, heart, star, star-empty, snowball, big-snowball, hit, knocked-down, dizzy, ping-good, ping-weak, ping-bad, chat, happy-face, sad-face, laugh-face, angry-face, help, lock, unlock, full-screen, share, clock.
- Backgrounds without transparency, 1920 x 1080: back-menu (the meadow in the evening sun with the village and lamps, calm in the middle), back-win (warm light, bunting, thrown caps), back-lose (the same place in blue dusk with one warm window, comforting and a little funny). No animals in them: the 3D figures stand in front.
- A pattern that repeats in both directions: pattern-knit 512 x 512.
Paint single pieces large with the built-in image tool on a plain ground, cut them out cleanly, keep light from the upper left and the same thread, felt and thickness everywhere. All buttons show clearly that they can be pressed; the pressed one is flatter.
${RULES}
DELIVER in out/: all PNG files, kit.json (name, file, width, height, margins, use), preview.html (without network: a menu, a waiting room for eight, the play screen for a computer and for a phone held sideways, the end of a round, built from the pieces with stand-in text in English and Japanese system type; buttons can be pressed), sheet.jpg (everything at a glance, icons also at 32 pixels), notes.md (short and honest).
`, files: ['kit.json', 'preview.html', 'sheet.jpg', 'button-main.png', 'panel.png', 'back-menu.png'] },
  'cv-shots': { refs: PLACE, names: ['fire-rifle', 'fire-pistol', 'fire-shotgun', 'fire-sniper', 'fire-mg', 'fire-world', 'gun-smoke', 'tracer', 'air-crack', 'hit-concrete', 'hit-rock', 'hit-metal', 'hit-wood', 'hit-glass', 'hit-sand', 'hit-tile', 'hit-water', 'hit-vest', 'hit-cloth', 'hit-helmet', 'knife-wall', 'holes', 'glass-crack'], text: effects('Shots and where they strike.', [
    ['fire-rifle', 'fire at the muzzle of a rifle seen from behind the weapon: small torn star of orange gas with three tongues, soft rim; four different ones in a row, one frame each and one of smoke after it; never white, never larger than a hand', 8, 0.12],
    ['fire-pistol', 'the same for a pistol: a short round tongue', 8, 0.1], ['fire-shotgun', 'a broad short cone of orange gas with single burning grains', 8, 0.16], ['fire-sniper', 'two flat tongues to the sides out of the brake and a rolling grey cloud (large)', 12, 0.5], ['fire-mg', 'long narrow tongue, five variants in turn', 10, 0.2],
    ['fire-world', 'the fire of another player\'s weapon seen from the side (to the right)', 8, 0.12], ['gun-smoke', 'thin smoke that curls from the muzzle after shots', 12, 1.4], ['tracer', 'a shot in flight to the right: thin warm line with a soft end', 4, 0.08], ['air-crack', 'a near miss passes: a faint bent line of pressed air', 6, 0.2],
    ['hit-concrete', 'grey dust jet out of the wall towards us, chips fall in arcs', 12, 0.7], ['hit-rock', 'red dust and splinters', 12, 0.7], ['hit-metal', 'a short spray of orange sparks that bounce, little smoke', 10, 0.4], ['hit-wood', 'pale splinters and a little dust', 10, 0.5], ['hit-glass', 'shards that tumble down', 12, 0.7], ['hit-sand', 'a narrow fountain of dry sand', 12, 0.7], ['hit-tile', 'broken glazed tile and white dust', 10, 0.6], ['hit-water', 'a thin splash and a ring', 10, 0.6],
    ['hit-vest', 'a shot stopped by armour: dull puff of dust and fibres, two small sparks; no blood', 8, 0.35], ['hit-cloth', 'a hit on clothing: a small puff of dust and threads; no blood', 8, 0.3], ['hit-helmet', 'a hit on the helmet, clearly different: bright metal sparks to one side and a ring of dust', 8, 0.4], ['knife-wall', 'a blade scratches a wall: short line of dust and three sparks', 8, 0.3],
    ['holes', 'not a motion: 16 still marks of shots, one per frame, seen exactly from the front: 4 concrete, 3 metal with bent rim, 3 wood, 2 rock, 2 glass, 2 tile; transparent round them', 16, 1], ['glass-crack', 'wired glass breaks step by step from one hole outward; last frame stays (large)', 8, 0.3]], cold) },
  'cv-blasts': { refs: PLACE, names: ['blast', 'blast-ground', 'blast-shards', 'smoke-start', 'smoke-loop', 'smoke-end', 'stun', 'stun-veil', 'bottle-burst', 'fire-floor', 'fire-end', 'fire-hand', 'drill-sparks', 'drill-smoke', 'cutter-sparks', 'vault-opens', 'gold-dust', 'barrel-burn'], text: effects('Grenades, fire and the work at the vault. A thrown thing must be seen in its true size, because players act by it.', [
    ['blast', 'the grenade bursts: one frame of deep orange heart, at once wrapped in dark earth-brown smoke with thrown dirt; the smoke column stands and tears (large); no white flash', 20, 1.6], ['blast-ground', 'seen exactly from above: ring of dust that runs outward along the floor (large)', 12, 0.8], ['blast-shards', 'dark splinters and pebbles flying out in arcs (large)', 12, 0.8],
    ['smoke-start', 'a smoke grenade opens: thick pale grey smoke wells up and fills a ball (large)', 16, 1.5], ['smoke-loop', 'one dense rolling piece of this smoke, many of them stand together as a wall 4 m wide that nobody sees through; runs round without a seam (large)', 16, 4], ['smoke-end', 'the piece thins, tears into rags and is gone (large)', 14, 2],
    ['stun', 'the stun grenade: a hard ring of pressed air and dust round a small amber point, no light (large)', 10, 0.5], ['stun-veil', 'what the stunned player sees over the whole picture: the rims darken and blur in slow blue-grey veils towards the middle, then clear again, one smooth breath, no brightness, no flicker (large); whole frame used, may touch the border', 16, 3],
    ['bottle-burst', 'the bottle breaks: shards, a low wave of burning liquid opens on the floor (large)', 14, 0.8], ['fire-floor', 'flames of 0.8 m on the floor, many side by side; runs round (large)', 16, 1.6], ['fire-end', 'they shrink to tongues and soot', 12, 1.2], ['fire-hand', 'the burning wick in the hand; runs round', 12, 1.0],
    ['drill-sparks', 'the drill in the steel door: a steady thin fan of orange sparks to the lower right; runs round', 12, 0.8], ['drill-smoke', 'thin cutting smoke above it; runs round', 16, 3], ['cutter-sparks', 'the drill is cut off: two short bursts of sparks', 10, 0.8], ['vault-opens', 'the great door gives way: dust falls from the joint and cold mist rolls out along the floor (large)', 16, 2.4], ['gold-dust', 'fine golden dust in the light over the open vault, a few slow glints, never blinking; runs round', 16, 5], ['barrel-burn', 'fire in a steel drum; runs round', 16, 1.8]], cold) },
  'cv-place': { refs: PLACE, names: ['dust-beam', 'sand-drift', 'dust-devil', 'heat', 'steam-jet', 'steam-soft', 'drip', 'water-ring', 'papers', 'leaves', 'tube-moths', 'cable-sparks', 'step-dust', 'land-dust', 'slide-dust', 'case-smoke', 'birds', 'cloud'], text: effects('What moves in the place by itself, quiet and slow, and under the feet. What runs round closes without a seam.', [
    ['dust-beam', 'motes in a slanting beam of amber light, few; runs round (large)', 16, 8], ['sand-drift', 'a thin veil of sand along the ground to the right; runs round (large)', 16, 4], ['dust-devil', 'a small far whirl of dust in the canyon; runs round', 16, 3], ['heat', 'grey-blue map of trembling hot air used to bend the picture: slow long waves; runs round', 16, 4],
    ['steam-jet', 'steam from a leaking pipe to the right; runs round (large)', 16, 1.6], ['steam-soft', 'soft steam over a floor grid; runs round (large)', 16, 6], ['drip', 'a drop falls from a pipe and breaks', 10, 1.2], ['water-ring', 'rings in a puddle seen from above', 12, 2], ['papers', 'three old sheets of paper lifted by the wind, nothing readable; runs round', 16, 5], ['leaves', 'dry desert leaves roll past to the right; runs round', 16, 4],
    ['tube-moths', 'two moths round a lamp, calm; runs round', 16, 4], ['cable-sparks', 'a torn cable drops a few slow orange sparks, once, seldom', 12, 0.9], ['step-dust', 'a boot in sand', 8, 0.4], ['land-dust', 'a landing after a jump, seen from the side', 10, 0.6], ['slide-dust', 'a fallen body or a dropped weapon stirs up dust', 10, 0.7], ['case-smoke', 'a hot case lies and smokes', 10, 1.2], ['birds', 'three far birds of prey circling, slow wings; runs round', 16, 4], ['cloud', 'one far thin evening cloud, wide, 12 variants of rest, no motion', 12, 12]], cold) },
  'cv-ui': { refs: PLACE, names: [], files: ['kit.json', 'preview.html', 'sheet.jpg'], text: `You are the lead interface artist of a small studio. Make the interface pictures of a game as one family.

${COLD}
THE HAND: a calm modern layout made of the station's own things: enamelled steel plates with worn edges, engraved lines, amber signal glass, punched tape, grease pencil. Dark petrol and warm grey, amber for what is chosen, pale blue-grey for the police, rust for the robbers. Quiet at the rims, nothing in the way of the eye in play, everything readable in half a second on concrete and in the dark.
WHAT IS NEEDED (each its own PNG with transparency in out/, twice the size in which it is shown; no words and no numbers anywhere, the game writes them)
- Stretchable pieces with four margins in kit.json: button-main, button-main-down, button-plain, button-plain-down, button-off, panel, panel-small, title-plate, tab, tab-on, field-input, row, row-own, bar-ground, bar-fill (white, coloured by the game), toast, note-kill (line of a hit list), wheel-slice (piece of a round choice for buying).
- Play: life-ground, armour-ground, ammo-ground, money-ground, clock-ground, score-police, score-robbers, radar-ground (round), radar-own, radar-foe, radar-goal, radar-drill, hit-mark, hit-mark-helmet, hurt-direction (soft arc in rust), crosshair-dot, crosshair-lines (one line, turned by the game), scope-heavy and scope-light (1920 x 1080 with a clear circle in the middle, fine lines, dark round it), progress-ring (12 steps, one sheet of 4 columns), goal-a, goal-b as shapes (vault wheel, turbine wheel), revive-not, spectate.
- Touch controls, 320 x 320: pad-fire, pad-aim, pad-reload, pad-jump, pad-crouch, pad-use, pad-knife, pad-throw, pad-next, pad-stick-ground, pad-stick-knob.
- Weapon pictures from the side, 640 x 240, white silhouettes with inner lines for list and purchase, own outlines of these classes: rifle-carbine (short black police carbine), rifle-bandit (wood and steel, curved magazine), rifle-scoped (magazine behind the grip, built-in scope), rifle-bullpup (long carrying handle), smg-police, smg-box, shotgun-pump, shotgun-auto, sniper-bolt, sniper-light, mg-belt, pistol-duty, pistol-heavy, pistol-old, knife-police, knife-robber, nade-blast, nade-smoke, nade-stun, nade-fire (bottle), drill, cutter, vest, helmet.
- Icons, 160 x 160, readable at 28 pixels: play, friends, room, random, settings, sound, sound-off, music, music-off, language, back, close, ok, no, buy, money, clock, trophy, medal-gold, medal-silver, medal-bronze, star, helmet-hit, knocked-out, assist, drill-set, drill-off, ping-good, ping-weak, ping-bad, chat, microphone, microphone-off, help, lock, full-screen, share, mouse, keyboard, gamepad, police-side, robbers-side.
- Backgrounds without transparency, 1920 x 1080, nobody in them, calm in the middle: back-menu (canyon with the gate in the evening sun), back-buy (open equipment locker), back-police-win (gate at dawn), back-robbers-win (open vault with gold light).
Paint single pieces large with the built-in image tool, cut them out cleanly, same light from the upper left, same steel everywhere.
${RULES}
DELIVER in out/: all PNG files, kit.json (name, file, width, height, margins, use), preview.html (without network: menu, waiting room for eight, buying, play screen for a computer and a phone held sideways over concept pictures, table at the end; stand-in text in English and Japanese system type), sheet.jpg (everything at a glance), notes.md (short and honest).
` },
  faces: { names: [], files: ['portraits.json', 'sheet.jpg', 'cover-wide.jpg', 'cover-square.jpg', 'cover-tall.jpg'], refs: { ...LOOK, ...Object.fromEntries(ANIMALS.map((a) => [`${a}.glb`, glb(a)])), 'sp-trees.png': 'sp-trees/out/sheet.png', 'sp-camp.png': 'sp-camp/out/sheet.png' }, blender: true, text: `You are the lead illustrator of a small studio. Make the portraits of all twelve players and the cover picture.

${WORLD}
refs/*.glb are the finished 3D figures: one skeleton, the same actions in all; mesh "team" (scarf and bobble) is nearly white and is multiplied by the team colour. Run Blender only by \`node blender.mjs <script.py>\` in this folder (no window; a run longer than 6 minutes is ended, so work in steps; do not start Blender yourself). The figures' colours are painted, show them unlit.

A. PORTRAITS, 512 x 512 with transparency, head and shoulders, from the real figures so that they match the game: for each of ${ANIMALS.join(', ')}: out/<animal>-calm.png (friendly, looks at us), -glad.png (laughs out loud), -hit.png (snow in the face, scream) and -sad.png. Pose the face bones yourself (jaw, brow, lid, mouth, tongue): the player must want to pick this one. Each fills its frame alike. The scarf neutral, and a second file <name>-team.png of the same size that holds only the scarf as a white mask, so that the game can colour it. A soft painted rim of warm light from the upper left holds them on any ground.
B. COVER: one painting of the battle at its best moment: a wild funny snowball fight in low golden sun, one animal in front throws with its tongue out, one gets the ball full in the face and tips over with its feet in the air, one hides behind a snow wall kneading, the others behind; red scarves against teal ones; the meadow, the wall, firs and the village far away. Build the arrangement in Blender from the real figures and paint over it with the built-in image tool, so that every animal stays the same as in the game (count paws, ears and tails). No words, no title; leave calm sky above for one. Every size arranged for itself, not cut: out/cover-wide.jpg 1920 x 1080, cover-square.jpg 1200 x 1200, cover-tall.jpg 1080 x 1920.
${RULES}
DELIVER in out/ also: portraits.json, sheet.jpg (all 48 portraits with red and teal scarves on light and dark ground, some at 64 pixels), notes.md (short and honest).
` },
};
const run = (set) => new Promise((done) => {
  const again = SETS[set], s = again.like ? { ...SETS[again.like], text: SETS[again.like].text + again.more } : again, dir = join(here, 'build/snow', again.dir ?? set); for (const d of ['out', 'refs']) mkdirSync(join(dir, d), { recursive: true });
  for (const [to, from] of Object.entries(s.refs)) copyFileSync(join(made, from), join(dir, 'refs', to));
  const stop = s.blender ? serve(dir) : () => {};
  writeFileSync(join(dir, 'prompt.txt'), s.text);
  const own = join(homedir(), '.local/bin/codex'), env = { ...process.env }; for (const key of ['OPENAI_API_KEY', 'CODEX_API_KEY', 'ANTHROPIC_API_KEY']) delete env[key];
  const child = spawn(existsSync(own) ? own : 'codex', ['exec', '--ephemeral', '--skip-git-repo-check', '--ignore-user-config', '--sandbox', 'workspace-write', '--cd', dir, '--enable', 'image_generation', '-c', 'approval_policy="never"', '-c', 'web_search="disabled"', '--effort', 'xhigh', '-'], { env, stdio: ['pipe', 'pipe', 'pipe'] });
  const log = createWriteStream(join(dir, 'run.log')); child.stdout.pipe(log); child.stderr.pipe(log); child.stdin.end(s.text);
  child.on('error', (e) => { console.error(e.message); done(1); });
  child.on('exit', (code) => { stop(); const no = (s.files ?? s.names.map((n) => n + '.png')).filter((f) => !existsSync(join(dir, 'out', f))); console.log(new Date().toLocaleString('ja-JP', { timeZone: 'Asia/Tokyo' }), set, 'exit', code, no.length ? 'MISSING ' + no.join(' ') : 'all there'); done(code ?? 1); });
});
const list = process.argv.slice(2); if (!list.length || list.some((s) => !SETS[s])) { console.error('Sets: ' + Object.keys(SETS).join(' ')); process.exit(2); }
process.exit((await Promise.all(list.map(run))).some(Boolean) ? 1 : 0);
