#!/usr/bin/env node
// Generate a game from one sentence.
//
//   node tools/generate.mjs "<idea>" [--name <slug>]
//
// Writes games/<slug>/main.ts (the game, written against engine/api only) and
// games/<slug>/gen.json (model, token usage and cost of every call).
// The key is read from ~/keys/game-anthropic.key and never printed.
//
// First version: program only. Games draw with shapes and text; images and sound come later.

import Anthropic from '@anthropic-ai/sdk';
import { spawnSync } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const MODEL = process.env.GAME_MODEL ?? 'claude-opus-5-5';
const MAX_FIX_ROUNDS = 2;
// US dollars per million tokens. Update together with MODEL.
const PRICE = { input: 4, output: 20, cacheRead: 0.2, cacheWrite: 5 };

function fail(message) {
  console.error('generate: ' + message);
  process.exit(1);
}

const args = process.argv.slice(2);
const nameAt = args.indexOf('--name');
const nameArg = nameAt >= 0 ? args.splice(nameAt, 2)[1] : undefined;
const idea = args.join(' ').trim();
if (!idea) fail('usage: node tools/generate.mjs "<idea>" [--name <slug>]');

const keyFile = process.env.GAME_ANTHROPIC_KEY_FILE ?? join(homedir(), 'keys', 'game-anthropic.key');
if (!existsSync(keyFile)) fail(`key file not found: ${keyFile}`);
const workspace = process.env.ANTHROPIC_WORKSPACE_ID;
const client = new Anthropic({
  apiKey: readFileSync(keyFile, 'utf8').trim(),
  ...(workspace ? { defaultHeaders: { 'anthropic-workspace-id': workspace } } : {}),
});

const stamp = new Date().toISOString().replace(/[-:T]/g, '').slice(0, 14);
const slug = (nameArg ?? 'game-' + stamp).replace(/[^a-z0-9-]/gi, '-').toLowerCase();
const dir = join(root, 'games', slug);
const file = join(dir, 'main.ts');

const read = (p) => readFileSync(join(root, p), 'utf8');
const FENCE = '`'.repeat(3);
const fenced = (title, body) => `### ${title}\n\n${FENCE}ts\n${body.trimEnd()}\n${FENCE}\n`;

// Everything here is the same for every game, so it is cached between calls.
const system = [
  'You write complete, small, fun 2D games in TypeScript for a game platform.',
  '',
  'A game is one file. It may import only from the middle engine API shown below: the core, plus the type modules it needs. Nothing else exists: no DOM, no window, no fetch, no timers, no Math.random (use ctx.random and ctx.time), no other packages.',
  '',
  'How to work:',
  '- Decide which type modules fit the idea. Use a module only when the game needs it; several can be combined.',
  '- Images and sounds are not available yet. Draw everything with `shape` and `text` actors, and declare `assets: {}`. Make it look deliberate: a consistent palette, clear contrast between player, hazards and pickups.',
  '- Declare input as actions. Never mention physical keys in on-screen text; the platform shows the right controls for keyboard and touch.',
  '- The game must be playable from the first second and must have a way to lose or finish, then a short result screen that offers to play again. Call ctx.platform.rank.submit with the score, ctx.platform.event("game_over", ...) and `await ctx.platform.ads.break()` there.',
  '- Tune numbers for feel: speeds, gravity, spawn rates and difficulty that ramps over time.',
  '- Write comments in English, and only where the reason for something is not obvious.',
  "- The file lives at games/<name>/main.ts, so imports look like `from '../../engine/api/core'`.",
  '',
  `Answer with the whole file in one ${FENCE}ts code block and nothing else.`,
  '',
  '## Middle engine API',
  '',
  fenced('engine/api/core.ts', read('engine/api/core.ts')),
  fenced('engine/api/platformer.ts', read('engine/api/platformer.ts')),
  fenced('engine/api/grid.ts', read('engine/api/grid.ts')),
  fenced('engine/api/shooter.ts', read('engine/api/shooter.ts')),
  fenced('engine/api/cards.ts', read('engine/api/cards.ts')),
  fenced('engine/api/story.ts', read('engine/api/story.ts')),
  fenced('engine/api/defense.ts', read('engine/api/defense.ts')),
  fenced('engine/api/physics.ts', read('engine/api/physics.ts')),
  fenced('engine/api/kit.ts', read('engine/api/kit.ts')),
  fenced('engine/api/stage3d.ts', read('engine/api/stage3d.ts')),
  fenced('engine/api/physics3d.ts', read('engine/api/physics3d.ts')),
  '## Examples (for the shape of the code only; do not copy their gameplay)',
  '',
  fenced('examples/jump.ts (imports use ../engine because of where it lives)', read('examples/jump.ts')),
  fenced('examples/slide.ts', read('examples/slide.ts')),
].join('\n');

