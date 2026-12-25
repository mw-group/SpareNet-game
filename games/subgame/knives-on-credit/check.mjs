// Three kinds of players walk the fifteen roads: node games/subgame/knives-on-credit/check.mjs [runs] [kind]
// They see what a person sees, think every so often, miss a dodge sometimes and buy things between the roads.
// It also proves that one term alone does not carry past road 10, that doing nothing never wins, and that every
// clearing offers what two known terms need.
import { COST, Debt, KIND, ROADS, TOP, W, known, slots } from './debt.ts';
export const rng = (s) => () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
export const KINDS = { good: { think: 0.15, flee: 0.82, wrong: 0.06, press: 5 }, usual: { think: 0.3, flee: 0.62, wrong: 0.18, press: 4 }, clumsy: { think: 0.5, flee: 0.42, wrong: 0.34, press: 3 } };
// What each of them is afraid of, best first.
const LIKE = { hare: ['wall', 'three', 'strike', 'water', 'stop'], crow: ['stop', 'strike', 'three', 'fall'], pig: ['back', 'wall', 'stop', 'strike', 'fall'], coon: ['three', 'strike', 'fall', 'stop'], toad: ['stop', 'water', 'strike', 'fall'], mantis: ['stop', 'strike', 'fall'], monk: ['fall', 'stop', 'strike', 'three'], twin: ['wall', 'three', 'strike', 'fall'], king: ['wall', 'back', 'strike', 'stop'], ferry: ['stop', 'water', 'strike'], clerk: ['stop', 'strike', 'back', 'wall'] };
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
export function bot(kind, r) {
  let wait = 0, want = null, press = 0, plan = { x: 0, y: 0 }, seen = {}, turn = 1, held = 0, step = 0;
  return (s, dt) => {
    const me = s.me, out = { x: 0, y: 0, toss: false, flip: false, flipHeld: false, dodge: false, dodgeHeld: false }; step -= dt;
    const foes = s.foes.filter((f) => f.state !== 'come' && f.friend <= 0), go = (x, y) => { const d = Math.hypot(x, y) || 1; plan = { x: x / d, y: y / d }; };
    if (s.clear) { const to = s.tea ?? { x: W, y: 5 }; go(to.x - me.x, to.y - me.y); out.x = plan.x; out.y = plan.y; for (const k of s.rocks) if (far(k, me) < k.r + 0.7) { out.y += me.y > k.y ? 1.2 : -1.2; } return out; }
    const f = s.aim() ?? [...foes].sort((a, b) => far(a, me) - far(b, me))[0];
    if ((wait -= dt) <= 0 && f) {
      wait = kind.think * (0.7 + r() * 0.6); if (r() < 0.08) turn = -turn;
      const like = LIKE[f.kind].filter((t) => s.terms.includes(t) && f.no !== t && f.paid !== t && (t !== 'wall' || s.rocks.length || s.road.wall) && (t !== 'water' || s.pools.length) && (t !== 'three' || foes.length > 3) && (t !== 'fall' || foes.some((o) => o !== f && far(o, f) < 6 && s.on(o).some((k) => k.term !== 'fall')))); want = like[0] ?? s.terms.find((t) => t !== f.no) ?? s.terms[0]; if (r() < kind.wrong) want = s.terms[Math.floor(r() * s.terms.length)];
      const own = s.on(f), old = Math.max(0, ...own.map((k) => k.age)); if (old > 8 && s.terms.includes('strike') && f.no !== 'strike') want = 'strike'; const t = own[0]?.term ?? want, dx = f.x - me.x, dy = f.y - me.y, d = Math.hypot(dx, dy) || 1, down = s.knives.filter((k) => k.state === 'ground').sort((a, b) => far(a, me) - far(b, me))[0];
      const spot = (o, off) => { const a = Math.atan2(o.y - f.y, o.x - f.x); return { x: o.x + Math.cos(a) * off, y: o.y + Math.sin(a) * off }; };
      let to = null;
      if (down && (s.inHand < 3 || far(down, me) < 2.5)) to = down;
      else if (t === 'wall' && own.length) { const o = [...s.rocks].sort((a, b) => far(a, me) + far(a, f) - far(b, me) - far(b, f))[0]; if (o) to = spot(o, -(o.r + 0.6)); if (s.road.wall && (!o || TOP - me.y < far(o, me))) to = { x: me.x, y: TOP - 0.1 }; }
      else if (t === 'water' && own.length && f.kind !== 'ferry') { const o = [...s.pools].sort((a, b) => far(a, f) - far(b, f))[0]; if (o) to = spot(o, o.r + 1.6); }
      if (to && Math.hypot(to.x - me.x, to.y - me.y) > 0.35) go(to.x - me.x, to.y - me.y); else if (to) plan = { x: 0, y: 0 };
      else if (d > 5.5) go(dx, dy); else if (d < 2) go(-dx, -dy); else { plan = { x: (-dy / d) * turn * 0.7, y: (dx / d) * turn * 0.7 }; }
    }
    out.x = plan.x; out.y = plan.y; if (Math.abs(me.x - W / 2) > W / 2 - 1.5 && Math.sign(out.x) === Math.sign(me.x - W / 2)) out.x *= -1; if (me.y < 1.6 && out.y < 0) out.y *= -1;
    if (want && s.term !== want && step <= 0) { out.flip = true; step = 0.22; }
    if (f && s.inHand && (s.term === want || r() < 0.02)) { const n = s.on(f).length, need = Math.min(kind.press, Math.ceil((f.boss ? 200 : f.hp) / (s.one * 1.5)) + (r() < kind.wrong ? 1 : 0)); if (n + s.knives.filter((k) => k.state === 'fly' && k.on === f.id).length < Math.max(1, need) + (f.boss ? 4 : f.big ? 4 : 0)) out.toss = true; }
    if (s.terms.includes('bell') && s.rings > 0) { const n = s.knives.filter((k) => k.state === 'on' && k.term === 'bell').length; if (n >= 4 || held > 0) { held += dt; out.dodgeHeld = true; if (held > 0.6) held = 0; } }
    // Slip aside from a blow, if it is noticed.
    const due = (o) => o.state === 'wind' ? o.t < 0.12 : o.state === 'act'; for (const o of foes) { if (!due(o)) { if (o.state !== 'act') delete seen[o.id]; continue; } if (far(o, me) > o.r + (o.kind === 'pig' || o.boss ? 3.4 : 2.6)) continue; seen[o.id] ??= r() < kind.flee ? 1 : 2; if (seen[o.id] === 1) { if (me.wait <= 0) { const dx = me.x - o.x, dy = me.y - o.y, d = Math.hypot(dx, dy) || 1; out.x = -dy / d * turn + dx / d * 0.3; out.y = dx / d * turn + dy / d * 0.3; out.dodge = true; } else { out.x = me.x - o.x; out.y = me.y - o.y; } } }
    for (const q of s.shots) { const near = q.kind === 'spit' ? Math.hypot(q.tx - me.x, q.ty - me.y) < 1.4 && q.t > 0.35 : far(q, me) < 1.6; if (near) { q.see ??= r() < kind.flee ? 1 : 2; if (q.see === 1) { if (q.kind === 'spit') { out.x = me.x - q.tx + 0.1; out.y = me.y - q.ty; } else if (me.wait <= 0) { out.x = -q.dy; out.y = q.dx; out.dodge = true; } } } }
    const l = Math.hypot(out.x, out.y); if (l > 1) { out.x /= l; out.y /= l; } return out;
  };
}
/** Which terms go along: those that most of this road's people are afraid of. */
export function choose(n, r, kind, own = known(n)) {
  const m = { ...ROADS[n].mobs }; if (ROADS[n].boss) m[ROADS[n].boss] = 1; const v = own.map((t) => { let q = 0; for (const k in m) { const i = LIKE[k].indexOf(t); if (i >= 0) q += (m[k] * KIND[k].hp) / (1 + i); } if (t === 'wall' && !ROADS[n].wall && ROADS[n].rocks < 2) q *= 0.4; if (t === 'water' && !ROADS[n].water) q *= 0.1; return [q * (1 - r() * kind.wrong * 1.5), t]; }).sort((a, b) => b[0] - a[0]); return v.slice(0, slots(n)).map((x) => x[1]);
}
export function run(n, terms, gear, play, r, o = {}) { const s = new Debt(n, terms, gear, r, o); let t = 0; const max = o.max ?? 600; while (!s.over && t < max) { s.step(1 / 30, play(s, 1 / 30)); t += 1 / 30; o.watch?.(s); } return { won: s.over === 'won', t, coins: s.coins + (s.over === 'won' ? ROADS[n].fee : 0), hp: s.me.hp / s.me.max, s }; }
export function shop(purse, gear, r) { for (;;) { const can = Object.keys(COST).filter((k) => COST[k][gear[k]] <= purse); if (!can.length) return purse; can.sort((a, b) => gear[a] - gear[b] || r() - 0.5); purse -= COST[can[0]][gear[can[0]]]; gear[can[0]]++; } }

