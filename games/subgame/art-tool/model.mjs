// Lets the installed Codex CLI (the owner's subscription, no API) make 3D models with Blender, one run per model:
//   node games/subgame/art-tool/model.mjs <brief ...> [--again "what to do better"]
// A brief is art-tool/models/<name>.json: { game, what, size, thin, gap, triangles, far, keep, sheet, refs: [paths from games/subgame] }.
// A set of things that belong together is made in one run and shares one texture, so that the game can draw them at once:
// the brief then has models: [{ name, what, triangles, far? }] besides "what", which tells what they have in common.
// Good examples: models/courier.json (figure with the old skeleton and motions), models/village-house.json.
// Codex works and writes only in art-tool/build/codex-model/<name>/ (prompt.txt, run.log, make.py, out/).
// Blender cannot start inside Codex's sandbox (it finds no graphics device and crashes), so Codex puts a request into jobs/ and
// this program starts Blender, in a sandbox of its own: it writes only in the model's folder, has no network and cannot read keys.
// The owner allowed that for the games in ALLOWED only (12-24 01:17 and 01:24, 12-26 05:19, on decision cards); ask him before adding one.
// Afterwards faces.mjs and a look in the game decide; nothing is copied into a game from here.
import { spawn } from 'node:child_process';
import { copyFileSync, createWriteStream, existsSync, mkdirSync, readFileSync, readdirSync, renameSync, writeFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { basename, dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url)), games = join(here, '..');
const args = process.argv.slice(2), at = args.indexOf('--again');
const again = at >= 0 ? args.splice(at, 2)[1] : undefined;
if (!args.length) { console.error('Usage: node model.mjs <brief ...> [--again "..."]'); process.exit(2); }

const ALLOWED = ['bramblepost', 'rooftop-encore', 'night-porter', 'soulwork',
  'snowpaws', // 12-29 01:05: a new game, a snowball fight of small animals; material only (models/snowpaws.py).
  // 12-28 04:16: the leading model of each of these, made and kept only (models/listed-heroes.py).
  'tidelight', 'snowball-run', 'six-sided-town', 'paper-boats', 'tallow-hollow', 'saltwind', 'windbend', 'rumble-alley', 'upstairs-billiards', 'bathhouse-rally', 'market-kickabout', 'ebb-court', 'blotter-rally', 'swell-supper', 'answer-isle'];
const brief = (name) => ({ name, ...JSON.parse(readFileSync(join(here, 'models', name + '.json'), 'utf8')) });
for (const a of args) if (!ALLOWED.includes(brief(a).game)) { console.error('Not allowed by the owner yet: ' + a); process.exit(2); }

const files = (b) => (b.models ?? [{ name: b.name, far: b.far }]).flatMap((m) => [m.name + '.glb', ...(m.far ? [m.name + '-far.glb'] : [])]);
const list = (b) => (b.models ? `\nTHE MODELS OF THIS SET\n${b.models.map((m) => `- ${m.name}: ${m.what} At most ${m.triangles} triangles.${m.far ? ' Far version: ' + m.far : ''}`).join('\n')}\nThey are one family: same hand, same materials. ALL files of the set use ONE and the same texture image (the same bytes and the
same places in it), so that the engine can draw them together. Each stands alone on its own origin like its reference file of the
same name, and has the same outer size within 5 percent, because the game's walls and paths follow the old shapes.\n` : '');

