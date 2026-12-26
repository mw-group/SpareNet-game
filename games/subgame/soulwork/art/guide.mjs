// Three proposals for the guide, "the one who keeps the lamps" (docs/GUIDE.md), drawn by the installed Codex CLI with its built-in image tool (the owner's subscription, no API):
//   node games/subgame/soulwork/art/guide.mjs <1|2|3> [--again "what to do better"]
// Codex works only in art-tool/build/soulwork-guide/<number>/ and leaves guide.png there. The chosen ones go to concepts/ by hand.
import { spawn } from 'node:child_process';
import { copyFileSync, createWriteStream, existsSync, mkdirSync } from 'node:fs';
import { homedir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const args = process.argv.slice(2), at = args.indexOf('--again');
const again = at >= 0 ? args.splice(at, 2)[1] : undefined;
const [name] = args;

const WOMAN = {
  1: `THE QUIET ONE. A long, soft oval face with high smooth cheeks, a small full mouth, a fine straight nose, long level brows. Large heavy-lidded eyes look down to
the lamp, the lashes low; a stillness as if she listened. Long straight black hair, parted in the middle, a little past the waist; the ends and single
strands rise slowly as if under water. She wears one long plain robe of pale washed ink white with very wide sleeves, high at the neck, hardly a fold, like a sheet of paper on which
nothing has been written yet; a narrow sash whose ends float upwards. She holds the lamp low before her with both hands.`,
  2: `THE COOL ONE. A clear-cut face: strong cheekbones, narrow chin, defined jaw, a slightly aquiline nose, straight dark brows, a firm finely drawn mouth without a smile.
Long almond eyes, very light grey, look STRAIGHT at us, calm and awake, not unkind. Dark hair pulled tightly up into a high tail that floats upwards and sideways like
smoke; the neck is free, a few short hairs at the temple. She wears the old service coat of a weigher's clerk, pale grey white: closed stand-up collar, narrow sleeves with worn
cuffs, firmly belted waist, a long skirt split for walking over narrow trousers and boots; row of small dull buttons. Upright, one hand holds the lamp out at breast height, the other rests on the rope at her waist.`,
  3: `THE WARM ONE. A heart-shaped, softer face with round cheeks, a slightly turned-up nose, a few freckles, a wide mouth with the beginning of a smile, one corner higher; warm dark eyes with small laughing
folds below them, the head tilted to one side. Chestnut-dark wavy hair, loosely pinned up with a plain wooden pin, half undone; locks float up round her face and neck. She wears many thin
layers of old washed cloth one over another, cream, ash and pale grey, a wrapped shawl, sleeves worn thin and frayed at the hem and turned back at the wrists, a long skirt of three uneven
layers whose edges lift. One hand raises the lamp beside her cheek as if to see who comes, the other is held out open, palm up, as a greeting.`,
};
if (!WOMAN[name]) { console.error('Usage: node guide.mjs <1|2|3> [--again "..."]'); process.exit(2); }

const here = dirname(fileURLToPath(import.meta.url)), dir = join(here, '../../art-tool/build/soulwork-guide', name);
mkdirSync(dir, { recursive: true });
copyFileSync(join(here, 'concepts/ink-a.jpg'), join(dir, 'hand.jpg'));

const prompt = `You are the character artist of a small studio that makes a dark, melancholy action adventure. Paint ONE character sheet with the built-in image
tool. The owner of the game will choose the guide of his players between three women by looking at one sheet for each. What counts most for him: SHE MUST BE
STRIKINGLY BEAUTIFUL, a face one remembers after one glance. You draw this one woman.

WHO SHE IS
The dead have weight, and a city steals it. She was the first from whom it was taken, so thoroughly that nothing was left: she cannot stand on the ground any more. She waits at the
scale lamps, keeps their light, and is the first who speaks to the hero.
${WOMAN[name]}

THE SAME FOR ALL THREE
- A grown woman, 25 to 30 years old, clearly adult in face and figure, real proportions of seven and a half to eight heads. Her beauty lies in her face, her bearing and
  her lightness. She is fully dressed, cloth opaque, neckline closed.
- She has no weight: hair, sash ends and hems drift slowly UPWARDS. The tips of her feet hang a hand's breadth clear of the ground, toes pointing down, relaxed as in
  water; under them, apart from them, lies a soft pale shadow on the stone. One must see at once that she floats.
- A thin hemp rope is knotted round her waist and runs, slightly taut, to the iron post of the scale lamp beside her: it keeps her from drifting away.
- The scale lamp: an iron post of a man's height with a small level beam on top, from one arm a lantern of amber glass, from the other a round stone weight, as at the right side of hand.jpg.
- In her hand a small lantern with warm amber light. It lights her face and hands from below and the side, softly, without hard shadows on the face.
- Clothes in pale washed ink white: she is the brightest thing in the picture. Behind her a wall of black, dry brushed ink; a little pale mist at the ground.
- The only red: one small cinnabar seal hanging at her rope. No other red, no make-up red. The only warm light: the two lanterns.

THE PICTURE
Landscape 16:9, as large as the tool gives. LEFT HALF: her whole figure beside the scale lamp, from the hair to the shadow under her feet, nothing cut off, about 85 percent
of the height. RIGHT HALF: a large portrait of the SAME woman, head and shoulders, nearly from the front, same face, same hair, same clothes, same light, with her expression as described. The two halves
flow into one another through mist or brush strokes, no hard frame. No text, no letters, no signature, no border.

THE HAND
hand.jpg is a picture of the game. Take from it ONLY the way it is painted (broad wet and dry ink strokes on warm paper, soft washes, hand-drawn contour, almost no colour) and
the shape of the scale lamp. Do not take over its scene, its people or its layout. The face is painted with finer strokes than the rest: soft washes for the skin, clean lines for lids,
nose and lips, clear light in the eyes. Not a photograph, not a 3D render, not Japanese animation, no big doll's eyes, no plastic skin. Original: no known character, no known actress or person, no known costume.

WORK
- Make the picture, OPEN it, then cut out and enlarge the face, the eyes, the mouth, each hand and the feet and look at every one of them as a strict art director: both eyes the same size, on one
  line, looking to the same place, irises round; mouth and nose straight in the axis of the face; ears right; every hand four fingers and a thumb, natural joints, really holding what it holds; both halves the same person;
  feet clear of the ground; the rope leads from the waist to the post; nothing smeared; and above all: is she beautiful, would you remember her tomorrow? If one thing fails, make the picture again or correct it with the
  tool from your best one. At most five pictures in all. Leave the best as guide.png in this folder (the full size of the tool), the others as try-1.png and so on.
- notes.md: three lines, honest: what is good, what is still wrong.
- Use no network and no other folder, install nothing, start no other program than needed for copying, cropping and looking at pictures.
${again ? `\nThis folder already holds your earlier work. What must become better:\n${again}\n` : ''}`;

const own = join(homedir(), '.local/bin/codex'), env = { ...process.env };
for (const key of ['OPENAI_API_KEY', 'CODEX_API_KEY', 'ANTHROPIC_API_KEY']) delete env[key];
const child = spawn(existsSync(own) ? own : 'codex', ['exec', '--ephemeral', '--skip-git-repo-check', '--ignore-user-config', '--sandbox', 'workspace-write', '--cd', dir,
  '--enable', 'image_generation', '-c', 'approval_policy="never"', '-c', 'web_search="disabled"', '--effort', 'high', '-'], { env, stdio: ['pipe', 'pipe', 'pipe'] });
const log = createWriteStream(join(dir, 'run.log'));
child.stdout.pipe(log); child.stderr.pipe(log);
child.stdin.end(prompt);
child.on('error', (e) => { console.error(e.message); process.exitCode = 1; });
child.on('exit', (code) => { console.log(name, 'exit', code, existsSync(join(dir, 'guide.png')) ? 'guide.png' : 'NO PICTURE'); process.exitCode = code ?? 1; });
