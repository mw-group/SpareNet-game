// Lets the installed Codex CLI (subscription, no API) paint moving effects as sheets of frames, one run per set:
//   node games/subgame/art-tool/fx.mjs <set ...>
// Sets are below. Codex works only in art-tool/build/fx/<set>/; nothing is copied into a game from here. Ordered by the owner 12-28 14:39 for soulwork.
import { spawn } from 'node:child_process';
import { copyFileSync, createWriteStream, existsSync, mkdirSync, writeFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { basename, dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url)), games = join(here, '..');
const REFS = [1, 2, 3, 4, 5].map((i) => `soulwork/art/cover/shots/${i}.jpg`).concat('soulwork/art/concepts/ink-a.jpg').filter((f) => existsSync(join(games, f)));
const BOSS = `The attacks of the great monsters; the hero is 1.7 m tall beside them. The owner asks for effects when the bosses attack. Each effect plays from the moment the blow falls (never before: the raised arm stays clear to read) and shows honestly how far the blow reaches. Each monster has its own material and hand, told apart without seeing the monster. Look at the pictures refs/*-sheet.png of the monsters. Give the arcs and rushes in 512 x 256 and everything that bursts or runs round in 512 x 512. THE MONSTERS: `;
const SETS = {
  blows: ['What is seen when weapons meet something. The owner says of the present game: "when I hit there is no effect, it feels bare".', [
    ['hit-light', 'a light cut that lands on a foe: ink thrown off in the direction of the cut, a few drops flying ahead (cut goes from left to right)', 8, 0.32],
    ['hit-heavy', 'a heavy cut that lands: a broad burst of wet ink with a torn dry-brush rim and heavy drops, a dark core that opens into a ring', 10, 0.5],
    ['hit-thrust', 'a thrust that lands: a narrow jet through and out behind (goes to the right)', 8, 0.32],
    ['hit-blunt', 'a hammer that lands: a round flattened shock of ink dust with chips of dull lead', 10, 0.5],
    ['block', 'a blade stopped by a shield: short pale scratches of a dry brush and a few warm amber specks, no star of light', 8, 0.3],
    ['parry', 'the well timed parry, the best moment of a fight: one clean crescent of brush ink that opens and leaves a thin ring, a little amber in its heart', 12, 0.6],
    ['wall', 'a blade that strikes stone: stone dust, two or three chips, one scratch', 8, 0.35],
    ['swing', 'the way of a blade through the air, one wide arc from left to right seen from above, a loaded brush at the start and dry bristles at the end; it fades from its beginning on', 8, 0.28],
    ['critical', 'the blow into an opened foe: ink bursts out behind in a tall fan and slowly sinks as heavy drops', 14, 0.9]]],
  bodies: ['What bodies and grounds do: steps, falls, death, great blows of monsters. In this world the dead have weight: what they lose is heavy grey lead and ink, never blood and never glowing magic.', [
    ['step-dust', 'a small low puff of dust under a running boot', 8, 0.45],
    ['roll-dust', 'the longer low trail of dust of a roll (goes to the right)', 10, 0.6],
    ['land', 'a landing after a jump: a flat ring of dust that runs outward along the ground, seen from a low side view', 10, 0.6],
    ['slam', 'a giant fist or belly striking the ground: a tall ragged wall of dust and broken stones that runs outward and sinks; the greatest effect of the game', 16, 1.2],
    ['ground-crack', 'seen exactly from above: brush cracks run out in the paving from one point and stay, the last frame stays', 8, 0.4],
    ['death', 'a foe goes to nothing: its outline of ink runs down, the colour drains to the ground like wet ink, a few lead flakes fall; nothing rises', 16, 1.6],
    ['weight-taken', 'the weight of a slain foe is drawn to the hero: short heavy threads of ink with lead beads, bending, coming in from the left to the middle', 12, 0.8],
    ['drink', 'the hero drinks broth: a thin warm breath that curls up once and is gone, pale with a touch of amber', 12, 1.0],
    ['lamp-lit', 'a lamp takes fire: one soft warm bloom of light on paper-like haze that opens slowly and stays as a quiet glow, no sparks', 12, 1.4],
    ['boss-rise', 'a boss enters: broad slow tongues of ink climb from the floor on both sides and lie down again', 16, 2.0]]],
  scenes: ['What moves in the places while nobody fights. The owner says: "the scenes have no effects either". All of these run round without a seam (last frame leads into the first), quiet and slow.', [
    ['mist-low', 'a wide bank of low mist along the ground, wide format', 16, 8],
    ['mist-wisp', 'one torn wisp of mist drifting', 12, 6],
    ['dust-light', 'motes of dust in a slanting beam of pale light, very few', 16, 8],
    ['ash', 'grey flakes that sink slowly and tilt', 16, 6],
    ['paper-scraps', 'small torn scraps of blank paper lifted by the wind', 16, 5],
    ['lamp-flame', 'the warm flame of the lamps: calm, amber, painted with a brush, it only leans a little', 12, 2.4],
    ['lead-steam', 'heavy grey steam over liquid lead', 16, 6],
    ['spark-drift', 'a few dim embers over a foundry fire, slow, amber going to grey', 16, 5],
    ['water-ring', 'seen from above: rings on black water from one drop', 12, 2.5],
    ['drip', 'one heavy drop of ink falls from above and breaks', 10, 1.2],
    ['wind-lines', 'long thin dry-brush strokes of wind passing', 12, 3],
    ['birds-far', 'three far birds in brush strokes, wings beating slowly', 12, 2]]],
  // Owner, 12-28 18:10: "add some effects for the attacks of the bosses".
  'boss-1': [BOSS + `THE SWALLOWER (4.2 m, a bloated body full of swallowed lead weights; heavy at first, later an empty skin that floats) and THE HOUSEHOLD (5.2 m, a walking wooden house on legs; later six people hand in hand round a table).`, [
    ['belly-fall', 'the swallower throws its whole belly on the ground: a very broad low wave of thick lead dust and wet ink pressed out on both sides, stones hop once; low and wide, not a tall wall', 14, 1.1],
    ['arm-sweep', 'its huge soft arm sweeps flat from left to right: one very wide heavy smear of a fat wet brush with torn lower rim and dust dragged along the ground', 10, 0.55],
    ['lead-spew', 'it spits lead: a heavy grey stream with lumps that arcs to the right and falls, seen from the side', 12, 0.8],
    ['lead-splash', 'a lump of lead hits the paving: a crown of thick dull metal drops that falls back at once and a flat puddle that stays', 10, 0.7],
    ['skin-swoop', 'the empty body rushes past to the right: long thin veils of dry ink like torn cloth in wind', 10, 0.6],
    ['skin-billow', 'the twisted skin bursts open: a ring of ragged veils opens in all directions and hangs a moment', 12, 0.8],
    ['house-kick', 'a beam leg of the house strikes: splinters, wood dust and one hard curved stroke (to the right)', 10, 0.55],
    ['house-sit', 'the house drops on the ground: dust squirts out flat below on both sides, boards and straw jump up a little', 14, 1.1],
    ['six-ring', 'seen exactly from above: six people whirl hand in hand, a turning wheel of six dry brush strokes round an empty middle, once round', 12, 0.8]], ['swallower', 'household']],
  'boss-2': [BOSS + `THE STRAIGHTENER (4.4 m, a stiff crooked figure with a giant ruler; it draws straight lines on the ground and strikes along them) and THE ALLBEARER (3.6 m, an old man bent under a mountain of other people's burdens, stone and lead).`, [
    ['ruler-line', 'seen exactly from above: a dead straight ink line is drawn along the ground from left to right, wet and dark at the tip, thin and dry behind; the last frame stays as the warning', 12, 0.9],
    ['ruler-strike', 'the giant ruler falls along that line (left to right, seen from a low side view): a long low hard wall of dust, all at once over the whole length, straight as a rule', 12, 0.8],
    ['ruler-sweep', 'the ruler sweeps level from left to right: one thin exact very wide arc, sharp outer rim, short tick marks torn off it', 10, 0.45],
    ['ruler-thrust', 'the point of the ruler thrusts to the right: a narrow straight dry stroke with a square end', 8, 0.35],
    ['shoulder-rush', 'the old man rams forward to the right: heavy dust thrown up behind and pebbles rolling along', 12, 0.8],
    ['mountain-sway', 'the mountain on his back swings round from left to right: a broad slow dark arc of stone dust with falling stones and small household shapes too vague to name', 12, 0.8],
    ['knee-drop', 'his knee strikes: a round low ring of dust, few big slabs tilt up and lie down', 12, 0.9],
    ['palm-press', 'seen exactly from above: a giant open hand is pressed on the ground; the ink is pushed out round a hand-shaped empty place, the print stays', 10, 0.6],
    ['quake-ring', 'seen exactly from above: a ring of broken paving and dust runs outward from a small middle to the rim of the frame, thin enough to be rolled through', 14, 0.9]], ['straightener', 'allbearer']],
  'boss-3': [BOSS + `THE GATHERER (3.4 m, grown together with a winch, throws and pulls ropes in the high pan) and THE SHADOW (1.8 m, the hero's own shadow made of ink, fights with the hero's weapons).`, [
    ['noose-whirl', 'seen exactly from above: a rope noose whirls round, dry strokes that turn faster; runs round without a seam', 12, 0.6],
    ['rope-lash', 'a rope end lashes far along the ground to the right: one long snaking whip stroke, straw fibres fly at its end, a line of dust below', 10, 0.5],
    ['rope-snap', 'a taut rope tears: both ends jump back, fibres burst from the middle, slow falling threads', 10, 0.6],
    ['spool-sweep', 'the winch arm sweeps half round from left to right: three or four rope strokes side by side in one wide arc', 10, 0.55],
    ['unwind', 'seen exactly from above: he whirls once all round, ropes stand out like spokes and trail; an even wide ring', 12, 0.8],
    ['ink-cut-light', 'the light cut of the shadow, left to right: a wet black stroke with a paper-pale rim so that it is seen on dark ground; its tail breaks into drops that hang', 10, 0.4],
    ['ink-cut-heavy', 'its heavy cut: broad black stroke, slower, the pale rim tears, long threads of ink run down from it', 12, 0.65],
    ['ink-ward', 'the shadow wards off a blow with its bare hand: ink closes to a small round shield and spreads as ripples', 10, 0.5],
    ['ink-leap', 'the shadow rushes to the right: its outline pulls out long into threads of ink that find each other again', 10, 0.55]], ['gatherer', 'shadow']],
  // Owner, 12-28 19:03: "death of monsters, death of the hero and drinking need effects too". One of each was in "bodies" (death, drink) and stays the ordinary one.
  fates: [`Three moments that must be felt: a monster dies, the hero dies, the hero drinks. In this world the dead have weight: what leaves a body is ink and dull grey lead that sink; nothing rises to heaven, no souls, no glowing magic, no blood. refs/foe-death.png and refs/hero-drink.png are the finished ordinary versions: the new ones belong to the same family and each must be told from them at a glance. Give all of them in 512 x 512, except drink-mouth and drink-empty. They are laid over and around the real 3D body, which stays visible at the beginning: leave the middle airy.`, [
    ['foe-small', 'a small light foe dies: it is blown apart to one quick wet blot, three or four flakes of lead tumble down, thin threads run off', 12, 0.9],
    ['foe-heavy', 'a big armoured foe dies: it sinks to its knees in its own ink, thick lead plates break off on both sides and drop, a low ring of dust when it touches the ground', 16, 1.8],
    ['foe-executed', 'a foe dies by the execution blow: a long tall brush stroke stands behind it for a moment, tears from the top and falls as rain of ink', 16, 1.6],
    ['boss-crack', 'a great monster is beaten, first part: dark brush cracks run over a huge body from the middle outward, pieces hang still for a moment', 14, 1.6],
    ['boss-fall', 'second part: everything it carried comes off, a slow heavy waterfall of ink and lead plates pours down over the whole height and spreads flat on the ground; the greatest and slowest effect of the game', 20, 3.2],
    ['boss-quiet', 'third part: a few last flakes sink through settling dust, then stillness; ends empty', 16, 3.0],
    ['hero-falls', 'the hero dies: his own ink runs out of him to the ground in a slow widening pool with soft wet fingers, seen from a low side view', 16, 2.0],
    ['hero-pool', 'the same pool seen exactly from above: it opens quietly round an empty middle and the last frame stays', 16, 2.4],
    ['hero-weight', 'the weight he carried leaves him: dull lead pieces roll off to both sides, come to rest and stay lying', 14, 1.4],
    ['hero-ink-in', 'the picture after his death closes: wet ink creeps in from all four rims towards the middle and leaves a small pale opening, then closes; whole frame used, this one alone may touch the border; one smooth motion, no pulse', 16, 2.4],
    ['hero-returns', 'he comes back at a lamp: scattered ink on the ground draws together to one dark shape as tall as a man, with one small touch of lamp amber in its heart', 16, 1.8],
    ['drink-mouth', 'the bottle is at his lips: small warm drops and a short breath of steam beside the mouth', 10, 0.7],
    ['drink-heal', 'the broth works: from the breast a warm pale wash with a touch of amber spreads slowly through a standing body shape and is drunk up by it; quiet, clear to see from behind at 4 metres', 14, 1.1],
    ['drink-ground', 'at the same moment on the ground, seen exactly from above: a soft amber-pale ring of wash opens round his feet once and dries', 12, 1.0],
    ['drink-spilled', 'he is struck while drinking: the broth splashes away to the right in a torn arc of warm drops', 10, 0.6],
    ['drink-empty', 'the bottle is empty: one single last drop falls and a little grey dust', 8, 0.6]], [], { 'foe-death.png': 'bodies/death.png', 'hero-drink.png': 'bodies/drink.png' }],
  // Owner, 12-28 21:21: a hidden great sword, three blows: slantwise left to right, once more, then the great sweep.
  hidden: [`The strong blow of the one hidden great sword, the most beautiful and most terrible stroke of the game: three cuts in a row, each larger than the one before. The blade cuts weight itself, so each cut leaves a WOUND IN THE PICTURE: a long black stroke of wet ink that reaches far beyond the blade, hangs in the air for a moment, opens along its middle like torn paper and closes again. ONE exception to the colours, for this weapon alone: a thin line of dull CINNABAR RED, the red of a seal on an old painting, runs along the heart of the stroke and dries to brown-black; it never glows and never looks like blood. A pale rim of paper keeps the black visible on dark ground. Your own design, not the look of any other game. Seen from behind the hero, who stands in the middle: his body must stay visible. All 512 x 512. refs/hidden-swing.png and refs/hidden-heavy.png are the ordinary swing and hit: this must be worlds above them.`, [
    ['cut-hold', 'he holds his breath before the first cut: thin ink threads and small lead flakes near the ground are drawn slowly towards the blade at the upper left; runs round without a seam', 12, 1.0],
    ['cut-one', 'the first cut: one long slightly curved stroke from UPPER LEFT to LOWER RIGHT, whole length there in the second frame, hangs, opens a finger wide along the cinnabar line, closes and breaks into dry bristles', 14, 0.9],
    ['cut-two', 'the second cut: again from UPPER LEFT to LOWER RIGHT, steeper, longer and broader, two bristle strokes beside the main one, heavy drops torn off at its lower end', 14, 1.0],
    ['cut-three', 'the great sweep from LEFT to RIGHT, seen from behind and a little above, a level ellipse all across the picture round the hero in the middle, the far side thin, the near side broad: a black river of ink with the cinnabar line in it, dust lifted below it; it hangs longest, then falls down as rain of ink', 18, 1.5],
    ['cut-three-ground', 'the same sweep seen exactly from above for the ground: an open ring from the left over the front to the right, a scratch in the paving and dust blown outward', 16, 1.3],
    ['cut-hit', 'what the stroke does to a body: a slanting black opening (upper left to lower right) with torn paper rim, out of which flat lead flakes burst and drop', 12, 0.7],
    ['cut-after', 'after the last blow: thin scraps of ink sink all round him in stillness and dry away; ends empty', 14, 1.8]], [], { 'hidden-swing.png': 'blows/swing.png', 'hidden-heavy.png': 'blows/hit-heavy.png' }],
};
const prompt = (set, refs) => `You are the lead effects artist of a small studio. Paint a family of moving effects for a finished game as sheets of frames.

THE GAME
"Lighter Than the Dead", a dark slow souls-like seen from behind the hero, painted like Chinese and Japanese ink: near black masses, middle greys, warm
paper white, and amber only for lamps. Look at the pictures first: ${refs.join(', ')}. Your effects must look as if the same brush had made them: wet and dry ink,
torn bristle rims, drops, washes on paper. Not glossy, not neon, not anime stars, no blood, no lens flare.

THIS FAMILY
${SETS[set][0]}

THE EFFECTS (name: what; number of frames; seconds)
${SETS[set][1].map(([n, w, f, s]) => `- ${n}: ${w}; ${f} frames; ${s} s`).join('\n')}

RULES THE OWNER HAS GIVEN
- Nothing flickers or trembles, no flash, no white-out: brightness and size change in one smooth way from frame to frame. His eyes tire easily.
- Strong at the first or second frame, so that a blow feels like a blow, then it calms down. A player must still see the foe through it: airy, with holes.
- Every effect has its own shape; nobody may mistake light for heavy, or a cut for a hammer.

HOW TO BUILD
- One PNG with transparency per effect: out/<name>.png, frames in reading order in a grid of 4 columns, each frame 256 x 256 (wide ones 512 x 256; the great
  ones slam, death, critical, boss-rise, mist-low 512 x 512). Straight alpha. No frame touches its border: 6 pixels free (for wide running mist the sides may fade out).
  Transparent pixels carry the colour of their neighbours, so that no pale or dark rim shows when the picture is made smaller.
- Frames must be ONE motion, not a row of separate drawings. The best way: paint a few rich pieces with the built-in image tool (single ink splashes, drops, dry
  strokes, smoke, flakes on plain white), cut them out by darkness, and let a Python program (numpy and Pillow are there; ffmpeg too) move, grow, thin, tear,
  bend and dissolve them along a designed curve of time, with many particles that fly on real paths. Use dissolving by noise, not mere fading.
- Keep make.py, which builds everything again. Install and download nothing, use no network, write only in this folder.
- Look at your work: make contact sheets on light stone, on dark stone and over the pictures of the game, open them, and criticise them as a strict art
  director; play them (several frames one after the other, differences of neighbours). Improve at least twice. Dull grey fog without form is a failure, so is a symmetric burst.

DELIVER in out/
- the PNG sheets, effects.json: { "<name>": { "file", "columns": 4, "rows", "frames", "width", "height", "seconds", "loop", "anchor": [x, y] in 0..1 where it sits on the world, "size": width in metres, "faces": "camera" | "ground" | "up", "blend": "normal" | "add" } }
- preview.html: one page without network that plays every effect over and over at its right speed, side by side on a light and a dark ground, with its name; for the
  blows also a slow version at a quarter of the speed. preview.mp4: the same as a film of about 20 seconds, 1280 wide.
- sheet.jpg: one picture with four moments of every effect. notes.md: honest and short, what you are not satisfied with.
`;
const run = (set) => new Promise((done) => {
  const dir = join(here, 'build/fx', set); for (const d of ['out', 'refs']) mkdirSync(join(dir, d), { recursive: true });
  const refs = REFS.map((f) => { copyFileSync(join(games, f), join(dir, 'refs', basename(f))); return 'refs/' + basename(f); });
  for (const m of SETS[set][2] ?? []) { const f = join(here, 'build/codex-model', m === 'shadow' ? 'sw-moves-shadow' : 'sw-' + m, 'out/sheet.png'); if (!existsSync(f)) throw new Error('no picture of ' + m); copyFileSync(f, join(dir, 'refs', m + '-sheet.png')); refs.push(`refs/${m}-sheet.png`); }
  for (const [to, from] of Object.entries(SETS[set][3] ?? {})) { copyFileSync(join(games, 'soulwork/art/fx', from), join(dir, 'refs', to)); refs.push('refs/' + to); }
  const text = prompt(set, refs); writeFileSync(join(dir, 'prompt.txt'), text);
  const own = join(homedir(), '.local/bin/codex'), env = { ...process.env }; for (const key of ['OPENAI_API_KEY', 'CODEX_API_KEY', 'ANTHROPIC_API_KEY']) delete env[key];
  const child = spawn(existsSync(own) ? own : 'codex', ['exec', '--ephemeral', '--skip-git-repo-check', '--ignore-user-config', '--sandbox', 'workspace-write', '--cd', dir, '--enable', 'image_generation', '-c', 'approval_policy="never"', '-c', 'web_search="disabled"', '--effort', 'xhigh', '-'], { env, stdio: ['pipe', 'pipe', 'pipe'] });
  const log = createWriteStream(join(dir, 'run.log')); child.stdout.pipe(log); child.stderr.pipe(log); child.stdin.end(text);
  child.on('error', (e) => { console.error(e.message); done(1); });
  child.on('exit', (code) => { const no = SETS[set][1].filter(([n]) => !existsSync(join(dir, 'out', n + '.png'))).map(([n]) => n); console.log(new Date().toLocaleTimeString('ja-JP', { timeZone: 'Asia/Tokyo' }), set, 'exit', code, no.length ? 'MISSING ' + no.join(' ') : 'all there'); done(code ?? 1); });
});
const list = process.argv.slice(2); if (!list.length || list.some((s) => !SETS[s])) { console.error('Sets: ' + Object.keys(SETS).join(' ')); process.exit(2); }
process.exit((await Promise.all(list.map(run))).some(Boolean) ? 1 : 0);
