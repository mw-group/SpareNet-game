// Codex runs of soulwork/docs/JANUARY.md that belong to the figures, one key press each or all together.
//   node games/subgame/art-tool/january.mjs                  tells what is ready and what is done; starts nothing
//   node games/subgame/art-tool/january.mjs go first          the first six (or `street`, `rest`, `sides`, `all`, or names, in the order given)
//   node games/subgame/art-tool/january.mjs again <name> "what must become better"     the one second try that is allowed
// Before every start it looks: is there quota, are fewer than ten runs going (eight when memory is short) in the whole project, are the brief and all its
// files there, is the piece not made already. After every run january-check.mjs asks its questions and january-look.py draws the strips. Nothing is committed here.
// It waits by itself for a free place, so it may be started once and left alone. Log: art-tool/build/january/log.txt.
import { execFileSync, spawn } from 'node:child_process';
import { appendFileSync, existsSync, mkdirSync, openSync, readFileSync, rmdirSync, statSync, writeFileSync } from 'node:fs';
import { basename, dirname, join } from 'node:path';
import { loadavg } from 'node:os';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url)), own = join(here, 'build/january/'), STOP = 95, TELL = 90, PLACES = 10, FEWER = 8, COST = 1.3;
const FIRST = ['sw-side-hookarm', 'sw-side-leadback', 'sw-side-swallower', 'sw-side-leaner', 'sw-moves-caller2', 'sw-moves-sidejog'], STREET = ['sw-hungout', 'sw-weigher', 'sw-underfloor'], REST = ['sw-flask', 'sw-side-shutin'], SIDES = ['sw-side-striker', 'sw-side-ladler', 'sw-side-trimmer', 'sw-side-miscast'], OTHERS = ['sw-own-first', 'sw-own-roll'], ALL = [...STREET, ...FIRST, ...REST, ...SIDES, ...OTHERS]; // OTHERS belong to 08
const wait = (s) => new Promise((r) => setTimeout(r, s * 1000)), clock = () => new Date().toLocaleTimeString('ja-JP', { timeZone: 'Asia/Tokyo', hour: '2-digit', minute: '2-digit' });
const say = (t) => { console.log(clock() + ' ' + t); appendFileSync(own + 'log.txt', clock() + ' ' + t + '\n'); };
const run = (file, args) => { try { return execFileSync(file, args, { encoding: 'utf8', timeout: 40000, stdio: ['ignore', 'pipe', 'ignore'] }); } catch (e) { return e.stdout ?? ''; } };

const out = (n) => join(here, 'build/codex-model', n, 'out'), brief = (n) => JSON.parse(readFileSync(join(here, 'models', n + '.json'), 'utf8'));
const files = (b, n) => (b.models ?? [{ name: n }]).map((m) => m.name + '.glb');
/** What stands in the way of a run; empty when it can start. */
function missing(n) {
  if (!existsSync(join(here, 'models', n + '.json'))) return ['no brief'];
  const b = brief(n), names = (b.refs ?? []).map((r) => basename(r)), no = (b.refs ?? []).filter((r) => !existsSync(join(here, '..', r))).map((r) => 'no ' + r);
  if (b.game !== 'soulwork') no.push('not of this game'); if (!b.keep || !b.what) no.push('brief has no text'); if (new Set(names).size < names.length) no.push('two files of one name');
  return no;
}
const made = (n) => files(brief(n), n).every((f) => existsSync(join(out(n), f))), kept = (n) => existsSync(join(here, 'models', n, 'out'));
const busy = () => run('/bin/ps', ['-axo', 'command']).split('\n').filter((l) => /^\/\S*codex exec /.test(l)).length;
const surfaces = () => +(run('/usr/sbin/ioclasscount', ['IOSurfaceRootUserClient']).match(/= (\d+)/)?.[1] ?? 0); // Blender leaks these; at 1020 it crashes until the computer starts again
/** Written down in a file, so that it holds at once for those that wait already. */
const most = () => { try { return Math.min(PLACES, +readFileSync(own + 'places.txt', 'utf8') || PLACES); } catch { return PLACES; } };
/** How many may run in the whole project: fewer when the computer is short of memory or has too much to do. */
const places = () => (loadavg()[0] > 40 || +(run('/usr/bin/memory_pressure', ['-Q']).match(/free percentage: (\d+)/)?.[1] ?? 100) < 25 ? Math.min(FEWER, most()) : most());
/** Percent of the week that is used, or null when the program does not answer. */
const used = () => { const m = [...run(process.execPath, [join(here, 'build/x/quota.mjs')]).matchAll(/(\d+(?:\.\d+)?) %/g)].map((x) => +x[1]); return m.length ? Math.max(...m) : null; };