const rules = (b, refs) => `You are the lead 3D artist of a small studio. Make one finished game model with Blender, at the quality of a
polished commercial stylised adventure game. The present model in the game looks like simple solids stuck together; yours must
look like one designed, sculpted thing. Look at your own renders and improve until you are proud of it.

WHAT IT IS
${b.what}
${list(b)}
HOW IT IS SEEN
A bright, friendly 3D world on phones and computers, unlit: the engine shows exactly the colours of the file, no lights, no normal
maps, no roughness. All light, shade, material feel and fine detail must be painted or baked into the colour texture.
${b.size}

HOW IT MUST BE BUILT (checked by a program afterwards)
- The main body is ONE continuous surface with flowing topology. Do not pile up intersecting boxes, balls and cylinders. If you
  begin from separate shapes, fuse them (remesh, sculpt), then make a clean low version with good edge flow and bake onto it.
- Separate pieces only where the real thing has a separate piece. Two surfaces never lie in the same place, or closer than
  ${b.gap} while facing the same way. No hidden faces inside or underneath others: delete them.
- Small detail (joints, planks, seams, stitches, buttons, strands of hair) belongs in the texture, not in tiny geometry.
  Triangles are for the silhouette. Nothing thinner than ${b.thin} in geometry.
- ${b.models ? 'Triangles: as listed above.' : `At most ${b.triangles} triangles.`} One colour texture (Base Color) of at most 1024 x 1024, JPEG of high quality inside the file (PNG only
  where parts are cut out by transparency), with good
  use of its area and at least 8 pixels of margin between islands: the engine makes smaller versions of it for far away.
${b.far ? `- A second file for far away: ${b.far}\n` : ''}- 1 unit = 1 metre, standing on the origin, front towards Blender's -Y, exported as .glb with +Y up, transforms applied, no
  Draco, no lamps, no cameras, no shape keys, with normals and UVs, no vertex colours (they would multiply).
- Material names decide how the engine draws: a name ending in _shine ignores the colour of the hour; plain names are solid.
${b.keep ?? ''}${b.game === 'soulwork' ? '\n- NOTHING TREMBLES in any motion, whatever is said above: no quick small movement to and fro of a body, a limb or a thing. Effort is shown by a pose wound tight and still, or by one slow sinking.' : ''}

HOW TO WORK
- Start Blender only like this: node blender.mjs make.py [arguments after --]
  It hands the script to a Blender 5.1 without a window (GPU rendering works there, Workbench and EEVEE), waits for its turn on
  this computer (some minutes are normal), prints Blender's output and gives back its exit code. Blender can write only in this
  folder. A run longer than 6 minutes is ended: work in steps and save between them. Do not start Blender yourself, it crashes in your sandbox. Install and download nothing, use no network and no other
  folder. numpy is inside Blender's Python.
- First draw a concept picture with the built-in image tool (front, side and back of one design on a plain ground), look at it,
  and model after it. The image tool may also paint texture material. The design is original: nothing from a known game or film.
- Look at your work often: render front, back, sides, three quarters and the distance of the game, unlit (Workbench flat with
  texture, or Emission), open the pictures and criticise them as a strict art director: proportions, silhouette, face, hands,
  edges, colour, seams. If rendering on the GPU fails in your sandbox, use Cycles on the CPU with few samples.
- Keep a script make.py (more files if useful) that builds everything again from nothing.
- Reference files (role, size and what must fit; do NOT copy their simple shapes): ${refs.join(', ')}

DELIVER in out/
- ${files(b).join(', ')}
- sheet.png: one picture, 1600 wide, ${b.models ? 'every model of the set from two sides, with its name' : 'front / side / back / three quarters'}, unlit as in the game${b.sheet ?? ''}
- notes.md: triangles, texture size, number of loose shells, what you are not satisfied with (honest, short)
`;

// What Codex calls. It only leaves a request and waits for the answer.
const ASK = `import { existsSync, readFileSync, renameSync, writeFileSync } from 'node:fs';
const [script, ...rest] = process.argv.slice(2), id = 'jobs/' + Date.now() + '-' + process.pid;
if (!script || !existsSync(script)) { console.error('Usage: node blender.mjs script.py [arguments]'); process.exit(2); }
writeFileSync(id + '.part', JSON.stringify({ script, args: rest }));
renameSync(id + '.part', id + '.ask');
while (!existsSync(id + '.done')) await new Promise((r) => setTimeout(r, 200));
process.stdout.write(readFileSync(id + '.log', 'utf8'), () => process.exit(Number(readFileSync(id + '.done', 'utf8'))));
`;