if (process.argv[1]?.endsWith('check.mjs')) {
  const N = Number(process.argv[2] ?? 40), only = process.argv[3]; let bad = 0; const f1 = (l, k = 1) => l.map((x) => (x / N).toFixed(k)).join(' ');
  for (const [name, kind] of Object.entries(KINDS)) {
    if (only && only !== name) continue; const Z = () => ROADS.map(() => 0), tries = Z(), time = Z(), hp = Z(), most = Z(), late = Z(), coins = Z(); let all = 0, stuck = 0; const by = {}; let mid = null;
    for (let i = 0; i < N; i++) { const r = rng(i * 7919 + 13), gear = { sharp: 0, knives: 0, guard: 0 }; let purse = 0;
      for (let n = 0; n < 15; n++) for (let k = 0; ; k++) { const o = run(n, choose(n, r, kind), gear, bot(kind, r), r, { watch: (s) => { for (const q of s.news) if (q.k === 'bill') by[q.term] = (by[q.term] ?? 0) + q.sum; } }); tries[n]++; all += o.t + 20; purse += Math.round(o.coins * (o.won ? 1 : 0.7)); purse = shop(purse, gear, r); if (o.won) { time[n] += o.t; hp[n] += o.hp; most[n] += o.s.most; late[n] += o.s.bad; coins[n] += o.coins; break; } if (k > 24) { stuck++; break; } }
      mid = gear; }
    console.log(`${name}: ${(all / N / 60).toFixed(1)} min, gave up ${stuck}, last gear ${JSON.stringify(mid)}`); console.log('  tries', f1(tries)); console.log('  sec  ', f1(time, 0)); console.log('  life ', f1(hp, 2)); console.log('  most ', f1(most)); console.log('  late ', f1(late)); console.log('  coins', f1(coins, 0)); const sum = Object.values(by).reduce((a, b) => a + b, 0); console.log('  terms', Object.entries(by).map(([k, v]) => `${k} ${Math.round((v / sum) * 100)}%`).join(', ')); if (stuck) bad++;
  }
  if (!only) {
    let w = 0; for (let i = 0; i < 40; i++) { const r = rng(i + 5); if (run(9, ['strike'], { sharp: 4, knives: 3, guard: 3 }, bot(KINDS.usual, r), r).won) w++; } console.log(`"strike" alone on road 10, usual hand: ${w} of 40`); let q = 0; for (let i = 0; i < 40; i++) { const r = rng(i + 5); if (run(9, choose(9, r, KINDS.usual), { sharp: 4, knives: 3, guard: 3 }, bot(KINDS.usual, r), r).won) q++; } console.log(`  four terms: ${q} of 40`); if (w > 14) { bad++; console.log('FAULT one term is enough'); }
    for (let n = 0; n < 15; n++) { const r = rng(n + 77), o = run(n, known(n).slice(-1), { sharp: 10, knives: 8, guard: 8 }, () => ({ x: 0, y: 0, toss: false, flip: false, flipHeld: false, dodge: false, dodgeHeld: false }), r, { max: 200 }); if (o.won) { bad++; console.log('FAULT doing nothing wins', n + 1); }
      for (let i = 0; i < 60; i++) { const s = new Debt(n, known(n).slice(0, slots(n)), { sharp: 0, knives: 0, guard: 0 }, rng(i * 31 + n)); const can = known(n).filter((t) => (t === 'wall' ? s.rocks.length > 0 || s.road.wall : t === 'water' ? s.pools.length > 0 || !!s.road.mobs.toad : true)).length; if (can < Math.min(2, known(n).length)) { bad++; console.log('FAULT a clearing without two terms', n + 1); break; } } }
  }
  console.log(bad ? `${bad} FAULTS` : 'all right'); process.exitCode = bad ? 1 : 0;
}
