// Which Stamp Went First, the rules: twelve shapes, stamping, what a picture is, every way to the same picture, the short codes.

export const SIZE = 8;
export const SHAPES = [
  { id: 'square', rows: ['###', '###', '###'] }, { id: 'bar', rows: ['#####'] }, { id: 'post', rows: ['#', '#', '#', '#', '#'] },
  { id: 'cross', rows: ['.#.', '###', '.#.'] }, { id: 'ring', rows: ['.##.', '#..#', '#..#', '.##.'] }, { id: 'roof', rows: ['..#..', '.###.', '#####'] },
  { id: 'stair', rows: ['#..', '##.', '###'] }, { id: 'gate', rows: ['####', '#..#', '#..#'] }, { id: 'big', rows: ['####', '####', '####', '####'] },
  { id: 'ex', rows: ['#.#', '.#.', '#.#'] }, { id: 'comb', rows: ['#.#.#', '#####'] }, { id: 'slash', rows: ['#...', '.#..', '..#.', '...#'] },
];
/** Each shape as squares [column, row] from its upper left corner. */
export const CELLS: [number, number][][] = SHAPES.map((s) => s.rows.flatMap((r, y) => [...r].flatMap((c, x) => (c === '#' ? [[x, y] as [number, number]] : []))));
export const wide = (shape: number): number => SHAPES[shape].rows[0].length;
export const high = (shape: number): number => SHAPES[shape].rows.length;

/** Colours: 0 red, 1 blue, 2 green. */
export interface Stamp { shape: number; color: number }
/** Stamp number `i` of the hand with its upper left corner on column x, row y. */
export interface Put { i: number; x: number; y: number }
export interface Sample { hand: Stamp[]; way: Put[]; /** So many of the hand were used. */ need: number }

export const squares = (st: Stamp, p: Put): number[] => CELLS[st.shape].map(([x, y]) => (p.y + y) * SIZE + p.x + x);
export const fits = (st: Stamp, x: number, y: number): boolean => x >= 0 && y >= 0 && x + wide(st.shape) <= SIZE && y + high(st.shape) <= SIZE;
/** The picture: a colour for each of the 64 squares, -1 for paper. */
export function picture(hand: Stamp[], puts: Put[]): number[] {
  const out = new Array<number>(SIZE * SIZE).fill(-1);
  for (const p of puts) for (const c of squares(hand[p.i], p)) out[c] = hand[p.i].color;
  return out;
}
/** Which stamps lie on a square, from the top down. */
export const under = (hand: Stamp[], puts: Put[], c: number): number[] => puts.filter((p) => squares(hand[p.i], p).includes(c)).map((p) => p.i).reverse();
/** The same picture, but moved a little. */
export function shifted(a: number[], b: number[]): boolean {
  const at = (p: number[], x: number, y: number): number => x < 0 || y < 0 || x >= SIZE || y >= SIZE ? -1 : p[y * SIZE + x];
  for (let dy = 1 - SIZE; dy < SIZE; dy++) for (let dx = 1 - SIZE; dx < SIZE; dx++) if ((dx || dy) && a.some((v) => v >= 0)) { let same = true; for (let y = 1 - SIZE; y < 2 * SIZE && same; y++) for (let x = 1 - SIZE; x < 2 * SIZE && same; x++) same = at(a, x, y) === at(b, x + dx, y + dy); if (same) return true; }
  return false;
}
export const off = (a: number[], b: number[]): number[] => a.flatMap((v, i) => (v === b[i] ? [] : [i]));

/** Two ways are the same when every stamp stands on the same place and of two that touch the same one is on top. Equal stamps count as one kind. */
export function keyOf(hand: Stamp[], puts: Put[]): string {
  const name = (p: Put): string => `${hand[p.i].shape}.${hand[p.i].color}.${p.x}.${p.y}`, own = puts.map((p) => new Set(squares(hand[p.i], p))), over: string[] = [];
  for (let a = 0; a < puts.length; a++) for (let b = a + 1; b < puts.length; b++) if ([...own[a]].some((c) => own[b].has(c))) over.push(name(puts[a]) + '<' + name(puts[b]));
  return puts.map(name).sort().join(' ') + '|' + over.sort().join(' ');
}