/** Answers the requests of one model's folder until the returned function is called. */
function serve(dir) {
  const jobs = join(dir, 'jobs'), own = join(dir, 'tmp'), q = JSON.stringify;
  mkdirSync(jobs, { recursive: true }); mkdirSync(own, { recursive: true });
  writeFileSync(join(dir, 'blender.mjs'), ASK);
  const secret = ['keys', '.ssh', '.codex', '.claude', '.sparenets', '.sparenet', 'Library/Keychains'].map((d) => `(subpath ${q(join(homedir(), d))})`).join(' ');
  const profile = `(version 1)(allow default)(deny network*)(deny file-write*)(allow file-write* (subpath ${q(dir)}) (literal "/dev/null"))(deny file-read* ${secret})`;
  let child;
  const timer = setInterval(() => {
    if (child) return;
    const ask = readdirSync(jobs).filter((f) => f.endsWith('.ask')).sort()[0];
    if (!ask) return;
    const id = join(jobs, ask.slice(0, -4)), job = JSON.parse(readFileSync(id + '.ask', 'utf8'));
    renameSync(id + '.ask', id + '.taken');
    const log = createWriteStream(id + '.log');
    child = spawn(process.execPath, [join(here, 'heavy.mjs'), '/usr/bin/sandbox-exec', '-p', profile, '/Applications/Blender.app/Contents/MacOS/Blender', '-b', '--factory-startup', '-t', '4', '--python-exit-code', '1', '-P', String(job.script), '--', ...job.args.map(String)], { cwd: dir, env: { PATH: process.env.PATH, HOME: homedir(), TMPDIR: own }, stdio: ['ignore', 'pipe', 'pipe'] });
    child.stdout.pipe(log, { end: false }); child.stderr.pipe(log, { end: false });
    // A script that runs into something endless must not hold a place in the queue: the time counts from its first output.
    let late;
    const begun = () => { late ??= setTimeout(() => { log.write('\nENDED: longer than 6 minutes. Do it in smaller steps, with fewer samples or a coarser mesh.\n'); child?.kill('SIGTERM'); }, 360_000); };
    child.stdout.on('data', begun);
    child.on('close', (code) => { clearTimeout(late); child = undefined; log.end(() => writeFileSync(id + '.done', String(code ?? 1))); });
  }, 200);
  return () => { clearInterval(timer); child?.kill('SIGTERM'); };
}

const run = (name) => new Promise((done) => {
  const b = brief(name);
  const dir = join(here, 'build/codex-model', name);
  mkdirSync(join(dir, 'out'), { recursive: true });
  mkdirSync(join(dir, 'refs'), { recursive: true });
  const refs = (b.refs ?? []).map((f) => { copyFileSync(join(games, f), join(dir, 'refs', basename(f))); return 'refs/' + basename(f); });
  const prompt = rules(b, refs) + (again ? `\nTHIS FOLDER ALREADY HOLDS YOUR EARLIER WORK. Go on from it. What must become better:\n${again}\n` : '');
  writeFileSync(join(dir, 'prompt.txt'), prompt);
  const own = join(homedir(), '.local/bin/codex'), codex = existsSync(own) ? own : 'codex';
  const env = { ...process.env };
  for (const key of ['OPENAI_API_KEY', 'CODEX_API_KEY', 'ANTHROPIC_API_KEY']) delete env[key];
  const stop = serve(dir);
  const child = spawn(codex, ['exec', '--ephemeral', '--skip-git-repo-check', '--ignore-user-config', '--sandbox', 'workspace-write', '--cd', dir, '--enable', 'image_generation', '-c', 'approval_policy="never"', '-c', 'web_search="disabled"', '--effort', 'xhigh', '-'], { env, stdio: ['pipe', 'pipe', 'pipe'] });
  const log = createWriteStream(join(dir, 'run.log'));
  child.stdout.pipe(log); child.stderr.pipe(log);
  child.stdin.end(prompt);
  child.on('error', (e) => { console.error(e.message); done(1); });
  child.on('exit', (code) => { stop(); console.log(name, 'exit', code, files(b).every((f) => existsSync(join(dir, 'out', f))) ? 'all files there' : 'FILES MISSING: ' + files(b).filter((f) => !existsSync(join(dir, 'out', f))).join(' ')); done(code ?? 1); });
});
process.exit((await Promise.all(args.map(run))).some(Boolean) ? 1 : 0);
