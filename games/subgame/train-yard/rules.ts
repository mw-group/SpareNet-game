// Toy Train Yard, the rules, without any drawing.
//
// Trains leave their tunnels at fixed times and run along the rails by themselves. The player turns
// switches and signals. A train that meets a waggon takes it along and grows by one. A train waits
// behind another one on the same rail, but two trains that meet on a crossing or where rails join
// crash. Everything happens in whole ticks, so the same taps always give the same result.

/** Sides of a cell: up, right, down, left. */
export type Side = 0 | 1 | 2 | 3;
export const DX = [0, 1, 0, -1];
export const DY = [-1, 0, 1, 0];
export const COLS = 7;
export const ROWS = 9;
/** Ticks a train needs for one cell, and the length of one waggon in ticks. */
export const UNIT = 12;
export const CAR = 6;
export const HEARTS = 3;
/** Ticks until a new waggon stands where one was taken. */
export const AGAIN = UNIT * 7;

export interface Yard {
  /** Way of every rail from a tunnel to a station, corner by corner, as [column, row]; row 0 at the top. */
  rails: [number, number][][];
  signals: [number, number][];
  waggons: [number, number][];
}
export interface Cell {
  /** For each side a train can come from: the sides it can leave by. */
  ways: Partial<Record<Side, Side[]>>;
  /** Number of the switch, the signal, the station and the tunnel here, or -1. */
  turn: number;
  signal: number;
  station: number;
  tunnel: number;
}
export interface Plan { cells: (Cell | null)[]; turns: number[]; signals: number[]; stations: number[]; tunnels: number[]; waggons: number[] }

export const at = (x: number, y: number): number => y * COLS + x;
const back = (s: Side): Side => ((s + 2) % 4) as Side;

/** Reads the rails of a yard and tells what is in every cell. Throws when rails do not fit together. */
export function planOf(yard: Yard): Plan {
  const cells: (Cell | null)[] = Array.from({ length: COLS * ROWS }, () => null);
  const cell = (i: number): Cell => (cells[i] ??= { ways: {}, turn: -1, signal: -1, station: -1, tunnel: -1 });
  const p: Plan = { cells: cells, turns: [], signals: [], stations: [], tunnels: [], waggons: yard.waggons.map(([x, y]) => at(x, y)) };
  for (const rail of yard.rails) {
    const way: number[] = [at(rail[0][0], rail[0][1])], dirs: Side[] = [];
    for (let i = 1; i < rail.length; i++) {
      let [x, y] = rail[i - 1];
      const [tx, ty] = rail[i];
      if ((x !== tx) === (y !== ty)) throw new Error(`rail bends at ${x},${y}`);
      const d = (tx > x ? 1 : tx < x ? 3 : ty > y ? 2 : 0) as Side;
      while (x !== tx || y !== ty) { x += DX[d]; y += DY[d]; way.push(at(x, y)); dirs.push(d); }
    }
    way.forEach((c, i) => {
      const here = cell(c);
      if (i === 0) { if (here.tunnel < 0) { here.tunnel = p.tunnels.length; p.tunnels.push(c); } }
      if (i === way.length - 1) { if (here.station < 0) { here.station = p.stations.length; p.stations.push(c); } }
      const from = i ? back(dirs[i - 1]) : back(dirs[0]);
      const to = i < dirs.length ? dirs[i] : back(from);
      const list = (here.ways[from] ??= []);
      if (!list.includes(to)) list.push(to);
    });
  }
  cells.forEach((c, i) => {
    if (!c) return;
    const from = Object.keys(c.ways).map(Number) as Side[], outs = from.map((f) => c.ways[f] as Side[]);
    if (outs.some((o) => o.length > 1)) {
      if (from.length > 1 || outs[0].length > 2) throw new Error(`cell ${i} is a switch and something else`);
      c.turn = p.turns.length;
      p.turns.push(i);
    } else if (from.length > 2) throw new Error(`cell ${i} has too many rails`);
    else if (from.length === 2) {
      const joins = outs[0][0] === outs[1][0], crosses = outs[0][0] === back(from[0]) && outs[1][0] === back(from[1]) && from[0] !== outs[1][0];
      if (!joins && !crosses) throw new Error(`cell ${i} is no crossing and no joint`);
    }
    if (from.some((f) => (c.ways[f] as Side[]).includes(f))) throw new Error(`cell ${i} turns back`);
  });
  for (const [x, y] of yard.signals) { const c = cells[at(x, y)]; if (!c || c.turn >= 0) throw new Error(`no place for a signal at ${x},${y}`); c.signal = p.signals.length; p.signals.push(at(x, y)); }
  for (const w of p.waggons) if (!cells[w] || (cells[w] as Cell).turn >= 0) throw new Error(`no place for a waggon at ${w}`);
  return p;
}

/** A train to come: tick, tunnel, and the station it wants, which is also its colour. */
export type Coming = [tick: number, tunnel: number, color: number];
/** What the platform hands out for a level: the yard, seconds a train needs for one cell, waggons to bring home for a star, and the timetable. */
export interface Level { yard: Yard; pace: number; goal: number; coming: Coming[] }
export interface Train {
  id: number;
  color: number;
  /** The cells passed so far, with the sides of coming and leaving. */
  path: { cell: number; from: Side; to: Side }[];
  /** Ticks from the start to the front of the train; the front car is the engine. */
  front: number;
  cars: number;
  end: '' | 'home' | 'wrong';
  waits: boolean;
}
export interface News { kind: 'start' | 'waggon' | 'home' | 'wrong' | 'crash' | 'out'; cell: number; train: number; other?: number }
export interface State {
  tick: number;
  next: number;
  trains: Train[];
  /** Which of its two ways a switch shows, and whether a signal is red. */
  turns: number[];
  red: boolean[];
  /** For every waggon place the tick from which a waggon stands there. */
  waggons: number[];
  hearts: number;
  brought: number;
  homes: number;
  news: News[];
}

