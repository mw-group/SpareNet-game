// Three kinds of surveyors go through the twelve houses. node --experimental-transform-types check-houses.mjs [runs] [hear 0..2] [only house]
import * as R from './rules.ts';
const RUNS = +(process.argv[2] ?? 60), HEAR = +(process.argv[3] ?? 2), ONLY = process.argv[4], KINDS = { good: [0.03, 0, 0], usual: [0.11, 0.12, 0.05], new: [0.2, 0.4, 0.2] };
const PRICE = [['lamp', 40], ['ear', 60], ['board', 30], ['tape', 70], ['candle', 50], ['lamp', 90], ['board', 60], ...Array(6).fill(['home', 40])];
const COMBO = (s, p) => { const out = []; if (p.many === 1) for (let a = 0; a < s.walls; a++) out.push([a]); else for (let a = 0; a < s.walls; a++) for (let b = a + 1; b < s.walls; b++) out.push([a, b]); return out; };
const key = (a) => [...a].sort((x, y) => x - y).join();
function day0(s, p, bel) { const out = []; for (const [k, w] of bel) { const at = k.split(',').map(Number); let sp = [[]]; for (const x of at) sp = sp.flatMap((q) => R.splits(s, p, x).map((v) => [...q, v])); sp = sp.filter((q) => s.rooms.every((r) => R.real(s, p, at, q, r.id) >= 1)); for (const q of sp) out.push({ at, sp: q, w: w / sp.length }); } return out; }
const norm = (h) => { const t = h.reduce((a, b) => a + b.w, 0); if (t <= 0) return null; h.forEach((x) => (x.w /= t)); return h; };
export function house(p, kit, kind, rand, first = true) {
  const s = R.shape(p), [err, wild, forget] = KINDS[kind]; let days = 0, tries = 0, last = [];
  for (;;) {
    tries++; let at = R.hide(s, p, rand, last); last = at; const b = Array(s.walls).fill(0); let boards = R.boardsOf(p, kit), candles = 3 + (kit.candle ? 1 : 0), room = -1, day = 0; let bel = new Map(COMBO(s, p).map((c) => [key(c), 1])), extra = 0; const start = days;
    while (candles > 0) {
      day++; days++; if (day > 60) { if (process.env.WHY) console.log('stuck', kind, p.rows, 'at', at, 'boards', b.join(''), boards, 'room', room, 'light', R.lightOf(p, kit), 'belief', [...bel].sort((x, y) => y[1] - x[1]).slice(0, 4).map((x) => x[0] + ':' + x[1].toFixed(2)).join(' ')); return { days, tries, day, stuck: true }; } if (boards < 2 && day > 1) { boards++; extra++; } let light = R.lightOf(p, kit), noisy = false, from = room; const sp = R.share(s, p, at, rand); let h = norm(day0(s, p, bel)) ?? norm(day0(s, p, new Map(COMBO(s, p).map((c) => [key(c), 1])))); const done = new Set(), mind = kind === 'good' ? 0.03 : 0.12;
      if (rand() < forget) h = norm(day0(s, p, new Map(COMBO(s, p).map((c) => [key(c), 1]))));
      const inWall = (w) => h.reduce((a, x) => a + (x.at.includes(w) ? x.w : 0), 0);
      for (;;) {
        // Board up what is known.
        let acted = false; const order = s.side.map((_, w) => w).filter((w) => !R.sealed(s, b, w)).map((w) => [inWall(w), w]).sort((x, y) => y[0] - x[0]);
        for (const [q, w] of order) { if (q < (kind === 'new' ? 0.7 : 0.8)) break; const open = [0, 1].filter((i) => s.side[w][i] >= 0 && !(b[w] & (1 << i))); if (open.length > boards) continue; const seq = open.sort((i, j) => R.path(s, from, s.side[w][i]) - R.path(s, from, s.side[w][j])); let f = from, c = 0; for (const i of seq) { c += R.nailCost(s, f, s.side[w][i]); f = s.side[w][i]; } if (c > light) continue; light -= c; from = f; boards -= open.length; b[w] = R.shutBits(s, w); acted = true; const hit = at.includes(w); h = norm(h.map((x) => ({ ...x, w: x.w * (x.at.includes(w) === hit ? 1 : 0.0001) }))); break; }
        if (at.every((w) => R.sealed(s, b, w))) return { days, tries, day, late: days - start };
        if (acted) continue;
        const acts = []; for (const r of s.rooms) if (!done.has('m' + r.id)) { const c = R.measureCost(s, from, r.id, kit); if (c <= light) acts.push(['m', r.id, c]); } for (let w = 0; w < s.walls; w++) if (!done.has('k' + w) && !b[w] && !(R.HOUSES.indexOf(p) >= 0 && R.HOUSES.indexOf(p) < 3)) { const c = R.knockCost(s, from, w, kit); if (c <= light) acts.push(['k', w, c]); }
        if (!acts.length) break; let best = null, top = 0.012;
        if (rand() < wild) best = acts[Math.floor(rand() * acts.length)]; else for (const a of acts) { const bins = new Map(); for (const x of h) { const o = a[0] === 'm' ? R.real(s, p, x.at, x.sp, a[1]) : x.at.includes(a[1]) ? 1 : 0; let e = bins.get(o); if (!e) bins.set(o, (e = new Map())); const k = key(x.at); e.set(k, (e.get(k) ?? 0) + x.w); } let H0 = 0; const all = new Map(); for (const e of bins.values()) for (const [k, w] of e) all.set(k, (all.get(k) ?? 0) + w); for (const w of all.values()) H0 -= w * Math.log(w); let H1 = 0; for (const e of bins.values()) { let t = 0; for (const w of e.values()) t += w; for (const w of e.values()) H1 -= w * Math.log(w / t); } const v = (H0 - H1) / (a[2] + (a[0] === 'k' && !kit.ear ? 4 : 0)); if (v > top) { top = v; best = a; } }
        if (!best) break; const [k, i, c] = best; light -= c; done.add(k + i); if (k === 'm') { let v = R.real(s, p, at, sp, i); if (!kit.tape && rand() < err) v += rand() < 0.5 ? 1 : -1; from = i; h = norm(h.map((x) => { const q = R.real(s, p, x.at, x.sp, i); return { ...x, w: x.w * (q === v ? 1 : kit.tape ? 1e-6 : Math.abs(q - v) === 1 ? mind / 2 : 1e-4) }; })) ?? h; } else { from = R.beside(s, from, i); const hit = at.includes(i); if (!kit.ear) noisy = true; h = norm(h.map((x) => ({ ...x, w: x.w * (x.at.includes(i) === hit ? 1 : 1e-6) }))) ?? h; }
      }
      // Sleep where it will most likely not come, and at one end if there is a choice.
      const far = p.move + (noisy ? 1 : 0); let bed = 0, low = 1e9; for (const r of s.rooms) { const risk = h.reduce((a, x) => { const to = move(s, b, x.at, r.id, far); return a + (to.some((w) => R.lost(s, w, r.id)) ? x.w : 0); }, 0), v = risk * 10 + R.path(s, -1, r.id) * 0.01 + (rand() < wild ? rand() * 6 : 0); if (v < low) { low = v; bed = r.id; } }
      room = bed; const was = at; at = move(s, b, at, bed, far); const loud = at.map((w, i) => R.hears(s, w, bed)); bel = new Map(); const tell = (l) => l.map((x) => (HEAR === 2 ? x.side + x.near : HEAR === 1 ? x.side : '')).sort().join();
      const got = tell(loud); for (const x of h) { const to = move(s, b, x.at, bed, far), hit = tell(to.map((w) => R.hears(s, w, bed))) === got; const q = x.w * (hit ? 1 : 0.02); bel.set(key(to), (bel.get(key(to)) ?? 0) + q); } for (const [k, v] of bel) if (v < 1e-7) bel.delete(k);
      if (at.some((w) => R.lost(s, w, bed))) candles--; void was;
    }
  }
}
export function move(s, b, at, room, far) { const out = [...at]; at.forEach((_, i) => { out[i] = R.goes(s, b, out[i], room, far, out.filter((_, j) => j !== i)); }); return out; }
if (ONLY !== undefined) { for (const kind of Object.keys(KINDS)) { let d = 0, t = 0; for (let i = 0; i < RUNS; i++) { const r = house(R.HOUSES[ONLY], R.BARE, kind, R.seeded(i + 1)); d += r.days; t += r.tries; } console.log(kind, (d / RUNS).toFixed(1), (t / RUNS).toFixed(2)); } }
else for (const kind of Object.keys(KINDS)) {
  const days = Array(12).fill(0), tries = Array(12).fill(0); let most = 0, sum = 0, end = 0, stuck = 0;
  for (let n = 0; n < RUNS; n++) { const rand = R.seeded(n * 7 + 3), kit = { ...R.BARE }; let money = 0, shop = [...PRICE], total = 0; for (let i = 0; i < 12; i++) { const r = house(R.HOUSES[i], kit, kind, rand); if (r.stuck) stuck++; days[i] += r.days; tries[i] += r.tries; total += r.days; money += R.pay(i, R.HOUSES[i], r.late ?? r.day) + 8 * (r.tries - 1); while (shop.length && money >= shop[0][1]) { const [w, c] = shop.shift(); money -= c; if (w === 'lamp') kit.lamp++; else if (w === 'board') kit.boards++; else if (w !== 'home') kit[w] = true; } } sum += total; most = Math.max(most, total); end += shop.length; }
  console.log(kind.padEnd(6), 'days', (sum / RUNS).toFixed(1), 'most', most, 'left in shop', (end / RUNS).toFixed(1), 'stuck', stuck, '\n   ', days.map((d, i) => (d / RUNS).toFixed(1) + '/' + R.HOUSES[i].days).join('  '), '\n    tries', tries.map((d) => (d / RUNS).toFixed(2)).join(' '));
}