const calls = [];

async function ask(messages) {
  const started = Date.now();
  const message = await client.beta.messages
    .stream({
      model: MODEL,
      max_tokens: 64000,
      betas: ['server-side-fallback-2026-07-01'],
      fallbacks: 'default',
      output_config: { effort: 'high' },
      system: [{ type: 'text', text: system, cache_control: { type: 'ephemeral' } }],
      messages,
    })
    .finalMessage();
  const u = message.usage;
  const cost =
    ((u.input_tokens ?? 0) * PRICE.input +
      (u.output_tokens ?? 0) * PRICE.output +
      (u.cache_read_input_tokens ?? 0) * PRICE.cacheRead +
      (u.cache_creation_input_tokens ?? 0) * PRICE.cacheWrite) / 1e6;
  calls.push({
    model: message.model,
    seconds: Math.round((Date.now() - started) / 1000),
    stop_reason: message.stop_reason,
    usage: u,
    cost_usd: Number(cost.toFixed(4)),
  });
  if (message.stop_reason === 'refusal') fail('the model declined this idea');
  if (message.stop_reason === 'max_tokens') fail('the answer was cut off at the token limit');
  return message;
}

function codeOf(message) {
  const text = message.content.filter((b) => b.type === 'text').map((b) => b.text).join('');
  const match = text.match(new RegExp(FENCE + '(?:ts|typescript)?\\n([\\s\\S]*?)' + FENCE));
  if (!match) fail('the answer contained no code block');
  return match[1];
}

const BANNED = ['window', 'document', 'fetch', 'eval', 'localStorage', 'setTimeout', 'setInterval', 'Math.random', 'globalThis', 'XMLHttpRequest'];

/** Problems a build would reject, as text the model can act on. Empty when the file is fine. */
function check(code) {
  const imports = [...code.matchAll(/(?:from|import)\s+['"]([^'"]+)['"]/g)].map((m) => m[1]);
  const foreign = imports.filter((p) => !/^(?:\.\.\/)+engine\/api\/[a-z]+$/.test(p));
  if (foreign.length) return `Forbidden imports: ${foreign.join(', ')}. Only engine/api may be imported.`;
  const used = BANNED.filter((w) => new RegExp('(?<![.\\w])' + w.replace('.', '\\.') + '\\b').test(code));
  if (used.length) return `Forbidden globals used: ${used.join(', ')}. Use ctx instead.`;
  writeFileSync(file, code);
  const tsc = join(root, 'node_modules', '.bin', 'tsc');
  if (!existsSync(tsc)) fail('TypeScript is not installed here. Run `npm install` in the game folder first.');
  const flags = ['--noEmit', '--strict', '--target', 'ES2020', '--module', 'ESNext', '--moduleResolution', 'Bundler', '--skipLibCheck', '--lib', 'ES2020', '--ignoreConfig'];
  const r = spawnSync(tsc, [...flags, file], { cwd: root, encoding: 'utf8' });
  if (r.status === 0) return '';
  const output = (r.stdout + r.stderr).trim();
  // An error that names no source file comes from the compiler setup, not from the game.
  // Stop instead of paying the model to fix something it cannot fix.
  if (r.error || !/\.ts[(:]/.test(output)) fail('the type check itself could not run:\n' + (r.error?.message ?? output));
  return ('TypeScript errors:\n' + output).slice(0, 6000);
}

mkdirSync(dir, { recursive: true });
const messages = [{ role: 'user', content: `Game idea: ${idea}` }];
let problem = '';
for (let round = 0; round <= MAX_FIX_ROUNDS; round++) {
  console.log(round === 0 ? `generate: asking ${MODEL} ...` : `generate: fixing (round ${round}) ...`);
  const message = await ask(messages);
  problem = check(codeOf(message));
  if (!problem) break;
  // Thinking blocks must go back unchanged, so the whole content is appended as it came.
  messages.push({ role: 'assistant', content: message.content });
  messages.push({ role: 'user', content: `The file does not pass the checks. Fix it and answer with the whole file again.\n\n${problem}` });
}

const total = calls.reduce((sum, c) => sum + c.cost_usd, 0);
const record = { idea, created: new Date().toISOString(), passed: !problem, calls, total_cost_usd: Number(total.toFixed(4)) };
writeFileSync(join(dir, 'gen.json'), JSON.stringify(record, null, 2) + '\n');
console.log(`generate: ${problem ? 'still failing after fixes' : 'ok'} -> ${file}`);
console.log(`generate: ${calls.length} call(s), $${total.toFixed(4)}`);
if (problem) {
  console.error(problem);
  process.exit(2);
}
