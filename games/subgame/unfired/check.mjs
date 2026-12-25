// Three kinds of players take a clay knight through the twelve floors: node games/subgame/unfired/check.mjs [runs] [kind]
// They walk to water to change a hand, dry on a warm floor before they strike, roll away from what they notice, buy and
// fire things between the floors. It also shows what one loses who never cares for the water, walks the knights of the
// shelf, and looks whether every room can be finished at all.
import { ARMS, Clay, COST, FIRES, FLOORS, PARTS, W, RULE } from './clay.ts';
export const rng = (s) => () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
export const KINDS = { good: { think: 0.13, flee: 0.8, wrong: 0.08, dry: 24 }, usual: { think: 0.27, flee: 0.6, wrong: 0.25, dry: 32 }, clumsy: { think: 0.45, flee: 0.42, wrong: 0.45, dry: 40 } };
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
/** What each foe is afraid of. */
const LIKE = { frog: ['mallet', 'hook'], flame: ['mallet', 'plate'], rat: ['hook', 'plate'], bellows: ['mallet', 'hook'], moss: ['mallet', 'hook'], soldier: ['mallet'], bee: ['hook'], mill: ['plate', 'mallet'], vat: ['mallet'], wheel: ['mallet'], kiln: ['mallet', 'hook'] };
export function bot(kind, r, o = {}) {
  let wait = 0, to = null, seen = {}, turn = 1, job = 'fight', t = 0, swap = -1, tap = 0, room = -1, clock = 0;
  return (s, dt) => {
    const m = s.me, out = { x: 0, y: 0, right: false, left: false, roll: false }; t += dt; tap -= dt; if (room !== s.room) { room = s.room; job = 'fight'; swap = -1; wait = 0; clock = 0; } clock += dt; const foes = s.foes.filter((f) => f.state !== 'come' || f.big), near = [...foes].sort((a, b) => far(a, m) - far(b, m))[0];
    const goTo = (p) => { const dx = p.x - m.x, dy = p.y - m.y, d = Math.hypot(dx, dy); if (d > 0.15) { out.x = dx / d; out.y = dy / d; } return d; }, pool = () => [...s.pools].filter((p) => p.full > 0.3).sort((a, b) => far(a, m) - far(b, m))[0], hot = () => s.hots.filter((h) => h.on).sort((a, b) => far(a, m) - far(b, m))[0];
    const hands = [0, 1].filter((i) => !(i === 0 && s.body.goal === 'left')), has = (sh) => hands.some((i) => m.shape[i] === sh && m.away[i] <= 0), free = hands.filter((i) => !s.firm(i));
    if (s.clear) { goTo({ x: W, y: 5 }); return out; }
    // A room without foes: water, bars, warm floor, press or pot, as they come.
    if (s.rooms[s.room].gear) {
      const p = s.presses.filter((q) => !q.down).sort((a, b) => a.x - b.x)[0] ?? s.pots[0], bar = s.fences.filter((f) => f.up && f.len > 9 && f.x > m.x && f.x < p.x).sort((a, b) => a.x - b.x)[0];
      if (bar) { if (m.wet < 90 && job !== 'pass') job = 'pool'; else job = 'pass'; if (job === 'pass' && m.wet < 72) job = 'pool'; if (job === 'pool' && pool()) goTo(pool()); else goTo({ x: bar.x + 2, y: s.fans.length ? 9.3 : m.y }); if (job === 'pass' && s.fans.length && m.y < 8.9 && m.x < 6) { out.x = 0.2; out.y = s.fans[0].y > 5 ? -1 : 1; if (s.fans[0].y > 5) { if (m.y < 1.2) { out.x = 1; out.y = 0; } } } }
      else { job = 'dry'; const wet = s.presses.length ? 14 : 34; if (m.wet > wet && !(m.wet < 30 && far(p, m) < 4)) { const h = hot(); if (h) goTo(h); } else { let d = far(p, m), a = { x: p.x, y: p.y }; if (s.presses.length) for (const q of s.pools) if (far(q, m) < q.r + 0.9 && far(q, p) < d + 1 && far(q, p) > 1) { a = { x: m.x - (q.y - m.y) * turn + (p.x - m.x) * 0.3, y: m.y + (q.x - m.x) * turn + (p.y - m.y) * 0.3 }; if (r() < 0.01) turn = -turn; } if (s.presses.length || d > 1.5) goTo(a); if (!s.presses.length && d < 2) { out[s.body.goal === 'left' ? 'left' : 'right'] = tap <= 0; if (tap <= -0.05) tap = 0.4; } if (d < 0.3) out.x = out.y = 0; } }
      return out;
    }
    if ((wait -= dt) <= 0) {
      wait = kind.think * (0.7 + r() * 0.6); if (r() < 0.06) turn = -turn;
      if (near) {
        const sum = {}; for (const f of foes) { const l = LIKE[f.kind]; sum[l[0]] = (sum[l[0]] ?? 0) + (f.big ? 4 : l.length === 1 ? 3 : 1); } const need = Object.entries(sum).sort((a, b) => b[1] - a[1]).map((x) => x[0]), miss = need.slice(0, 2).find((x) => !has(x)), must = foes.every((f) => !LIKE[f.kind].some((x) => has(x)));
        if (swap < 0 && miss && free.length && !o.stay && (must || r() > kind.wrong + 0.35)) { const i = free.find((q) => !need.slice(0, 2).includes(m.shape[q])) ?? (must ? free[0] : -1); if (i >= 0 && pool()) { swap = i; to = miss; } }
        if (swap >= 0 && (m.shape[swap] === to || !pool())) swap = -1;
        const calm = far(near, m) > 2.2 && !foes.some((f) => f.state === 'act' && far(f, m) < 4);
        if (swap >= 0) job = 'change'; else if (o.goal === 'wet') job = m.wet < 76 ? 'pool' : m.wet > 92 ? 'fight' : job === 'pool' ? 'pool' : 'fight'; else if (o.stay) job = m.wet < 45 && pool() ? (m.wet < 40 ? 'pool' : job) : 'fight'; else if (o.goal === 'whole') job = m.wet < 40 && pool() ? 'pool' : m.wet > 58 ? 'fight' : job === 'pool' ? 'pool' : 'fight'; else if (m.hp < m.max * 0.3 && s.pools.length && m.wet < 90 && kind.think < 0.4 && !s.has('heart') && job !== 'fight') job = 'pool'; else if (hot() && m.wet > (s.firm(0) && s.firm(1) ? 60 : kind.dry + 8) && calm && r() > kind.wrong) job = 'dry'; else if (job === 'dry' && m.wet > kind.dry - 8 && hot() && calm) job = 'dry'; else job = 'fight';
      }
    }
    const strike = (f) => { const best = LIKE[f.kind].find((x) => has(x)), order = hands.filter((i) => m.away[i] <= 0).sort((a, b) => (m.shape[a] === best ? 0 : 1) - (m.shape[b] === best ? 0 : 1)); for (const i of order) { const reach = m.shape[i] === 'hook' ? 3.3 : m.shape[i] === 'plate' ? 1.5 : 1.6; if (m.shape[i] !== best && best && far(f, m) - f.r > 1.4) continue; if (far(f, m) - f.r < reach && m.cool[i] <= 0 && m.lock <= 0 && tap <= 0) { out[i ? 'left' : 'right'] = true; tap = 0.1; break; } } return best; };
    if (job === 'change') { const p = pool(); if (p && m.wet < 72) goTo(p); if (m.wet >= 61) { out[swap ? 'left' : 'right'] = true; } }
    else if (job === 'pool' && pool()) { goTo(pool()); if (near) strike(near); }
    else if (job === 'dry' && hot()) { goTo(hot()); if (near) strike(near); }
    else if (near) { const best = strike(near), d = far(near, m) - near.r, want = best === 'hook' ? 2.4 : 1.1, a = near.kind === 'bellows' ? { x: near.x - near.lx * 1.4, y: near.y - near.ly * 1.4 } : near; if (d > want) goTo(a); else if (d < want - 0.7) { goTo(near); out.x *= -1; out.y *= -1; } else { const dx = near.x - m.x, dy = near.y - m.y, q = Math.hypot(dx, dy) || 1; out.x = (-dy / q) * turn * 0.5; out.y = (dx / q) * turn * 0.5; }
      if (s.body.goal !== 'left' || !s.firm(1)) for (const i of hands) if (s.firm(i) && s.n >= RULE.toss && m.shape[i] !== 'plate' && d > 2.4 && d < 5) { m.cool[i] <= 0 && (out[i ? 'left' : 'right'] = true); } }
    else goTo({ x: 11, y: 5 });
    for (const f of s.fences) if (f.up && f.x < m.x + 1.2 && f.x > m.x && out.x > 0 && Math.abs(m.y - f.y) < f.len / 2 + 0.4 && (near || !s.clear)) out.x = 0;
    if (job === 'fight' && clock > 60 && near) goTo(near);
    // Away from what is coming, if it is noticed.
    const due = (f) => (f.state === 'wind' ? f.t < 0.1 : f.state === 'act'), reach = { frog: 0, bellows: 3, rat: 2.6, flame: 2.4, moss: 2, soldier: 2.4, bee: 2.4, mill: 3, vat: 4, wheel: 4.4, kiln: 5.8 }; for (const f of foes) { if (!due(f)) { if (f.state !== 'act') delete seen[f.id]; continue; } if (!reach[f.kind] || far(f, m) > reach[f.kind] || f.act === 'rain' || f.act === 'ember') continue; seen[f.id] ??= r() < kind.flee ? 1 : 2; if (seen[f.id] === 1) { const dx = m.x - f.x, dy = m.y - f.y, d = Math.hypot(dx, dy) || 1; if (m.wait <= 0) { out.x = (-dy / d) * turn + (dx / d) * 0.6; out.y = (dx / d) * turn + (dy / d) * 0.6; out.roll = true; } else { out.x = dx / d; out.y = dy / d; } } }
    for (const q of s.shots) if (Math.hypot(q.tx - m.x, q.ty - m.y) < q.r + 0.4 && q.t > 0.3) { q.see ??= r() < kind.flee ? 1 : 2; if (q.see === 1 && !(q.kind === 'spit' && m.wet < 40 && swap >= 0)) { const dx = m.x - q.tx + 0.05, dy = m.y - q.ty, d = Math.hypot(dx, dy); out.x = dx / d; out.y = dy / d; if (q.T - q.t < 0.2 && m.wait <= 0) out.roll = true; } }
    const l = Math.hypot(out.x, out.y); if (l > 1) { out.x /= l; out.y /= l; } return out;
  };
}
export const body = (o = {}) => ({ fired: [], right: 'mallet', left: 'plate', glaze: '', goal: '', ...o });
/** What goes into the kiln next: half for force, half for life, as one likes it. */
export function fire(b, n, r) { if (b.goal === 'legs' && n < 3) return n === 0 ? 'rleg' : 'lleg'; const rest = PARTS.filter((p) => !b.fired.includes(p)), arms = ['rarm', 'larm', 'rfist'].filter((p) => rest.includes(p) && !(b.goal === 'left' && p === 'rfist') && !(b.goal === 'fists' && p === 'rfist')), others = rest.filter((p) => !ARMS.includes(p)); return b.fired.length % 2 === 0 && arms.length ? arms[0] : others[Math.floor(r() * others.length)]; }
export function run(n, b, gear, play, r, o = {}) { const s = new Clay(n, b, gear, r, o.mode ?? 'floor', o.depth ?? 0); let t = 0; const max = o.max ?? 900; while (!s.over && t < max) { s.step(1 / 30, play(s, 1 / 30)); t += 1 / 30; o.watch?.(s); } return { won: s.over === 'won', t, clay: s.clay, hp: s.me.hp / s.me.top, s }; }
export function shop(purse, gear, n, r) { for (;;) { const can = Object.keys(COST).filter((k) => (k !== 'glaze' || n >= RULE.glaze) && COST[k][gear[k]] <= purse); if (!can.length) return purse; can.sort((a, b) => COST[a][gear[a]] - COST[b][gear[b]] || r() - 0.5); purse -= COST[can[0]][gear[can[0]]]; gear[can[0]]++; } }
export function walkAll(kind, r, o = {}, gear = { knead: 0, add: 0, glaze: 0 }, note) {
  const b = body({ goal: o.goal ?? '' }); let purse = 0, all = 0; for (let n = 0; n < 12; n++) for (let k = 0; ; k++) { if (n >= RULE.colour) b.glaze = n === 11 ? 'green' : 'white'; const q = run(n, b, gear, bot(kind, r, o), r, { watch: o.watch }); b.right = b.fired.includes('rfist') ? b.right : q.s.me.shape[0]; b.left = b.fired.includes('lfist') ? b.left : q.s.me.shape[1]; all += q.t + 20; note?.(n, q); purse += Math.round(q.clay * (q.won ? 1 : 0.6)); purse = shop(purse, gear, n, r); if (q.won && !q.s.broken) { if (FIRES.includes(n)) { const p = fire(b, n, r); b.fired.push(p); if (p === 'rfist') b.right = 'mallet'; } break; } if (k > 24) return { all, stuck: n }; }
  return { all, stuck: -1, gear, b };
}
if (process.argv[1]?.endsWith('check.mjs')) {
  const N = Number(process.argv[2] ?? 20), only = process.argv[3]; let bad = 0; const f1 = (l, k = 1) => l.map((x) => (x / N).toFixed(k)).join(' '), Z = () => FLOORS.map(() => 0);
  for (const [name, kind] of Object.entries(KINDS)) {
    if (only && only !== name) continue; const tries = Z(), time = Z(), hp = Z(), clay = Z(), states = { wet: 0, firm: 0, dry: 0 }, lost = Array.from({ length: 12 }, () => [0, 0, 0, 0]); let all = 0, stuck = 0, chips = 0, shapes = 0, last;
    for (let i = 0; i < N; i++) { const r = rng(i * 7919 + 13); const q = walkAll(kind, r, { watch: (s) => { states[s.state]++; for (const e of s.news) if (e.k === 'shape') shapes++; } }, undefined, (n, q) => { tries[n]++; if (q.won) { time[n] += q.t; hp[n] += q.hp; clay[n] += q.clay; chips += q.s.chips; } else lost[n][q.s.room]++; }); all += q.all; last = q.gear; if (q.stuck >= 0) { stuck++; console.log('   stuck on', q.stuck + 1); } }
    const sum = states.wet + states.firm + states.dry; console.log(`${name}: ${(all / N / 60).toFixed(1)} min, gave up ${stuck}, last gear ${JSON.stringify(last)}`); console.log('  tries', f1(tries)); console.log('  sec  ', f1(time, 0)); console.log('  life ', f1(hp, 2)); console.log('  clay ', f1(clay, 0)); console.log('  lost in room', lost.map((l) => l.join('')).join(' ')); console.log(`  wet ${Math.round((states.wet / sum) * 100)}%, firm ${Math.round((states.firm / sum) * 100)}%, dry ${Math.round((states.dry / sum) * 100)}%, chips a run ${(chips / N).toFixed(0)}, new hands ${(shapes / N).toFixed(0)}`); if (stuck) bad++;
  }
  if (!only) {
    const M = Math.max(4, Math.ceil(N / 2)), line = (t, o, gear) => { let a = 0, st = 0; for (let i = 0; i < M; i++) { const q = walkAll(KINDS.usual, rng(i * 31 + 7), o, gear ? { ...gear } : undefined); a += q.all; if (q.stuck >= 0) st++; } console.log(`${t}: ${(a / M / 60).toFixed(1)} min, stuck ${st} of ${M}`); return st; };
    line('always firm, usual hand', { stay: true }); for (const g of ['wet', 'left', 'legs', 'bare', 'whole', 'fists']) if (line('  knight "' + g + '"', { goal: g }, { knead: 7, add: 7, glaze: 4 })) bad++;
    let deep = 0; for (let i = 0; i < M; i++) { const r = rng(i + 400), b = body({ fired: ['rarm', 'larm', 'chest', 'back', 'belly'] }); let d = 0; while (d < 60 && run(20, b, { knead: 7, add: 7, glaze: 4 }, bot(KINDS.usual, r), r, { mode: 'deep', depth: d }).won) d++; deep += d; } console.log(`bottomless kiln, usual hand: ${(deep / M).toFixed(1)} floors`);
    for (let n = 0; n < 12; n++) { const o = run(n, body(), { knead: 8, add: 8, glaze: 5 }, () => ({ x: 0, y: 0, right: false, left: false, roll: false }), rng(n), { max: 120 }); if (o.won) { bad++; console.log('FAULT doing nothing wins', n + 1); } }
  }
  console.log(bad ? `${bad} FAULTS` : 'all right');
}
