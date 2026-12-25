#!/usr/bin/env node
// Play whole dungeons without drawing them: can the game be won in every school year, how hard is each mode, does it ever get stuck?
//
//   node games/subgame/sumlight/check-fights.mjs [runs per mode]
//
//   node games/subgame/sumlight/check-fights.mjs years [climbs per year]   what is asked in whole climbs: repeats, shares, long ones
//
// "new" walks at foes, dodges one time in three and knows six answers of ten; "good" dodges mostly and knows nine of ten.
// They see only what a player sees. A fall in 'brave' ends the run, in the other modes he wakes at the lamp of the floor.

import { registerHooks } from 'node:module';

registerHooks({ resolve: (name, context, next) => next(/^\.\/[\w-]+$/.test(name) ? name + '.ts' : name, context) });
const { Arena, newGear, DOORS, GAP, MODES } = await import('./arena.ts');
const { buildFloor, newNotes, Tutor, WEAPONS, BACK } = await import('./dungeon.ts');
const { dice } = await import('./maths.ts');
const { default: floors } = await import('./content/floors.ts'), { default: tables } = await import('./content/tables.ts');
(await import('./tables.ts')).learn(tables);

const years = process.argv[2] === 'years', runs = Number(process.argv[years ? 3 : 2] ?? (years ? 10 : 24));
const PEOPLE = { new: { dodge: 0.3, knows: 0.6, keep: false }, good: { dodge: 0.85, knows: 0.92, keep: true } };
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);

/** Walks towards a point and round what stands in the way. */
function around(a, x, y) {
  let dx = x - a.x, dy = y - a.y; const n = Math.hypot(dx, dy) || 1;
  if (n < 6) return { x: 0, y: 0, use: false };
  dx /= n; dy /= n;
  const blocks = [...a.pillars.map(([px, py, r]) => ({ x: px, y: py, r })), ...a.crates.map((c) => ({ x: c.x, y: c.y, r: 25 })), ...a.things.filter((t) => t.kind !== 'plank' && t.kind !== 'weight').map((t) => ({ x: t.x, y: t.y, r: t.kind === 'stone' ? 48 : 28 }))].filter((b) => Math.hypot(b.x - x, b.y - y) > b.r + 12);
  for (const b of blocks.sort((p, q) => far(p, a) - far(q, a))) {
    const along = (b.x - a.x) * dx + (b.y - a.y) * dy, off = (b.x - a.x) * dy - (b.y - a.y) * dx, need = b.r + 24, m = far(b, a) || 1;
    if (along <= 0 || along > n || Math.abs(off) > need) continue;
    // Off along the tangent on the nearer side.
    const s = off > 0 ? 1 : -1, ux = (b.x - a.x) / m, uy = (b.y - a.y) / m, c = m > need ? need / m : 1, e = Math.sqrt(1 - c * c);
    return { x: ux * e - s * uy * c, y: uy * e + s * ux * c, use: false };
  }
  return { x: dx, y: dy, use: false };
}

