// Single pictures for the scenery, painted by the installed Codex CLI with its image tool (the owner's subscription, no API):
//   node games/subgame/soulwork/art/paint.mjs <name> [--again "what to do better"]      the order is soulwork/art/orders/<name>.txt
// Codex works only in art-tool/build/soulwork-paint/<name>/ and sees refs/ink-a.jpg, the picture the owner chose.
import { spawn } from 'node:child_process';
import { copyFileSync, createWriteStream, existsSync, mkdirSync, readFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const args = process.argv.slice(2), at = args.indexOf('--again'), again = at >= 0 ? args.splice(at, 2)[1] : undefined, [name] = args;
const here = dirname(fileURLToPath(import.meta.url)), order = join(here, 'orders', name + '.txt');
if (!name || !existsSync(order)) { console.error('Usage: node paint.mjs <name of orders/name.txt> [--again "..."]'); process.exit(2); }
const dir = join(here, '../../art-tool/build/soulwork-paint', name);
mkdirSync(join(dir, 'refs'), { recursive: true });
copyFileSync(join(here, 'concepts/ink-a.jpg'), join(dir, 'refs/ink-a.jpg'));

const prompt = `You are the lead painter of a small studio. The art direction is chosen: refs/ink-a.jpg, a dark, melancholy 3D adventure that seems painted with brush and
black ink on old paper. Open it first. Everything you paint must look as if the same hand had painted it with the same brushes.
Use the built-in image tool, with refs/ink-a.jpg as the style reference. Original work: nothing from a known game, film or painting. No writing, no seal, no border.

${readFileSync(order, 'utf8')}
WORK
Save the pictures in this folder under the names given. Open each one, compare it with refs/ink-a.jpg and check every point of the order strictly; if one fails, paint it again (at most three
tries each). notes.md: one line per picture, what is good and what is wrong. Use no network and no other folder, install nothing.
${again ? `\nThis folder already holds your earlier work. What must become better:\n${again}\n` : ''}`;
const own = join(homedir(), '.local/bin/codex'), env = { ...process.env };
for (const key of ['OPENAI_API_KEY', 'CODEX_API_KEY', 'ANTHROPIC_API_KEY']) delete env[key];
const child = spawn(existsSync(own) ? own : 'codex', ['exec', '--ephemeral', '--skip-git-repo-check', '--ignore-user-config', '--sandbox', 'workspace-write', '--cd', dir,
  '--enable', 'image_generation', '-c', 'approval_policy="never"', '-c', 'web_search="disabled"', '--effort', 'high', '-'], { env, stdio: ['pipe', 'pipe', 'pipe'] });
const log = createWriteStream(join(dir, 'run.log'));
child.stdout.pipe(log); child.stderr.pipe(log); child.stdin.end(prompt);
child.on('error', (e) => { console.error(e.message); process.exitCode = 1; });
child.on('exit', (code) => { console.log(name, 'exit', code); process.exitCode = code ?? 1; });
