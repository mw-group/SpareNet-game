// Concept pictures of the first area, drawn by the installed Codex CLI with its built-in image tool (the owner's subscription, no API):
//   node games/subgame/soulwork/art/concepts.mjs <grey|dry|ink> [picture whose layout is to be kept] [--again "what to do better"]
// Codex works only in art-tool/build/soulwork-concepts/<direction>/ and leaves a.png, b.png, c.png there. The chosen ones go to concepts/ by hand.
import { spawn } from 'node:child_process';
import { copyFileSync, createWriteStream, existsSync, mkdirSync } from 'node:fs';
import { homedir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const args = process.argv.slice(2), at = args.indexOf('--again');
const again = at >= 0 ? args.splice(at, 2)[1] : undefined;
const [name, layout] = args;

const LOOK = {
  grey: `GREY COLD STONE. The gate is a town of large pale grey blocks climbing a cliff in thin cold fog: tall narrow weighing houses grown together,
buttresses, slate roofs, stairs instead of streets, rusted iron beams and pulleys, thick hemp ropes. Colours: blue greys, chalk, slate, dull rust.
Overcast, late, heavy; deep shade under arches and roofs, so that the lighter worn road stands out.`,
  dry: `WITHERED YELLOW MOOR. The gate lies on a high, windswept moor under a low ochre and grey sky. No town here: a sunken road of cracked earth and
old slabs between leaning timber hoists, half buried stone scales, a few huts of dry stone and grey planks, one long broken customs wall, dead trees with few
thick branches from which ropes and weights hang. Colours: bone, straw, ochre, umber, lichen, cold grey far away. Wide and lonely. Grass only as single
simple tufts and as paint on the ground.`,
  ink: `BLACK INK. The gate on a mountain pass that seems painted with brush and ink on old paper, and yet is a real 3D game world. Rock walls, plank
walks along the cliff, timber hoists and the gate house are built of broad wet and dry brush strokes; edges break up into dry brush; ropes are single brush lines;
distance is washed out in two or three pale layers with empty paper-coloured mist between them. Almost no colour: ink black, warm greys, paper; one restrained
cinnabar red only on small things (cords, a stain on a slip). Nobody's real country: no temples, pagodas, torii, dragons, bamboo hats.`,
};
if (!LOOK[name]) { console.error('Usage: node concepts.mjs <grey|dry|ink> [layout picture] [--again "..."]'); process.exit(2); }

const dir = join(dirname(fileURLToPath(import.meta.url)), '../../art-tool/build/soulwork-concepts', name);
mkdirSync(dir, { recursive: true });
if (layout) copyFileSync(layout, join(dir, 'layout.png'));

const prompt = `You are the art director of a small studio that begins a dark, melancholy action adventure seen from behind the hero. Paint concept pictures
with the built-in image tool. The owner will choose between three art directions by looking at the same scene in each; you do this one direction.

EVERY PICTURE IS A SCREENSHOT OF THE FINISHED GAME, not a poster, not a book cover, not film: the plain camera of a third person game, about
4 metres behind and a little above the hero, field of view about 55 degrees, everything in focus, no lens effects, no title, no text, no letters,
no interface, no border. Landscape 16:9, as large as the tool gives.

THE WORLD IN SHORT
The dead have weight. A city stole that weight, cast it into lead and piled it on the low side of a balance larger than a mountain; so its own side rose above
the clouds. Now nobody can sink into the earth and die. Those who are too heavy have grown together with lead and still carry it. The hero weighs almost nothing.

THE SCENE, the same in every picture: the WEIGHING GATE, an old customs gate where everything that goes in was weighed
- The hero from behind, standing, full figure with feet on the ground, a bit left of the middle, about 40 percent of the picture's height. A young grown
  person with real proportions, seven and a half heads tall, lean, no large head or hands. Poor, worn, believable gear: a short mantle of patched
  heavy cloth with a plain hood lying on the shoulders, cropped hair, one dented plate on the left shoulder, a coil of rope and two small stone weights at the belt,
  wrapped boots; a plain straight sword held low in the right hand, a small battered shield of wood and iron on the left arm. The outline stands out at one glance.
- The place of rest at the right side near the front: a SCALE LAMP, an iron post of a man's height with a small balance beam on top: from one arm hangs an amber lamp of
  thick glass, from the other a round stone weight, the beam level. At its foot a flat stone to sit on and slips of paper tied to the post with cord. Its amber light lies
  on the ground and the nearest wall or rock. It is the ONLY warm light in the picture. No bonfire, no candles, no sword stuck in the ground.
- Around the way: balances of very different sizes, from a hand scale to one as tall as a house with empty pans; thick hemp ropes, hoists, a few large crates and
  sacks; yellowed paper receipts lying about, mostly painted flat on the ground, only a few loose ones, marked with strokes that are no writing.
- The way leads from the hero's feet into the depth, bends, and goes up through the open arch of the customs gate. The eye follows it without help.
- One monster on that way, about 13 metres ahead, in a lighter patch so that its outline is clear: THE LEAD BEARER. It was a person once; now it is a hulk a head and a
  half taller than the hero, bent double under thick slabs of dull grey lead that have grown out of its back and neck in uneven layers like a badly stacked load, held by
  ropes that have sunk into the flesh; not a neat parcel or a backpack: skin and lead run into each other. The head hangs low between the shoulders, the face hidden in shadow. Short bowed legs, one huge arm dragging a slab of
  lead by an iron ring as its weapon. Pitiful as well as dangerous. It has noticed the hero. Not a knight, not a skeleton, not a turtle, no blood.
- Far away and high above, THE GREAT BALANCE, to which the game will lead later, seen through haze as flat silhouettes in two or three tones, never fully hidden: a tower-like
  pillar rising from the ground into the clouds, over it a tilted beam as long as a mountain range; at its raised end, above a layer of cloud, a small WHITE CITY hanging on
  chains like the pan of a scale; at its lowered end enormous chains going down behind the cliffs, each link as big as a house, with tiny dwellings on them. One must
  understand at once: the whole world is a balance, and it hangs crooked. It must feel enormous and very far: paler than the farthest mountains, clouds pass in
  front of the pillar, the beam and the pan, no sharp edges, no bolts or beams to count. Not a crane, not a machine standing behind the houses. The white city is
  crowded old houses, domes and stairs of white stone, not a modern skyline and not a fairy castle.

THIS DIRECTION
${LOOK[name]}

STYLE FOR ALL DIRECTIONS: hand-painted, visible brush strokes in stone, rusty iron, old cloth and bone, like oil paint laid on simple solid forms; worn
edges. Dark, grave and cold as a whole, with real contrast between deep shade and the lit way, not a clean friendly
storybook; but never murky: hero, monster and the walkable ground are readable at once, also on a phone.

IT MUST BE BUILDABLE for phones: about 100 000 triangles on screen, unlit painted textures that already contain light and shade, plain distance fog, a few
soft glow cards. So: big clear forms from a kit of repeating pieces (wall, corner, stair, arch, rock, stump), detail as paint and not as geometry, far things
as flat layers. No reflections, no wet mirror ground, no light shafts, no clouds of particles, no crowds of tiny objects, no thousands of leaves or blades.

ORIGINAL: nothing that recalls a known game, film or book; no known armour, emblem, monster or place.
${layout ? `\nlayout.png shows the SAME scene in another art direction. Give it to the image tool as a reference and keep its LAYOUT: camera, place and size of hero, scale lamp,
monster, gate, way and great balance. Replace the world, materials, colours and light completely by this direction; the two pictures must not look like
one picture with another colour filter. The things beside the way (houses, rocks, trees) are other things of about the same mass.\n` : ''}
WORK
- Make three pictures that differ in light and weather, in the things beside the way and in how the great balance is built and seen, not in the scene. Save them in this folder as a.png, b.png, c.png.
- Open each one and check it strictly: hero's proportions and hands, feet on the ground, one sword, one shield, monster clear, great balance understood at once, only one warm light, 16:9, no text,
  looks like a running game, buildable. If one fails, make it again (at most two more tries each) and overwrite it.
- notes.md: one line per picture, what is good and what is wrong with it.
- Use no network and no other folder, install nothing, start no other program than needed for copying and looking at pictures.
${again ? `\nThis folder already holds your earlier work. What must become better:\n${again}\n` : ''}`;

const own = join(homedir(), '.local/bin/codex'), env = { ...process.env };
for (const key of ['OPENAI_API_KEY', 'CODEX_API_KEY', 'ANTHROPIC_API_KEY']) delete env[key];
const child = spawn(existsSync(own) ? own : 'codex', ['exec', '--ephemeral', '--skip-git-repo-check', '--ignore-user-config', '--sandbox', 'workspace-write', '--cd', dir,
  '--enable', 'image_generation', '-c', 'approval_policy="never"', '-c', 'web_search="disabled"', '--effort', 'high', '-'], { env, stdio: ['pipe', 'pipe', 'pipe'] });
const log = createWriteStream(join(dir, 'run.log'));
child.stdout.pipe(log); child.stderr.pipe(log);
child.stdin.end(prompt);
child.on('error', (e) => { console.error(e.message); process.exitCode = 1; });
child.on('exit', (code) => { console.log(name, 'exit', code, ['a', 'b', 'c'].filter((p) => existsSync(join(dir, p + '.png'))).join(' ')); process.exitCode = code ?? 1; });
