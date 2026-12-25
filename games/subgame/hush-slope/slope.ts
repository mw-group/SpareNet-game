// The slope without any picture: what each square still bears, who stands where, what one step or one whistle does, and a
// searcher that finds a way to bring everybody down. All of it is plain data; nothing here is left to chance.
export type Ground = 'snow' | 'hard' | 'tree' | 'rock' | 'ice' | 'hut' | 'foot';
export interface Cell { g: Ground; n: number }
/** `at`: waiting in the snow, on somebody's back, resting at the hut, down by the fire, or down with a hurt leg. */
export interface Lost { r: number; c: number; w: number; at: 'snow' | 'back' | 'hut' | 'fire' | 'hurt'; legs: number }
export interface Helper { k: number; r: number; c: number; load: number; out: boolean; fresh: boolean; half: boolean }
export interface Gear { whistle: number; pole: number; board: number; team: number }
export interface Plan { h: number; w: number; lo: number; hi: number; lost: number; steps: number; need: number; /** A hill written by hand: digits, T a tree, letters for those who wait. */ map?: string[]; land?: 'track' | 'trees' | 'poles' | 'sun' | 'gully' | 'tents' | 'fog' | 'ridge' | 'ice' | 'wind' | 'hut' | 'echo' | 'cabin' }
export interface State { cells: Cell[]; lost: Lost[]; team: Helper[]; steps: number; used: number; whistles: number; poles: number }
export interface Slide { cells: number[]; helpers: number[]; lost: number[] }

