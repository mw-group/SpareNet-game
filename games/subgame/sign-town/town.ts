// The rules of the town, without a picture. People walk on and on; signs turn them; walls turn them to the right.
// The same signs always give the same day: a whole day is reckoned in advance and kept, so that it can be shown, wound back and compared.

export type Item = 'B' | 'M' | 'E' | 'L' | 'P' | 'T' | 'F' | 'C' | 'W' | 'K' | 'O';
export const ITEMS: Item[] = ['B', 'M', 'E', 'L', 'P', 'T', 'F', 'C', 'W', 'K', 'O'];
/** Whom a sign speaks to: everybody, empty hands, taking turns, or whoever carries this thing. */
export type Who = '*' | '0' | '%' | Item;
/** 0 up, 1 right, 2 down, 3 left. */
export type Dir = 0 | 1 | 2 | 3;
export interface Sign { who: Who; dir: Dir }
export type Signs = Record<number, Sign>;
/** Ordinary; turns left at walls; stops to greet; a goose; wears the mayor's hat. */
export type Kind = 'n' | 'left' | 'greet' | 'goose' | 'hat';
export interface Person { x: number; y: number; d: Dir; kind?: Kind }
export interface Job { w: number; h: number; /** '#' house, '~' pond, '=' bridge, '.' road. */ map: string[]; src: { item: Item; k: number }[]; dst: { item: Item; k: number; need: number }[]; people: Person[]; /** Signs of the mayor that cannot be moved. */ fixed?: Signs }
export const DAY = 240;
export const DX = [0, 1, 0, -1], DY = [-1, 0, 1, 0];
export const solid = (j: Job, x: number, y: number): boolean => x < 0 || y < 0 || x >= j.w || y >= j.h || j.map[y][x] === '#' || j.map[y][x] === '~';

/** Why somebody turned in this step. */
export type Why = '' | 'sign' | 'wall' | 'folk' | 'shrug' | 'hat';
export interface At { k: number; d: Dir; c: Item | null; why: Why; 
  /** Nodded at a sign that spoke to them. */ read: boolean; /** Carried a thing home, or took one, in this step. */ did: '' | 'take' | 'give'; to: number }
export interface Day { /** at[step][person]; at[0] is the morning. */ at: At[][]; /** got[step][door] */ got: number[][]; /** How many have walked off each taking-turns sign: turns[step][cell]. */ turns: Record<number, number>[]; done: boolean }
export interface Bend { /** Other orders and no rest after passing: only for the checks. */ back?: boolean; quick?: boolean }

