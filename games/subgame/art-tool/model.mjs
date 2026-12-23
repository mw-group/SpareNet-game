// Lets the installed Codex CLI (the owner's subscription, no API) make 3D models with Blender, one run per model:
//   node games/subgame/art-tool/model.mjs <brief ...> [--again "what to do better"]
// A brief is art-tool/models/<name>.json: { what, size, thin, triangles, far, keep, sheet, refs: [paths from games/subgame] }.
// Codex works and writes only in art-tool/build/codex-model/<name>/ (prompt.txt, run.log, make.py, out/).
// Afterwards faces.mjs and a look in the game decide; nothing is copied into a game from here.
import { spawn } from 'node:child_process';
import { copyFileSync, createWriteStream, existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { basename, dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url)), games = join(here, '..'), heavy = join(here, 'build/heavy');
const args = process.argv.slice(2), at = args.indexOf('--again');
const again = at >= 0 ? args.splice(at, 2)[1] : undefined;
if (!args.length) { console.error('Usage: node model.mjs <brief ...> [--again "..."]'); process.exit(2); }

const rules = (b, refs) => `You are the lead 3D artist of a small studio. Make one finished game model with Blender, at the quality of a
polished commercial stylised adventure game. The present model in the game looks like simple solids stuck together; yours must
look like one designed, sculpted thing. Look at your own renders and improve until you are proud of it.

WHAT IT IS
${b.what}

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
- At most ${b.triangles} triangles. One colour texture (Base Color) of at most 1024 x 1024, PNG or JPEG inside the file, with good
  use of its area and at least 8 pixels of margin between islands: the engine makes smaller versions of it for far away.
- A second file for far away: ${b.far}
- 1 unit = 1 metre, standing on the origin, front towards Blender's -Y, exported as .glb with +Y up, transforms applied, no
  Draco, no lamps, no cameras, no shape keys, with normals and UVs, no vertex colours (they would multiply).
- Material names decide how the engine draws: a name ending in _shine ignores the colour of the hour; plain names are solid.
${b.keep}

HOW TO WORK
- Start Blender only like this: ${process.execPath} ${join(here, 'heavy.mjs')} /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -t 4 -P make.py
  (heavy.mjs waits for its turn, because the owner works on this computer; waiting some minutes is normal). Always -b, never a
  window. Install and download nothing, use no network and no other folder. numpy is inside Blender's Python.
- First draw a concept picture with the built-in image tool (front, side and back of one design on a plain ground), look at it,
  and model after it. The image tool may also paint texture material. The design is original: nothing from a known game or film.
- Look at your work often: render front, back, sides, three quarters and the distance of the game, unlit (Workbench flat with
  texture, or Emission), open the pictures and criticise them as a strict art director: proportions, silhouette, face, hands,
  edges, colour, seams. If rendering on the GPU fails in your sandbox, use Cycles on the CPU with few samples.
- Keep a script make.py (more files if useful) that builds everything again from nothing.
- Reference files (role, size and what must fit; do NOT copy their simple shapes): ${refs.join(', ')}

DELIVER in out/
- ${b.name}.glb and ${b.name}-far.glb
- sheet.png: one picture, 1600 wide, front / side / back / three quarters, unlit as in the game${b.sheet ?? ''}
- notes.md: triangles, texture size, number of loose shells, what you are not satisfied with (honest, short)
`;

const run = (name) => new Promise((done) => {
  const b = { name, ...JSON.parse(readFileSync(join(here, 'models', name + '.json'), 'utf8')) };
  const dir = join(here, 'build/codex-model', name);
  mkdirSync(join(dir, 'out'), { recursive: true });
  mkdirSync(join(dir, 'refs'), { recursive: true });
  const refs = (b.refs ?? []).map((f) => { copyFileSync(join(games, f), join(dir, 'refs', basename(f))); return 'refs/' + basename(f); });
  const prompt = rules(b, refs) + (again ? `\nTHIS FOLDER ALREADY HOLDS YOUR EARLIER WORK. Go on from it. What must become better:\n${again}\n` : '');
  writeFileSync(join(dir, 'prompt.txt'), prompt);
  const own = join(homedir(), '.local/bin/codex'), codex = existsSync(own) ? own : 'codex';
  const env = { ...process.env };
  for (const key of ['OPENAI_API_KEY', 'CODEX_API_KEY', 'ANTHROPIC_API_KEY']) delete env[key];
  // Besides its own folder it may write only the tickets of the queue for heavy work.
  const child = spawn(codex, ['exec', '--ephemeral', '--skip-git-repo-check', '--ignore-user-config', '--sandbox', 'workspace-write', '--cd', dir, '--enable', 'image_generation', '-c', `sandbox_workspace_write.writable_roots=${JSON.stringify([heavy])}`, '-c', 'approval_policy="never"', '-c', 'web_search="disabled"', '--effort', 'xhigh', '-'], { env, stdio: ['pipe', 'pipe', 'pipe'] });
  const log = createWriteStream(join(dir, 'run.log'));
  child.stdout.pipe(log); child.stderr.pipe(log);
  child.stdin.end(prompt);
  child.on('error', (e) => { console.error(e.message); done(1); });
  child.on('exit', (code) => { console.log(name, 'exit', code, existsSync(join(dir, 'out', name + '.glb')) ? 'model there' : 'NO MODEL'); done(code ?? 1); });
});
process.exit((await Promise.all(args.map(run))).some(Boolean) ? 1 : 0);