export const BARE: Gear = { whistle: 0, pole: 0, board: 0, team: 0 };
export function dice(seed: number): () => number { let a = (seed * 2654435761) >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const DIRS: [number, number][] = [[-1, 0], [0, 1], [0, -1], [1, 0]];

/** Row 0 is the top, row h-1 the foot, which always holds. */
export function lay(p: Plan, seed: number, gear: Gear): State {
  const r = dice(seed), cells: Cell[] = [], at = (y: number, x: number): Cell => cells[y * p.w + x], snow = p.h - 1, mid = (p.w - 1) / 2;
  for (let y = 0; y < p.h; y++) for (let x = 0; x < p.w; x++) { const low = r() < 0.3, v = p.lo + Math.floor((low ? r() * 0.4 : 0.25 + r() * 0.75) * (p.hi - p.lo + 0.999)), extra = r(); cells.push(y === snow ? { g: 'foot', n: 0 } : { g: 'snow', n: Math.min(p.hi, v) + (gear.board === 1 ? (extra < 0.75 ? 1 : 0) : gear.board === 2 ? 1 + (extra < 0.5 ? 1 : 0) : 0) }); }
  const put = (g: Ground, y: number, x: number): void => { at(y, x).g = g; at(y, x).n = 0; }, pick = (a: number, b: number): number => a + Math.floor(r() * (b - a + 1));
  if (p.land === 'track') { let x = pick(1, p.w - 2); for (let y = snow - 1; y > 0; y--) { at(y, x).n = Math.max(2, at(y, x).n - 2); if (r() < 0.4) x = Math.max(0, Math.min(p.w - 1, x + (r() < 0.5 ? -1 : 1))); } }
  if (p.land === 'trees') for (const x of [1, 3, 5]) put('tree', pick(3, snow - 2), x);
  if (p.land === 'poles') for (const x of [1, 5]) { const y = pick(2, snow - 3); put('rock', y, x); for (const d of [-1, 1]) if (x + d >= 0 && x + d < p.w) put('hard', y, x + d); }
  if (p.land === 'gully') for (let y = 0; y < snow; y++) { if (y < snow - 1 && y % 3 !== 1) { put('rock', y, 0); if (y % 2) put('rock', y, p.w - 1); } }
  if (p.land === 'ridge') for (let y = 1; y < snow - 1; y++) put('rock', y, Math.round(mid));
  if (p.land === 'ice') for (let k = 0; k < 6; k++) put('ice', 2 + k, Math.max(0, Math.min(p.w - 1, Math.round(mid) + (k % 2 ? 1 : 0) + (k > 3 ? -2 : 0))));
  if (p.land === 'hut' || p.land === 'cabin') put('hut', p.land === 'hut' ? Math.floor(snow / 2) : 1, Math.round(mid));
  const lost: Lost[] = [], cols = Array.from({ length: p.w }, (_, x) => x).filter((x) => p.land !== 'cabin' || Math.abs(x - mid) > 1); for (let k = cols.length - 1; k > 0; k--) { const j = Math.floor(r() * (k + 1)); [cols[k], cols[j]] = [cols[j], cols[k]]; }
  const spots: [number, number][] = []; const own = p.land === 'cabin' ? 3 : 0;
  for (let i = 0; i < own; i++) spots.push([1, Math.round(mid) + [0, -1, 1][i]]);
  for (let i = spots.length; i < p.lost; i++) { const j = i - own, m = p.lost - own; if (p.land === 'tents' && i % 2) { spots.push([Math.min(snow - 2, spots[i - 1][0] + 3 + Math.floor(r() * 2)), spots[i - 1][1]]); continue; } const x = cols[j % cols.length], t = m === 1 ? 0.35 : j / (m - 1), y = Math.round((1 - t) * (snow - 3) * 0.85 + t * (p.h > 9 ? 1 : 1.5)); spots.push([Math.max(0, Math.min(snow - 2, y)), x]); }
  spots.forEach(([y, x], i) => { if (at(y, x).g !== 'snow' && at(y, x).g !== 'hut') { const q = [1, -1, 2, -2].find((d) => at(y, x + d)?.g === 'snow' && x + d >= 0 && x + d < p.w && !spots.some((z, m) => m !== i && z[0] === y && z[1] === x + d)); if (q !== undefined) x += q; else { at(y, x).g = 'snow'; at(y, x).n = p.hi; } spots[i] = [y, x]; } at(y, x).n = Math.max(at(y, x).n, 6); lost.push({ r: y, c: x, w: i === p.lost - 1 && p.lost > 2 ? 4 : 3, at: at(y, x).g === 'hut' && p.land === 'hut' ? 'snow' : 'snow', legs: i < own ? 3 : 0 }); });
  if (p.map) { lost.length = 0; p.map.forEach((row, y) => [...row].forEach((ch, x) => { const q = at(y, x); q.g = ch === 'T' ? 'tree' : 'snow'; q.n = ch === 'T' ? 0 : +ch || 6; if (ch >= 'a') lost.push({ r: y, c: x, w: 3, at: 'snow', legs: 0 }); })); }
  const n = 3 + gear.team, team = Array.from({ length: n }, (_, k): Helper => ({ k, r: snow, c: Math.round(((k + 0.5) / n) * p.w - 0.5), load: -1, out: false, fresh: true, half: false }));
  return { cells, lost, team, steps: p.steps, used: 0, whistles: 3 + gear.whistle, poles: gear.pole };
}

export class Slope {
  readonly p: Plan; s: State;
  constructor(p: Plan, s: State) { this.p = p; this.s = s; }
  copy(): Slope { const { s } = this; return new Slope(this.p, { ...s, cells: s.cells.map((c) => ({ ...c })), lost: s.lost.map((l) => ({ ...l })), team: s.team.map((t) => ({ ...t })) }); }
  cell(r: number, c: number): Cell | undefined { return c < 0 || c >= this.p.w || r < 0 || r >= this.p.h ? undefined : this.s.cells[r * this.p.w + c]; }
  /** Somebody who still lies in the snow of this square. */
  waiting(r: number, c: number): number { return this.s.lost.findIndex((l) => l.r === r && l.c === c && (l.at === 'snow' || l.at === 'hut')); }
  /** What a step into this square takes away. Helper 0 walks his first step without weight, helper 1 carries lightly. */
  weight(t: Helper, r: number, c: number, load = t.load, fresh = t.fresh): number { const q = this.cell(r, c)!; if (q.g !== 'snow') return 0; return load >= 0 ? (t.k === 1 ? 2 : this.s.lost[load].w) : t.k === 0 && fresh ? 0 : 2; }
  /** Steps of the day that one step costs. */
  cost(t: Helper, r: number, c: number): number { const wind = this.p.land === 'wind' && r < 2 ? 2 : 1; if (t.k === 4 && this.cell(r, c)!.g !== 'snow') return t.half ? 0 : wind; return wind; }
  open(t: Helper, r: number, c: number, load = t.load): boolean { const q = this.cell(r, c); return !!q && q.g !== 'tree' && q.g !== 'rock' && !(q.g === 'ice' && load >= 0); }
  /** The squares that slide when this one breaks: down to the foot, or to a tree. */
  run(r: number, c: number): number[] { const l: number[] = []; for (let y = r; y < this.p.h - 1; y++) { const q = this.cell(y, c)!; if (q.g === 'tree' || q.g === 'rock') break; if (q.g !== 'hut') l.push(y * this.p.w + c); } return l; }
  inRun(l: number[]): number[] { return this.s.lost.map((q, i) => (q.at === 'snow' && this.cell(q.r, q.c)!.g !== 'hut' && l.includes(q.r * this.p.w + q.c) ? i : -1)).filter((i) => i >= 0); }
  private slide(r: number, c: number): Slide { const cells = this.run(r, c), lost = this.inRun(cells), helpers: number[] = []; for (const i of lost) this.s.lost[i].at = 'hurt'; this.s.team.forEach((t, k) => { if (!t.out && cells.includes(t.r * this.p.w + t.c)) { helpers.push(k); t.out = true; t.r = this.p.h - 1; if (t.load >= 0) { this.s.lost[t.load].at = 'hurt'; lost.push(t.load); t.load = -1; } } }); for (const i of cells) { this.s.cells[i].g = 'hard'; this.s.cells[i].n = 0; } return { cells, helpers, lost }; }
  private tick(n: number): void { const { s, p } = this; for (let i = 0; i < n; i++) { s.used++; s.steps--; if (p.land === 'sun' && s.used % 20 === 0) for (let y = 0; y < p.h - 1; y++) for (let x = Math.ceil(p.w / 2); x < p.w; x++) { const q = this.cell(y, x)!; if (q.g === 'snow' && q.n > 1) q.n--; } } }
  get over(): boolean { const { s } = this; return s.steps <= 0 || s.lost.some((l) => l.at === 'hurt') || s.lost.every((l) => l.at === 'fire') || s.team.every((t) => t.out); }
  get down(): number { return this.s.lost.filter((l) => l.at === 'fire').length; }
  /** Enough people are down, and whoever is still up is not alone in the night. */
  get won(): boolean { const { s, p } = this, left = s.lost.length - this.down; return !s.lost.some((l) => l.at === 'hurt') && this.down >= p.need && (left === 0 || (left === 1 && s.team.some((t) => !t.out))); }
  step(k: number, r: number, c: number): Slide | null {
    const { s } = this, t = s.team[k]; if (t.out || Math.abs(t.r - r) + Math.abs(t.c - c) !== 1 || !this.open(t, r, c)) return null; const q = this.cell(r, c)!, w = this.weight(t, r, c), n = this.cost(t, r, c); if (t.k === 4) t.half = q.g !== 'snow' ? !t.half : false; t.r = r; t.c = c; t.fresh = false; this.tick(n);
    if (q.g === 'snow') { q.n -= w; if (q.n <= 0) return this.slide(r, c); }
    if (t.load < 0) { const i = this.waiting(r, c); if (i >= 0 && q.g !== 'foot') { t.load = i; s.lost[i].at = 'back'; } } else { s.lost[t.load].r = r; s.lost[t.load].c = c; }
    if (q.g === 'foot' && t.load >= 0) { s.lost[t.load].at = 'fire'; t.load = -1; } return null;
  }
  /** Leaves the one on his back at the hut. */
  rest(k: number): boolean { const t = this.s.team[k]; if (t.load < 0 || this.cell(t.r, t.c)?.g !== 'hut') return false; this.s.lost[t.load].at = 'hut'; t.load = -1; return true; }
  /** Those from the cabin can walk three steps themselves; each step weighs two. */
  walk(i: number, r: number, c: number): Slide | null { const l = this.s.lost[i], q = this.cell(r, c); if (!q || l.legs <= 0 || l.at !== 'snow' || Math.abs(l.r - r) + Math.abs(l.c - c) !== 1 || q.g === 'tree' || q.g === 'rock' || this.waiting(r, c) >= 0) return null; l.r = r; l.c = c; l.legs--; this.tick(1); if (q.g === 'foot') { l.at = 'fire'; return null; } if (q.g === 'snow') { q.n -= 2; if (q.n <= 0) return this.slide(r, c); } return null; }
  /** Why no whistle may be blown here, or null. Fourth helper only: over the ridge. */
  mute(r: number, c: number): 'none' | 'snow' | 'lost' | 'team' | 'ridge' | null { const { s, p } = this, q = this.cell(r, c); if (s.whistles <= 0) return 'none'; if (!q || q.g !== 'snow') return 'snow'; const run = this.run(r, c); if (this.inRun(run).length) return 'lost'; if (s.team.some((t) => !t.out && run.includes(t.r * p.w + t.c))) return 'team'; if (p.land === 'ridge' && !s.team.some((t) => t.k === 3 && !t.out)) { const m = Math.round((p.w - 1) / 2), side = Math.sign(c - m); if (!s.team.some((t) => !t.out && Math.sign(t.c - m) * side >= 0)) return 'ridge'; } return null; }
  whistle(r: number, c: number): Slide | null {
    const { s, p } = this; if (this.mute(r, c)) return null; s.whistles--; this.tick(1); const q = this.cell(r, c)!; q.n -= 3; let out = q.n <= 0 ? this.slide(r, c) : null;
    if (p.land === 'echo') { const x = p.w - 1 - c, e = this.cell(r, x)!; if (x !== c && e.g === 'snow') { e.n -= 2; if (e.n <= 0) { if (this.inRun(this.run(r, x)).length) e.n = 1; else { const more = this.slide(r, x); out = out ? { cells: [...out.cells, ...more.cells], helpers: [...out.helpers, ...more.helpers], lost: [...out.lost, ...more.lost] } : more; } } } } return out;
  }
  canPole(r: number, c: number): boolean { const q = this.cell(r, c); return this.s.poles > 0 && q?.g === 'snow' && this.s.team.some((t) => !t.out && Math.abs(t.r - r) + Math.abs(t.c - c) <= 1); }
  pole(r: number, c: number): boolean { if (!this.canPole(r, c)) return false; this.s.poles--; this.cell(r, c)!.n += 5; return true; }

  /** The way with the fewest steps that breaks nothing if there is one; thin squares count a little more. `care` 0 to 1. */
  /** `r` -1: to any square of the foot. */
  way(k: number, r: number, c: number, load = this.s.team[k].load, care = 0.3): number[] | null {
    const { p } = this, t = this.s.team[k], start = t.r * p.w + t.c, size = p.w * p.h, base = (p.h - 1) * p.w, goal = r * p.w + c, dist = new Float64Array(size).fill(1e9), prev = new Int16Array(size).fill(-1), done = new Uint8Array(size), open = [start]; dist[start] = 0; let end = -1;
    while (open.length) { let m = 0; for (let i = 1; i < open.length; i++) if (dist[open[i]] < dist[open[m]]) m = i; const u = open[m]; open[m] = open[open.length - 1]; open.pop(); if (done[u]) continue; if (r < 0 ? u >= base : u === goal) { end = u; break; } done[u] = 1; const y = Math.floor(u / p.w), x = u % p.w; for (const [a, b] of DIRS) { const Y = y + a, X = x + b, v = Y * p.w + X; if (!this.open(t, Y, X, load) || done[v]) continue; const q = this.s.cells[v], left = q.n - this.weight(t, Y, X, load, u === start && t.fresh), e = dist[u] + this.cost(t, Y, X) + (q.g === 'snow' ? (left <= 0 ? 60 : care * (left < 3 ? 1.5 : left < 5 ? 0.5 : 0)) : 0) + 0.001 * a; if (e < dist[v]) { dist[v] = e; prev[v] = u; open.push(v); } } }
    if (end < 0) return null; const l: number[] = []; for (let u = end; u !== start; u = prev[u]) l.unshift(u); return l;
  }
  safe(k: number, way: number[], load = this.s.team[k].load): boolean { const t = this.s.team[k], seen = new Map<number, number>(); let first = t.fresh; for (const v of way) { const q = this.s.cells[v], w = this.weight(t, Math.floor(v / this.p.w), v % this.p.w, load, first); first = false; if (q.g !== 'snow') continue; const n = (seen.get(v) ?? 0) + w; if (q.n - n <= 0) return false; seen.set(v, n); } return true; }
}

export interface Act { a: 'go' | 'whistle' | 'pole'; k: number; r: number; c: number; way?: number[] }
export interface Skill { care: number; whistles: number; slip: number; tries: number }
/** One player who looks at the whole slope: fetches those he can fetch without breaking anything, brings down empty columns
 *  when that opens a way, props a square up when nothing else helps. Returns what he did. */
export function rescue(v: Slope, k: Skill, r: () => number): Act[] {
  const acts: Act[] = [], { p } = v, foot = p.h - 1;
  const trip = (t: Helper, i: number): { up: number[]; back: number[]; cost: number } | null => { const l = v.s.lost[i], up = v.way(t.k, l.r, l.c, -1, k.care * (0.6 + r() * 0.8)); if (!up || !v.safe(t.k, up, -1)) return null; const w = v.copy(); for (const u of up) w.step(t.k, Math.floor(u / p.w), u % p.w); if (w.s.team[t.k].load !== i) return null; const b = w.way(t.k, -1, 0, i, k.care), best = b && w.safe(t.k, b, i) ? b : null; return best ? { up, back: best, cost: [...up, ...best].reduce((n, u) => n + v.cost(t, Math.floor(u / p.w), u % p.w), 0) } : null; };
  const fetch = (): boolean => { let b: { t: Helper; i: number; q: { up: number[]; back: number[]; cost: number }; v: number } | null = null; v.s.lost.forEach((l, i) => { if (l.at !== 'snow' && l.at !== 'hut') return; for (const t of v.s.team) { if (t.out) continue; const q = trip(t, i); if (q && q.cost <= v.s.steps) { const s = q.cost * (0.75 + r() * 0.5) - (l.r / p.h) * 4; if (!b || s < b.v) b = { t, i, q, v: s }; } } }); const g = b as { t: Helper; i: number; q: { up: number[]; back: number[] } } | null; if (!g) return false; for (const way of [g.q.up, g.q.back]) { acts.push({ a: 'go', k: g.t.k, r: Math.floor(way[way.length - 1] / p.w), c: way[way.length - 1] % p.w, way }); for (const u of way) v.step(g.t.k, Math.floor(u / p.w), u % p.w); } return true; };
  let guard = 0; while (!v.over && guard++ < 40) {
    if (v.s.whistles > 0 && r() < k.whistles) { // Brings down the longest empty column that costs least and lies near somebody.
      const list: { r: number; c: number; v: number }[] = []; for (let c = 0; c < p.w; c++) for (let y = 0; y < foot - 2; y++) { const q = v.cell(y, c)!; if (q.g !== 'snow' || v.mute(y, c)) continue; const n = Math.ceil(q.n / 3); if (n > v.s.whistles || n > 2) continue; const len = v.run(y, c).filter((u) => v.s.cells[u].g === 'snow').length, near = v.s.lost.filter((l) => l.at === 'snow' && Math.abs(l.c - c) < 3 && l.r >= y - 2).length; if (len > 2 && near) list.push({ r: y, c, v: len / (n + 0.4) + near * 0.8 + r() * 2.5 }); }
      list.sort((a, b) => b.v - a.v); const g = list[0]; if (g) { while (v.cell(g.r, g.c)!.g === 'snow' && v.s.whistles > 0 && !v.over && !v.mute(g.r, g.c)) { acts.push({ a: 'whistle', k: 0, r: g.r, c: g.c }); v.whistle(g.r, g.c); } continue; }
    }
    if (fetch()) continue;
    if (v.s.poles > 0) { let done = false; for (const t of v.s.team) { if (t.out || t.r !== foot) continue; for (let c = 0; c < p.w && !done; c++) { const q = v.cell(foot - 1, c)!; if (q.g === 'snow' && q.n < 6 && r() < 0.5) { const way = v.way(t.k, foot, c); if (way && way.length < v.s.steps) { if (way.length) acts.push({ a: 'go', k: t.k, r: foot, c, way }); for (const u of way) v.step(t.k, foot, u % p.w); acts.push({ a: 'pole', k: t.k, r: foot - 1, c }); v.pole(foot - 1, c); done = true; } } } if (done) break; } if (done) continue; }
    if (v.s.whistles > 0 && k.whistles > 0) { const l: [number, number][] = []; for (let c = 0; c < p.w; c++) for (let y = 0; y < foot; y++) if (!v.mute(y, c) && v.cell(y, c)!.n <= 3) l.push([y, c]); if (l.length) { const g = l[Math.floor(r() * Math.min(l.length, 6))]; acts.push({ a: 'whistle', k: 0, r: g[0], c: g[1] }); v.whistle(g[0], g[1]); continue; } }
    break;
  }
  return acts;
}
/** Tries many plays and keeps the best: everybody down, then the fewest steps. */
export function best(p: Plan, start: State, tries: number, seed: number, stop = false): { acts: Act[]; saved: number; steps: number } { let out = { acts: [] as Act[], saved: -1, steps: 1e9 }; const r = dice(seed); for (let i = 0; i < tries; i++) { const v = new Slope(p, start).copy(), acts = rescue(v, { care: r() * 1.4, whistles: 0.2 + r() * 0.8, slip: 0, tries: 1 }, r), saved = v.s.lost.some((l) => l.at === 'hurt') ? -1 : v.down; if (saved > out.saved || (saved === out.saved && v.s.used < out.steps)) out = { acts, saved, steps: v.s.used }; if (stop && saved === p.lost) break; } return out; }
