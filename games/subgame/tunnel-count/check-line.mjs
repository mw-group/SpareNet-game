// node --experimental-transform-types check-line.mjs [runs]
// Plays the whole railway with invented passengers: every tap is a little off, and what is off adds up.
import * as R from './rules.ts';
const RUNS = +(process.argv[2] ?? 200); let seed = 7; const rnd = () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t ^= t + Math.imul(t ^ (t >>> 7), 61 | t); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const gauss = () => Math.sqrt(-2 * Math.log(1 - rnd())) * Math.cos(6.283185 * rnd());
const med = (l) => [...l].sort((a, b) => a - b)[l.length >> 1];

// 1. Somebody who is exactly right loses nothing, also over 84 beats, also every other beat; somebody a beat off is found out.
for (const s of R.STRETCHES) {
  const w = R.wayOf(s); for (const p of [0, 7.3, w.end]) if (Math.abs(R.beatAt(w.paces, R.secondsAt(w.paces, p)) - p) > 1e-6) throw Error('pace');
  for (const m of w.mouths) for (const step of m.lamps === 'must' ? [2] : m.lamps ? [1, 2] : [1]) { const d = new R.Dark(m.n, 60000 / R.paceAt(w.paces, m.start + 1), m.lamps); for (let k = 1; k <= m.n + 1; k += step) d.tap(k); const v = d.end(); if (v.cost || Math.abs(v.ms) > 1) throw Error('exact ' + JSON.stringify([m, step, v])); }
}
{
  const t = (f) => { const d = new R.Dark(20, 500); f(d); return d.end(); }, say = (n, v) => console.log(n.padEnd(30), v.ms, v.fault, v.cost);
  say('one tap left out', t((d) => { for (let k = 1; k <= 21; k++) if (k !== 9) d.tap(k); }));
  say('drifted a whole beat ahead', t((d) => { for (let k = 1; k <= 22; k++) d.tap((k * 21) / 22); }));
  say('two extra taps', t((d) => { for (let k = 1; k <= 21; k++) { d.tap(k); if (k === 5 || k === 9) d.tap(k + 0.3); } }));
  say('nothing at all', t(() => {})); say('hammering', t((d) => { for (let k = 0; k <= 210; k++) d.tap(1 + k * 0.1); }));
  say('waits for the song', t((d) => { for (let k = 1; k <= 20; k++) d.tap(k + 0.3); d.tap(21.2); })); say('stops one beat early', t((d) => { for (let k = 1; k <= 20; k++) d.tap(k); }));
  say('slow by 1 %', t((d) => { for (let k = 1; k <= 21; k++) d.tap(k * 1.01); })); say('heard beat 10', t((d) => { for (let k = 1; k <= 9; k++) d.tap(k * 0.97); d.hear(10); for (let k = 11; k <= 21; k++) d.tap(k + 0.02); }));
}

