#!/usr/bin/env node
// Compute every sound of the game and put it into assets/. Nothing is sampled or downloaded.
//
//   node games/subgame/tallow-hollow/make-sounds.mjs
//
// sound/base.py makes the music of the town and of the fight, the guns and the first effects; sound/make.py makes all
// the others with the same theme and rooms. Both were written by Codex; sound/check.py measures the second half.
// Needs python3 with numpy, and lame. Music and longer effects become MP3, short ones stay WAV.

import { spawnSync } from 'node:child_process';
import { copyFileSync, mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url)), assets = join(here, 'assets'), work = join(here, '../../../.work/tallow-hollow-sound');
const run = (cmd, args) => { const r = spawnSync(cmd, args, { cwd: work, encoding: 'utf8', env: { ...process.env, PYTHONDONTWRITEBYTECODE: '1' } }); if (r.error || r.status) throw new Error(cmd + ': ' + (r.error ?? r.stderr)); };

/** File name in the game, where it differs from the name in the programs. */
const NAMES = { music: 'music-town', battle: 'music-boss' };
/** Too long for the time the player has to wait: reload-pistol takes its place. */
const UNUSED = ['reload'];
/** Decibels added to what came out too quiet beside the rest. */
const LOUDER = { tap: 9, goal: 4 };

mkdirSync(join(work, 'out'), { recursive: true });
for (const f of readdirSync(join(work, 'out'))) rmSync(join(work, 'out', f));
for (const f of ['base.py', 'make.py']) run('/opt/homebrew/bin/python3', [join(here, 'sound', f)]);
for (const f of readdirSync(assets)) if (/\.(wav|mp3)$/.test(f)) rmSync(join(assets, f));

/** Makes a 16-bit WAV louder; the peaks of these two leave enough room. */
function lift(file, db) {
  const b = readFileSync(file), at = b.indexOf('data') + 8, k = 10 ** (db / 20);
  for (let i = at; i + 1 < b.length; i += 2) b.writeInt16LE(Math.max(-32767, Math.min(32767, Math.round(b.readInt16LE(i) * k))), i);
  writeFileSync(file, b);
}

/** MP3 is least exact at the two ends. So a piece is cut where it is quietest within a quarter second of its start: then the loop point cannot be heard. */
function quietCut(file) {
  const b = readFileSync(file), at = b.indexOf('data') + 8, n = (b.length - at) / 4, half = 220, reach = 11025;
  const power = (i) => { const k = at + (((i % n) + n) % n) * 4; return b.readInt16LE(k) ** 2 + b.readInt16LE(k + 2) ** 2; };
  let sum = 0, best = Infinity, cut = 0;
  for (let i = -reach - half; i < -reach + half; i++) sum += power(i);
  for (let i = -reach; i < reach; i++) { if (sum < best) { best = sum; cut = i; } sum += power(i + half) - power(i - half); }
  const from = at + ((cut + n) % n) * 4;
  writeFileSync(file, Buffer.concat([b.subarray(0, at), b.subarray(from), b.subarray(at, from)]));
}

let size = 0;
for (const f of readdirSync(join(work, 'out')).filter((n) => n.endsWith('.wav')).sort()) {
  const name = f.slice(0, -4), from = join(work, 'out', f), music = name in NAMES || name.startsWith('music'), to = NAMES[name] ?? name;
  if (UNUSED.includes(name)) continue;
  if (LOUDER[name]) lift(from, LOUDER[name]);
  const seconds = (readFileSync(from).length - 44) / 4 / 44100;
  if (music) quietCut(from);
  const file = join(assets, to + (music || seconds > 0.6 ? '.mp3' : '.wav'));
  if (file.endsWith('.mp3')) run('/opt/homebrew/bin/lame', ['--quiet', '-m', 'j', '-b', '80', from, file]);
  else copyFileSync(from, file);
  size += readFileSync(file).length;
}
rmSync(work, { recursive: true, force: true });
console.log((size / 1e6).toFixed(2) + ' MB');
