// node --experimental-transform-types check.mjs [skill 0..1] [runs] : a program sews the whole quilt with the same inputs a player has.
import { registerHooks } from 'node:module';
registerHooks({ resolve(s, c, n) { try { return n(s, c); } catch (e) { if (s.startsWith('.')) return n(s + '.ts', c); throw e; } } });
const { Cloth } = await import('./cloth.ts'), S = await import('./stages.ts'), { makePilot } = await import('./pilot.mjs'), pilot = makePilot({});
const dice = (seed) => { let s = seed * 9973 + 7; return () => { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; return s / 4294967296; }; };
export function sew(stage, tools, skill, seed) {
  const w = new Cloth(stage, tools, seed), p = pilot(w, skill, dice(seed)); let k = 0;
  for (; k < 600 * 60 && !w.over; k++) { w.step(p()); if (process.env.TR) { for (const e of w.told) if (process.env.TR === '2' || !/end|come|tooth|hemmed|roll|bump/.test(e.k)) console.log('  ', w.t.toFixed(1), e.k, e.n, e.m, 'hp', w.hp, 'foes', w.foes.length, 'todo', w.todo); if (k % 120 === 0) console.log(w.t.toFixed(0), w.x.toFixed(1), w.y.toFixed(1), p.why, w.foes.map((f) => f.k + f.st + f.need).join(' ')); } w.told.length = 0; }
  return w;
}
const skill = Number(process.argv[2] ?? 0.6), runs = Number(process.argv[3] ?? 3), only = process.env.ONLY ? Number(process.env.ONLY) - 1 : -1; let bad = 0;
for (let r = 0; r < runs; r++) {
  const have = process.env.ALL ? S.TOOLS.map((t) => t.id) : []; let coins = 0, total = 0, tries = 0; const line = [];
  for (let i = 0; i < 24; i++) {
    if (only >= 0 && i !== only) continue; const s = S.STAGES[i]; let q = 0, w; for (;;) { q++; tries++; w = sew(s, only >= 0 && process.env.HAVE ? process.env.HAVE.split(',') : have, skill, r * 1000 + i * 40 + q); total += w.t; coins += w.ends; if (w.over === 'won') break; coins += 8; while (buy()); if (q > 14) { bad++; console.log('FAULT stage', i + 1, 'todo', w.todo, 'hp', w.hp, 't', w.t.toFixed(0)); break; } }
    coins += s.coins + 5 * (1 + (w.count.best >= 5 ? 1 : 0) + (w.count.cuts ? 0 : 1)); line.push(`${Math.floor(i / 6) + 1}-${(i % 6) + 1}:${Math.round(w.t)}/${s.time}${q > 1 ? 'x' + q : ''}${w.count.best >= 5 ? '*' : ''}${w.count.cuts ? '' : '-'}`); while (buy());
  }
  function buy() { const t = S.TOOLS.find((v) => !have.includes(v.id)); if (t && coins >= t.cost) { coins -= t.cost; have.push(t.id); line.push('[' + t.id + ']'); return true; } return false; }
  console.log('run', r, (total / 60).toFixed(0), 'min, tries', tries, 'tools', have.length, 'left', coins, '\n ', line.join(' '));
}
console.log(bad ? 'FAULTS ' + bad : 'all well');