/** What this player does now. */
function hands(a, p, r, mind) {
  const go = (x, y) => around(a, x, y);
  const w = WEAPONS[a.gear.weapon];
  // Something dangerous close by: step or roll aside.
  const danger = [...a.shots.map((s) => ({ x: s.x, y: s.y, vx: s.vx, vy: s.vy, near: 95 })), ...a.foes.filter((f) => f.act === 'dash' || (f.act === 'wind' && f.t > f.dur - 0.25)).map((f) => ({ x: f.x, y: f.y, vx: f.vx || a.x - f.x, vy: f.vy || a.y - f.y, near: 190 })), ...a.rings.map((q) => { const n = Math.hypot(a.x - q.x, a.y - q.y) || 1; return { x: q.x + ((a.x - q.x) / n) * q.r, y: q.y + ((a.y - q.y) / n) * q.r, vx: a.x - q.x, vy: a.y - q.y, near: 42, roll: true }; }), ...a.foes.filter((f) => f.act === 'leap').map((f) => ({ x: f.tx, y: f.ty, vx: 1, vy: 0, near: 110 }))]
    .filter((s) => far(s, a) < s.near && (s.vx * (a.x - s.x) + s.vy * (a.y - s.y)) >= 0)[0];
  if (danger) {
    if (mind.of !== danger.x && mind.wait <= 0) { mind.will = r.next() < p.dodge; mind.wait = 0.5; }
    if (mind.will) { const n = Math.hypot(danger.vx, danger.vy) || 1, side = (a.x - danger.x) * -danger.vy + (a.y - danger.y) * danger.vx > 0 ? 1 : -1; let x = (-danger.vy / n) * side, y = (danger.vx / n) * side; if (Math.abs(a.x + x * 90) > 215) x = -x; if (a.y + y * 90 > 215 || a.y + y * 90 < -410) y = -y; return { x, y, use: a.ready <= 0 && !a.near && (danger.roll || far(danger, a) < 70) }; }
  }
  const foes = a.foes.filter((f) => f.act !== 'write' && f.act !== 'leap'), sealed = foes.find((f) => f.shield), free = foes.filter((f) => !f.shield).sort((x, y) => far(x, a) - far(y, a))[0];
  if (free && !(a.board && a.board.ask && a.room.kind === 'boss' && a.foes.some((f) => f.act === 'write'))) {
    const n = far(free, a), like = p.keep ? Math.max(48, w.reach * 0.8) + free.r : Math.max(40, w.reach * 0.45) + free.r;
    if (n > like) return go(free.x, free.y);
    if (p.keep && n < like * 0.7) return go(2 * a.x - free.x + (r.next() - 0.5) * 60, 2 * a.y - free.y + (r.next() - 0.5) * 60);
    return { x: 0, y: 0, use: false };
  }
  if (sealed) return a.near === sealed ? { x: 0, y: 0, use: true } : go(sealed.x, sealed.y);
  if (a.board) {
    if (mind.board !== a.board) { mind.board = a.board; mind.knows = r.next() < p.knows; }
    let t;
    const left = a.things.filter((q) => !q.lit && !q.gone);
    if (a.board.ask) t = left.find((q) => q.kind === 'stone' && (q.index === a.board.ask.right) === mind.knows) ?? left[0];
    else if (a.board.sort) { const lit = a.things.filter((q) => q.lit).length; t = left.find((q) => (q.index === lit) === mind.knows) ?? left[0]; }
    else if (a.room.kind === 'bridge') t = left.find((q) => (q.worth === a.board.want) === mind.knows);
    else {
      const have = a.things.filter((q) => q.lit).reduce((s, q) => s + q.worth, 0), need = a.board.want - have, sums = (l, n) => (n === 0 ? [] : l.length && n > 0 ? (sums(l.slice(1), n - l[0].worth) ? [l[0], ...sums(l.slice(1), n - l[0].worth)] : sums(l.slice(1), n)) : null);
      t = (mind.knows && sums(left, need)?.[0]) || left[Math.floor(r.next() * left.length)];
      if (!mind.knows) mind.board = null;
    }
    if (a.near === t) { mind.board = null; return { x: 0, y: 0, use: true }; }
    if (a.room.kind === 'bridge') { const edge = a.rows ? GAP.first + (a.rows - 1) * GAP.row + 18 : GAP.bottom - 8; return go(t.x, edge); }
    return go(t.x, t.y - 20);
  }
  return null;
}

