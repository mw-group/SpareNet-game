// node --experimental-transform-types check-days.mjs [runs] : three kinds of sellers go through the twenty-five days.
import { readFileSync, writeFileSync, mkdtempSync } from 'node:fs'; import { tmpdir } from 'node:os';
const d = mkdtempSync(tmpdir() + '/s'); writeFileSync(d + '/rules.ts', readFileSync(new URL('./rules.ts', import.meta.url))); const R = await import(d + '/rules.ts'), rnd = Math.random, runs = +(process.argv[2] ?? 100);
const WHO = { good: [14, .05, .05, .02], usual: [9, .16, .12, .12], new: [6, .3, .22, .3], 'taps without listening': [0, 0, 0, 1], 'always the shortest': [9, .16, .12, 0, 'short'], 'always the longest': [9, .16, .12, 0, 'long'] };
export function day(who, gear, known, [look, wrong, miss, wild, only], pick) {
  const s = new R.Street(who, Math.floor(rnd() * 24)), wide = s.widest, can = known.filter((c) => R.CRIES[c] <= wide), size = 4 + gear.mind; let list;
  if (pick === 'rand') list = [...known].sort((a, b) => (R.CRIES[a] > wide) - (R.CRIES[b] > wide) || rnd() - .5).slice(0, 10); else { const hist = {}; for (let b = 0; b < 720; b++) if (s.loud(b - 1) && !s.loud(b)) { const g = Math.min(8, s.gap(b)); hist[g] = (hist[g] ?? 0) + g; } const val = (l) => { let v = 0, n = 0; for (const [g, m] of Object.entries(hist)) { n += m; if (l <= +g) v += m * (R.worth(l, gear, false) / (l + R.breath(l, gear) + 1)) * (1 - (+g - l) * .04); } return v / n; }; list = [...can].sort((a, b) => val(R.CRIES[b]) - val(R.CRIES[a])).slice(0, 10); const rest = known.filter((c) => !list.includes(c)); while (list.length < 10) list.push(rest.shift()); }
  const b = new R.Basket(list, size, rnd); let t = 0, got = 0;
  while (t < R.DAY) {
    if (rnd() < wild) { const k = Math.floor(rnd() * size), l = R.CRIES[b.hand[k]]; if (t + l > R.DAY) break; const r = R.cry(s, t, l, gear); got += r.got; b.use(k); t = r.free + (rnd() < .5 ? 1 : 0); continue; }
    let best = 0, slot = -1, at = 0;
    for (let w = 0; w <= look; w++) { if (s.loud(t + w)) continue; let g = s.gap(t + w); if (rnd() < wrong) g += rnd() < .5 ? 1 : -1; const tail = s.loud(t + w - 1); b.hand.forEach((c, k) => { const l = R.CRIES[c]; if (l > g || t + w + l > R.DAY) return; if (only === 'short' && l > 2 || only === 'long' && l < 4) return; const v = R.worth(l, gear, tail) / (w + l + R.breath(l, gear)); if (v > best) { best = v; slot = k; at = t + w; } }); }
    if (slot < 0) { t++; continue; } let off = 0; if (rnd() < miss * (1 - .3 * 0)) off = rnd() < .5 ? 1 : 0; const near = !(rnd() < miss * Math.pow(.7, gear.cheek)); const r = R.cry(s, at + off, R.CRIES[b.hand[slot]], gear, near); got += r.got; b.use(slot); t = r.free;
  }
  return got;
}
const ORDER = [['tea', 0], ['box', 0], ['L', 10], ['cheek', 0], ['L', 12], ['mind', 0], ['L', 14], ['box', 1], ['tea', 1], ['L', 15], ['L', 17], ['L', 13], ['cheek', 1], ['L', 11]];
export function life(w, tab) {
  const gear = { box: 0, tea: 0, mind: 0, cheek: 0 }, known = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]; let money = 0, days = 0; const order = [...ORDER];
  for (let i = 0; i < 25; i++) for (;;) { days++; if (i >= 14 && !known.includes(16)) known.push(16); const got = day(R.DAYS[i].who, gear, known, w, w[0] < 7 ? 'rand' : 'best'); if (tab) { tab[i].n++; tab[i].got.push(got); } money += R.pay(got, R.DAYS[i].need);
    while (order.length) { const [k, v] = order[0], p = k === 'L' ? R.LEARN[R.CRIES[v]] : R.PRICE[k][v]; if (money < p) break; money -= p; order.shift(); if (k === 'L') known.push(v); else gear[k]++; }
    if (got >= R.DAYS[i].need) break; if (days > 400) return 999; }
  return days;
}
for (const [n, w] of Object.entries(WHO)) { const tab = R.DAYS.map(() => ({ n: 0, got: [] })), l = Array.from({ length: runs }, () => life(w, tab)); const m = l.reduce((a, b) => a + b) / runs; console.log(n.padEnd(24), m >= 400 ? 'never gets through' : `days ${m.toFixed(1)} most ${Math.max(...l)}`, m >= 400 ? '' : tab.map((t) => (t.n / runs).toFixed(1)).join(' ')); if (n === 'usual') console.log('  middle/need', tab.map((t, i) => t.got.sort((a, b) => a - b)[t.got.length >> 1] + '/' + R.DAYS[i].need).join(' ')); }
