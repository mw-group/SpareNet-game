// Dew & Dye, the rules without any drawing: the field, the flight of a shot, dyeing and popping.
//
// The field is a text of ROWS * COLS letters. Odd rows are pushed half a drop to the right and
// have one place less. Letters: r y b  primary drops   o p g  mixed drops   w  clear dew
//                                s  pebble            l  sleeping ladybug  .  nothing

export const COLS = 9;
export const ROWS = 12;
export const R = 38;
export const STEP = 66;
export const TOP = 486;
/** Where shots start. */
export const FROM = { x: 0, y: -416 };
/** Largest angle to either side, in degrees from straight up. */
export const LEAN = 78;
const WALL = 342 - R;
/** Shots slip through gaps a little narrower than a drop. */
const TOUCH = R * 2 * 0.84;

export type Field = string;
export interface Point { x: number; y: number }
export interface Flight { points: Point[]; cell: number }
export interface Outcome {
  field: Field;
  /** Drops that took a new colour, with that colour. */
  dyed: { cell: number; color: string }[];
  popped: number[];
  woken: number[];
  fallen: number[];
  /** The shot was used up without staying on the field. */
  gone: boolean;
}

const BITS: Record<string, number> = { r: 1, y: 2, b: 4, o: 3, p: 5, g: 6 };
const NAMES = '.ryobpg';
export const isColor = (c: string): boolean => BITS[c] !== undefined;
export const isPrimary = (c: string): boolean => c === 'r' || c === 'y' || c === 'b';
/** The colour a drop takes when a primary shot touches it. */
export function dye(drop: string, shot: string): string {
  if (drop === 'w') return shot;
  return isPrimary(drop) && drop !== shot ? NAMES[BITS[drop] | BITS[shot]] : drop;
}

export const rowOf = (cell: number): number => Math.floor(cell / COLS);
export const real = (row: number, col: number): boolean => row >= 0 && row < ROWS && col >= 0 && col < COLS - (row % 2);
export const xOf = (cell: number): number => -WALL + (cell % COLS) * R * 2 + (rowOf(cell) % 2) * R;
export const yOf = (cell: number): number => TOP - rowOf(cell) * STEP;

const NEAR: number[][] = [];
for (let cell = 0; cell < ROWS * COLS; cell++) {
  const row = rowOf(cell), col = cell % COLS, side = row % 2 ? 1 : -1;
  NEAR.push(!real(row, col) ? [] : [[row, col - 1], [row, col + 1], [row - 1, col], [row - 1, col + side], [row + 1, col], [row + 1, col + side]]
    .filter(([r, c]) => real(r, c)).map(([r, c]) => r * COLS + c));
}
export const near = (cell: number): number[] => NEAR[cell];

/** Where a shot flies and which place it takes; -1 when there is no room for it. */
export function fly(field: Field, angle: number): Flight {
  const turn = (angle * Math.PI) / 180;
  let dx = Math.sin(turn);
  const dy = Math.cos(turn);
  let x = FROM.x, y = FROM.y;
  const points: Point[] = [{ x: x, y: y }];
  for (let leg = 0; leg < 24; leg++) {
    // Distance to the wall, to the top, and to the first drop in the way.
    let way = dx > 1e-6 ? (WALL - x) / dx : dx < -1e-6 ? (-WALL - x) / dx : Infinity;
    let stop = (TOP - y) / dy < way;
    if (stop) way = (TOP - y) / dy;
    for (let cell = 0; cell < field.length; cell++) {
      if (field[cell] === '.') continue;
      const ox = xOf(cell) - x, oy = yOf(cell) - y;
      const along = ox * dx + oy * dy;
      const off = ox * ox + oy * oy - along * along;
      if (along <= 0 || off >= TOUCH * TOUCH) continue;
      const at = along - Math.sqrt(TOUCH * TOUCH - off);
      if (at < way) { way = Math.max(0, at); stop = true; }
    }
    x += dx * way;
    y += dy * way;
    points.push({ x: x, y: y });
    if (stop) break;
    dx = -dx;
  }
  let best = -1, far = R * 2 * 1.1;
  for (let cell = 0; cell < field.length; cell++) {
    if (field[cell] !== '.' || !real(rowOf(cell), cell % COLS)) continue;
    const d = Math.hypot(xOf(cell) - x, yOf(cell) - y);
    if (d < far && (cell < COLS || NEAR[cell].some((n) => field[n] !== '.'))) { far = d; best = cell; }
  }
  return { points: points, cell: best };
}

