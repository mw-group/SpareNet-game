// The fewest days of a road, found by going through everything that can happen, day by day. Only for the workshop:
// check.mjs and make-later.mjs use it, the game does not.
import { FULL, WEEK, type Rules } from './rules';

export interface Found { days: number; /** Where every night is spent, and what lies in the bag then. */ nights: number[]; packs: number[] }
/** Ways that would rob the other one of what he comes for are left out. */
export function fewest(r: Rules, limit: number, trace = false): Found | null {
  const { o, last } = r, spots: number[] = []; for (let i = 1; i < last; i++) if (r.room(i)) spots.push(i);
  const mul: number[] = [], rooms = spots.map((s) => r.room(s) + 1); let all = 1; for (const n of rooms) { mul.push(all); all *= n; }
  const P = r.size + 1, A = last + 1, S = P * A * 3, N = all * S, slot = Array.from({ length: A }, (_, i) => spots.indexOf(i)), b = r.begin();
  const digits = new Uint8Array(all * spots.length); for (let g = 0; g < all; g++) for (let k = 0; k < spots.length; k++) digits[g * spots.length + k] = Math.floor(g / mul[k]) % rooms[k];
  const D = (g: number, k: number): number => digits[g * spots.length + k], id = (g: number, d: number, a: number, p: number): number => g * S + (d * A + a) * P + p;
  let now = new Uint8Array(N), next = new Uint8Array(N); const past: Uint8Array[] = [];
  now[id(spots.reduce((s, c, k) => s + b.lies[c] * mul[k], 0), 0, 0, 0)] = 1;
  const turn = (day: number): Int32Array | null => {
    const crow = day % WEEK === 0 && spots.some((c) => r.crows(c)), com = (o.comes ?? []).filter((v) => v[0] === day + 1); if (!crow && !com.length) return null;
    return Int32Array.from({ length: all }, (_, g) => { const v = spots.map((_c, k) => D(g, k)); if (crow) spots.forEach((c, k) => { if (r.crows(c) && v[k]) v[k]--; }); for (const [, at, n] of com) { const k = slot[at]; v[k] = Math.min(FULL, v[k] + n); if (v[k] < 0) return -1; } return v.reduce((s, x, k) => s + x * mul[k], 0); });
  };
  for (let day = 1; day <= limit; day++) {
    if (trace) past.push(now.slice()); next.fill(0); const wind = r.windy(day), change = turn(day), free = wind && r.good === 'tent', rest = limit - day; let won = -1; const need = spots.map((c) => r.need(c, day));
    for (let g = 0; g < all; g++) for (let d = 0; d < 3; d++) for (let a = 0; a <= last; a++) {
      const base = id(g, d, a, 0); let any = false; for (let p = 0; p < P; p++) if (now[base + p]) { any = true; break; } if (!any) continue;
      const k = slot[a], here = k < 0 ? 0 : D(g, k), hold = k < 0 ? 0 : rooms[k] - 1;
      for (let e = d; ; e = 1) {
        const most = r.size - (e === 1 ? o.size : 0);
        for (let q = 0; q <= most; q++) {
          // Which bags can be turned into q here?
          let ok = a === 0; if (!ok) for (let p = 0; p < P && !ok; p++) if (now[base + p]) { const lie = here + p - q; ok = k < 0 ? p === q : lie >= 0 && lie <= hold; if (ok && k >= 0) { mark(g + (p - q) * mul[k], q, e); ok = false; } }
          if (ok) mark(g, q, e);
        }
        if (a !== 0 || d === 2 || e === 1) break;
      }
      function mark(g2: number, q: number, e: number): void {
        const left = free ? q : q - 1; if (left < 0) return; const h = change ? change[g2] : g2; if (h < 0) return;
        for (let by = wind ? 0 : -1; by <= (wind ? 0 : 1); by++) { const to = a + by; if (to < 0 || to > last) continue; const f = to === last && e === 1 ? 2 : e; if ((f === 2 ? to : 2 * last - to + (e === 0 ? 2 * to : 0)) > rest) continue; next[id(h, f, to, left)] = 1; if (to === 0 && f === 2 && need.every((v, k2) => D(h, k2) >= v)) won = id(h, f, to, left); }
      }
    }
    [now, next] = [next, now];
    if (won >= 0) return trace ? { days: day, ...back(won, day) } : { days: day, nights: [], packs: [] };
  }
  return null;

  /** Walks the days backwards from the end that was found. */
  function back(end: number, days: number): { nights: number[]; packs: number[] } {
    const nights = [0], packs = [end % P]; let at = end;
    for (let day = days; day >= 1; day--) {
      const layer = past[day - 1], change = turn(day), wind = r.windy(day), free = wind && r.good === 'tent', p1 = at % P, a1 = Math.floor(at / P) % A, d1 = Math.floor(at / P / A) % 3, g1 = Math.floor(at / S); let was = -1;
      const from = change ? Array.from({ length: all }, (_, g) => g).filter((g) => change[g] === g1) : [g1];
      for (const by of wind ? [0] : [0, -1, 1]) { const a = a1 - by; if (a < 0 || a > last || was >= 0) continue; const q = free ? p1 : p1 + 1;
        for (const g of from) for (const e of d1 === 2 && a1 === last ? [2, 1] : [d1]) { if (q > r.size - (e === 1 ? o.size : 0) || was >= 0) continue; const k = slot[a];
          for (const d of a === 0 && e < 2 ? [0, 1] : [e]) for (let p = 0; p < P && was < 0; p++) { const h = a === 0 || k < 0 ? g : g + (q - p) * mul[k]; if (a !== 0 && k < 0 && p !== q) continue; if (a !== 0 && k >= 0) { const w = D(g, k) + q - p; if (w < 0 || w >= rooms[k]) continue; } if (layer[id(h, d, a, p)]) was = id(h, d, a, p); } } }
      if (was < 0) throw new Error('lost the way back'); at = was; nights.push(Math.floor(at / P) % A); packs.push(at % P);
    }
    return { nights: nights.reverse(), packs: packs.reverse() };
  }
}
