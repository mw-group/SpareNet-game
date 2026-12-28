// Lets the installed Codex CLI (subscription, no API) paint what the snowball fight still lacks, one run per set:
//   node games/subgame/art-tool/snow.mjs <set ...>
// Works only in art-tool/build/snow/<set>/; nothing is copied into a game from here. Ordered by the owner 12-29 08:54 (effects, interface, sound).
import { spawn } from 'node:child_process';
import { copyFileSync, createWriteStream, existsSync, mkdirSync, writeFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { serve } from './blender-serve.mjs';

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
const effects = (what, list) => `You are the lead effects artist of a small studio. Paint a family of moving effects as sheets of frames.

${WORLD}
THIS FAMILY
${what} Seen from 5 to 7 metres behind and above, on bright snow: white alone disappears there, so every effect carries lilac-blue shade and a warm peach light side and reads by its shape.

THE EFFECTS (name: what; number of frames; seconds)
${list.map(([n, w, f, s]) => `- ${n}: ${w}; ${f} frames; ${s} s`).join('\n')}

HOW TO BUILD
- One PNG with transparency per effect: out/<name>.png, frames in reading order in 4 columns, each frame 256 x 256 (where I say large: 512 x 512).
- Frames are ONE motion, not a row of separate drawings. Best way: paint a few rich pieces with the built-in image tool (lumps of snow, crumbs, puffs, wool stars) on a plain ground, cut them out, and let a
  Python program move, grow, turn, break and dissolve them on real paths with weight along a designed curve of time. Dissolve into crumbs, not by mere fading.
- Strong in the first or second frame, then calm. Shape and timing are funny: squash, plop, one late crumb.
${RULES}
DELIVER in out/: the PNG sheets; effects.json: { "<name>": { "file", "columns": 4, "rows", "frames", "width", "height", "seconds", "loop", "anchor": [x, y] in 0..1 where it sits on the world, "size": width in metres, "faces": "camera" | "ground" | "up", "blend": "normal" | "add" } };
preview.html: one page without network that plays all of them at the right speed over a snow ground and a dark one, with names; sheet.jpg: four moments of every effect; notes.md: short and honest, what is still weak.
`;
const SETS = {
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
  const s = SETS[set], dir = join(here, 'build/snow', set); for (const d of ['out', 'refs']) mkdirSync(join(dir, d), { recursive: true });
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
