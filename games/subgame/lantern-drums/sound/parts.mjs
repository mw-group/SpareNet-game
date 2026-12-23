// Takes over what the composer delivered beside the sounds: writes parts.ts (who strikes when, for every song) and
// assets/sfx/metronome.wav (the ticks of the timing test), and puts the further songs (sound/order.mjs), each made in a
// folder of its own, into assets/sfx and their programs into sound/songs. Run it after art-tool/sound/install.mjs, which
// clears assets/sfx.
//
//   node games/subgame/lantern-drums/sound/parts.mjs
import { spawnSync } from 'node:child_process';
import { copyFileSync, existsSync, mkdirSync, readdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const home = join(dirname(fileURLToPath(import.meta.url)), '..'), work = join(home, '../art-tool/build/codex-sound'), out = join(work, 'lantern-drums/out');
const parts = {}, found = readdirSync(work).filter((d) => /^lantern-drums/.test(d) && existsSync(join(work, d, 'out'))).flatMap((d) => readdirSync(join(work, d, 'out')).filter((n) => n.endsWith('.part.json')).map((f) => [d, f.slice(0, -10)]));
for (const [d, id] of found) {
  const from = join(work, d, 'out'), p = JSON.parse(readFileSync(join(from, id + '.part.json'), 'utf8')), round = (n) => Math.round(n * 10000) / 10000;
  const wav = readFileSync(join(from, id + '.wav')), data = wav.indexOf('data');
  if (d !== 'lantern-drums') {
    const r = spawnSync('/opt/homebrew/bin/lame', ['--quiet', '-m', 'j', '-b', '96', join(from, id + '.wav'), join(home, 'assets/sfx', id + '.mp3')]);
    if (r.status) throw new Error('lame: ' + r.stderr);
    mkdirSync(join(home, 'sound/songs'), { recursive: true });
    copyFileSync(join(work, d, 'make.py'), join(home, 'sound/songs', id + '.py'));
  }
  parts[id] = { bpm: p.bpm, beatsPerBar: p.beatsPerBar, bars: p.bars, seconds: round(wav.readUInt32LE(data + 4) / wav.readUInt32LE(28)),
    notes: p.notes.map((n) => [round(n.beat), n.hand, n.rank]).sort((a, b) => a[0] - b[0]), rolls: p.rolls.map((r) => [round(r.beat), round(r.beats), r.rank]).sort((a, b) => a[0] - b[0]) };
}
const lines = Object.entries(parts).map(([id, p]) => {
  const rows = [];
  for (let i = 0; i < p.notes.length; i += 12) rows.push('      ' + p.notes.slice(i, i + 12).map((n) => `[${n[0]}, '${n[1]}', ${n[2]}]`).join(', ') + ',');
  return `  ${id}: {\n    bpm: ${p.bpm}, beatsPerBar: ${p.beatsPerBar}, bars: ${p.bars}, seconds: ${p.seconds},\n    notes: [\n${rows.join('\n')}\n    ],\n    rolls: ${JSON.stringify(p.rolls)},\n  },`;
});
writeFileSync(join(home, 'parts.ts'), `// Written by sound/parts.mjs from the composer's own parts: run it again instead of changing this file.\nimport type { Part } from './songs';\n\nexport const PARTS: Record<string, Part> = {\n${lines.join('\n')}\n};\n`);

// Forty ticks 0.6 s apart: 24 s, which the loop repeats without a seam. A quarter of the usual rate would dull the click, so 22 kHz mono.
const tick = readFileSync(join(out, 'tick.wav')), from = tick.indexOf('data') + 8, RATE = 22050, ticks = 40, step = RATE * 0.6, pcm = Buffer.alloc(ticks * step * 2);
for (let k = 0; k < ticks; k++) for (let i = 0; from + i * 8 + 6 < tick.length && i < step; i++) { let sum = 0; for (let c = 0; c < 4; c++) sum += tick.readInt16LE(from + i * 8 + c * 2); pcm.writeInt16LE(Math.round(sum / 4), (k * step + i) * 2); }
const head = Buffer.alloc(44);
head.write('RIFF', 0); head.writeUInt32LE(36 + pcm.length, 4); head.write('WAVEfmt ', 8); head.writeUInt32LE(16, 16); head.writeUInt16LE(1, 20); head.writeUInt16LE(1, 22); head.writeUInt32LE(RATE, 24); head.writeUInt32LE(RATE * 2, 28); head.writeUInt16LE(2, 32); head.writeUInt16LE(16, 34); head.write('data', 36); head.writeUInt32LE(pcm.length, 40);
writeFileSync(join(home, 'assets/sfx/metronome.wav'), Buffer.concat([head, pcm]));
for (const [id, p] of Object.entries(parts)) console.log(id, p.bpm, 'bpm', p.seconds, 's', [1, 2, 3].map((r) => p.notes.filter((n) => n[2] <= r).length).join(' / '), 'notes', p.rolls.length, 'rolls', existsSync(join(home, 'assets/sfx', id + '.mp3')) ? (statSync(join(home, 'assets/sfx', id + '.mp3')).size / 1e6).toFixed(2) + ' MB' : 'not installed');