/** All drops of one colour joined to this one. */
export function group(field: ArrayLike<string>, cell: number): number[] {
  const out = [cell];
  for (let i = 0; i < out.length; i++) for (const n of NEAR[out[i]]) if (field[n] === field[cell] && out.indexOf(n) < 0) out.push(n);
  return out;
}

/** Everything that no longer hangs from the top. */
export function loose(field: ArrayLike<string>): number[] {
  const held = new Uint8Array(ROWS * COLS);
  const todo: number[] = [];
  for (let c = 0; c < COLS; c++) if (field[c] !== '.') { held[c] = 1; todo.push(c); }
  while (todo.length) for (const n of NEAR[todo.pop()!]) if (!held[n] && field[n] !== '.') { held[n] = 1; todo.push(n); }
  const out: number[] = [];
  for (let c = 0; c < ROWS * COLS; c++) if (!held[c] && field[c] !== '.') out.push(c);
  return out;
}

/** A shot comes to rest: it dyes what it touches, then three alike pop and loose drops fall. */
export function land(field: Field, cell: number, shot: string): Outcome {
  const out: Outcome = { field: field, dyed: [], popped: [], woken: [], fallen: [], gone: false };
  if (cell < 0) { out.gone = true; return out; }
  const f = field.split('');
  f[cell] = shot;
  for (const n of NEAR[cell]) {
    const color = dye(f[n], shot);
    if (color !== f[n]) { f[n] = color; out.dyed.push({ cell: n, color: color }); }
  }
  for (const start of [cell].concat(out.dyed.map((d) => d.cell))) {
    if (out.popped.indexOf(start) >= 0) continue;
    const all = group(f, start);
    if (all.length >= 3) out.popped.push(...all);
  }
  if (out.popped.length) {
    // The shot goes together with what it popped.
    if (out.popped.indexOf(cell) < 0) out.popped.push(cell);
    for (const p of out.popped) for (const n of NEAR[p]) if (f[n] === 'l' && out.woken.indexOf(n) < 0) out.woken.push(n);
    for (const p of out.popped.concat(out.woken)) f[p] = '.';
    out.fallen = loose(f);
    for (const p of out.fallen) f[p] = '.';
    out.gone = true;
  }
  out.field = f.join('');
  return out;
}

export const bugs = (field: Field): number => field.split('l').length - 1;

export interface Level {
  /** Rows from the top, without the empty ones. */
  rows: string[];
  /** The colours the player gets, in order. The letters after `shots` are for the second chance. */
  queue: string;
  shots: number;
  /** Shots left over that give two and three stars. */
  stars: [number, number];
}
export const EXTRA = 5;

export function fieldOf(level: Level): Field {
  let out = '';
  for (let row = 0; row < ROWS; row++) out += ((level.rows[row] ?? '') + '.........').slice(0, COLS);
  return out;
}

export const starsOf = (level: Level, left: number): number => (left >= level.stars[1] ? 3 : left >= level.stars[0] ? 2 : 1);

/** Points of one shot; falling drops are worth more, and more so in numbers. */
export const pointsOf = (o: Outcome): number => o.popped.length * 10 + o.fallen.length * 20 + Math.max(0, o.fallen.length - 4) * 10;
export const PER_SHOT = 100;
export const PER_BUG = 100;