// 2. Whole careers. a: deviation of one tap at the start, b: what practice can reach, slow: rides until a third of the rest is left, lapse: how often a thought wanders off.
// In the dark everybody also takes a slightly wrong speed along, until the next true beat.
const LEAN = +(process.argv[3] ?? 0.5);
const WHO = { good: { a: 0.048, b: 0.031, slow: 40, lapse: 0.0015 }, usual: { a: 0.068, b: 0.041, slow: 64, lapse: 0.003 }, new: { a: 0.092, b: 0.05, slow: 95, lapse: 0.006 } };
function ride(s, k, who, skill) {
  const w = R.wayOf(s), has = (i) => k.worn.includes(i), left = w.mouths.map((m) => m.n); let sleep = 100, oil = k.oil, halves = 0, first = has('shoes');
  for (let i = 0; i < 3; i++) {
    const m = w.mouths[i], ms = 60000 / R.paceAt(w.paces, m.start + 1), d = new R.Dark(m.n, ms, m.lamps), step = m.lamps === 'must' ? 2 : 1;
    // Drops go where the longest piece without a sound is; this tunnel gets its share.
    const share = left.map(() => 0); for (let q = 0; q < oil; q++) { let at = i; for (let j = i; j < 3; j++) if (left[j] / (share[j] + 1) > left[at] / (share[at] + 1)) at = j; if (left[at] / (share[at] + 1) < 7) break; share[at]++; }
    const mine = share[i], every = m.n / (mine + 1), sk = skill * (step === 2 ? 1.4 : 1) * (has('cane') ? 0.92 : 1) * (s.noise.includes('echo') ? 1.05 : 1), loud = s.noise.includes('wheels') || s.noise.includes('clocks');
    const lean = () => gauss() * sk * LEAN * (has('cane') ? 0.75 : 1) * (loud ? 1.15 : 1) * ms * step; let e = gauss() * skill * ms * (loud ? 0.7 : 0.45), next = every, run = lean();
    for (let b = 1; b <= m.n + 1; b += step) {
      if (oil > 0 && mine && b > next && b <= m.n) { oil--; next += every; run = lean(); d.hear(b); e = gauss() * skill * ms * (has('scope') ? 0.3 : 0.6); if (has('scope') && step === 1 && b + 2 <= m.n) { d.hear(b + 1); d.hear(b + 2); b += 2; } continue; }
      if (!(has('watch') && b <= 4)) e += gauss() * sk * ms + run; if (s.noise.includes('rain') && b <= 4 && !has('watch')) e += gauss() * sk * ms * 0.5;
      if (has('cat') && b % 8 === 0) e *= 0.65; if (has('tea') && Math.abs(e) > 70) e *= 0.75;
      if (rnd() < who.lapse * (k.worn.length ? 0.5 : 1)) e += (rnd() < 0.5 ? -1 : 1) * ms * 0.35;
      d.tap(b + e / ms);
    }
    const v = d.end(); let c = v.cost; if (c && first) { c = Math.ceil(c / 2); first = false; } sleep -= c; if (v.half && m.lamps === 'may' && Math.abs(v.ms) <= 85 && !v.fault) halves++;
    if (sleep <= 0) return { stars: 0, sec: R.secondsAt(w.paces, m.start + m.n + 2), oil, halves: 0 };
  }
  return { stars: R.starsOf(sleep), sec: R.secondsAt(w.paces, w.end), oil, halves };
}
const PICK = ['watch', 'cane', 'cat', 'tea', 'scope', 'shoes'];
for (const [name, who] of Object.entries(WHO)) {
  const mins = [], runs = [], worst = R.STRETCHES.map(() => []), firsts = R.STRETCHES.map(() => []), bought = {}; let stuck = 0;
  for (let r = 0; r < RUNS; r++) {
    const k = { best: Array(30).fill(0), oil: R.START_OIL, items: [], worn: [], coins: 0 }, all = () => k.best.reduce((a, b) => a + b, 0); let sec = 0, n = 0, at = 0, tries = 0, back = 0;
    while (at < 30 && n < 900) {
      let go = at; if (all() < R.GATE[Math.floor(at / 5)] || back > 0) { let l = 3; for (let i = 0; i < at; i++) if (k.best[i] < l) { l = k.best[i]; go = i; } if (back > 0) back--; }
      const skill = who.b + (who.a - who.b) * Math.exp(-n / who.slow), o = ride(R.STRETCHES[go], k, who, skill); n++; sec += o.sec + 11; if (go === at) tries++;
      k.coins += o.stars ? R.fare(o.stars, k.best[go], o.oil, o.halves) : R.WOKEN; if (o.stars > k.best[go]) k.best[go] = o.stars;
      if (o.stars && go === at) { worst[at].push(tries); firsts[at].push(sec / 60); at++; tries = 0; } else if (go === at && tries % 4 === 3) back = 2;
      for (;;) {
        const w = PICK.find((i) => !k.items.includes(i));
        if (k.oil < R.MOST_OIL && k.coins >= R.OIL[k.oil - 2] && (k.oil < 4 || k.items.length >= k.oil - 3)) { k.coins -= R.OIL[k.oil - 2]; k.oil++; (bought['oil' + k.oil] ??= []).push(n); continue; }
        if (w && k.coins >= R.ITEM_PRICE[w] && (k.oil >= R.MOST_OIL || (k.oil >= 4 && k.items.length < k.oil - 3))) { k.coins -= R.ITEM_PRICE[w]; k.items.push(w); (bought[w] ??= []).push(n); continue; }
        break;
      }
      k.worn = ['cat', 'tea', 'cane', 'scope', 'watch'].filter((i) => k.items.includes(i)).slice(0, at >= R.TWO_FROM ? 2 : 1);
    }
    if (at < 30) stuck++; mins.push(sec / 60); runs.push(n);
  }
  const m = worst.map((w) => med(w)), top = m.indexOf(Math.max(...m));
  console.log(name.padEnd(6), 'minutes', med(mins).toFixed(0), 'rides', med(runs), 'stuck', stuck, 'worst', top, 'tries', m[top], '| tries', m.join(' '));
  if (name === 'usual') { console.log('  minutes at the end of a line', [4, 9, 14, 19, 24, 29].map((i) => med(firsts[i]).toFixed(0)).join(' ')); console.log('  bought after rides', Object.entries(bought).map(([a, b]) => a + ':' + med(b)).join(' ')); }
}