function play(grade, mode, who, seed) {
  const r = dice(seed), p = PEOPLE[who], notes = newNotes(grade), tutor = new Tutor(notes, dice(seed + 1)), gear = newGear(mode), make = tutor.make.bind(tutor);
  tutor.make = (kind, stars) => { const q = make(kind, stars); out.asks.push(q); return q; };
  const out = { get score() { return Math.round(gear.score); }, won: false, falls: 0, floor: 0, time: 0, stuck: '', asks: [] };
  for (gear.floor = 0; gear.floor < 5; gear.floor++) {
    const { rooms } = buildFloor(gear.floor, floors[gear.floor], seed, gear.owned), done = new Set(), chestAt = rooms.find((q) => q.kind === 'chest').id, springAt = rooms.find((q) => q.kind === 'spring').id;
    out.floor = gear.floor;
    let at = 0, from = null;
    for (;;) {
      const a = new Arena(rooms[at], gear, tutor, from, done.has(at)), mind = { wait: 0 };
      let exit = null;
      // Where next: side rooms first, then on; after the last master up to the next floor.
      const target = () => (at === 3 && !done.has(chestAt) ? chestAt : at === 5 && !done.has(springAt) ? springAt : at === chestAt ? 3 : at === springAt ? 5 : at + 1);
      while (!exit) {
        mind.wait -= 1 / 30;
        let h = hands(a, p, r, mind);
        const chest = a.things.find((t) => t.kind === 'chest');
        if (!h && chest && !a.things.some((t) => t.lit) && a.things.some((t) => !t.gone)) { const t = a.things.filter((q) => !q.gone).at(-1), n = far(t, a); h = a.near === t ? { x: 0, y: 0, use: true } : { x: (t.x - a.x) / n, y: (t.y - a.y) / n, use: false }; }
        const spring = a.things.find((t) => t.kind === 'spring' && !t.lit);
        if (!h && spring) { const n = far(spring, a); h = a.near ? { x: 0, y: 0, use: true } : { x: (spring.x - a.x) / n, y: (spring.y - a.y) / n, use: false }; }
        if (!h && a.open) {
          done.add(at);
          if (at === 6) { exit = 'floor'; break; }
          const way = Object.entries(rooms[at].exits).find(([, id]) => id === target())[0], d = DOORS[way], side = way === 'left' || way === 'right';
          // First level with the door, then through it; round what stands in the middle.
          let gx = d.x, gy = d.y;
          if (side && Math.abs(a.y - d.y) > 28) gx = Math.sign(d.x) * 60, gy = d.y; if (!side && Math.abs(a.x) > 14 && Math.abs(a.y - d.y) > 120) gx = 0, gy = a.y + Math.sign(d.y - a.y) * 60;
          h = around(a, gx, gy);
        }
        a.step(1 / 30, h ?? { x: 0, y: 0, use: false });
        out.time += 1 / 30;
        for (const e of a.happened) {
          if (e.e === 'ask') { let q = e.ask; out.time += 6; while (q) { const ok = r.next() < p.knows; q = a.answer(ok ? q.right : (q.right + 1) % q.opts.length); if (q) out.time += 8; } }
          if (e.e === 'exit') exit = e.way;
          if (e.e === 'wrong') out.time += 6;
          if (e.e === 'down') exit = 'down';
        }
        if (a.time > 400) { out.stuck = `${rooms[at].kind} floor ${gear.floor} plan ${rooms[at].plan} foes ${a.foes.map((f) => f.kind + f.act)} at ${a.x | 0},${a.y | 0}`; return out; }
      }
      if (exit === 'floor') break;
      if (exit === 'down') { out.falls++; if (mode === 'brave' || out.falls > 25) return out; gear.hp = gear.full; at = 0; from = null; continue; }
      at = rooms[at].exits[exit]; from = BACK[exit];
    }
    gear.hp = Math.min(gear.full, gear.hp + 4);
  }
  out.won = true;
  return out;
}

if (years) {
  // Work in a question: steps of its explanation, and digits to handle in them. Bots do not think, so this stands for the time.
  const work = (q) => q.why.length * 2 + q.why.join('').replace(/[^0-9]/g, '').length * 0.25 + (q.fig ? 1 : 0);
  for (let g = 1; g <= 12; g++) {
    const all = [...Array(runs).keys()].map((i) => play(g, 'usual', 'good', 5000 + i * 41)), n = all.reduce((s, o) => s + o.asks.length, 0) / runs, kinds = {};
    let twice = 0, close = 0;
    for (const o of all) { const seen = new Set(); let last = ''; for (const q of o.asks) { const id = q.kind + JSON.stringify(q.lines) + JSON.stringify(q.fig ?? 0); if (seen.has(id)) twice++; seen.add(id); if (q.kind === last) close++; last = q.kind; (kinds[q.kind] ??= []).push(work(q)); } }
    const rows = Object.entries(kinds).map(([k, l]) => [k, l.length / runs, l.reduce((a, b) => a + b, 0) / l.length]).sort((a, b) => b[1] - a[1]);
    console.log(`year ${String(g).padStart(2)}: won ${all.filter((o) => o.won).length}/${runs}, ${n.toFixed(1)} questions, same one again ${(twice / runs).toFixed(1)}, same kind in a row ${(close / runs).toFixed(1)}`);
    console.log('   times (work): ' + rows.map(([k, c, w]) => `${k} ${c.toFixed(1)} (${w.toFixed(0)})`).join(', '));
  }
  process.exit(0);
}

let bad = 0;
for (const mode of Object.keys(MODES)) for (const who of Object.keys(PEOPLE)) {
  const all = [];
  for (let i = 0; i < runs; i++) all.push(play(1 + (i % 12), mode, who, 1000 + i * 37));
  const won = all.filter((o) => o.won).length, mean = (f) => (all.reduce((s, o) => s + f(o), 0) / all.length).toFixed(1);
  const ended = [0, 1, 2, 3, 4].map((f) => all.filter((o) => !o.won && o.floor === f).length).join(' ');
  console.log(`${mode.padEnd(6)} ${who.padEnd(5)} won ${won}/${runs}, falls ${mean((o) => o.falls)}, minutes ${mean((o) => o.time / 60)}, points ${Math.max(...all.map((o) => o.score))} at most, ended on floor ${ended}`);
  for (const o of all) if (o.stuck) { bad++; if (bad < 8) console.log('  stuck: ' + o.stuck); }
}
process.exit(bad ? 1 : 0);
