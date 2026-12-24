// Roads without end, on which somebody has left food before: three ways of dealing with it, in turn. The same number
// gives the same road to everybody. Every road is gone through completely before it is offered.
import { Rules, type Road } from './rules';
import { fewest } from './solve';

/** 0 give back what you use, 1 he put it in the wrong place, 2 he is two days ahead. */
export type Kind = 0 | 1 | 2;
export const kindOf = (n: number): Kind => n % 3 as Kind;
function dice(seed: number): (n: number) => number { let s = seed * 2654435761 >>> 0 || 1; const next = (): number => { s = s + 0x6d2b79f5 >>> 0; let t = s; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296; }; next(); return (n) => Math.floor(next() * n); }

function draft(n: number, seed: number): Road | null {
  const d = dice(seed), kind = kindOf(n), long = 4 + d(3) + (n > 5 ? 1 : 0), way = ['c']; for (let i = 1; i < long; i++) way.push('hhlrr'[d(5)]); way.push('e'); const w = way.join('');
  const stores = way.flatMap((p, i) => p === 'h' || p === 'l' ? [i] : []), caves = stores.filter((i) => way[i] === 'h'); if (caves.length < 2 || stores.length > 3 || /rrr/.test(w) || (w.match(/l/g)?.length ?? 0) > 1) return null;
  const cap = 6 + d(3), size = 1 + d(2), wind: number[] = []; for (let i = d(3); i > 0; i--) wind.push(4 + d(12)); const o: Road = { way: w, cap: cap, size: size, wind: [...new Set(wind)].sort((a, b) => a - b) }, zero = way.map(() => 0);
  const far = caves[caves.length - 1], near = caves[0], some = 2 + d(3);
  if (kind === 0) { const s = zero.slice(); s[far] = some; if (d(2)) s[near] = 1 + d(2); o.start = s; o.goal = s.slice(); }
  else if (kind === 1) { const s = zero.slice(), g = zero.slice(), out = d(2) === 0; s[out ? near : far] = some; g[out ? far : near] = some; if (d(2)) { s[out ? far : near] = 1; g[out ? near : far] = 1; } o.start = s; o.goal = g; }
  else { const a = 1 + near + d(2), s = zero.slice(); s[near] = 1 + d(2); o.start = s; const b = a + (far - near) * 2 + d(3); o.comes = [[a, near, some], [b, far, some], [b + 5 + d(4), far, -some], [b + 8 + d(4) + 3, near, -Math.min(some, 2)]]; }
  return o;
}
/** Finds road number n (from 0). `rest` is called now and then, so that the picture does not stand still. */
export async function later(n: number, rest: () => Promise<void>): Promise<{ road: Road; few: number }> {
  for (let seed = n * 7919 + 11; ; seed += 104729) {
    const o = draft(n, seed); if (!o) continue; await rest();
    const f = fewest(new Rules(o), 32); if (!f || f.days < 12) continue; await rest();
    // It must matter that somebody was here: alone it takes longer, and not everything is over in a few steps.
    const alone = fewest(new Rules({ way: o.way, cap: o.cap, size: o.size, wind: o.wind }), f.days + (kindOf(n) === 1 ? 0 : 1)); if (kindOf(n) !== 1 && alone || kindOf(n) === 1 && alone?.days === f.days) continue;
    return { road: o, few: f.days };
  }
}