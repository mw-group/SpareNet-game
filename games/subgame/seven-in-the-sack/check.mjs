// Plays the rules of bag.ts with three kinds of players: node check.mjs [lives]
import { BOWLS, FOES, MINE, SHELF, STAMPS, SWAPS, THEIRS, begin, hand, listOf, meet, offer, rest, roadOf, startBag, tidy, topHp, wild } from './bag.ts';

export const rng = (s) => () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
export const MINDS = { good: { slip: 0, memory: true, sec: 4.5 }, usual: { slip: 0.25, memory: false, sec: 4.5 }, green: { slip: 0.45, memory: false, sec: 5 } };
const avg = (a, its, used) => { let s = 0; for (const b of its) { const r = meet(a, b, used); s += r.it - 0.8 * r.me; } return s / its.length; };
/** Good: a move is worth using when the rest of its sack suits it better than the whole sack does. Others: only what looks best now. */
export function pick(f, mind, r, top) {
  const kinds = [...new Set(f.mine)]; if (r() < mind.slip) return f.mine[Math.floor(r() * f.mine.length)];
  const full = listOf(FOES[f.foe].bag); let best = kinds[0], most = -1e9;
  for (const a of kinds) {
    let v; if (!mind.memory) v = avg(a, full, f.used);
    else { v = avg(a, f.its, f.used); let mean = 0; for (let u = 0; u < 7; u++) mean += avg(a, full, u) / 7; let win = 0, die = 0, span = 0; for (const b of f.its) { const q = meet(a, b, f.used); if (f.hp - q.it <= 0) win++; else if (f.me - q.me <= 0) die++; span += Math.abs(q.it - 0.8 * q.me - v); } v = v - mean * 0.75 - (0.12 * span) / f.its.length + (win * 9 - die * 14) / f.its.length; }
    if (v > most) { most = v; best = a; }
  }
  return best;
}
/** How well a sack suits what comes: the next one counts most. */
const suits = (a, foes) => { let s = 0, w = 0; foes.forEach((n, i) => { const full = listOf(FOES[n].bag), k = i === 0 ? 2 : 1; let m = -9; for (let u = 1; u < 7; u += 2) m = Math.max(m, avg(a, full, u)); s += m * k; w += k; }); return w ? s / w : 0; };
export function change(bag, three, foes, mind, r) { if (r() < mind.slip) { const b = [...bag]; b[Math.floor(r() * 7)] = three[Math.floor(r() * 3)]; return tidy(b); } const worst = bag.map((m, i) => [suits(m, foes), i]).sort((p, q) => p[0] - q[0])[0], top = three.map((m) => [suits(m, foes), m]).sort((p, q) => q[0] - p[0])[0]; if (top[0] <= worst[0]) return bag; const b = [...bag]; b[worst[1]] = top[1]; return tidy(b); }
export function walk(list, own, mind, r) {
  const top = topHp(own.bowls); let me = top, bag = startBag(own.worn), coins = 0, hands = 0, sec = 25;
  for (let i = 0; i < list.length; i++) {
    let f = begin(list[i], me, bag); while (!f.end) { const a = pick(f, mind, r, top), b = f.its[Math.floor(r() * f.its.length)]; f = hand(f, a, b, top).next; hands++; sec += mind.sec; }
    sec += 4; if (f.end !== 'won') return { ok: false, at: i, coins, sec, hands }; coins += FOES[list[i]].coins; me = rest(f, top); if (i < list.length - 1) { bag = change(bag, offer(bag, own.shelf, i, r), list.slice(i + 1), mind, r); sec += 12; }
  }
  return { ok: true, at: list.length, coins, sec, hands, me };
}
export function shop(own) { for (;;) { const c = [], b = BOWLS[own.bowls], w = SWAPS[own.worn.length]; if (b) c.push([b, () => own.bowls++]); if (w) c.push([w.cost, () => own.worn.push(own.worn.length)]); SHELF.forEach((s, i) => { if (!own.shelf.includes(i)) c.push([s.cost * 1.25, () => own.shelf.push(i), s.cost]); }); c.sort((p, q) => p[0] - q[0]); const n = c[0]; if (!n || (n[2] ?? n[0]) > own.coins) return; own.coins -= n[2] ?? n[0]; n[1](); } }
export const all = () => ({ bowls: 6, worn: [0, 1, 2, 3, 4, 5], shelf: [0, 1, 2, 3, 4], coins: 0 });
export function life(mind, seed) { const r = rng(seed), own = { bowls: 0, worn: [], shelf: [], coins: 0 }, goes = [0, 0, 0], falls = Array(24).fill(0); let sec = 0; for (let n = 0; n < 3; n++) for (;;) { shop(own); goes[n]++; const w = walk(roadOf(n), own, mind, r); sec += w.sec; own.coins += w.coins; if (w.ok) break; falls[n * 8 + w.at]++; if (goes[n] > 60) break; } return { goes, sec, own, falls }; }