mkdirSync(own, { recursive: true });
const [verb, ...rest] = process.argv.slice(2);
if (!verb) {
  for (const n of ALL) { const no = missing(n); console.log(`${n.padEnd(20)} ${no.length ? 'NOT READY: ' + no.join(', ') : kept(n) ? 'accepted' : made(n) ? 'made, not accepted yet' : `ready, ${brief(n).refs.length} files with it`}`); }
  const q = used(); console.log(`\nused ${q ?? '?'} %, ${busy()} runs going, ${surfaces()} graphics clients; one run is about ${COST} %.`);
  process.exit(0);
}
if (verb !== 'go' && verb !== 'again') { console.error('Usage: node january.mjs [go street|first|rest|sides|all|<name ...>] [again <name> "..."]'); process.exit(2); }

const better = verb === 'again' ? rest[1] : undefined, list = verb === 'again' ? [rest[0]] : rest.flatMap((x) => ({ first: FIRST, street: STREET, rest: REST, sides: SIDES, all: [...STREET, ...FIRST, ...REST, ...SIDES] })[x] ?? [x]);
if (!list.length || list.some((n) => !existsSync(join(here, 'models', n + '.json'))) || (verb === 'again' && !better)) { console.error('No such brief. In the list: ' + ALL.join(' ')); process.exit(2); }
if (better && existsSync(own + list[0] + '.again')) { console.error(list[0] + ' had its second try already. More is decided by 00.'); process.exit(2); }

let halt = '', told = false, turn = Promise.resolve();
/** The same among all threads that start runs with this program: a folder that only one can make. Who has died with it in its hand loses it after two minutes. */
const LOCK = own + 'start.lock', age = () => { try { return (Date.now() - statSync(LOCK).mtimeMs) / 1000; } catch { return 0; } };
const open = () => { try { rmdirSync(LOCK); } catch { /* gone already */ } };
async function alone(f) { for (;;) { try { mkdirSync(LOCK); break; } catch { if (age() > 120) open(); await wait(2 + Math.random() * 3); } } try { return await f(); } finally { open(); } }
/** Lets one after the other through, so that two of them never take the same last place. */
const gate = (f) => (turn = turn.then(f, f));
async function mayStart(n) {
  for (;;) {
    if (halt) return false;
    if (surfaces() > 700) { halt = 'too many graphics clients: the computer must be started anew first'; return false; }
    if (busy() < places()) {
      const q = used(); if (q === null) { halt = 'the quota cannot be read'; return false; }
      if (q >= TELL && !told) { told = true; say(`${q} % used: TELL 00`); }
      if (q + COST * (busy() + 1) > STOP) { halt = `${q} % used, one more might pass ${STOP} %`; return false; }
      return true;
    }
    await wait(20);
  }
}
async function one(n) {
  const no = missing(n); if (no.length) return say(`${n} left out: ${no.join(', ')}`);
  if (!better && (made(n) || kept(n))) return say(n + ' left out: it is made already');
  let over;
  const ok = await gate(async () => {
    if (!(await mayStart(n))) return false; let went = false; while (!went) { went = await alone(async () => { if (busy() >= places()) return false; await start(); return true; }); if (!went && !(await mayStart(n))) return false; } return true;
  });
  async function start() {
    if (run('/bin/ps', ['-axo', 'command']).split('\n').some((l) => l.includes('model.mjs') && l.split(' ').includes(n))) { say(n + ' left out: another thread makes it now'); over = Promise.resolve('elsewhere'); return; }
    if (better) writeFileSync(own + n + '.again', better);
    say(`start ${n}${better ? ' again' : ''}`); const log = openSync(own + n + '.log', 'a');
    over = new Promise((r) => spawn(process.execPath, [join(here, 'model.mjs'), n, ...(better ? ['--again', better] : [])], { stdio: ['ignore', log, log] }).on('exit', r));
    await wait(15); // until ps shows it
  }
  if (!ok) return say(`${n} not started: ${halt}`);
  const code = await over; if (code === 'elsewhere') return; if (code) { halt = `${n} ended with ${code}, see build/january/${n}.log`; return say(halt); }
  const text = run(process.execPath, [join(here, 'january-check.mjs'), n]); writeFileSync(own + n + '.check.txt', text); say(`done ${n}, ${used() ?? '?'} % used\n${text.trim()}`);
  // The strips for the eyes. Blender takes its turn like every heavy program.
  if (n !== 'sw-flask') await new Promise((r) => spawn(process.execPath, [join(here, 'heavy.mjs'), '/Applications/Blender.app/Contents/MacOS/Blender', '-b', '-P', join(here, 'january-look.py'), '--', n], { stdio: 'ignore' }).on('exit', r));
}
await Promise.all(list.map(one)); say(halt ? 'STOPPED: ' + halt : 'all done');
process.exit(halt ? 1 : 0);
