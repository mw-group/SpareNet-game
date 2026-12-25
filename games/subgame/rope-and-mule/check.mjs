// Three kinds of players walk the sixteen valleys with a mule that the game leads: node games/subgame/rope-and-mule/check.mjs [runs] [kind]
// They hold the mule still, bring a beast between themselves and it, run circles, throw what is wound, dodge what they
// notice, do every place that needs a rope, and buy things between the valleys. It also tries the side roads, the knots,
// the walk as a mule, and looks whether the rope ever jumps.
import { COST, H, KIND, Rope, TAU, VALLEYS, W, far, need, still } from './rope.ts';
export const rng = (s) => () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
export const KINDS = { good: { think: 0.12, flee: 0.8, idle: 0.04, aim: 0.15 }, usual: { think: 0.26, flee: 0.6, idle: 0.14, aim: 0.5 }, clumsy: { think: 0.45, flee: 0.42, idle: 0.28, aim: 1 } };

export function bot(kind, r) {
  let clock = 0, dull = 0, wait = 0, lazy = 0, tap = 0, room = -1, seen = {}, turn = 1, target = null, phase = 0, called = 0;
  return (s, dt) => {
    for (const e of s.news) if (e.k === 'hit' || e.k === 'yield') dull = 0; const out = still(), me = s.way.asMule ? s.mule : s.child, mate = s.way.asMule ? s.child : s.mule, L = s.L; tap -= dt; clock += dt; called -= dt; if (room !== s.field) { room = s.field; clock = 0; phase = 0; target = null; lazy = 0; dull = 0; } dull += dt; if (s.way.asMule && dull > 9 && !s.now.gear) { const o2 = still(); o2.dig = dull < 11; if (dull > 13) dull = 0; else if (!o2.dig) { o2.x = Math.sign(12 - me.x); o2.y = Math.sign(5 - me.y) * 0.5; } return o2; } for (const e of s.news) if (e.k === 'hit' || e.k === 'yield') dull = 0;
    const go = (x, y, near = 0.15) => { const dx = x - me.x, dy = y - me.y, d = Math.hypot(dx, dy); if (d > near) { out.x = dx / d; out.y = dy / d; } return d; };
    const pull = () => { if (tap <= 0) { out.pull = true; tap = 0.6 + r() * kind.think; } }, stay = (on) => { if (s.way.asMule && s.now.gear && !on && far(me, mate) > 2.6 && !s.clear) out.dig = clock % 4 < 1.5; if (!s.way.asMule && mate.stay !== on && called <= 0) { out.call = true; called = 0.5; } };
    // Round posts instead of against them.
    const round = () => { for (const p of [...s.posts, ...s.blocks.filter((b) => !b.done)]) { const dx = p.x - me.x, dy = p.y - me.y, d = Math.hypot(dx, dy); if (d < p.r + 0.75 && dx * out.x + dy * out.y > 0) { const q = Math.abs(dx * out.y - dy * out.x) < 0.25 ? (clock % 5 < 2.5 ? 1 : -1) : dx * out.y - dy * out.x > 0 ? 1 : -1; out.x = (-dy / d) * q; out.y = (dx / d) * q; } } };
    if ((wait -= dt) <= 0) { wait = kind.think * (0.7 + r() * 0.6); if (r() < kind.idle * 0.35) lazy = 0.5 + r() * kind.idle * 3; } lazy -= dt;
    if (mate.down) { stay(false); if (tap <= 0) pull(); return out; } if (me.down) return out;
    if (s.clear) { stay(false); if (me.x < W - 0.5) go(W + 1, me.y > 5 ? Math.max(5, me.y - 1) : 5); round(); return out; }
    const g = s.now.gear; if (g) { gear(s, g, me, mate, out, go, pull, stay, { L, clock, phase: (n) => (n === undefined ? phase : (phase = n)) }); round(); return out; }
    const foes = s.foes.filter((f) => f.state !== 'come'); if (!foes.length) { stay(false); go(10, 5, 2); return out; }
    const knot = foes.find((f) => f.state === 'knot'); if (knot) { stay(false); const a = Math.atan2(me.y - knot.y, me.x - knot.x) - 0.45; go(knot.x + Math.cos(a) * 3, knot.y + Math.sin(a) * 2.8); return out; }
    if (foes.some((f) => f.state === 'hooked')) { stay(true); if (!mate.stay) out.dig = true; return out; }
    const held = s.catches.filter((c) => c.foe && s.foes.includes(c.foe)).sort((p, q) => q.a - p.a)[0];
    if (held) target = held.foe; else if (!target || !s.foes.includes(target) || r() < 0.01) target = [...foes].filter((f) => f.state !== 'under').sort((a, b) => far(a, me) + far(a, mate) * 0.5 - far(b, me) - far(b, mate) * 0.5)[0] ?? foes[0];
    const T = target, air = foes.find((f) => (f.kind === 'kite' || f.kind === 'kite3') && f.state !== 'down' && far(f, me) < 5.2); stay(far(T, mate) < L + 2 || !!held || foes.some((f) => far(f, mate) < 6));
    if (s.way.friend && !s.helped && foes.length > 2) out.help = true; if (foes.some((f) => f.along)) pull();
    if (dull > 9) { stay(false); go(12, 5, 1); if (dull > 11.5) dull = 0; }
    else if (lazy > 0) { /* looks about */ }
    else if (held) {
      const f = held.foe, n = held.a / TAU, others = foes.some((q) => q !== f && far(q, f) < 8 && q.state !== 'under'); if (!f.big && n >= 1.95 && need(f) > n + 0.2 && (others || need(f) - n > 1.3)) pull(); else if (f.kind === 'slab' && n >= 1 && f.state !== 'down') pull();
      const a = Math.atan2(me.y - f.y, me.x - f.x) - (s.way.asMule ? -held.s : held.s) * 0.7, R = f.r + (f.kind === 'slab' ? 1.7 : f.kind === 'guard' ? 1.9 : f.kind === 'lord' ? 2 : 1.4); go(f.x + Math.cos(a) * R, Math.max(0.7, Math.min(H - 0.5, f.y + Math.sin(a) * R)));
    } else if (air && (T === air || r() < 0.3)) { pull(); go(air.x, air.y, 2.6); }
    else {
      const dx = T.x - mate.x, dy = T.y - mate.y, d = Math.hypot(dx, dy) || 1, reach = Math.min(L * 0.97, d + 2.4); if (d + 1 > L) { stay(false); go(T.x, T.y, 3); } else {
        // To the far side of it, along an arc.
        const px = mate.x + (dx / d) * reach, py = mate.y + (dy / d) * reach, off = far(me, T); if (off < T.r + 1.1) { const a = Math.atan2(me.y - T.y, me.x - T.x) + turn * 0.6; go(T.x + Math.cos(a) * (T.r + 1.6), T.y + Math.sin(a) * (T.r + 1.6)); } else { const a0 = Math.atan2(me.y - mate.y, me.x - mate.x), a1 = Math.atan2(dy, dx) + turn * 0.25 + (r() - 0.5) * kind.aim * 0.2; let q = a1 - a0; while (q > Math.PI) q -= TAU; while (q < -Math.PI) q += TAU; const step = a0 + Math.max(-0.5, Math.min(0.5, q)); { const R = Math.min(L * 0.97, Math.max(L * 0.72, d + 1.8)); go(Math.max(0.8, Math.min(W - 1, mate.x + Math.cos(step) * R)), Math.max(0.8, Math.min(H - 0.6, mate.y + Math.sin(step) * R))); }; if (Math.abs(q) < 0.1) { turn = -turn; } void px; void py; }
      }
      if (r() < 0.004) turn = -turn;
    }
    if (s.way.asMule || s.way.duo) for (const f of foes) if (far(f, me) < 1.8 + f.r && me.kick <= 0 && r() < 0.2) out.kick = true;
    // Out of the way of what is coming, across its line.
    for (const f of foes) { if (f.state !== 'wind' && f.state !== 'act' && f.kind !== 'roller') { delete seen[f.id]; continue; } if (f.kind === 'roller' ? far(f, me) > 2.4 : far(f, me) > 7) continue; seen[f.id] ??= r() < kind.flee ? 1 : 2; if (seen[f.id] !== 1 || (f.aim && f.aim !== me && far(f, me) > 3)) continue; const dx = me.x - f.x, dy = me.y - f.y, d = Math.hypot(dx, dy) || 1; if (f.act === 'ring' || f.act === 'pop' || f.act === 'bite') { if (d < (f.kind === 'lord' ? 3.4 : f.kind === 'guard' ? 2.9 : 2.3)) { out.x = dx / d; out.y = dy / d; } } else if (f.state === 'act' || f.t < 0.3) { let ax = -dy / d, ay = dx / d; if ((me.x + ax * 2 - mate.x) ** 2 + (me.y + ay * 2 - mate.y) ** 2 < (me.x - ax * 2 - mate.x) ** 2 + (me.y - ay * 2 - mate.y) ** 2) { ax = -ax; ay = -ay; } if (me.y + ay * 1.5 < 0.6 || me.y + ay * 1.5 > H - 0.4) { ax = -ax; ay = -ay; } out.x = ax; out.y = ay; } }
    round(); const l = Math.hypot(out.x, out.y); if (l > 1) { out.x /= l; out.y /= l; } return out;
  };
}
/** How each place that needs a rope is done. */
function gear(s, g, me, mate, out, go, pull, stay, o) {
  const { L } = o, left = s.loose.find((l) => !l.got && l.kind !== 'under' && Math.abs(l.x - me.x) < 3 && o.clock < 14); if (left && g !== 'bridge') { stay(false); if (go(left.x, left.y, left.kind === 'high' ? 2.6 : 0.4) < 3 && left.kind === 'high') pull(); return; }
  if (g === 'plank') { stay(false); if (me.x < 14) { if (Math.abs(me.y - 5) > 0.3 && me.x < 9.4) go(8.6, 5); else go(14.4, 5); } else go(16.5 + Math.min(3, L - 6), 5); }
  else if (g === 'bridge') { stay(false); if (s.tugs < 3) { if (go(7.1, 5, 0.5) < 0.6) pull(); } else go(20, 5); }
  else if (g === 'drag' || g === 'fill') {
    const b = s.blocks.filter((q) => !q.done && q.tx !== -1).sort((p, q) => q.x - p.x)[0]; stay(false); if (!b) { go(22, 5); return; } if (!b.roped) { go(b.x, b.y, b.r + 0.6); if (far(b, me) < b.r + 1.5) pull(); return; } if (g === 'fill' ? go(17.5, 5, 0.4) < 0.6 : go(b.x, 9, 0.4) < 0.6) pull();
  }
  else if (g === 'gap' || g === 'zip' || (g === 'mix' && s.lit)) { const v = s.voids[0]; if (me.x < v.x0 + 0.2) { if (mate.x < v.x0 - 3 && o.phase() < 5) { stay(false); go(v.x0 - 0.2, 5, 0.1); } else { o.phase(5); stay(true); if (g === 'zip' && !s.zipped) { if (go(7.6, 6, 0.5) < 1) pull(); } else go(v.x0 + 1.2, 5); } } else { stay(false); if (mate.x < v.x1) { if (me.x < v.x1 + 0.4) go(v.x1 + 0.8, 5); else out.dig = !me.leap; } else go(21, 5); } }
  else if (g === 'posts' || g === 'door' || g === 'mix') { // Round all of the marks at once.
    const p = s.posts.filter((q) => q.mark), m = { x: p.reduce((n, q) => n + q.x, 0) / p.length, y: p.reduce((n, q) => n + q.y, 0) / p.length }; if (p.every((q) => s.catches.some((c) => c.post === q)) && g === 'door') { pull(); stay(true); return; } if (o.phase() === 0) { stay(false); if (go(m.x - 1.9, m.y - 0.4, 0.3) < 0.5 && far(mate, me) < 3) o.phase(1); return; } stay(true); const c = s.catches.find((q) => q.post && q.post.mark && q.a > 0.15), n = Math.atan2(me.y - m.y, me.x - m.x) - (c ? c.s : 1) * (s.way.asMule ? -0.55 : 0.55); go(m.x + Math.cos(n) * 2.1, m.y + Math.sin(n) * 2.1); if (o.clock % 30 > 29) o.phase(0); }
  else if (g === 'wind') { stay(s.wind.on || s.wind.t % 4.6 > 2.3); if (s.wind.on || s.wind.t % 4.6 > 2.5) out.dig = true; else go(21, 5); }
  else if (g === 'climb') { if (me.x < 4) { stay(false); go(5, 5); return; } const lead = me.x - mate.x; if (lead < L * 0.8 && o.phase() === 0) { stay(true); go(me.x + 3, 5); if (lead > L * 0.78 || me.x > 20.6) o.phase(1); } else { o.phase(1); stay(false); out.dig = me.x < 20.2; if (me.x >= 20.2) go(21.5, 5); if (lead < 3.4) o.phase(0); } }
  else if (g === 'dark' || g === 'ice') { stay(false); const l = s.lamps.find((q) => !q.lit); if (l) go(l.x, l.y, 0.2); }
  else if (g === 'hoist') { const b = s.blocks.find((q) => q.kind === 'log'); if (b.done) { stay(false); go(21, 5); return; } stay(false); if (!b.roped) { go(b.x, b.y, b.r + 0.6); if (far(b, me) < b.r + 1.5) pull(); } else if (go(10.4, 6.2, 0.4) < 0.6) pull(); }
  else if (g === 'snow') { stay(false); const u = s.snow.t % 6.2, rocks = s.posts.filter((p) => p.kind === 'rock'), here = rocks.find((p) => Math.abs(p.x - me.x) < 1.2 && me.y < p.y); const next = rocks.find((p) => p.x > me.x + 1) ?? { x: 21, y: 6 }; if (u > 1.9 && u < 4.3 && me.x > 3.6) { if (here) go(here.x, here.y - 1.4, 0.3); else { const n = rocks.sort((a, b) => far(a, me) - far(b, me))[0]; go(n.x, n.y - 1.5, 0.3); } } else go(next.x, next.y - 1.5, 0.3); }
}
export const bag = (o = {}) => ({ twist: 0, splice: 0, pad: 0, feed: 0, ...o });
export const way = (valley, o = {}) => ({ valley, bag: bag(), walked: Math.min(valley, 16), knot: '', length: 0, got: [false, false, false], friend: '', mode: 'road', duo: false, asMule: false, ...o });
export function run(w, play, r, o = {}) { const s = new Rope(w, r), jumps = { most: 0 }; let t = 0, was = null, field = 0; const max = o.max ?? 900; while (!s.over && t < max) { s.step(1 / 30, play(s, 1 / 30), null); t += 1 / 30; o.watch?.(s); const u = s.used; if (was !== null && field === s.field && s.catches.length === (jumps.n ?? 0)) jumps.most = Math.max(jumps.most, Math.abs(u - was)); jumps.n = s.catches.length; was = u; field = s.field; } return { won: s.over === 'won', t, s, jumps: jumps.most }; }
export function shop(purse, b, r) { for (;;) { const can = Object.keys(COST).filter((k) => COST[k][b[k]] <= purse); if (!can.length) return purse; can.sort((p, q) => COST[p][b[p]] - COST[q][b[q]] + (r() - 0.5) * 60); purse -= COST[can[0]][b[can[0]]]; b[can[0]]++; } }
export function walkAll(kind, r, o = {}, note) { const b = bag(); let purse = 0, all = 0; for (let n = 0; n < 16; n++) for (let k = 0; ; k++) { const q = run(way(n, { bag: { ...b }, walked: n, knot: n >= 4 ? o.knot ?? 'loose' : '', friend: n >= 14 ? 'ram' : '', asMule: !!o.asMule }), bot(kind, r), r, o); all += q.t + 25; note?.(n, q); purse += Math.round(q.s.money * (q.won ? 1 : 0.75)); purse = shop(purse, b, r); if (q.won) break; if (k > 24) return { all, stuck: n, b }; } return { all, stuck: -1, b, purse }; }
if (process.argv[1]?.endsWith('check.mjs')) {
  const N = Number(process.argv[2] ?? 4), only = process.argv[3]; let bad = 0; const Z = () => VALLEYS.map(() => 0).slice(0, 16), f1 = (l, k = 1) => l.map((x) => (x / N).toFixed(k)).join(' ');
  for (const [name, kind] of Object.entries(KINDS)) {
    if (only && only !== name) continue; const tries = Z(), time = Z(), hp = Z(), pay = Z(), lost = Z().map(() => [0, 0, 0, 0, 0]), hits = {}; let all = 0, stuck = 0, tight = 0, sum = 0, jump = 0, bells = 0, downs = 0, last;
    for (let i = 0; i < N; i++) { const r = rng(i * 7919 + 13), q = walkAll(kind, r, { watch: (s) => { if (!s.now.gear) { sum++; if (s.taut) tight++; } for (const e of s.news) if (e.k === 'hit') hits[e.how] = (hits[e.how] ?? 0) + 1; else if (e.k === 'yield') bells++; else if (e.k === 'fall') downs++; } }, (n, q) => { tries[n]++; jump = Math.max(jump, q.jumps); if (q.won) { time[n] += q.t; hp[n] += (q.s.child.hp + q.s.mule.hp) / q.s.child.max / 2; pay[n] += q.s.money; } else lost[n][q.s.field]++; }); all += q.all; last = q.b; if (q.stuck >= 0) { stuck++; console.log('   stuck in valley', q.stuck + 1); } }
    console.log(`${name}: ${(all / N / 60).toFixed(1)} min, gave up ${stuck}, tight ${Math.round((tight / sum) * 100)}%, bells ${Math.round((bells / (bells + downs)) * 100)}%, longest jump ${jump.toFixed(2)} m, bag ${JSON.stringify(last)}`); console.log('  tries', f1(tries)); console.log('  sec  ', f1(time, 0)); console.log('  life ', f1(hp, 2)); console.log('  pay  ', f1(pay, 0)); console.log('  lost in piece', lost.map((l) => l.join('')).join(' ')); console.log('  blows', JSON.stringify(Object.fromEntries(Object.entries(hits).map(([k, x]) => [k, Math.round(x / N)])))); if (stuck) bad++;
  }
  if (!only || only === 'rest') {
    const full = bag({ twist: 7, splice: 4, pad: 6, feed: 4 }), M = 3; for (let n = 16; n < 20; n++) { let w = 0; for (let i = 0; i < M; i++) if (run(way(n, { bag: full, walked: 16, knot: 'loose', friend: 'ram' }), bot(KINDS.usual, rng(i + n)), rng(i * 7 + n)).won) w++; console.log(`side road ${n - 15}: won ${w} of ${M}`); if (!w) bad++; }
    for (const k of ['loose', 'pulley', 'bell', 'double']) { let t = 0, w = 0; for (let i = 0; i < M; i++) { const q = run(way(9, { bag: bag({ twist: 5, splice: 2, pad: 4, feed: 2 }), walked: 9, knot: k }), bot(KINDS.usual, rng(i + 5)), rng(i + 91)); t += q.t; if (q.won) w++; } console.log(`knot ${k}: won ${w} of ${M}, ${(t / M).toFixed(0)} s`); }
    { let t = 0, w = 0, f = 0; for (let n = 0; n < 16; n++) { const q = run(way(n, { bag: full, walked: 16, knot: 'loose', friend: 'ram', mode: 'night' }), bot(KINDS.usual, rng(n)), rng(n + 3)); t += q.t; f += q.s.falls; if (q.won) w++; } console.log(`night road: ${w} of 16 stations, ${(t / 60).toFixed(1)} min, somebody fell ${f} times`); }
    const m = walkAll(KINDS.usual, rng(78), { asMule: true }); console.log(`as the mule: ${(m.all / 60).toFixed(1)} min, stuck ${m.stuck}`); if (m.stuck >= 0) bad++;
    for (let n = 0; n < 16; n += 3) { const q = run(way(n, { bag: full, walked: 16 }), () => still(), rng(n), { max: 90 }); if (q.won) { bad++; console.log('FAULT doing nothing wins', n + 1); } }
  }
  console.log(bad ? `${bad} FAULTS` : 'all right');
}