export const startOf = (p: Plan): State => ({
  tick: 0, next: 0, trains: [], turns: p.turns.map(() => 0), red: p.signals.map(() => false), waggons: p.waggons.map(() => 0), hearts: HEARTS, brought: 0, homes: 0, news: [],
});
export const present = (s: State, w: number): boolean => s.tick >= s.waggons[w];

const tailCell = (t: Train): number => Math.max(0, Math.floor((t.front - t.cars * CAR) / UNIT));
/** The pass of a train through a cell it still stands on, or undefined. */
export const standsOn = (t: Train, cell: number): { from: Side } | undefined => {
  for (let i = t.path.length - 1; i >= tailCell(t); i--) if (t.path[i].cell === cell) return t.path[i];
  return undefined;
};
export const busy = (s: State, cell: number): boolean => s.trains.some((t) => standsOn(t, cell));

/** The way a train coming from `from` takes through a cell now. */
export const wayOut = (p: Plan, s: State, cell: number, from: Side): Side => {
  const c = p.cells[cell] as Cell, list = c.ways[from] as Side[];
  return list[c.turn >= 0 ? s.turns[c.turn] : 0];
};
/** A switch cannot be turned under a train. */
export function flip(p: Plan, s: State, turn: number): boolean {
  if (busy(s, p.turns[turn])) return false;
  s.turns[turn] = 1 - s.turns[turn];
  return true;
}

/** One tick. Changes the state in place and leaves in `news` what happened. */
export function step(p: Plan, coming: Coming[], s: State): void {
  s.news = [];
  s.tick++;
  const gone = new Set<number>();
  if (s.next < coming.length && s.tick >= coming[s.next][0]) {
    const [, tunnel, color] = coming[s.next], cell = p.tunnels[tunnel];
    if (!busy(s, cell)) {
      const from = Number(Object.keys((p.cells[cell] as Cell).ways)[0]) as Side;
      s.trains.push({ id: s.next, color: color, path: [{ cell: cell, from: from, to: wayOut(p, s, cell, from) }], front: UNIT / 2, cars: 1, end: '', waits: false });
      s.news.push({ kind: 'start', cell: cell, train: s.next });
      s.next++;
    }
  }
  // A new waggon does not appear under a train.
  p.waggons.forEach((cell, w) => { if (s.waggons[w] === s.tick && busy(s, cell)) s.waggons[w]++; });
  for (const t of s.trains) {
    if (gone.has(t.id)) continue;
    const here = t.path[t.path.length - 1];
    t.waits = false;
    if (t.end) {
      t.front++;
      if (t.front - t.cars * CAR >= (t.path.length - 1) * UNIT + UNIT / 2) { gone.add(t.id); s.news.push({ kind: 'out', cell: here.cell, train: t.id }); }
      continue;
    }
    if (t.front + 1 < t.path.length * UNIT) {
      t.front++;
      // The front meets a waggon in the middle of the cell: it becomes the first car of the train.
      const w = p.waggons.indexOf(here.cell);
      if (w >= 0 && present(s, w) && t.front % UNIT === UNIT / 2 - CAR / 2) {
        s.waggons[w] = s.tick + AGAIN;
        t.cars++;
        t.front += CAR;
        s.news.push({ kind: 'waggon', cell: here.cell, train: t.id });
      }
      continue;
    }
    const c = p.cells[here.cell] as Cell;
    if (c.signal >= 0 && s.red[c.signal]) { t.waits = true; continue; }
    const cell = here.cell + DX[here.to] + DY[here.to] * COLS, from = back(here.to);
    const other = s.trains.find((o) => !gone.has(o.id) && standsOn(o, cell));
    if (other) {
      if (other !== t && standsOn(other, cell)?.from === from) { t.waits = true; continue; }
      gone.add(t.id);
      gone.add(other.id);
      s.hearts--;
      s.news.push({ kind: 'crash', cell: cell, train: t.id, other: other.id });
      continue;
    }
    t.front++;
    t.path.push({ cell: cell, from: from, to: wayOut(p, s, cell, from) });
    const station = (p.cells[cell] as Cell).station;
    if (station >= 0) {
      t.end = station === t.color ? 'home' : 'wrong';
      if (t.end === 'home') { s.homes++; s.brought += t.cars - 1; } else s.hearts--;
      s.news.push({ kind: t.end, cell: cell, train: t.id });
    }
  }
  if (gone.size) s.trains = s.trains.filter((t) => !gone.has(t.id));
}

export const over = (coming: Coming[], s: State): boolean => s.hearts <= 0 || (s.next >= coming.length && !s.trains.length);
/** One star for the end, one for no mistake, one for enough waggons brought home. */
export const starsOf = (goal: number, s: State): number => (s.hearts <= 0 ? 0 : 1 + (s.hearts === HEARTS ? 1 : 0) + (s.brought >= goal ? 1 : 0));
export const pointsOf = (s: State): number => s.homes * 100 + s.brought * 150 + s.hearts * 200;
