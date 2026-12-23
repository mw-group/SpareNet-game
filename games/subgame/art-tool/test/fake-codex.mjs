#!/usr/bin/env node
// Stands in for the Codex CLI in test.mjs. It behaves as codex 0.179.0 was seen to behave against a
// local fake server: same events, same file place, and exit code 0 when only the image call failed.
// FAKE_PLAN lists what each run does, comma separated; the last entry repeats.
import { appendFileSync, existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { blank, writePng } from '../png.mjs';

const args = process.argv.slice(2), home = process.env.CODEX_HOME;
if (args[0] === '--version') { console.log('codex-cli 0.179.0'); process.exit(0); }
if (args[0] === 'login') { console.error(process.env.FAKE_LOGIN ?? 'Logged in using ChatGPT'); process.exit(0); }

const prompt = readFileSync(0, 'utf8'), diary = join(home, 'calls.jsonl');
const turn = existsSync(diary) ? readFileSync(diary, 'utf8').trim().split('\n').length : 0;
const plan = (process.env.FAKE_PLAN ?? 'ok').split(','), act = plan[Math.min(turn, plan.length - 1)];
const refs = args.flatMap((a, i) => (a === '--image' ? [{ path: args[i + 1], there: existsSync(args[i + 1]) }] : []));
appendFileSync(diary, JSON.stringify({ act, args, prompt, refs, env: Object.keys(process.env) }) + '\n');

const say = (e) => console.log(JSON.stringify(e)), id = `thread-${turn}-${process.pid}`;
const answer = (text) => { say({ type: 'item.completed', item: { id: 'm', type: 'agent_message', text } }); say({ type: 'turn.completed', usage: {} }); };
say({ type: 'thread.started', thread_id: id });
say({ type: 'turn.started' });

const clear = !prompt.includes('transparent_background: false'), layout = /exactly (\d+) columns and (\d+) row/.exec(prompt), plate = /flat plate .*?(\d+):(\d+) wide to high/.exec(prompt);
function save(w, h, spots, solid = false) {
  const img = blank(w, h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const o = (y * w + x) * 4, hit = spots.find((s) => (s.ring ? Math.hypot((x - s.x) / s.rx, (y - s.y) / s.ry) > 0.6 : true) && Math.hypot((x - s.x) / s.rx, (y - s.y) / s.ry) < 1);
    if (hit) img.data.set([200, (hit.x * 7) % 256, (hit.y * 5) % 256, 255], o); else if (solid) img.data.set([(x * 255) / w, 60, (y * 255) / h, 255], o);
  }
  const dir = join(home, 'generated_images', id);
  mkdirSync(dir, { recursive: true });
  writeFileSync(join(dir, 'exec-1.png'), writePng(img, solid));
}
function good(cols, rows, shift = 0) {
  const spots = [], w = 768, h = Math.round((768 / cols) * rows * 0.75);
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) spots.push({ x: ((c + 0.5) * w) / cols + shift * (c % 2), y: ((r + 0.5) * h) / rows, rx: (w / cols) * (0.28 + 0.03 * ((r * cols + c) % 4)), ry: (h / rows) * 0.38 });
  save(w, h, spots);
}

if (act === 'ok') {
  if (!clear) save(768, 512, [{ x: 380, y: 200, rx: 90, ry: 90 }], true);
  else if (layout) good(+layout[1], +layout[2]);
  else if (/horizontal strip/.test(prompt)) save(768, 512, [{ x: 380, y: 500, rx: 700, ry: 180 }]);
  else if (plate) save(768, 700, [{ x: 384, y: 350, rx: Math.min(370, (330 * plate[1]) / plate[2]), ry: Math.min(330, (370 * plate[2]) / plate[1]) }]);
  else if (/slightly wider than tall/.test(prompt)) save(512, 512, [{ x: 250, y: 260, rx: 200, ry: 180 }]);
  else if (/rest is halo/.test(prompt)) save(512, 512, [{ x: 250, y: 260, rx: 190, ry: 190 }]);
  else { const [, w, h] = /proportions about (\d+):(\d+)/.exec(prompt), k = Math.min(360 / w, 330 / h); save(768, 700, [{ x: 380, y: 356, rx: w * k, ry: h * k, ring: /empty transparent centre|completely empty/.test(prompt) }]); }
  answer('done');
} else if (act === 'opaque') { save(512, 512, [{ x: 250, y: 260, rx: 180, ry: 200 }], true); answer('done'); }
else if (act === 'empty') { save(512, 512, []); answer('done'); }
else if (act === 'fewframes') { good(3, 4); answer('done'); }
else if (act === 'touching') { save(768, 576, [{ x: 384, y: 72, rx: 370, ry: 50 }, ...[216, 360, 504].map((y) => ({ x: 384, y, rx: 370, ry: 50 }))]); answer('done'); }
else if (act === 'broken') { save(512, 512, [{ x: 250, y: 260, rx: 180, ry: 200 }]); const f = join(home, 'generated_images', id, 'exec-1.png'); writeFileSync(f, readFileSync(f).subarray(0, 300)); answer('done'); }
else if (act === 'nofile') answer('I am sorry, I could not draw this.');
else if (act === 'blocked') { console.error('2026 ERROR codex_core::tools::router: error=image generation failed: http 400: moderation_blocked'); answer('blocked'); }
else if (act === 'imagelimit') { console.error('2026 ERROR codex_core::tools::router: error=image generation failed: http 429 Too Many Requests: Some("{\\"error\\":{\\"type\\":\\"usage_limit_reached\\"}}")'); answer('The call failed.'); }
else if (act === 'limit') { say({ type: 'turn.failed', error: { message: 'You’ve hit your usage limit. Upgrade to Pro or try again at 6:02 PM.' } }); process.exitCode = 1; }
else if (act === 'login') { say({ type: 'turn.failed', error: { message: 'error sending request for url (https://auth.openai.com/oauth/token)' } }); process.exitCode = 1; }
else if (act === 'hang') setTimeout(() => {}, 60_000);
