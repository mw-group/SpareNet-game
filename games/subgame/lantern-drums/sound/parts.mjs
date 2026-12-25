// Takes over what the composer delivered beside the sounds: writes content/charts.ts (who strikes when, for every song;
// the platform keeps it, it is not built into the game) and
// assets/sfx/metronome.wav (the ticks of the timing test), and puts the further songs (sound/order.mjs), each made in a
// folder of its own, into assets/sfx and their programs into sound/songs. Run it after art-tool/sound/install.mjs, which
// clears assets/sfx.
//
//   node games/subgame/lantern-drums/sound/parts.mjs [--charts]     --charts: only content/charts.ts, no sounds
import { spawnSync } from 'node:child_process';
import { copyFileSync, existsSync, mkdirSync, readdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { SONGS } from '../songs.ts';

const home = join(dirname(fileURLToPath(import.meta.url)), '..'), work = join(home, '../art-tool/build/codex-sound'), out = join(work, 'lantern-drums/out');
const only = process.argv.includes('--charts'), parts = {}, found = readdirSync(work).filter((d) => /^lantern-drums/.test(d) && existsSync(join(work, d, 'out'))).flatMap((d) => readdirSync(join(work, d, 'out')).filter((n) => n.endsWith('.part.json')).map((f) => [d, f.slice(0, -10)]));
for (const [d, id] of found) {
  const from = join(work, d, 'out'), p = JSON.parse(readFileSync(join(from, id + '.part.json'), 'utf8')), round = (n) => Math.round(n * 10000) / 10000;
  const wav = readFileSync(join(from, id + '.wav')), data = wav.indexOf('data');
  if (d !== 'lantern-drums' && !only) {
    const r = spawnSync('/opt/homebrew/bin/lame', ['--quiet', '-m', 'j', '-b', '96', join(from, id + '.wav'), join(home, 'assets/sfx', id + '.mp3')]);
    if (r.status) throw new Error('lame: ' + r.stderr);
    mkdirSync(join(home, 'sound/songs'), { recursive: true });
    copyFileSync(join(work, d, 'make.py'), join(home, 'sound/songs', id + '.py'));
  }
  parts[id] = { bpm: p.bpm, beatsPerBar: p.beatsPerBar, bars: p.bars, seconds: round(wav.readUInt32LE(data + 4) / wav.readUInt32LE(28)),
    notes: p.notes.map((n) => [round(n.beat), n.hand, n.rank]).sort((a, b) => a[0] - b[0]), rolls: p.rolls.map((r) => [round(r.beat), round(r.beats), r.rank]).sort((a, b) => a[0] - b[0]) };
}
for (const s of SONGS) if (!parts[s.id]) throw new Error(`songs.ts names "${s.id}", but the composer has delivered no part for it`);
const lines = SONGS.map(({ id }) => {
  const p = parts[id];
  const rows = [];
  for (let i = 0; i < p.notes.length; i += 12) rows.push('      ' + p.notes.slice(i, i + 12).map((n) => `[${n[0]}, '${n[1]}', ${n[2]}]`).join(', ') + ',');
  return `  {\n    song: '${id}', bpm: ${p.bpm}, beatsPerBar: ${p.beatsPerBar}, seconds: ${p.seconds},\n    notes: [\n${rows.join('\n')}\n    ],\n    rolls: ${JSON.stringify(p.rolls)},\n  },`;
});
mkdirSync(join(home, 'content'), { recursive: true });
writeFileSync(join(home, 'content/charts.ts'), `// Written by sound/parts.mjs from the composer's own parts: run it again instead of changing this file.
// Kept by the platform, not built into the game. Three sheets for each song, in the order of songs.ts.
import type { Hand } from '../judge';
import type { Sheet } from '../songs';

/** A part as delivered; the rank says from which difficulty on a note is played. */
interface Part { song: string; bpm: number; beatsPerBar: number; seconds: number; notes: [beat: number, hand: Hand | 'B', rank: number][]; rolls: [beat: number, beats: number, rank: number][] }
const PARTS: Part[] = [
${lines.join('\n')}
];

/** Difficulty 1 to 3: the notes of rank 1, of 1 and 2, or all. A roll takes the place of the lanterns the easier parts have there, and leaves a moment to come to rest. */
const sheets: Sheet[] = PARTS.flatMap(({ song, bpm, beatsPerBar, seconds, notes, rolls }) => [1, 2, 3].map((level): Sheet => {
  const beat = 60 / bpm, mine = rolls.filter((r) => r[2] <= level);
  return { song, bpm, beatsPerBar, seconds,
    notes: notes.filter((n) => n[2] <= level && !mine.some((r) => n[0] * beat > r[0] * beat - 0.12 && n[0] * beat < (r[0] + r[1]) * beat + 0.22)).map(([b, hand]) => [b, hand]),
    rolls: mine.map(([b, len]) => [b, len]) };
}));
export default sheets;
export const batch = 3;
// The three difficulties of a song open together; one great lantern in any of them opens the next song.
export const open = 'groups';

/** The most a sheet can bring (judge.ts, score): a faultless song, every double, and thirty strokes a second in the rolls. */
const most = sheets.map((s) => 1_000_000 + 1000 * s.notes.filter((n) => n[1] === 'B').length + s.rolls.reduce((sum, r) => sum + 300 * Math.ceil(((r[1] * 60) / s.bpm + 0.16) * 30), 0));
/** A song ends when its music does, so no result can come much sooner. For the ranking the platform adds up the best of all sheets. */
export const limits = sheets.map((s, i) => ({ score: most[i], seconds: Math.floor(s.seconds * 0.8), rank: 'sum' }));
`);

if (only) process.exit(0);

// Forty ticks 0.6 s apart: 24 s, which the loop repeats without a seam. A quarter of the usual rate would dull the click, so 22 kHz mono.
const tick = readFileSync(join(out, 'tick.wav')), from = tick.indexOf('data') + 8, RATE = 22050, ticks = 40, step = RATE * 0.6, pcm = Buffer.alloc(ticks * step * 2);
for (let k = 0; k < ticks; k++) for (let i = 0; from + i * 8 + 6 < tick.length && i < step; i++) { let sum = 0; for (let c = 0; c < 4; c++) sum += tick.readInt16LE(from + i * 8 + c * 2); pcm.writeInt16LE(Math.round(sum / 4), (k * step + i) * 2); }
const head = Buffer.alloc(44);
head.write('RIFF', 0); head.writeUInt32LE(36 + pcm.length, 4); head.write('WAVEfmt ', 8); head.writeUInt32LE(16, 16); head.writeUInt16LE(1, 20); head.writeUInt16LE(1, 22); head.writeUInt32LE(RATE, 24); head.writeUInt32LE(RATE * 2, 28); head.writeUInt16LE(2, 32); head.writeUInt16LE(16, 34); head.write('data', 36); head.writeUInt32LE(pcm.length, 40);
writeFileSync(join(home, 'assets/sfx/metronome.wav'), Buffer.concat([head, pcm]));
for (const [id, p] of Object.entries(parts)) console.log(id, p.bpm, 'bpm', p.seconds, 's', [1, 2, 3].map((r) => p.notes.filter((n) => n[2] <= r).length).join(' / '), 'notes', p.rolls.length, 'rolls', existsSync(join(home, 'assets/sfx', id + '.mp3')) ? (statSync(join(home, 'assets/sfx', id + '.mp3')).size / 1e6).toFixed(2) + ' MB' : 'not installed');
