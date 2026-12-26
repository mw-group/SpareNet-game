// One concept picture for each further land, in the same hand as concepts/ink-a.jpg, drawn by the installed Codex CLI with its built-in image tool
// (the owner's subscription, no API):
//   node games/subgame/soulwork/art/lands.mjs <field|pillar> [--again "what to do better"]
// Codex works only in art-tool/build/soulwork-concepts/<land>/ and leaves a.png and b.png there. The chosen one goes to concepts/ by hand.
import { spawn } from 'node:child_process';
import { copyFileSync, createWriteStream, existsSync, mkdirSync } from 'node:fs';
import { homedir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const args = process.argv.slice(2), at = args.indexOf('--again');
const again = at >= 0 ? args.splice(at, 2)[1] : undefined;
const [name] = args;

const LAND = {
  field: `THE DROPFIELDS, the waste under the high city. The city above must stay light, so every morning whatever has grown heavy is pushed over its rim. Things grow heavy
because somebody could not let go of them. First came the chairs, then the people who sat on them. It must NOT look like a rubbish heap: nothing here is junk, every
single thing was somebody's dearest one, and somebody has set it up again with care.
INK FOR THIS LAND: DRY AND EMPTY. More than half of the picture is bare paper: a wide, pale, windswept plain under a white sky. Dry, split brush strokes, all leaning the same
way with the wind; few things, far apart, each alone against the pale ground. Black only in a few small strong places. The gate of ink-a.jpg is wet and closed in, this is dry and open.
- Ground: pale trodden earth with long dry strokes, a few cracks, some flattened grass as paint. A faint path, one person wide, leads from the hero into the depth.
- Near, left: four or five wooden chairs of different homes, all standing with their backs to the wind and to us, all leaning a little backwards, all empty.
- Middle: a bedroom without walls: a made bed, a small table with a drawer, a standing mirror frame without glass, a door in its frame that stands all alone, with a door mat before it. In good order,
  as if someone comes home tonight.
- Far: one hill made of piled furniture (wardrobes, beds, tables, planks), dark and jagged, the only mass on the horizon; a few single doors stand on the plain before it.
- High above, very pale and enormous: the round UNDERSIDE of the high pan that carries the white city, cut off by the upper edge of the picture, seen from below through haze, its chains going up out of
  the picture; from its rim ONE rope, thick as a house, hangs down to the horizon far away. Along the rim a few tiny white houses. One understands: all this fell from there.
- One wardrobe has just come down: it is still in the air far away, small and dark, a round soft shadow on the ground under it. Nothing breaks, no dust cloud.
- No grave, no cross, no bones, no wreck, no car, nothing modern.
THE MONSTER, about 11 metres ahead, alone on bare pale ground so that its outline is clear: THE CATCHER. Once it stood below to catch its family when they fell, and it has looked up for centuries. Two and a half
metres tall, thin, in the remains of a long house coat; the neck has bent back for so long that the face looks straight up at the sky and one sees only throat and chin; the arms have grown so long that the
backs of its hands lie on the ground, both very large palms open and turned up, waiting. It stands still, a little bowed at the knees. Sad before it is frightening. No blood, no weapon, no long claws, no extra arms.`,
  pillar: `THE MIDDLE OF THE PILLAR. The pillar that carries the great balance is hollow, a round tower inside, seventy metres wide and a hundred high, with galleries and stairs running up along its inner wall. In
its middle hangs THE NEEDLE of the balance. One morning the needle was off by a hair. Nobody above wanted to hear it. So the people here first tried to push the needle straight with their shoulders; then
they chiselled out the zero mark and cut it anew a step farther on; at last they rebuilt the floors, the stairs and the door frames to match, until the crooked needle looked straight. Nobody tells the player.
He must be able to see it: THE HANGING THINGS ARE RIGHT AND THE BUILDING IS CROOKED.
INK FOR THIS LAND: TALL AND NARROW. Everything runs upwards. Bright above, black below: pale cold daylight comes from high windows into the upper half, washed out like mist; downwards the ink gets wetter and
darker until the bottom is nearly black, held open only by one lamp. Long vertical wet strokes on the walls. The picture stays landscape, but the masses in it stand upright.
- THE NEEDLE, what one remembers: one single plain rod of dark iron, as thick as a small room (three metres), coming down out of the bright mist far above, dead straight, tapering at the end to a blunt point that
  stops a hand above the stone floor of the foot. It leans by a hardly visible angle, about two degrees, the same way as the upper building. No ornament, no gears, no clock face.
- The round wall: old pale stone, on it four or five rings of timber and stone galleries one above another, with stairs between them. The lowest one is level. Each one higher is tilted a little more, all to the
  SAME side, the highest visible one by six degrees: floor, railing, door frames and steps together, calmly and solidly built that way, not collapsing, not broken, not bent.
- Beside those tilted door frames hang ropes and chains with small unlit lanterns and lead plumbs, every one of them EXACTLY VERTICAL. The eye must notice the angle between a plumb rope and the door frame next to
  it. This is the most important thing in the picture.
- On the wall a row of old marks going up: each a short upright cut with a small round hollow under it, each struck out by one diagonal cut, the next one a step beside it. No numbers, no letters.
- Some dozens of timber props stand slanting against ONE side of the needle; most have snapped in the middle.
- In the floor of the foot, near the lamp, a small round hollow, polished by use. The point of the needle stands one step beside it, not above it.
- No windows with laundry, no street, no market, no machines, no gold.
THE MONSTER: THE LEANER. Once one of those who pushed against the needle with the shoulder. Half a head taller than the hero, thin and sinewy, in rags of a work smock; the WHOLE body is slanted from heel to head
like a prop set against a wall; one shoulder is worn flat and smooth like a stone step; the head hangs down in front of that shoulder, the face hidden by hair and shadow, not an ordinary face; long arms hanging
with empty hands; the feet dug in behind. It leans against the needle and still pushes. No blood, no weapon, no armour, no horns. Its outline must be clear against a paler place.
THE TWO PICTURES stand in different places. a.png at the foot: the hero on the old level stone floor, the scale lamp near on the right, the point of the needle and the polished hollow in front of the hero, the
leaner pushing against the needle about nine metres ahead, the eye drawn up along the needle past the tilting galleries into the light. b.png on a gallery at a third of the height: the hero on its tilted planks
beside the railing, the needle huge and close, the leaner ahead where a timber bridge touches the needle, pushing; far down in the black the one small amber lamp with its circle of light; above the higher
galleries, more and more tilted. In b.png the scale lamp stands only down there, small.`,
};
if (!LAND[name]) { console.error('Usage: node lands.mjs <field|pillar> [--again "..."]'); process.exit(2); }

const here = dirname(fileURLToPath(import.meta.url)), dir = join(here, '../../art-tool/build/soulwork-concepts', name);
mkdirSync(dir, { recursive: true });
copyFileSync(join(here, 'concepts/ink-a.jpg'), join(dir, 'ink-a.jpg'));

const prompt = `You are the art director of a small studio that makes a dark, melancholy action adventure seen from behind the hero. Paint a concept picture for a new
land of it with the built-in image tool.

ONE HAND. ink-a.jpg is the picture the owner chose; the first land of the game is built after it. Give it to the image tool as a reference. The new picture must look as if the
same painter made it in the same week: same ink, same paper, same brush, same amount of detail, same hero, same lamp. Copy neither its layout nor its place.

IT IS A SCREENSHOT OF THE FINISHED GAME, not a poster, not a book cover, not film: the plain camera of a third person game, about 4 metres behind and a little above the hero, field of
view about 55 degrees, everything in focus, no lens effects, no title, no text, no letters, no interface, no border. Landscape 16:9, as large as the tool gives.

THE WORLD IN SHORT. The dead have weight. A city stole that weight, cast it into lead and piled it on the low side of a balance larger than a mountain; so its own side rose above the clouds. Now nobody
can sink into the earth and die. The hero weighs almost nothing.

ALWAYS THE SAME
- The hero of ink-a.jpg from behind, standing, full figure with feet on the ground, a bit left of the middle, about 38 percent of the picture's height: a lean young grown person, short dark hair, short mantle of
  patched cloth with a hood lying on the shoulders, one dented plate on the left shoulder, rope and two small stone weights at the belt, wrapped boots, a plain straight sword held low in the right hand, a
  round shield of wood and iron on the left arm.
- The place of rest at the right side near the front, exactly the one of ink-a.jpg: the SCALE LAMP, an iron post with a small balance beam, on one arm the amber lamp of thick glass, on the other a round stone weight;
  at its foot a flat stone to sit on, slips of paper tied to the post with red cord. Its amber light lies on the ground around it. It is the ONLY warm light and, with the cord, the only colour in the picture.
- One monster, clear at one glance.

THIS LAND
${LAND[name]}

IT MUST BE BUILDABLE for phones: about 100 000 triangles on screen, unlit painted textures that already contain light and shade, plain distance fog. So: big clear forms from a kit of repeating pieces, detail as
paint and not as geometry, far things as flat layers. No reflections, no light shafts, no clouds of particles, no crowds of tiny objects. Hero, monster and the walkable ground are readable at once, also on a phone.

ORIGINAL: nothing that recalls a known game, film or book; no known armour, emblem, monster or place. No temples, pagodas, torii, dragons, bamboo hats.

WORK
- Make two pictures of the scene, a.png and b.png, that differ in composition (where things stand, how much is seen of what is above or below), not in what is there.
- Open each one and check it strictly beside ink-a.jpg: same hand; hero's proportions and hands, feet on the ground, one sword, one shield; the monster exactly as described; the ink of this land as described; only one warm
  light; 16:9; no text; looks like a running game; buildable. If one fails, make it again (at most two more tries each) and overwrite it.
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
child.on('exit', (code) => { console.log(name, 'exit', code, ['a', 'b'].filter((p) => existsSync(join(dir, p + '.png'))).join(' ')); process.exitCode = code ?? 1; });
