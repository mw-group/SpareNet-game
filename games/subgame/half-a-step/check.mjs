// node --experimental-transform-types check.mjs [one|camp|row] : fights all thirty with three kinds of players through the real rules.
import { Duel, Brain, FOES, body, foeBody, SKILLS, prize, ROWS, rowFoe, LIVES, STREAK, LIFT, FALL } from './rules.ts';
let sd = 7; const U = () => { sd |= 0; sd = (sd + 0x6d2b79f5) | 0; let t = Math.imul(sd ^ (sd >>> 15), 1 | sd); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }, G = () => Math.sqrt(-2 * Math.log(U() + 1e-12)) * Math.cos(6.28318 * U());
/** A player, s from 0 to 1. Sees a shoulder after about .25 s and two frames, sometimes not at all; reads fakes; knows the habit better after every loss. */
export class Hand {
  constructor(s, known = 0, lazy = '') { this.s = s; this.know = Math.min(0.9, 0.1 + 0.45 * s + 0.14 * known); this.wait = 0.4; this.seen = 'idle'; this.out = -1; this.back = -1; this.lazy = lazy; this.plan = []; }
  think(v, dt) {
    const m = v.f[0], n = v.f[1], s = this.s, d = n.x - m.x, far = n.b.reach, R = m.b.reach, fresh = n.state !== this.seen, go = (q) => v.press(0, q); this.seen = n.state;
    if (this.lazy === 'mash') { if (m.state === 'idle' && U() < 0.2) go('hit'); return; }
    if (this.lazy === 'walk') { this.wait = m.state === 'idle' ? this.wait - dt : 0.18; if (this.wait < 0) go(d > 4 && m.breath ? 'in' : 'hit'); return; }
    if (this.lazy === 'random') { if (m.state === 'idle' && U() < 0.08) go(['in', 'out', 'hit'][Math.floor(U() * 3)]); return; }
    if (n.state !== 'step') this.met = false; else if (!this.met && n.act > 0 && Math.abs(n.to - m.x) <= R + 0.01 && n.t > 0.05) { this.met = true; if (U() < 0.1 + 0.6 * s * this.know) this.greet = 0.12; } if (this.greet > 0 && (this.greet -= dt) <= 0 && m.state === 'idle') { this.plan = []; go('hit'); this.wait = 0.1; return; }
    if (m.state === 'cross') { this.bind ??= 0.32 + U() * 0.8; m.hold = v.crossT < this.bind; return; } this.bind = undefined;
    if (fresh && (n.state === 'lift' || n.state === 'fake') && d <= far + 0.6) { const early = U() < this.know, fooled = n.state === 'lift' || U() > 0.15 + 0.6 * s; if (fooled && (early || U() < 0.4 + 0.55 * s)) this.out = Math.max(0.12, (early ? 0.17 : 0.25) + 0.03 * G()) + 0.033; }
    if (fresh && n.state === 'miss' && U() < 0.3 + 0.65 * s) this.back = m.dodged > v.t - 0.6 ? 0.1 + 0.08 * U() : 0.25 + 0.03 * G(); if (fresh && n.state === 'stumble') this.back = 0.15;
    if (this.out >= 0 && (this.out -= dt) < 0 && m.breath > 0 && m.x > 1 && ['lift', 'fall', 'fake'].includes(n.state)) { go('out'); this.wait = 0.1; this.plan = []; return; }
    if (this.back >= 0 && (this.back -= dt) < 0) { const left = n.span - n.t, need = Math.max(0, Math.ceil(d - R - 0.01)); if ((n.state === 'miss' || n.state === 'stumble') && need * m.b.step + (v.t - m.dodged < 0.5 ? m.b.counter : LIFT + FALL) < left + 0.05 + 0.1 * (1 - s)) { this.plan = [...Array(need).fill('in'), 'hit']; this.wait = 0; } }
    if (m.state !== 'idle') return; if (this.wait > 0) { this.wait -= dt; return; }
    if (this.plan.length) { go(this.plan.shift()); this.wait = 0.02; return; } this.wait = 0.16 + U() * 0.3;
    if (d > far + 1) { if (m.breath > 1 && U() < 0.6) go('in'); return; } const keep = s > 0.4 ? 1 : 0, r = U();
    if (d > R) { if (m.breath > keep) { if (r < 0.18 + 0.3 * s && far <= R) this.plan = ['in', 'out']; else if (r < 0.5) this.plan = [...Array(Math.ceil(d - R)).fill('in'), 'hit']; } return; }
    if (r < 0.42) this.plan = ['hit']; else if (r > 0.75 && m.breath && m.x > 2) go('out');
  }
}
export function point(s, o, skills, known = 1, score = [0, 0], mem = [], lazy = '', rush = 0) { const v = new Duel(body(skills, { stride: o.stride }), foeBody(o), o.wide), h = new Hand(s, known, lazy), b = new Brain(o, U, score[0], score[1], mem, rush); while (!v.end && v.t < 120) { h.think(v, 1 / 60); b.think(v, 1 / 60); v.step(1 / 60); } v.rush = b.rush; return v; }
export function match(s, o, skills, known = 0, lazy = '') { const c = [0, 0]; let t = 3, mem = [], k = 0, rush = 0; while (c[0] < 3 && c[1] < 3 && k++ < 30) { const v = point(s, o, skills, Math.min(3, known), c, mem, lazy, rush); mem = v.log; rush = v.rush; t += v.t + 1.2; if (v.end) c[v.end.who]++; } return { won: c[0] === 3, c, t }; }
const arg = process.argv[2] ?? 'all', some = [{ t: 0.5, m: 'in' }, { t: 1, m: 'in' }, { t: 1.6, m: 'hit' }, { t: 2.8, m: 'out' }];
if (arg === 'one' || arg === 'all') for (const o of FOES) {
  const sk = SKILLS.slice(0, Math.min(8, Math.ceil((o.id - 1) / 4))).map((k) => k[0]);
  const row = [0.2, 0.5, 0.85].map((s) => { let w = 0, l = 0, t = 0, e = 0; for (let i = 0; i < 160; i++) { const v = point(s, o, sk, 1, [i % 3, (i >> 1) % 3], some); t += v.t; if (!v.end) continue; if (v.end.why === 'edge') e++; if (v.end.who) l++; else w++; } return `${(w / (w + l)).toFixed(2)} ${(t / 160).toFixed(0)}s e${(e / 1.6).toFixed(0)}`; });
  const dull = ['mash', 'walk', 'random'].map((z) => { let w = 0; for (let i = 0; i < 60; i++) w += match(0, o, sk, 0, z).won; return (w / 60).toFixed(2); });
  console.log(String(o.id).padStart(2), row.join(' | '), '| mash walk random win', dull.join(' '));
}
if (arg === 'camp' || arg === 'all') for (const s of [0.2, 0.5, 0.85]) {
  const runs = 40, all = [];
  for (let k = 0; k < runs; k++) { let coins = 0, t = 0, fights = 0, most = 0, red = 0; const sk = []; for (const o of FOES) { let n = 0; for (;;) { const m = match(Math.min(1, s + fights * 0.004), o, sk, n); n++; fights++; t += m.t + 6; if (m.won) { coins += prize(o.id) + (m.c[1] <= 1 ? 5 : 0) + (m.c[1] === 0 ? 5 : 0); if (!m.c[1]) red++; } else coins += 5; for (const [id, c] of SKILLS) { if (sk.includes(id)) continue; if (coins < c) break; coins -= c; sk.push(id); } if (m.won || n > 60) break; } most = Math.max(most, n); } all.push([t / 60, fights, most, sk.length, red]); }
  const mid = (i) => all.map((a) => a[i]).sort((a, b) => a - b)[runs >> 1]; console.log('skill', s, 'minutes', mid(0).toFixed(0), 'fights', mid(1), 'hardest', mid(2), 'worst', Math.max(...all.map((a) => a[2])), 'steps', mid(3), 'three to nil', mid(4));
}
if (arg === 'row' || arg === 'all') ROWS.forEach((_, r) => { const got = [0.5, 0.85].map((s) => { const a = []; for (let k = 0; k < 30; k++) { let left = LIVES, i = 0, won = 0, run = 0; for (; i < 100 && left > 0; i++) if (point(s, rowFoe(r, i), SKILLS.map((q) => q[0]), 2).end?.who === 0) { won++; if (++run % STREAK === 0) left = Math.min(LIVES, left + 1); } else { left--; run = 0; } a.push(won); } return a.sort((x, y) => x - y)[15]; }); console.log('row', r + 1, 'beaten', got.join(' / ')); });