export function live(j: Job, own: Signs, bend: Bend = {}, steps = DAY): Day {
  const signs: Signs = { ...own, ...j.fixed }, W = j.w, folk = j.people.map((p) => ({ x: p.x, y: p.y, d: p.d, c: null as Item | null, rest: 0, kind: p.kind ?? 'n' })), order = folk.map((_, i) => i); if (bend.back) order.reverse();
  const cell = (p: { x: number; y: number }): number => p.y * W + p.x, seat = new Map<number, number>(); folk.forEach((p, i) => seat.set(cell(p), i));
  const turns: Record<number, number> = {}, got = j.dst.map(() => 0), out: Day = { at: [folk.map((p) => ({ k: cell(p), d: p.d, c: null, why: '', read: false, did: '', to: -1 }))], got: [[...got]], turns: [{}], done: false }; let still = 0;
  for (let s = 0; s < steps; s++) {
    const now: At[] = folk.map((p) => ({ k: 0, d: p.d, c: null, why: '', read: false, did: '', to: -1 })); let moved = false;
    const land = (i: number): void => { const p = folk[i], k = cell(p); if (p.kind === 'goose') return; if (!p.c) { const f = j.src.find((q) => q.k === k); if (f) { p.c = f.item; now[i].did = 'take'; } } else { const t = j.dst.findIndex((q) => q.k === k && q.item === p.c); if (t >= 0) { p.c = null; got[t]++; now[i].did = 'give'; now[i].to = t; } } };
    for (const i of order) {
      const p = folk[i]; if (s < p.rest) continue; const k = cell(p), g = p.kind === 'goose' ? undefined : signs[k]; let d: Dir = p.d, counts = false, why: Why = '';
      const boss = p.kind === 'n' ? folk.find((q) => q.kind === 'hat' && Math.abs(q.x - p.x) + Math.abs(q.y - p.y) <= 2) : undefined;
      if (boss) { if (d !== boss.d) why = 'hat'; d = boss.d; }
      else if (g) { if (g.who === '*' || (g.who === '0' && !p.c) || g.who === p.c) { if (d !== g.dir) why = 'sign'; d = g.dir; now[i].read = true; } else if (g.who === '%') { counts = true; now[i].read = true; if (((turns[k] ?? 0) + 1) % 2 === 0) { if (d !== g.dir) why = 'sign'; d = g.dir; } } }
      let n = 0; while (solid(j, p.x + DX[d], p.y + DY[d]) && n++ < 4) { d = ((d + (p.kind === 'left' ? 3 : 1)) % 4) as Dir; why = 'wall'; } if (n >= 4) continue;
      const x = p.x + DX[d], y = p.y + DY[d], to = y * W + x, other = seat.get(to);
      if (other !== undefined) {
        const o = folk[other], goose = p.kind === 'goose' && o.kind !== 'goose';
        if (!goose && o.d !== (d + 2) % 4) continue;
        if (!goose && (j.map[p.y][p.x] === '=' || j.map[y][x] === '=')) { p.d = ((d + 2) % 4) as Dir; now[i].why = 'folk'; moved = true; continue; }
        [p.x, o.x] = [o.x, p.x]; [p.y, o.y] = [o.y, p.y]; seat.set(to, i); seat.set(k, other); p.d = d; if (counts) turns[k] = (turns[k] ?? 0) + 1;
        const rest = s + (bend.quick ? 1 : 2) + (p.kind === 'greet' || o.kind === 'greet' ? 2 : 0); if (!goose) p.rest = rest; if (o.kind !== 'goose' || !goose) o.rest = rest; now[i].why = why || 'folk'; now[other].why = 'folk'; moved = true; land(i); land(other); continue;
      }
      if (counts) turns[k] = (turns[k] ?? 0) + 1; seat.delete(k); seat.set(to, i); p.x = x; p.y = y; p.d = d; now[i].why = why; moved = true; land(i);
    }
    // Nobody moved for twenty steps: the first one shrugs and turns round.
    still = moved ? 0 : still + 1; if (still >= 20) { const i = order.find((q) => folk[q].kind !== 'goose'); if (i !== undefined) { folk[i].d = ((folk[i].d + 2) % 4) as Dir; now[i].why = 'shrug'; } still = 0; }
    folk.forEach((p, i) => { now[i].k = cell(p); now[i].d = p.d; now[i].c = p.c; }); out.at.push(now); out.got.push([...got]); out.turns.push({ ...turns });
  }
  out.done = j.dst.length > 0 && j.dst.every((t, i) => got[i] >= t.need); return out;
}
export const last = (d: Day): number[] => d.got[d.got.length - 1];
/** The step in which the lamp of this door was lit, or -1. */
export const litAt = (j: Job, d: Day, door: number): number => d.got.findIndex((g) => g[door] >= j.dst[door].need);
/** The first moment at which a door is behind its time: a share of the day for every piece, and forty steps of patience. */
export function lateAt(j: Job, d: Day): { step: number; door: number } | null { let best: { step: number; door: number } | null = null; j.dst.forEach((t, i) => { for (let n = 1; n <= t.need; n++) { const step = Math.min(DAY, Math.round(40 + ((DAY - 40) * n) / t.need)); if (d.got[step][i] < n) { if (!best || step < best.step) best = { step, door: i }; break; } } }); return best; }
/** The first step in which two days are not the same, and who went another way. */
export function apart(a: Day, b: Day): { step: number; who: number } | null { for (let s = 1; s < a.at.length; s++) for (let i = 0; i < a.at[s].length; i++) if (a.at[s][i].k !== b.at[s][i].k) return { step: s, who: i }; return null; }

