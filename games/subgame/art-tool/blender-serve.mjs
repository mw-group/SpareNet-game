// Answers the requests of a Codex run for Blender (used by model.mjs and snow.mjs; why: see the head of model.mjs).
import { spawn } from 'node:child_process';
import { createWriteStream, mkdirSync, readFileSync, readdirSync, renameSync, writeFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));

// What Codex calls. It only leaves a request and waits for the answer.
const ASK = `import { existsSync, readFileSync, renameSync, writeFileSync } from 'node:fs';
const [script, ...rest] = process.argv.slice(2), id = 'jobs/' + Date.now() + '-' + process.pid;
if (!script || !existsSync(script)) { console.error('Usage: node blender.mjs script.py [arguments]'); process.exit(2); }
writeFileSync(id + '.part', JSON.stringify({ script, args: rest }));
renameSync(id + '.part', id + '.ask');
while (!existsSync(id + '.done')) await new Promise((r) => setTimeout(r, 200));
process.stdout.write(readFileSync(id + '.log', 'utf8'), () => process.exit(Number(readFileSync(id + '.done', 'utf8'))));
`;

/** Answers the requests of one model's folder until the returned function is called. */
export function serve(dir, minutes = 6) {
  const jobs = join(dir, 'jobs'), own = join(dir, 'tmp'), q = JSON.stringify;
  mkdirSync(jobs, { recursive: true }); mkdirSync(own, { recursive: true });
  writeFileSync(join(dir, 'blender.mjs'), ASK);
  const secret = ['keys', '.ssh', '.codex', '.claude', '.sparenets', '.sparenet', 'Library/Keychains'].map((d) => `(subpath ${q(join(homedir(), d))})`).join(' ');
  const profile = `(version 1)(allow default)(deny network*)(deny file-write*)(allow file-write* (subpath ${q(dir)}) (literal "/dev/null"))(deny file-read* ${secret})`;
  let child;
  const timer = setInterval(() => {
    if (child) return;
    const ask = readdirSync(jobs).filter((f) => f.endsWith('.ask')).sort()[0];
    if (!ask) return;
    const id = join(jobs, ask.slice(0, -4)), job = JSON.parse(readFileSync(id + '.ask', 'utf8'));
    renameSync(id + '.ask', id + '.taken');
    const log = createWriteStream(id + '.log');
    child = spawn(process.execPath, [join(here, 'heavy.mjs'), '/usr/bin/sandbox-exec', '-p', profile, '/Applications/Blender.app/Contents/MacOS/Blender', '-b', '--factory-startup', '-t', '4', '--python-exit-code', '1', '-P', String(job.script), '--', ...job.args.map(String)], { cwd: dir, env: { PATH: process.env.PATH, HOME: homedir(), TMPDIR: own }, stdio: ['ignore', 'pipe', 'pipe'] });
    child.stdout.pipe(log, { end: false }); child.stderr.pipe(log, { end: false });
    // A script that runs into something endless must not hold a place in the queue: the time counts from its first output.
    let late;
    const begun = () => { late ??= setTimeout(() => { log.write('\nENDED: longer than ' + minutes + ' minutes. Do it in smaller steps, with fewer samples or a coarser mesh.\n'); child?.kill('SIGTERM'); }, minutes * 60_000); };
    child.stdout.on('data', begun);
    child.on('close', (code) => { clearTimeout(late); child = undefined; log.end(() => writeFileSync(id + '.done', String(code ?? 1))); });
  }, 200);
  return () => { clearInterval(timer); child?.kill('SIGTERM'); };
}
