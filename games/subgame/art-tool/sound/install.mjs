// Puts the sounds Codex made into a game: music and effects over half a second as MP3, short effects as WAV.
//
//   node games/subgame/art-tool/sound/install.mjs <game> [--into <folder>]
//
// It writes assets/sfx, sound/make.py and sound/check.py (the program that makes the sounds again), clears the old
// sounds of the game there and in the build's copy, writes sounds.ts (the lists for main.ts and hear(), which plays
// a variant), and prints the tempo of the music and the size.
import { spawnSync } from 'node:child_process';
import { copyFileSync, existsSync, mkdirSync, readFileSync, readdirSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url)), [game, , into] = process.argv.slice(2);
const from = join(here, '../build/codex-sound', game), home = into ?? join(here, '../..', game), sfx = join(home, 'assets/sfx');
const brief = JSON.parse(readFileSync(join(here, 'briefs', game + '.json'), 'utf8'));
const run = (cmd, args) => { const r = spawnSync(cmd, args, { encoding: 'utf8' }); if (r.status) throw new Error(cmd + ' failed: ' + (r.stderr || r.error)); };
const seconds = (file) => (statSync(file).size - 44) / (44100 * 4);

const music = brief.music.map((m) => m.name), effects = brief.effects.flatMap((e) => (e.count ? Array.from({ length: e.count }, (_, i) => e.name + (i + 1)) : [e.name]));
for (const n of [...music, ...effects]) if (!existsSync(join(from, 'out', n + '.wav'))) throw new Error(`${n}.wav is missing`);
mkdirSync(sfx, { recursive: true }); mkdirSync(join(home, 'sound'), { recursive: true });
const built = join(here, '../../../../.work', game, 'project/assets/resources/sfx');
for (const dir of [sfx, ...(!into && existsSync(built) ? [built] : [])]) for (const f of readdirSync(dir)) if (/\.(wav|mp3)(\.meta)?$/.test(f)) rmSync(join(dir, f));

// The size of all sounds should stay near 3 MB: games with much music get a lower rate, and what is almost mono is saved as mono.
const kbps = music.reduce((t, n) => t + seconds(join(from, 'out', n + '.wav')), 0) > 150 ? '80' : '96';
function mono(file, to) {
  const b = readFileSync(file), at = b.indexOf('data') + 8, n = (b.length - at) >> 2, out = Buffer.alloc(44 + n * 2); let mid = 0, side = 0;
  for (let i = 0; i < n; i++) { const l = b.readInt16LE(at + i * 4), r = b.readInt16LE(at + i * 4 + 2); mid += (l + r) ** 2; side += (l - r) ** 2; out.writeInt16LE((l + r) >> 1, 44 + i * 2); }
  if (side > mid * 0.05) return false;
  out.write('RIFF', 0); out.writeUInt32LE(36 + n * 2, 4); out.write('WAVEfmt ', 8); out.writeUInt32LE(16, 16); out.writeUInt16LE(1, 20); out.writeUInt16LE(1, 22);
  out.writeUInt32LE(44100, 24); out.writeUInt32LE(88200, 28); out.writeUInt16LE(2, 32); out.writeUInt16LE(16, 34); out.write('data', 36); out.writeUInt32LE(n * 2, 40);
  writeFileSync(to, out); return true;
}
// The engine loops WAV files without a gap, so an effect that loops is never turned into an MP3.
const loops = new Set(brief.effects.filter((e) => e.loop).map((e) => e.name));
const mp3 = [], wav = [];
for (const n of [...music, ...effects]) {
  const file = join(from, 'out', n + '.wav'), isMusic = music.includes(n);
  if (isMusic || (seconds(file) > 0.5 && !loops.has(n))) { run('/opt/homebrew/bin/lame', ['--quiet', '-m', 'j', '-b', isMusic ? kbps : '80', file, join(sfx, n + '.mp3')]); if (!isMusic) mp3.push(n); }
  else { if (!mono(file, join(sfx, n + '.wav'))) copyFileSync(file, join(sfx, n + '.wav')); wav.push(n); }
}
for (const f of ['make.py', 'check.py']) if (existsSync(join(from, f))) copyFileSync(join(from, f), join(home, 'sound', f));
const quoted = (names, end) => names.map((n) => `  ${/^\w+$/.test(n) ? n : `'${n}'`}: 'sfx/${n}.${end}',`).join('\n');
const tempo = existsSync(join(from, 'out/music.json')) ? JSON.parse(readFileSync(join(from, 'out/music.json'), 'utf8')) : {};
const several = brief.effects.filter((e) => e.count && !e.rising).map((e) => `'${e.name}': ${e.count}`).join(', ');
writeFileSync(join(home, 'sounds.ts'), `// Written by art-tool/sound/install.mjs: run it again instead of changing this file.
// The sounds themselves are computed by sound/make.py; what each one is for stands in art-tool/sound/briefs/${game}.json.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
${quoted(wav, 'wav')}
${quoted(mp3, 'mp3')}
};
export const MUSIC: Record<string, string> = {
${quoted(music, 'mp3')}
};

/** Sounds that come often and so exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { ${several} };
const last: Record<string, number> = {};
let calls = 0;
/** Plays an effect; of one with variants never the same twice in a row. */
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void {
  const n = SEVERAL[name];
  if (n) { last[name] = ((last[name] ?? 0) + 1 + ((calls++ * 5) >> 2) % Math.max(1, n - 1)) % n; name += last[name] + 1; }
  ctx.audio.play(name, options);
}
`);
console.log(JSON.stringify(tempo));
console.log(`${(readdirSync(sfx).reduce((s, f) => s + statSync(join(sfx, f)).size, 0) / 1e6).toFixed(2)} MB in ${sfx}`);