// ───────── The thirteen things to do in town, and the two that the mayor never managed ─────────
const MAPS = {
  A: ['.......', '.#.#.#.', '.......', '.#.#.#.', '.......', '.#.#.#.', '.......', '.#.#.#.', '.......'],
  B: ['.......', '.##.##.', '.......', '.#...#.', '...#...', '.#...#.', '.......', '.##.##.', '.......'],
  C: ['...#...', '.#...#.', '.#.#.#.', '.......', '##.#.##', '.......', '.#.#.#.', '.#...#.', '...#...'],
};
const at = (s: string): number => { const [c, r] = s.split('-').map(Number); return (r - 1) * 7 + c - 1; };
const ARROW = '↑→↓←';
/** '% ← 7-3' and the like: whom, which way, column-row. */
export const signsOf = (s: string): Signs => Object.fromEntries(s.split(' ').filter(Boolean).map((q) => [at(q.slice(2)), { who: q[0] as Who, dir: ARROW.indexOf(q[1]) as Dir }]));
const job = (map: keyof typeof MAPS, people: string, src: string, dst: string, answer: string, fixed = ''): Job & { answer: string } => ({
  w: 7, h: 9, map: MAPS[map], answer, ...(fixed ? { fixed: signsOf(fixed) } : {}), people: people.split(' ').map((q) => { const k = at(q.slice(0, 3)); return { x: k % 7, y: Math.floor(k / 7), d: ARROW.indexOf(q[3]) as Dir }; }),
  src: src.split(' ').map((q) => ({ item: q[0] as Item, k: at(q.slice(1)) })), dst: dst.split(' ').map((q) => { const [w, n] = q.slice(1).split(':'); return { item: q[0] as Item, k: at(w), need: Number(n) }; }),
});
export const JOBS: readonly (Job & { answer: string })[] = [
  job('A', '4-1↓', 'B1-1', 'B4-5:10', '*←7-5'),
  job('A', '1-9↑ 7-1↓', 'B4-9', 'B4-5:18', '*→1-5'),
  job('A', '4-1↓ 4-5↓ 4-9↑', 'B1-1 M7-1', 'B7-9:12 M1-9:12', '0↑5-9'),
  job('A', '4-1↓', 'B1-1', 'B4-3:4 B1-9:4', '%←7-3'),
  job('A', '4-1↓ 1-9↑', 'B1-1', 'B7-5:7 B4-9:7', '%↓5-1'),
  job('B', '4-1↓ 4-9↑', 'B1-5', 'B7-3:7 B7-7:7', '%→1-5', '*↑2-7'),
  job('A', '4-1↓ 4-9↑ 4-5→ 2-5→', 'L1-5 P7-5', 'L7-1:5 L7-9:5 P1-1:14', '%↓3-1 L→3-9'),
  job('A', '4-1↓ 4-5↓ 4-9↑ 2-5→', 'B1-1 M7-1 E1-9', 'B7-9:11 M1-5:11 E7-5:11', '0↑7-5'),
  job('B', '4-1↓ 4-9↑ 1-5→ 7-5← 4-7↑', 'T1-1 F7-9', 'T4-4:14 T7-1:14 F4-6:14 F1-9:14', '%↓4-1 %↑4-9'),
  job('C', '1-4→ 7-4← 1-6→ 7-6← 3-8→', 'C4-6 B4-4', 'C1-1:7 C7-1:7 B1-9:7 B7-9:7', '%←5-4 %→6-4 %→3-6'),
  job('B', '1-7↑ 7-7← 3-7→ 5-7←', 'W4-9', 'W1-1:6 W4-1:6 W7-1:6', '%→1-3 %↑4-3 W←7-4'),
  job('B', '1-3→ 7-7← 4-7↑', 'B4-4', 'B1-1:5 B7-1:5 B4-9:5', '0↓4-1 %↓6-3 %↑4-4'),
  job('C', '3-4→ 5-4← 3-6→ 5-6←', 'K4-4', 'K1-1:4 K7-1:4 K1-9:4 K7-9:4', '%↓3-4 %↑4-4 K↑5-4 %→3-6'),
  job('C', '4-4↓ 4-6↓ 1-6→ 7-6←', 'O1-9', 'O3-2:4 O5-2:4 O7-4:4', '%→2-4 0↓3-4 %←5-4 *↓7-6'),
  job('A', '1-9↑ 7-9↑ 4-5↓ 4-3↓ 1-5→', 'F4-9', 'F1-1:4 F3-1:4 F5-1:4 F7-1:4', '*↓5-1 %→1-7 %↑3-7 F↑5-9 %↑7-9'),
];
export const STORY = 13;
export const reward = (n: number): number => (n < STORY ? 20 + 4 * n : 80);
/** What the signs may say in the n-th thing: learned one after the other. */
export function kindsOf(n: number): Who[] { const items = [...new Set(JOBS[n].src.map((s) => s.item))]; return ['*', ...(n >= 2 ? ['0' as Who] : []), ...(n >= 3 ? ['%' as Who] : []), ...(n >= 6 ? items : [])]; }
export const people = (j: Job): number => j.people.length;

