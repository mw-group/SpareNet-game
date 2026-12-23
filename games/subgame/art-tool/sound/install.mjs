// Puts the sounds Codex made into a game: music and effects over a second as MP3, short effects as WAV.
//
//   node games/subgame/art-tool/sound/install.mjs <game> [--into <folder>]
//
// It writes assets/sfx, sound/make.py and sound/check.py (the program that makes the sounds again), clears the old
// sounds of the game there and in the build's copy, and prints the two lines for main.ts and the size.
import { spawnSync } from 'node:child_process';
import { copyFileSync, existsSync, mkdirSync, readFileSync, readdirSync, rmSync, statSync } from 'node:fs';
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

const mp3 = [], wav = [];
for (const n of [...music, ...effects]) {
  const file = join(from, 'out', n + '.wav'), isMusic = music.includes(n);
  if (isMusic || seconds(file) > 1) { run('/opt/homebrew/bin/lame', ['--quiet', '-m', 'j', '-b', isMusic ? '112' : '96', file, join(sfx, n + '.mp3')]); if (!isMusic) mp3.push(n); }
  else { copyFileSync(file, join(sfx, n + '.wav')); wav.push(n); }
}
for (const f of ['make.py', 'check.py']) if (existsSync(join(from, f))) copyFileSync(join(from, f), join(home, 'sound', f));
const list = (names, end) => `...[${names.map((n) => `'${n}'`).join(', ')}].map((n) => [n, \`sfx/\${n}.${end}\`]),`;
console.log(`sounds: Object.fromEntries([\n  ${list(wav, 'wav')}\n  ${list(mp3, 'mp3')}\n]),\nmusic: Object.fromEntries([${list(music, 'mp3').slice(0, -1)}]),`);
console.log(`${(readdirSync(sfx).reduce((s, f) => s + statSync(join(sfx, f)).size, 0) / 1e6).toFixed(2)} MB in ${sfx}`);
if (existsSync(join(from, 'out/music.json'))) console.log(readFileSync(join(from, 'out/music.json'), 'utf8'));
