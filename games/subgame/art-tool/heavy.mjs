// Runs a heavy command (Blender, a sound render, a build, a long check) when it is its turn, so that ten threads at work
// do not slow down the owner's own computer: at most three at once on the whole machine, first come, first served, low priority.
//   node games/subgame/art-tool/heavy.mjs <command> [arguments]
// The exit code is that of the command. In scripts: `const leave = await turn('build x'); ...; leave();`
import { spawn } from 'node:child_process';
import { mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { constants } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const dir = process.env.HEAVY_DIR ?? join(dirname(fileURLToPath(import.meta.url)), 'build/heavy');
const PLACES = Number(process.env.HEAVY_PLACES) || 3;
const alive = (pid) => { try { process.kill(pid, 0); return pid > 0; } catch (e) { return e.code === 'EPERM'; } };

/** Waits for a free place and returns the function that gives it back; the end of the process gives it back too. */
export async function turn(name) {
  // Inside a command that already has a place: a second one could wait for the first for ever.
  if (process.env.HEAVY_HELD) return () => {};
  mkdirSync(dir, { recursive: true });
  const ticket = `wait-${String(Date.now()).padStart(15, '0')}-${process.pid}`;
  writeFileSync(join(dir, ticket), name);
  let place = '';
  const leave = () => { rmSync(join(dir, ticket), { force: true }); if (place) rmSync(place, { force: true }); place = ''; };
  process.on('exit', leave);
  for (let told = false; ; ) {
    // What a process left behind that was ended by force is cleared away.
    const queue = readdirSync(dir).filter((f) => f.startsWith('wait-')).sort().filter((f) => alive(+f.split('-')[2]) || rmSync(join(dir, f), { force: true }));
    const taken = [], free = [];
    for (let i = 1; i <= PLACES; i++) {
      const file = join(dir, `place-${i}`);
      let text = '';
      try { text = readFileSync(file, 'utf8'); } catch { free.push(file); continue; }
      // An empty file is one that is being written at this moment.
      if (!text || alive(parseInt(text, 10))) taken.push(text.split('\n')[1] ?? '?'); else { rmSync(file, { force: true }); free.push(file); }
    }
    const before = queue.indexOf(ticket);
    if (before < free.length) for (const file of free) {
      try { writeFileSync(file, `${process.pid}\n${name}`, { flag: 'wx' }); place = file; break; } catch {}
    }
    if (place) { rmSync(join(dir, ticket), { force: true }); return leave; }
    if (!told) { told = true; console.error(`排队：前面还有 ${before} 个在等，正在运行：${taken.join('；')}`); }
    await new Promise((r) => setTimeout(r, 300));
  }
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const [command, ...args] = process.argv.slice(2);
  if (!command) { console.error('用法：node heavy.mjs <命令> [参数]'); process.exit(2); }
  let child;
  for (const s of ['SIGINT', 'SIGTERM']) process.on(s, () => { child?.kill(s); process.exit(128 + constants.signals[s]); });
  await turn([command.split('/').pop(), ...args].join(' ').slice(0, 120));
  child = spawn('nice', ['-n', '10', command, ...args], { stdio: 'inherit', env: { ...process.env, HEAVY_HELD: '1' } });
  child.on('error', (e) => { console.error(e.message); process.exit(1); });
  child.on('exit', (code, signal) => process.exit(code ?? 128 + constants.signals[signal]));
}