/** Looks for ways to a picture, peeling from the top, until `max` different ones are known or `steps` are used up. */
export function ways(s: Sample, max = 2, steps = 400000): { keys: string[]; whole: boolean } {
  const goal = picture(s.hand, s.way), keys = new Set<string>(), free = goal.map(() => false), took: Put[] = [];
  let left = steps;
  const seen = new Set<string>();
  const go = (): void => {
    if (keys.size >= max || left-- < 0) return;
    if (took.length === s.need) { if (goal.every((g, c) => g < 0 || free[c])) keys.add(keyOf(s.hand, took.slice().reverse())); return; }
    // What is still to be explained has to fit under the stamps that are left.
    const open = [0, 0, 0]; goal.forEach((g, c) => { if (g >= 0 && !free[c]) open[g]++; });
    const rest = s.hand.map((_h, i) => i).filter((i) => !took.some((t) => t.i === i));
    for (const c of [0, 1, 2]) if (open[c] > rest.reduce((n, i) => n + (s.hand[i].color === c ? CELLS[s.hand[i].shape].length : 0), 0)) return;
    // The same stamps peeled in another order lead to the same rest.
    const state = took.map((t) => `${t.i},${t.x},${t.y}`).sort().join(';'), order = keyOf(s.hand, took.slice().reverse());
    if (seen.has(state + order)) return;
    seen.add(state + order);
    for (const i of rest) for (let y = 0; y + high(s.hand[i].shape) <= SIZE; y++) for (let x = 0; x + wide(s.hand[i].shape) <= SIZE; x++) {
      const p = { i: i, x: x, y: y }, on = squares(s.hand[i], p);
      if (on.some((c) => !free[c] && goal[c] !== s.hand[i].color)) continue;
      const fresh = on.filter((c) => !free[c]);
      fresh.forEach((c) => { free[c] = true; }); took.push(p);
      go();
      took.pop(); fresh.forEach((c) => { free[c] = false; });
      if (keys.size >= max || left < 0) return;
    }
  };
  go();
  return { keys: [...keys], whole: left >= 0 };
}

// ── Short codes: two letters for each stamp, one that checks them ──
const ABC = '0123456789ABCDEFGHJKLMNPQRSTUVWXYZ';
const START: number[] = []; let TOTAL = 0;
SHAPES.forEach((_s, i) => { START.push(TOTAL); TOTAL += (SIZE + 1 - wide(i)) * (SIZE + 1 - high(i)); });
export function toCode(s: Sample): string {
  const two = (st: Stamp, x: number, y: number): string => { const n = (START[st.shape] + y * (SIZE + 1 - wide(st.shape)) + x) * 3 + st.color; return ABC[Math.floor(n / 34)] + ABC[n % 34]; };
  const body = s.way.map((p) => two(s.hand[p.i], p.x, p.y)).join('') + s.hand.filter((_h, i) => !s.way.some((p) => p.i === i)).map((h) => two(h, 0, 0)).join('');
  let sum = 0; for (const c of body) sum = (sum * 5 + ABC.indexOf(c) + 3) % 17;
  return ABC[sum * 2 + (s.hand.length > s.need ? 1 : 0)] + body;
}
export function fromCode(text: string): Sample | null {
  const t = text.toUpperCase().replace(/[^0-9A-Z]/g, '').replace(/O/g, '0').replace(/I/g, '1'), body = t.slice(1), n = body.length / 2, more = ABC.indexOf(t[0]) % 2;
  if (n % 1 || n - more < 2 || n - more > 9 || n > 10) return null;
  let sum = 0; for (const c of body) sum = (sum * 5 + ABC.indexOf(c) + 3) % 17;
  if (ABC.indexOf(t[0]) !== sum * 2 + more) return null;
  const all: { st: Stamp; x: number; y: number }[] = [];
  for (let k = 0; k < n; k++) {
    const v = ABC.indexOf(body[2 * k]) * 34 + ABC.indexOf(body[2 * k + 1]), at = Math.floor(v / 3);
    if (at >= TOTAL) return null;
    let i = SHAPES.length - 1; while (START[i] > at) i--;
    const w = SIZE + 1 - wide(i);
    all.push({ st: { shape: i, color: v % 3 }, x: (at - START[i]) % w, y: Math.floor((at - START[i]) / w) });
  }
  return shuffled(all, n - more);
}
/** The hand lies sorted by shape, so that it tells nothing about the order. */
export function shuffled(all: { st: Stamp; x: number; y: number }[], need: number): Sample {
  const order = all.map((_a, i) => i).sort((a, b) => all[a].st.shape * 3 + all[a].st.color - all[b].st.shape * 3 - all[b].st.color || a - b);
  return { hand: order.map((i) => all[i].st), way: all.slice(0, need).map((a, i) => ({ i: order.indexOf(i), x: a.x, y: a.y })), need: need };
}
