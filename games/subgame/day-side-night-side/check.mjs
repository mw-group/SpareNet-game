// Lets stand-ins live on the planet: node check.mjs [good|usual|clumsy] [seed]
import { RIDDLES, WORKS, PRICE, beg, gap, isNight, lacks, near, riddle, since, until, behind, gift, lap, len, mind, newWorld, onward, step, think, turnOf } from './planet.ts';
export const KINDS = { good: { lag: 0.15, skip: 0.02, slow: 0.96 }, usual: { lag: 0.7, skip: 0.1, slow: 0.86 }, clumsy: { lag: 1.5, skip: 0.22, slow: 0.72 } };
export const rng = (s) => () => { s = (s + 0x6d2b79f5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
/** Buys as people do: the cheapest that can be paid. */
export function shop(w) { for (let k = 0; k < 9; k++) { const t = ['box', 'cart', 'clock'].filter((q) => PRICE[q][w.tools[q]] !== undefined).sort((a, b) => PRICE[a][w.tools[a]] - PRICE[b][w.tools[b]])[0]; if (!t || PRICE[t][w.tools[t]] > w.coins) return; w.coins -= PRICE[t][w.tools[t]]; w.tools[t]++; } }
/** Marks with chalk the places where the other one has something to do. */
export function chalk(w, p) { if (w.work < 3 || w.signs.some((s) => s.by === p.side && Math.abs(s.s - p.s) < 16)) return; const q = w.slots.find((s, i) => Math.abs(s.s - p.s) < 6 && s.k < WORKS[w.work].steps.length); if (q && w.signs.length < 6) w.signs.push({ s: q.s, what: ['here'], by: p.side, read: -1 }); }
/** Solves a riddle the plain way: what must go into the dark is laid in front of the dusk line, sand for the lens stays in the hand, a sign says what is wished for. */
export function solve(n, tell = false) {
  const w = riddle(n), p = w.people[0], q = RIDDLES[n], b = mind(0.3, null), r = rng(n + 1), RAW = { ice: 'water', block: 'sand', brick: 'sand', flower: 'seed', tall: 'spore' }; let t = 0, wait = 0;
  q.his.forEach((k, i) => w.signs.push({ s: k === 'dew' && q.goal.flower ? 14 : 22 + i * 7, what: [k, String(q.goal[k] ?? (k === 'dew' ? q.goal.flower : 0) ?? 1).replace('0', '1')], by: 0, read: -1 }));
  const dark = Object.entries(q.goal).flatMap(([k, m]) => (RAW[k] ? Array(m).fill(RAW[k]) : [])), laid = new Set();
  while (t < 260) {
    if (!Object.keys(lacks(w, n)).length) return t; const h = { x: 0, y: 0, take: false, work: false, down: false }; wait -= 1 / 15; const at = near(w, p), day = w.things.filter((o) => !isNight(w, o.s)), u = until(w, p.s), go = (s, y, e = 0.5) => { const x = behind(w, p.s) - behind(w, s); if (Math.abs(x) > e) h.x = Math.sign(x); else if (Math.abs(y - p.y) > 0.1) h.y = Math.sign(y - p.y); else return true; return false; }, press = () => { if (wait <= 0) { h.take = true; wait = 0.45; } };
    const count = (k) => p.hands.filter((o) => o === k).length, lens = day.find((o) => o.kind === 'lens'), glassy = (q.goal.glass ?? 0) - w.things.filter((o) => o.kind === 'glass').length - (lens ? day.filter((o) => o.kind === 'sand' && Math.abs(gap(w, o.s, lens.s)) < 4).length : 0), used = (o) => lens && Math.abs(gap(w, o.s, lens.s)) < 4;
    const line = (k) => (k === 'seed' ? 13 : 9), wantDark = (k) => { const m = dark.filter((o) => o === k).length; return m - w.things.filter((o) => laid.has(o.id)).filter((o) => o.kind === k || ['ice', 'block', 'brick', 'sprout', 'bud', 'flower', 'cap', 'tall'].includes(o.kind) && RAW[o.kind === 'cap' ? 'tall' : o.kind === 'sprout' || o.kind === 'bud' ? 'flower' : o.kind] === k).length; };
    for (const o of w.things) if (!laid.has(o.id) && !isNight(w, o.s) && dark.includes(o.kind) && wantDark(o.kind) > 0 && until(w, o.s) < line(o.kind) + 2 && until(w, o.s) > (o.kind === 'seed' ? 8.5 : 0) && !(o.kind === 'sand' && glassy > 0 && !count('sand') && !day.some((x) => x !== o && x.kind === 'sand'))) laid.add(o.id);
    const hurry = day.filter((o) => !laid.has(o.id) && !used(o) && (o.kind === 'sand' && glassy > count('sand') || dark.includes(o.kind) && wantDark(o.kind) > count(o.kind) - (o.kind === 'sand' ? Math.max(0, glassy) : 0) || o.kind === 'lens' && glassy > 0 && until(w, o.s) < 14)).sort((a, c) => until(w, a.s) - until(w, c.s))[0], drop = p.hands.at(-1);
    if (glassy > 0 && lens && until(w, lens.s) > 9 && drop !== 'sand' && count('sand')) { if (at.thing) h.x = 1; else press(); }
    else if (glassy > 0 && lens && until(w, lens.s) > 9 && drop === 'sand') { if (go(lens.s + 2.9, 0.5, 0.25)) press(); }
    else if (hurry && p.hands.length < 3) { if (go(hurry.s, hurry.y)) press(); }
    else if (drop && (drop === 'lens' ? u > 20 : dark.includes(drop) && wantDark(drop) > 0 && !(drop === 'sand' && glassy >= count('sand')) && u < line(drop) + 1.5 && u > line(drop) - 3) && !at.thing) { const id = w.ids; press(); if (h.take && drop !== 'lens') laid.add(id); }
    else if (drop && dark.includes(drop) && wantDark(drop) > 0 && !(drop === 'sand' && glassy >= count('sand'))) h.x = at.thing && u < 13 ? 1 : Math.sign(u < line(drop) ? 1 : -1);
    else { const fresh = day.filter((o) => ['ice', 'block', 'tall', 'dew'].includes(o.kind) && o.kind in q.goal && count(o.kind) < q.goal[o.kind] && !(o.kind === 'block' && q.goal.brick && day.filter((x) => x.kind === 'block' || x.kind === 'brick').length <= q.goal.brick) && since(w, o.s) < 33).sort((a, c) => since(w, c.s) - since(w, a.s))[0]; if (fresh && p.hands.length < 3) { if (go(fresh.s, fresh.y)) press(); } else { const f = since(w, p.s); h.x = f > 9 ? 1 : f < 5 ? -0.6 : 0; } }
    if (tell && Math.floor(t) !== Math.floor(t - 1 / 15) && Math.floor(t) % 6 === 0) console.log(t.toFixed(0), p.hands.join(), w.things.map((o) => o.kind + (isNight(w, o.s) ? '*' : '') + until(w, o.s).toFixed(0)).join(' '), '|', w.people[1].hands.join(), 'u', u.toFixed(0), 'his', behind(w, w.people[1].s).toFixed(0), JSON.stringify(b).slice(0, 90), JSON.stringify(near(w, w.people[1])).slice(0, 200));
    step(w, 1 / 15, [h, think(w, w.people[1], b, 1 / 15)], r); t += 1 / 15;
  }
  return -1;
}
if (process.argv[1]?.endsWith('check.mjs')) {
  if (process.argv[2] === 'tell') { solve(+process.argv[3] - 1, true); process.exit(); }
  if (process.argv[2] === 'riddles') { const t = RIDDLES.map((_, i) => solve(i)); console.log(t.map((x, i) => `${i + 1}:${x < 0 ? 'NO' : x.toFixed(0)}/${RIDDLES[i].s}`).join(' ')); process.exit(); }
  const kinds = process.argv[2] ? [process.argv[2]] : Object.keys(KINDS), seeds = process.argv[3] ? [+process.argv[3]] : [1, 2, 3]; let bad = 0;
  for (const name of kinds) for (const seed of seeds) {
    const K = KINDS[name], r = rng(seed), w = newWorld(), a = mind(K.lag, K.skip), b = mind(0.7, null), rows = []; let t = 0, t0 = 0, n0 = 0, idleT = 0, lost = 0; const DT = 1 / 15;
    while (w.work < 14 && t < 6 * 3600) { const h = think(w, w.people[0], a, DT); h.x *= K.slow; if (h.x && !w.people[0].hands.length) idleT += DT; chalk(w, w.people[0]); beg(w, w.people[0]); beg(w, w.people[1]); const g = think(w, w.people[1], b, DT); g.x *= 0.8; const news = step(w, DT, [h, g], r); gift(w, b); t += DT; for (const e of news) { if (e.k === 'turn') shop(w); if (e.k === 'work') { rows.push(`${WORKS[w.work].id} ${((t - t0) / lap(w)).toFixed(1)}t ${w.lost - lost}x`); lost = w.lost; t0 = t; onward(w); } } if (t - t0 > 14 * lap(w)) { rows.push('STUCK ' + WORKS[w.work].id + ' ' + JSON.stringify(w.slots.map((s) => s.k))); bad++; break; } }
    console.log(name, seed, (t / 60).toFixed(0) + ' min', 'turns', turnOf(w), 'tools', Object.values(w.tools).join('/'), 'coins', w.coins, 'notes', w.notes, 'empty', (idleT / t).toFixed(2), '\n   ', rows.join(', '));
  }
  console.log(bad ? 'NOT all right' : 'all right');
}