// ───────── A town of one's own as a line of letters ─────────
const AZ = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_', CELLS = '.#~=', KINDS: Kind[] = ['n', 'left', 'greet', 'goose', 'hat'], two = (n: number): string => AZ[n >> 6] + AZ[n & 63], un = (s: string, i: number): number => AZ.indexOf(s[i]) * 64 + AZ.indexOf(s[i + 1]);
export function pack(j: Job): string {
  const all = j.map.join(''); let m = ''; for (let i = 0; i < all.length; i += 3) m += AZ[[0, 1, 2].reduce((a, q) => a * 4 + Math.max(0, CELLS.indexOf(all[i + q] ?? '.')), 0)];
  return `T1${j.w === 9 ? 'b' : 'a'}${m}.${j.src.map((s) => s.item + two(s.k)).join('')}.${j.dst.map((t) => t.item + two(t.k) + AZ[Math.min(63, t.need)]).join('')}.${j.people.map((p) => AZ[KINDS.indexOf(p.kind ?? 'n') * 4 + p.d] + two(p.y * j.w + p.x)).join('')}`;
}
export function unpack(s: string): Job | null {
  const m = /^T1([ab])([\w-]+)\.([\w-]*)\.([\w-]*)\.([\w-]*)$/.exec(s.trim()); if (!m) return null; const w = m[1] === 'b' ? 9 : 7, h = m[1] === 'b' ? 12 : 9, n = w * h; if (m[2].length !== Math.ceil(n / 3) || m[3].length % 3 || m[4].length % 4 || m[5].length % 3) return null;
  let all = ''; for (const c of m[2]) { const v = AZ.indexOf(c); all += CELLS[(v >> 4) & 3] + CELLS[(v >> 2) & 3] + CELLS[v & 3]; } const map = Array.from({ length: h }, (_, y) => all.slice(y * w, y * w + w)), j: Job = { w, h, map, src: [], dst: [], people: [] }, ok = (k: number): boolean => k >= 0 && k < n && !solid(j, k % w, Math.floor(k / w)), seen = new Set<number>();
  for (let i = 0; i < m[3].length; i += 3) { const item = m[3][i] as Item, k = un(m[3], i + 1); if (!ITEMS.includes(item) || !ok(k) || seen.has(k)) return null; seen.add(k); j.src.push({ item, k }); }
  for (let i = 0; i < m[4].length; i += 4) { const item = m[4][i] as Item, k = un(m[4], i + 1), need = AZ.indexOf(m[4][i + 3]); if (!ITEMS.includes(item) || !ok(k) || seen.has(k) || need < 1) return null; seen.add(k); j.dst.push({ item, k, need }); }
  const busy = new Set<number>(); for (let i = 0; i < m[5].length; i += 3) { const v = AZ.indexOf(m[5][i]), k = un(m[5], i + 1), kind = KINDS[v >> 2]; if (!kind || !ok(k) || busy.has(k)) return null; busy.add(k); j.people.push({ x: k % w, y: Math.floor(k / w), d: (v & 3) as Dir, kind }); }
  return j.people.length > 20 ? null : j;
}
