// Lets Codex compose the music and design the sounds of games: it writes a program (make.py) that computes every sound.
//
//   node games/subgame/art-tool/sound/compose.mjs <game ...> [--at-once 2] [--again "what to do better"]
//
// The order for a game is briefs/<game>.json: the game, its player and mood, and what
// each piece and effect has to do for the play. The work lies in
// ../build/codex-sound/<game>/ (prompt.txt, run.log, make.py, check.py, out/). Afterwards measure.py looks at the
// result independently and install.mjs puts it into the game. Codex runs with the login on this Mac, without network,
// and can write only in that folder. With --again it goes on with what is there.
import { spawn } from 'node:child_process';
import { createWriteStream, existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url)), args = process.argv.slice(2);
const option = (name) => { const i = args.indexOf(name); return i < 0 ? null : args.splice(i, 2)[1]; };
const atOnce = Math.min(3, Number(option('--at-once') ?? 2)), again = option('--again');

// The order speaks like a game director: what happens, what the player should feel and understand, how often it comes.
// Which instruments and which synthesis serve that is left to Codex (the user's rule); only the delivery is technical.
function prompt(game) {
  const b = JSON.parse(readFileSync(join(here, 'briefs', game + '.json'), 'utf8'));
  const names = (e) => (e.count ? `${e.name}1 to ${e.name}${e.count}` : e.name);
  const music = b.music.map((m) => `- ${m.name} (about ${m.seconds} s): ${m.what}`);
  const effects = b.effects.map((e) => `- ${names(e)} (about ${e.seconds} s, ${e.often}): ${e.what}`);
  return `Make the complete sound of a game: its music and all its effects. You are the composer and sound designer; I am the director and tell you what the game needs. How it is played, with what and how it is made, you decide.

THE GAME: ${b.title}
${b.game}

THE PLAYER
${b.player}

THE MOOD
${b.mood}

MUSIC
${music.join('\n')}
${b.note ? b.note + '\n' : ''}All pieces belong to the same game: one should recognise it by a tune that stays in the ear. It should be music one would like to hear outside the game as well.

EFFECTS (what happens, and what the player should feel)
${effects.join('\n')}

HOW IT WORKS TOGETHER
The music carries the mood and leaves room; the effects tell the player what is happening. He must be able to tell every event apart without looking, warnings and mistakes first of all. The more often something sounds, the smaller, softer and shorter it is: after ten minutes nothing may be annoying. The rare great moments may be big. Effects and music fit together as if they came from the same world. Numbered files are the same event in slightly different ways, so that it does not sound like a machine (or rising steps, where I say so). The game is mostly played on a phone speaker, sometimes with headphones. The quality to aim for is a finished, well-loved game on the market, not a prototype with beeps.

DELIVERY
- One program make.py (English comments, fixed random seed, optional first argument: output folder, default out) writes every sound as <name>.wav, 44.1 kHz, stereo, 16 bit, and out/music.json with the exact tempo, beats per bar, bars and seconds of each piece.
- Tools: /opt/homebrew/bin/python3 with numpy, /opt/homebrew/bin/ffmpeg for measuring. No network, no downloads, no recordings or samples, no sound fonts, no sound banks of the system. Rendering takes three minutes at most. Work only in the current folder.
- Your own original composition; no imitation of an existing piece or of another game's sounds.
- Music loops without a seam: a whole number of bars, and what rings beyond the end goes on at the beginning. Effects start at once, without silence in front, unless I gave a moment.
- Levels: music about -18 LUFS, true peak of every file below -1.5 dB, no clicks. Frequent effects about 8 dB softer than the rare great ones.
- You cannot listen. So write check.py, measure what you made against what I asked for, and work over whatever is weak at least twice before you finish.
At the end answer in ten lines at most: the idea of the music, and what you think is still weak.
`;
}

function run(game) {
  const dir = join(here, '..', 'build', 'codex-sound', game);
  mkdirSync(dir, { recursive: true });
  const more = again ? `The current folder holds your earlier work for this order: make.py, check.py and out/. Improve it as follows, then render and check everything again. Answer in ten lines at most.\n\n${again}\n\nThe order was:\n\n` : '';
  const text = more + prompt(game), log = createWriteStream(join(dir, 'run.log'), { flags: 'a' }), start = Date.now();
  writeFileSync(join(dir, 'prompt.txt'), text);
  const own = join(homedir(), '.local/bin/codex'), codex = existsSync(own) ? own : 'codex';
  const child = spawn(codex, ['exec', '--ephemeral', '--skip-git-repo-check', '--ignore-user-config', '--sandbox', 'workspace-write', '--cd', dir, '-c', 'approval_policy="never"', '--effort', 'high', '-c', 'web_search="disabled"', '-'], { stdio: ['pipe', 'pipe', 'pipe'] });
  child.stdout.pipe(log, { end: false }); child.stderr.pipe(log, { end: false });
  child.stdin.end(text);
  console.log(`${new Date().toTimeString().slice(0, 8)} ${game} started`);
  return new Promise((done) => child.on('close', (code) => { log.end(); console.log(`${new Date().toTimeString().slice(0, 8)} ${game} ended with ${code} after ${Math.round((Date.now() - start) / 60000)} min, make.py ${existsSync(join(dir, 'make.py')) ? 'there' : 'MISSING'}`); done(); }));
}

const games = args.filter((g) => existsSync(join(here, 'briefs', g + '.json')) || console.log(`no order briefs/${g}.json`));
await Promise.all(Array.from({ length: atOnce }, async () => { while (games.length) await run(games.shift()); }));
