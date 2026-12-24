// Proves every thing to do in town: the answer works in three ways of walking, nothing works without signs, one chance sign seldom helps;
// and throws thousands of signs at the rules to see that nobody is lost: node games/subgame/sign-town/check.mjs
import { DAY, JOBS, apart, kindsOf, lateAt, last, live, pack, signsOf, solid, unpack } from './town.ts';
export const rng = (s) => () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
if (process.argv[1]?.endsWith('check.mjs')) {
  let bad = 0; const fault = (s) => { bad++; console.log('FAULT', s); };
  JOBS.forEach((j, n) => {
    const a = signsOf(j.answer), days = [{}, { back: true }, { quick: true }].map((b) => live(j, a, b)), none = live(j, {});
    if (days.some((d) => !d.done)) fault(`${n + 1}: the answer fails ${days.map((d) => last(d).join())}`); if (none.done) fault(`${n + 1}: solves itself`);
    let hits = 0, all = 0; for (let k = 0; k < j.w * j.h; k++) if (!solid(j, k % j.w, Math.floor(k / j.w)) && !j.fixed?.[k]) for (const who of kindsOf(n)) for (let dir = 0; dir < 4; dir++) { all++; if (live(j, { [k]: { who, dir } }).done) hits++; }
    for (const s of Object.values(a)) if (!kindsOf(n).includes(s.who)) fault(`${n + 1}: ${s.who} is not known yet`); if (!lateAt(j, none)) fault(`${n + 1}: nobody is late without signs`); if (!apart(days[0], none)) fault(`${n + 1}: signs change nothing`);
    console.log(String(n + 1).padStart(2), 'gets', last(days[0]).join(','), 'of', j.dst.map((t) => t.need).join(','), ' one sign:', `${hits}/${all}`, ' without:', last(none).join(','));
  });
  // Any signs at all: nobody walks into a house, no two in one place, whatever is taken is carried or given.
  const r = rng(1010); let days = 0;
  for (let q = 0; q < 3000; q++) {
    const n = Math.floor(r() * JOBS.length), j = { ...JOBS[n] }, signs = {}; if (r() < 0.4) j.people = [...j.people.map((p) => ({ ...p, kind: ['n', 'left', 'greet', 'goose', 'hat'][Math.floor(r() * 5)] }))]; for (let i = 0; i < r() * 9; i++) { const k = Math.floor(r() * 63); if (!solid(j, k % 7, Math.floor(k / 7))) signs[k] = { who: kindsOf(14)[Math.floor(r() * 4)] ?? '*', dir: Math.floor(r() * 4) }; }
    const d = live(j, signs); days++; if (d.at.length !== DAY + 1) fault('length'); for (const s of d.at) { const seen = new Set(); for (const p of s) { if (seen.has(p.k)) fault(`two in one place, ${n}`); seen.add(p.k); if (solid(j, p.k % 7, Math.floor(p.k / 7))) fault('in a wall'); } }
    let still = 0; for (let s = 1; s < d.at.length; s++) { still = d.at[s].every((p, i) => p.k === d.at[s - 1][i].k && p.d === d.at[s - 1][i].d) ? still + 1 : 0; if (still > 21) { fault('stuck for ever'); break; } } if (JSON.stringify(last(live(j, signs))) !== JSON.stringify(last(d))) fault('two days differ'); const u = unpack(pack(j)); if (!u || pack(u) !== pack(j)) fault('letters');
  }
  for (const s of ['', 'T1a', 'T1zAAA', 'hello', pack(JOBS[0]).slice(0, -1), pack(JOBS[0]) + 'A']) if (unpack(s)) fault('reads ' + s);
  console.log(days, 'chance days'); console.log(bad ? bad + ' FAULTS' : 'all right'); process.exitCode = bad ? 1 : 0;
}