if (process.argv[1]?.endsWith('check.mjs')) {
  const N = +(process.argv[2] ?? 200), bad = [], say = (...a) => console.log(...a), pc = (v) => Math.round(v * 100) + '%';
  FOES.forEach((f, i) => { if (listOf(f.bag).length !== 7) bad.push(`foe ${i} has not seven moves`); });
  for (const a of MINE) for (const b of THEIRS) for (let u = 0; u < 7; u++) { const q = meet(a, b, u); if (!Number.isInteger(q.me) || !Number.isInteger(q.it)) bad.push(`${a} against ${b} is not whole`); }
  const mean = {}; for (const [n, m] of Object.entries(MINDS)) { const L = Array.from({ length: N }, (_, i) => life(m, i + 1)), g = [0, 1, 2].map((k) => L.reduce((a, l) => a + l.goes[k], 0) / N), min = L.map((l) => l.sec / 60).sort((a, b) => a - b), falls = FOES.map((_, i) => L.reduce((a, l) => a + l.falls[i], 0) / N); mean[n] = { g, m: min[N >> 1] }; say(n.padEnd(6), Math.round(min[N >> 1]) + ' min (' + Math.round(min[Math.floor(N * 0.9)]) + ' at 90%)', 'goes', g.map((v) => v.toFixed(1)).join(' '), ' falls', falls.map((v) => v.toFixed(1)).join(' ')); }
  if (mean.good.m < 25 || mean.usual.m > 95 || mean.green.g.some((v) => v > 8)) bad.push('the length of the three roads');
  const r = rng(7); for (const [n, m] of Object.entries(MINDS)) { let ok = 0, sec = 0; for (let i = 0; i < N * 2; i++) { const w = walk(wild(r), all(), m, r); ok += w.ok; sec += w.sec; } say('wild  ', n, pc(ok / N / 2), 'gets through,', (sec / N / 2 / 60).toFixed(1), 'min'); }
  // Two of one kind among the same five: no move may be far better than the rest.
  const base = ['chop', 'shield', 'heavy', 'breath', 'double'], score = MINE.map((m) => { let ok = 0, n = 0; for (let i = 0; i < 24; i++) for (let k = 0; k < Math.max(8, N / 4); k++) { let f = begin(i, 24, tidy([...base, m, m])); while (!f.end) f = hand(f, pick(f, MINDS.good, r, 38), f.its[Math.floor(r() * f.its.length)], 38).next; ok += f.end === 'won' ? 0.5 + f.me / 76 : 0; n++; } return [m, ok / n]; }), mid = score.reduce((a, b) => a + b[1], 0) / 16;
  say('worth ', score.sort((a, b) => b[1] - a[1]).map(([m, v]) => `${m} ${(v / mid).toFixed(2)}`).join('  ')); if (score[0][1] / mid > 1.3) bad.push(score[0][0] + ' is too good');
  // Each of the fourteen stamps can be had by somebody who tries for it.
  const need = STAMPS.map((m) => { let best = 0, who = 0; for (let i = 0; i < 24; i++) { let ok = 0; for (let k = 0; k < 40; k++) { let f = begin(i, 30, tidy(['chop', 'heavy', 'double', 'breath', 'stab', m, m])); while (!f.end) { let a = pick(f, MINDS.good, r, 38); if (f.mine.includes(m) && f.its.filter((b) => f.hp - meet(m, b, f.used).it <= 0).length * 2 >= f.its.length) a = m; const h = hand(f, a, f.its[Math.floor(r() * f.its.length)], 38); if (h.next.end === 'won' && a === m) ok++; f = h.next; } } if (ok > best) { best = ok; who = i; } } if (best < 6) bad.push('stamp ' + m); return `${m} ${pc(best / 40)}@${who + 1}`; }); say('stamps', need.join('  '));
  say(bad.length ? 'FAULTS\n' + bad.join('\n') : 'all right'); process.exitCode = bad.length ? 1 : 0;
}
