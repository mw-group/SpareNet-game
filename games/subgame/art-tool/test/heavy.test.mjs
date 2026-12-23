import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';

const tool = join(dirname(fileURLToPath(import.meta.url)), '../heavy.mjs');
const run = (dir, ...args) => new Promise((done) => {
  const p = spawn(process.execPath, [tool, ...args], { env: { ...process.env, HEAVY_DIR: dir, HEAVY_HELD: '' } });
  let text = '';
  p.stdout.on('data', (d) => (text += d)); p.stderr.on('data', (d) => (text += d));
  p.on('close', (code) => done({ code, text }));
});

test('never more than two at once, all of them run, and nothing is left behind', { timeout: 60_000 }, async (t) => {
  const dir = mkdtempSync(join(tmpdir(), 'heavy-')), log = join(dir, 'log');
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  // A place whose owner is gone does not count.
  writeFileSync(join(dir, 'place-1'), '999999\nold');
  const job = `const f=require('fs');f.appendFileSync(${JSON.stringify(log)},'+');setTimeout(()=>f.appendFileSync(${JSON.stringify(log)},'-'),500)`;
  const all = await Promise.all(Array.from({ length: 6 }, () => run(dir, process.execPath, '-e', job)));
  assert.ok(all.every((a) => a.code === 0), JSON.stringify(all));
  let now = 0, most = 0;
  for (const c of readFileSync(log, 'utf8')) most = Math.max(most, (now += c === '+' ? 1 : -1));
  assert.equal(now, 0);
  assert.equal(most, 2);
  assert.deepEqual(readdirSync(dir), ['log']);
});

test('the exit code is that of the command, and a command within a command does not wait', { timeout: 30_000 }, async (t) => {
  const dir = mkdtempSync(join(tmpdir(), 'heavy-'));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  assert.equal((await run(dir, process.execPath, '-e', 'process.exit(7)')).code, 7);
  const inner = await run(dir, process.execPath, tool, process.execPath, tool, process.execPath, '-e', 'console.log("deep")');
  assert.equal(inner.code, 0); assert.match(inner.text, /deep/);
  assert.equal((await run(dir)).code, 2);
});
