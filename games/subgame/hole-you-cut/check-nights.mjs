// Plays the fourteen nights with three kinds of players: node --experimental-transform-types check-nights.mjs [runs]
import { DOORS, FISH, GUESTS, LAYERS, MIMIC, NIGHTS, Night, SHOP, fillBy, sawSpeed, ticketsFor } from './rules.ts';
const RUNS = +(process.argv[2] ?? 100);
/** react: seconds until a sign is understood; blind: signs taken for another one; early: pulls at a nibble; fooled: takes the even float for a fish; slack: seconds lost between two things. */
export const KINDS = { good: { react: 0.8, blind: 0.02, early: 0.03, fooled: 0.05, slack: 0.3 }, usual: { react: 1.8, blind: 0.1, early: 0.12, fooled: 0.25, slack: 0.7 }, new: { react: 2.8, blind: 0.22, early: 0.25, fooled: 0.5, slack: 1.3 } };
const layersOf = (no) => LAYERS.filter((l) => l.from <= no + 1).length;
const rate = (l, w, gear, k) => { const L = LAYERS[l], sum = L.mix.reduce((a, b) => a + b, 0), hold = gear[2] ? 0.75 : 0; let v = 0; L.mix.forEach((m, f) => { v += (m / sum) * FISH[f].worth * (FISH[f].width < w - 1 ? 1 : FISH[f].width < w + hold * sawSpeed(gear) * ([0, 4, 7][gear[2]]) ? 0.8 : 0); }); return v / (2 * L.time + L.wait * (1 - 0.13 * gear[4]) + k.slack + 0.6); };
export function play(def, gear, layers, k, rnd, style = 'plan', limit = 9999) {
  const n = new Night(def, gear, layers, rnd, style === 'endless'), left = [...def.guests]; let idle = 0, seen = null, told = 0, goal = 0, guess = 0, plan = null; const dt = 0.05, noSaw = def.saw === false;
  while (!n.ended && n.t < limit) {
    n.step(dt); for (const e of n.events) { if (e.kind === 'sign') { told = n.t + k.react; seen = e.value; guess = rnd() < k.blind ? 1 + Math.floor(rnd() * 3) : e.value; } if (e.kind === 'left' || e.kind === 'mimicgone') { const i = left.indexOf(e.value ?? MIMIC); if (i >= 0) left.splice(i, 1); seen = null; plan = null; } if (e.kind === 'in') { const i = left.indexOf(e.value); if (i >= 0) left.splice(i, 1); plan = null; } if (e.kind === 'nibble') n.act = rnd() < k.early ? 'early' : 'ok'; if (e.kind === 'mimic') n.act = rnd() < k.fooled ? 'pull' : 'see'; if (['catch', 'bump', 'empty', 'fill', 'full', 'store'].includes(e.kind)) idle = n.t + k.slack; } n.events = [];
    if (n.t < idle) { n.sawing = false; continue; }
    if (style === 'narrow') goal = 13; else if (style === 'wide') goal = 38;
    else if (!plan) { // the widest hole that can still be filled in time for the narrowest one who is still to come
      const names = style === 'endless' ? [3, 2, 1, ...(n.t > 90 ? [0] : [])] : left.filter((g) => g !== MIMIC), min = Math.min(99, ...names.map((g) => GUESTS[g].width)), room = min - 0.6 + fillBy(gear) * 3 * (k === KINDS.new ? 0.7 : 1); let best = [0, 0, 12]; for (let w = 8; w <= Math.min(38.5, room); w += 1) for (let l = 0; l < layers; l++) { const cut = Math.max(0, w - n.w) / sawSpeed(gear), v = rate(l, noSaw ? Math.min(w, n.w) : w, gear, k) * Math.max(10, 60 - cut); if (v > best[0] + 1e-6) best = [v, l, w]; } plan = { l: best[1], w: best[2] }; goal = plan.w;
    }
    const lay = plan ? plan.l : [0, 1, 2, 3].slice(0, layers).sort((a, b) => rate(b, goal, gear, k) - rate(a, goal, gear, k))[0], ln = n.line;
    const danger = seen !== null && n.t >= told && n.guest?.phase === 'sign';
    if (ln?.phase === 'nibble') { if (n.act === 'early') { n.act = ''; n.pull(); } continue; }
    if (ln?.phase === 'mimic') { if (ln.beat > 1.2 + k.react * 0.6) { if (n.act === 'pull') n.pull(); } if (!danger) continue; }
    if (ln?.phase === 'under') { n.sawing = false; if (FISH[ln.fish].width >= n.w - 0.1 && gear[2] && !noSaw && !danger) { n.sawing = true; if (ln.t < 0.25) n.pull(); continue; } if (ln.beat > 0) n.pull(); continue; }
    n.sawing = false; if (ln && (ln.phase === 'up' || ln.phase === 'down')) continue;
    if (danger) { if (n.w >= GUESTS[guess].width - 0.4) { if (!n.fill()) n.shovel(); continue; } if (n.pile.length && !n.busy) { n.store(); } continue; }
    if (n.busy) continue; if (n.guest && ['in', 'look'].includes(n.guest.phase)) { if (n.snow < 3) n.shovel(); continue; }
    if (noSaw && plan && n.w > plan.w + 5 && false) { n.fill(); continue; }
    if (!ln) { if (n.pile.length && (n.pile.reduce((s, f) => s + FISH[f].worth, 0) >= 24 || (left.length && n.pile.length > 2)) && left.length) { n.store(); continue; } if (!noSaw && n.w < goal - 1.5) { n.want = true; } if (n.w >= goal) n.want = false; if (n.want && !noSaw) { n.sawing = true; continue; } if (n.snow < 3 && (left.length || style === 'endless')) { n.shovel(); continue; } n.cast(lay); }
  }
  return n;
}
let seed = 7; const rnd = () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const WANT = { mixed: [1, 2, 0, 4, 1, 0, 2, 4, 3], hold: [2, 1, 2, 4, 0, 1, 4, 0, 3], saw: [0, 0, 1, 4, 2, 1, 4, 2, 3] };
export function road(k, style = 'plan', want = 'mixed') { const gear = [0, 0, 0, 0, 0], tries = []; let tick = 0, sum = 0, time = 0; const first = []; for (let no = 0; no < 14; no++) { let c = 0; for (;;) { for (const i of WANT[want]) { const p = SHOP[i].price[gear[i]]; if (p === undefined) continue; if (tick >= p) { tick -= p; gear[i]++; } else break; } const n = play(NIGHTS[no], gear, layersOf(no), k, rnd, style); c++; time += n.t + 25; const ok = n.ended === 'dawn' && n.caught >= NIGHTS[no].need; if (c === 1) first[no] = n.ended === 'over' ? 0 : n.caught; const got = ticketsFor(NIGHTS[no], n.caught, ok); tick += got; sum += got; if (ok || c > 60) break; } tries.push(c); } return { tries, sum, time, first }; }
if (process.argv[1].endsWith('check-nights.mjs')) {
  const med = (a) => [...a].sort((x, y) => x - y)[a.length >> 1];
  for (const [name, k] of Object.entries(KINDS)) { const r = Array.from({ length: RUNS }, () => road(k)), t = r.map((x) => x.tries.reduce((a, b) => a + b, 0)); console.log(name.padEnd(6), 'nights', med(t), 'max', Math.max(...t), 'min', Math.round(med(r.map((x) => x.time)) / 60), 'tickets', med(r.map((x) => x.sum)), '\n  tries ', NIGHTS.map((_, i) => (r.reduce((a, x) => a + x.tries[i], 0) / RUNS).toFixed(1)).join(' '), '\n  first ', NIGHTS.map((n, i) => med(r.map((x) => x.first[i])) + '/' + n.need).join(' ')); }
  for (const s of ['narrow', 'wide']) { const t = Array.from({ length: 20 }, () => road(KINDS.usual, s).tries.reduce((a, b) => a + b, 0)); console.log('usual, always', s, med(t)); }
  for (const w of ['hold', 'saw']) console.log('usual, buys', w, 'first', med(Array.from({ length: RUNS }, () => road(KINDS.usual, 'plan', w).tries.reduce((a, b) => a + b, 0))));
  for (const [name, k] of Object.entries(KINDS)) console.log('next door', name, DOORS.map((d) => { let ok = 0; const got = []; for (let i = 0; i < RUNS; i++) { const n = play(d, [2, 1, 1, 1, 1], 4, k, rnd); got.push(n.caught); if (n.ended === 'dawn' && n.caught >= d.need) ok++; } return `${med(got)}/${d.need} ${Math.round((100 * ok) / RUNS)}%`; }).join('  '));
  for (const [name, k] of Object.entries(KINDS)) { const a = [], b = []; for (let i = 0; i < RUNS; i++) { const n = play({ len: 300, ice: 0.08, guests: [], need: 0 }, [2, 2, 2, 1, 1], 4, k, rnd, 'endless', 1800); a.push(n.total); b.push(n.t); } console.log('long night', name, 'shares', med(a), 'minutes', (med(b) / 60).toFixed(1)); }
}
