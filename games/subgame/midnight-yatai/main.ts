// Midnight Yatai: a match-3 about a late-night food stall.
//
// The file has three parts: the rules (no drawing, also used by check-levels.mjs), the
// look of everything, and the scenes. Everything is a picture (see art.md and style.md);
// particles are described in effects.ts.
import { defineGame, type Actor, type Ctx } from '../../../engine/api/core';
import { fx, type Emitter, type Fx } from '../../../engine/api/fx';
import { grid, type Cell } from '../../../engine/api/grid';
import { skin, type Skin } from '../../../engine/api/skin';
import * as FX from './effects';
import { Keys, NAV } from './keys';
import { hear, MUSIC, SOUNDS } from './sounds';

// ───────── Rules ─────────

const COLS = 7;
const ROWS = 8;
const KINDS = 6;
/** Order items after the six ingredients. */
const ICE = 6;
const CRATE = 7;

/** 0 plain, 1 skewer clearing a row, 2 skewer clearing a column, 3 ember clearing 3x3, 4 pot clearing one kind. */
type Special = 0 | 1 | 2 | 3 | 4;
interface Piece { id: number; kind: number; sp: Special }

interface Beam { type: 'row' | 'col' | 'ember' | 'pot'; cell: number; size: number; targets: number[] }

/** One beat of a cascade, with everything the view needs to show it. */
interface Step {
  chain: number;
  points: number;
  changed: { id: number; kind: number; sp: Special; cell: number }[];
  beams: Beam[];
  cleared: { id: number; kind: number; cell: number; into: number }[];
  born: { id: number; kind: number; sp: Special; cell: number }[];
  ice: { cell: number; left: number }[];
  crate: { cell: number; left: number }[];
  moved: { id: number; from: number; to: number }[];
  fresh: { id: number; kind: number; to: number; drop: number }[];
}

interface Order { guest: number; dish: number; need: [item: number, count: number][] }
interface Level {
  moves: number;
  kinds: number;
  /** Moves that must be left for three and for two stars. */
  stars: [three: number, two: number];
  orders: Order[];
  /** '.' free, '#' no cell, '1' '2' ice, 'a' 'b' crates. Missing means all free. */
  map?: string[];
  tip?: string;
  /** Starting pattern that offers one special piece on the first move. */
  lesson?: 'four' | 'corner' | 'five';
}

interface Run { cells: number[]; horizontal: boolean }
interface Match { cells: number[]; longest: number; horizontal: boolean; cross: number }

const cellOf = (col: number, row: number): number => row * COLS + col;
const colOf = (i: number): number => i % COLS;
const rowOf = (i: number): number => Math.floor(i / COLS);

/** Lesson patterns: cells that get the wanted kind, and the swap that completes them. */
const LESSONS: Record<string, { cells: [number, number][]; swap: [[number, number], [number, number]] }> = {
  four: { cells: [[1, 4], [2, 4], [4, 4], [3, 3]], swap: [[3, 3], [3, 4]] },
  corner: { cells: [[1, 4], [2, 4], [3, 5], [3, 6], [3, 3]], swap: [[3, 3], [3, 4]] },
  five: { cells: [[1, 4], [2, 4], [4, 4], [5, 4], [3, 3]], swap: [[3, 3], [3, 4]] },
};

class Kitchen {
  pieces: (Piece | null)[] = [];
  hole: boolean[] = [];
  ice: number[] = [];
  crate: number[] = [];
  kinds: number;
  rnd: () => number;
  nextId = 1;
  /** Set on a copy that only looks one beat ahead. */
  private peeking = false;

  constructor(level: Level, rnd: () => number) {
    this.kinds = level.kinds;
    this.rnd = rnd;
    for (let i = 0; i < COLS * ROWS; i++) {
      const c = level.map ? level.map[rowOf(i)].charAt(colOf(i)) : '.';
      this.hole.push(c === '#');
      this.ice.push(c === '1' ? 1 : c === '2' ? 2 : 0);
      this.crate.push(c === 'a' ? 1 : c === 'b' ? 2 : 0);
      this.pieces.push(null);
    }
    this.deal(level.lesson, level.orders[0].need[0][0]);
  }

  private deal(lesson: string | undefined, wanted: number): void {
    const fixed = new Map<number, number>();
    if (lesson) for (const [c, r] of LESSONS[lesson].cells) fixed.set(cellOf(c, r), wanted);
    do {
      for (let i = 0; i < this.pieces.length; i++) {
        if (this.hole[i] || this.crate[i]) continue;
        const kind = fixed.has(i) ? wanted : Math.floor(this.rnd() * this.kinds);
        this.pieces[i] = { id: this.nextId++, kind: kind, sp: 0 };
      }
      // Reroll free cells that already line up; the outer loop covers what is left.
      for (let pass = 0; pass < 30; pass++) {
        const lined = this.matches();
        if (!lined.length) break;
        for (const m of lined) for (const i of m.cells) if (!fixed.has(i)) this.pieces[i]!.kind = Math.floor(this.rnd() * this.kinds);
      }
    } while (this.matches().length || !this.moves().length);
  }

  private copy(rnd: () => number): Kitchen {
    const k = Object.create(Kitchen.prototype) as Kitchen;
    k.pieces = this.pieces.map((p) => (p ? { ...p } : null));
    k.hole = this.hole;
    k.ice = [...this.ice];
    k.crate = [...this.crate];
    k.kinds = this.kinds;
    k.rnd = rnd;
    k.nextId = this.nextId;
    return k;
  }

  /** What a move clears before anything new falls. The board stays as it is. */
  peek(a: number, b: number): Step {
    const k = this.copy(() => 0.5);
    k.peeking = true;
    return k.play(a, b)![0];
  }

  canMove(i: number): boolean {
    return !this.hole[i] && !this.crate[i] && !this.ice[i] && this.pieces[i] !== null;
  }

  private kindAt(i: number): number {
    const p = this.pieces[i];
    return p ? p.kind : -1;
  }

  private runs(): Run[] {
    const out: Run[] = [];
    const scan = (lines: number, length: number, at: (line: number, i: number) => number, horizontal: boolean): void => {
      for (let line = 0; line < lines; line++) {
        let start = 0;
        for (let i = 1; i <= length; i++) {
          const kind = this.kindAt(at(line, start));
          if (i < length && kind >= 0 && this.kindAt(at(line, i)) === kind) continue;
          if (kind >= 0 && i - start >= 3) {
            const cells: number[] = [];
            for (let j = start; j < i; j++) cells.push(at(line, j));
            out.push({ cells: cells, horizontal: horizontal });
          }
          start = i;
        }
      }
    };
    scan(ROWS, COLS, (row, col) => cellOf(col, row), true);
    scan(COLS, ROWS, (col, row) => cellOf(col, row), false);
    return out;
  }

  /** Lined-up cells, with runs that share a cell merged into one match. */
  matches(): Match[] {
    const out: Match[] = [];
    for (const run of this.runs()) {
      const merged: Match = { cells: [...run.cells], longest: run.cells.length, horizontal: run.horizontal, cross: -1 };
      for (let i = out.length - 1; i >= 0; i--) {
        const shared = out[i].cells.find((c) => merged.cells.indexOf(c) >= 0);
        if (shared === undefined) continue;
        const other = out.splice(i, 1)[0];
        if (other.longest > merged.longest) { merged.longest = other.longest; merged.horizontal = other.horizontal; }
        merged.cross = shared;
        for (const c of other.cells) if (merged.cells.indexOf(c) < 0) merged.cells.push(c);
      }
      out.push(merged);
    }
    return out;
  }

  private exchange(a: number, b: number): void {
    const t = this.pieces[a];
    this.pieces[a] = this.pieces[b];
    this.pieces[b] = t;
  }

  private linedUp(i: number): boolean {
    const kind = this.kindAt(i);
    if (kind < 0) return false;
    const reach = (dc: number, dr: number): number => {
      let n = 0;
      let c = colOf(i) + dc;
      let r = rowOf(i) + dr;
      while (c >= 0 && r >= 0 && c < COLS && r < ROWS && this.kindAt(cellOf(c, r)) === kind) { n++; c += dc; r += dr; }
      return n;
    };
    return reach(-1, 0) + reach(1, 0) >= 2 || reach(0, -1) + reach(0, 1) >= 2;
  }

  private isCombo(a: number, b: number): boolean {
    const pa = this.pieces[a]!;
    const pb = this.pieces[b]!;
    return pa.sp === 4 || pb.sp === 4 || (pa.sp > 0 && pb.sp > 0);
  }

  allowed(a: number, b: number): boolean {
    if (!this.canMove(a) || !this.canMove(b)) return false;
    if (this.isCombo(a, b)) return true;
    this.exchange(a, b);
    const ok = this.linedUp(a) || this.linedUp(b);
    this.exchange(a, b);
    return ok;
  }

  moves(): [number, number][] {
    const out: [number, number][] = [];
    for (let i = 0; i < this.pieces.length; i++) {
      if (colOf(i) < COLS - 1 && this.allowed(i, i + 1)) out.push([i, i + 1]);
      if (rowOf(i) < ROWS - 1 && this.allowed(i, i + COLS)) out.push([i, i + COLS]);
    }
    return out;
  }

  private rowCells(row: number): number[] {
    const out: number[] = [];
    for (let c = 0; c < COLS; c++) if (row >= 0 && row < ROWS) out.push(cellOf(c, row));
    return out;
  }

  private colCells(col: number): number[] {
    const out: number[] = [];
    for (let r = 0; r < ROWS; r++) if (col >= 0 && col < COLS) out.push(cellOf(col, r));
    return out;
  }

  private around(i: number, size: number): number[] {
    const out: number[] = [];
    for (let r = rowOf(i) - size; r <= rowOf(i) + size; r++) {
      for (let c = colOf(i) - size; c <= colOf(i) + size; c++) if (c >= 0 && r >= 0 && c < COLS && r < ROWS) out.push(cellOf(c, r));
    }
    return out;
  }

  private cellsOfKind(kind: number): number[] {
    const out: number[] = [];
    this.pieces.forEach((p, i) => { if (p && p.kind === kind) out.push(i); });
    return out;
  }

  private commonKind(): number {
    let best = 0;
    for (let k = 1; k < this.kinds; k++) if (this.cellsOfKind(k).length > this.cellsOfKind(best).length) best = k;
    return best;
  }

  private beam(type: Beam['type'], cell: number, size = 1, kind = -1): Beam {
    const targets = type === 'row' ? this.rowCells(rowOf(cell)) : type === 'col' ? this.colCells(colOf(cell)) : type === 'ember' ? this.around(cell, size) : this.cellsOfKind(kind);
    return { type: type, cell: cell, size: size, targets: targets };
  }

  private emptyStep(chain: number): Step {
    return { chain: chain, points: 0, changed: [], beams: [], cleared: [], born: [], ice: [], crate: [], moved: [], fresh: [] };
  }

  /** Swap two neighbours and play the cascade out. Null when the swap does nothing; the board is then unchanged. */
  play(a: number, b: number): Step[] | null {
    if (!this.allowed(a, b)) return null;
    const combo = this.isCombo(a, b);
    this.exchange(a, b);
    if (!combo) return this.cascade(this.emptyStep(1), [], [a, b]);

    // The dragged piece now sits at b, which is where the combination goes off.
    const step = this.emptyStep(1);
    const p = this.pieces[b]!;
    const q = this.pieces[a]!;
    const pot = p.sp === 4 ? p : q.sp === 4 ? q : null;
    const other = pot === p ? q : p;
    const hits = [a, b];
    if (pot && other.sp === 4) {
      step.beams.push({ type: 'pot', cell: b, size: 1, targets: this.pieces.map((_, i) => i) });
    } else if (pot && other.sp > 0) {
      const targets = this.cellsOfKind(other.kind).filter((i) => this.canMove(i));
      for (const i of targets) this.convert(step, i, other.sp === 3 ? 3 : this.rnd() < 0.5 ? 1 : 2);
      step.beams.push({ type: 'pot', cell: b, size: 1, targets: targets });
    } else if (pot) {
      step.beams.push(this.beam('pot', b, 1, other.kind));
    } else if (p.sp === 3 && q.sp === 3) {
      step.beams.push(this.beam('ember', b, 2));
    } else if (p.sp === 3 || q.sp === 3) {
      for (const d of [-1, 0, 1]) {
        if (rowOf(b) + d >= 0 && rowOf(b) + d < ROWS) step.beams.push(this.beam('row', b + d * COLS));
        if (colOf(b) + d >= 0 && colOf(b) + d < COLS) step.beams.push(this.beam('col', b + d));
      }
    } else {
      step.beams.push(this.beam('row', b), this.beam('col', b));
    }
    // Both pieces are used up by the combination and must not go off a second time.
    p.sp = 0;
    q.sp = 0;
    if (pot) pot.kind = -1;
    for (const beam of step.beams) hits.push(...beam.targets);
    return this.cascade(step, hits, []);
  }

  private convert(step: Step, i: number, sp: Special): void {
    const p = this.pieces[i]!;
    p.sp = sp;
    step.changed.push({ id: p.id, kind: p.kind, sp: sp, cell: i });
  }

  /** Closing time: turn up to n plain pieces into skewers and set them all off. */
  bonus(n: number): Step[] {
    const step = this.emptyStep(1);
    const plain: number[] = [];
    this.pieces.forEach((p, i) => { if (p && p.sp === 0 && this.canMove(i)) plain.push(i); });
    const hits: number[] = [];
    this.pieces.forEach((p, i) => { if (p && p.sp > 0 && this.canMove(i)) hits.push(i); });
    for (let k = 0; k < n && plain.length; k++) {
      const i = plain.splice(Math.floor(this.rnd() * plain.length), 1)[0];
      this.convert(step, i, this.rnd() < 0.5 ? 1 : 2);
      hits.push(i);
    }
    return hits.length ? this.cascade(step, hits, []) : [];
  }

  private cascade(first: Step, firstHits: number[], swapped: number[]): Step[] {
    const steps: Step[] = [];
    let step = first;
    let hits = firstHits;
    for (;;) {
      this.beat(step, hits, swapped);
      steps.push(step);
      if (this.peeking || !this.matches().length) return steps;
      step = this.emptyStep(step.chain + 1);
      hits = [];
      swapped = [];
    }
  }

  private beat(step: Step, hits: number[], swapped: number[]): void {
    const into = new Map<number, number>();
    const queue = new Set<number>(hits);
    const nearMatch = new Set<number>();
    const born: { cell: number; kind: number; sp: Special }[] = [];

    for (const m of this.matches()) {
      const kind = this.kindAt(m.cells[0]);
      const sp: Special = m.longest >= 5 ? 4 : m.cross >= 0 ? 3 : m.longest === 4 ? (m.horizontal ? 1 : 2) : 0;
      if (sp) {
        const free = m.cells.filter((i) => this.canMove(i));
        const spot = free.find((i) => swapped.indexOf(i) >= 0) ?? (free.indexOf(m.cross) >= 0 ? m.cross : free[Math.floor(free.length / 2)]);
        if (spot !== undefined) {
          born.push({ cell: spot, kind: sp === 4 ? -1 : kind, sp: sp });
          for (const i of m.cells) into.set(i, spot);
        }
      }
      for (const i of m.cells) { queue.add(i); nearMatch.add(i); }
    }

    // Specials set each other off. A Set keeps growing while it is being walked.
    const fired = new Set<number>();
    for (const i of queue) {
      const p = this.pieces[i];
      if (!p || p.sp === 0 || this.ice[i] || fired.has(p.id)) continue;
      fired.add(p.id);
      const beam = this.beam(p.sp === 1 ? 'row' : p.sp === 2 ? 'col' : p.sp === 3 ? 'ember' : 'pot', i, 1, p.sp === 4 ? this.commonKind() : -1);
      step.beams.push(beam);
      for (const t of beam.targets) queue.add(t);
    }

    // Ice and crates also take a hit from a match right next to them, once per beat.
    const covered = new Set<number>(queue);
    for (const i of nearMatch) {
      if (colOf(i) > 0) covered.add(i - 1);
      if (colOf(i) < COLS - 1) covered.add(i + 1);
      if (rowOf(i) > 0) covered.add(i - COLS);
      if (rowOf(i) < ROWS - 1) covered.add(i + COLS);
    }
    for (const i of queue) {
      if (this.hole[i] || this.crate[i] || this.ice[i]) continue;
      const p = this.pieces[i];
      if (!p) continue;
      step.cleared.push({ id: p.id, kind: p.kind, cell: i, into: into.has(i) ? into.get(i)! : -1 });
      this.pieces[i] = null;
    }
    for (const i of covered) {
      if (this.ice[i]) step.ice.push({ cell: i, left: --this.ice[i] });
      else if (this.crate[i]) step.crate.push({ cell: i, left: --this.crate[i] });
    }
    for (const b of born) {
      const p: Piece = { id: this.nextId++, kind: b.kind, sp: b.sp };
      this.pieces[b.cell] = p;
      step.born.push({ id: p.id, kind: p.kind, sp: p.sp, cell: b.cell });
    }
    step.points = (step.cleared.length * 10 + step.born.length * 40 + (step.ice.length + step.crate.length) * 20) * step.chain;
    this.fall(step);
  }

  /** Pieces drop down their column. Ice and crates stay put; falling pieces pass behind them. */
  private fall(step: Step): void {
    for (let col = 0; col < COLS; col++) {
      const slots = this.colCells(col).filter((i) => !this.hole[i] && !this.crate[i] && !this.ice[i]);
      const kept: { p: Piece; from: number }[] = [];
      for (const i of slots) if (this.pieces[i]) kept.push({ p: this.pieces[i]!, from: i });
      const missing = slots.length - kept.length;
      slots.forEach((to, n) => {
        if (n < missing) {
          const p: Piece = { id: this.nextId++, kind: Math.floor(this.rnd() * this.kinds), sp: 0 };
          this.pieces[to] = p;
          step.fresh.push({ id: p.id, kind: p.kind, to: to, drop: missing - n });
        } else {
          const k = kept[n - missing];
          this.pieces[to] = k.p;
          if (k.from !== to) step.moved.push({ id: k.p.id, from: k.from, to: to });
        }
      });
    }
  }

  /** Rearrange the loose pieces until a move exists. Returns where each piece went. */
  shuffle(): { id: number; kind: number; sp: Special; to: number }[] {
    const cells: number[] = [];
    for (let i = 0; i < this.pieces.length; i++) if (this.canMove(i)) cells.push(i);
    const loose = cells.map((i) => this.pieces[i]!);
    for (let tries = 0; ; tries++) {
      for (let i = loose.length - 1; i > 0; i--) {
        const j = Math.floor(this.rnd() * (i + 1));
        [loose[i], loose[j]] = [loose[j], loose[i]];
      }
      // A mix that cannot be arranged gets new ingredients.
      if (tries > 60) for (const p of loose) if (p.sp === 0) p.kind = Math.floor(this.rnd() * this.kinds);
      cells.forEach((c, n) => { this.pieces[c] = loose[n]; });
      if (!this.matches().length && this.moves().length) break;
    }
    return cells.map((c) => ({ id: this.pieces[c]!.id, kind: this.pieces[c]!.kind, sp: this.pieces[c]!.sp, to: c }));
  }

  count(what: number): number {
    return (what === ICE ? this.ice : this.crate).filter((n) => n > 0).length;
  }
}

/** One level being played: the board plus guests, moves and score. */
class Night {
  kitchen: Kitchen;
  level: Level;
  moves: number;
  score = 0;
  served = 0;
  /** Extra moves were added, so moves left no longer earn stars. */
  helped = false;
  left: number[] = [];

  constructor(level: Level, rnd: () => number) {
    this.level = level;
    this.kitchen = new Kitchen(level, rnd);
    this.moves = level.moves;
    this.takeOrder();
  }

  get order(): Order { return this.level.orders[Math.min(this.served, this.level.orders.length - 1)]; }
  get won(): boolean { return this.served >= this.level.orders.length; }

  private takeOrder(): void {
    this.left = this.order.need.map(([item, count]) => (item < KINDS ? count : this.kitchen.count(item)));
  }

  take(step: Step): void {
    this.score += step.points;
    if (this.won) return;
    this.order.need.forEach(([item], n) => {
      const got = item === ICE ? step.ice.filter((x) => !x.left).length
        : item === CRATE ? step.crate.filter((x) => !x.left).length
          : step.cleared.filter((x) => x.kind === item).length;
      this.left[n] = Math.max(0, this.left[n] - got);
    });
  }

  get ready(): boolean { return !this.won && this.left.every((n) => n <= 0); }

  /** Hand the dish over and take the next order. */
  serve(): void {
    this.score += 200;
    this.served++;
    if (!this.won) this.takeOrder();
  }

  get stars(): number {
    if (this.helped) return 1;
    return this.moves >= this.level.stars[0] ? 3 : this.moves >= this.level.stars[1] ? 2 : 1;
  }
}

const TOMATO = 0, EGG = 1, RICE = 2, LEEK = 3, SHRIMP = 4, NASU = 5;

const LEVELS: Level[] = [
  { moves: 16, kinds: 5, stars: [8, 4], tip: 'swap', orders: [{ guest: 0, dish: 0, need: [[TOMATO, 12]] }] },
  { moves: 18, kinds: 5, stars: [8, 4], tip: 'four', lesson: 'four', orders: [{ guest: 1, dish: 1, need: [[EGG, 12], [RICE, 12]] }] },
  { moves: 20, kinds: 5, stars: [8, 4], tip: 'corner', lesson: 'corner', orders: [{ guest: 2, dish: 2, need: [[LEEK, 12]] }, { guest: 0, dish: 3, need: [[SHRIMP, 12]] }] },
  { moves: 18, kinds: 5, stars: [8, 4], tip: 'five', lesson: 'five', orders: [{ guest: 3, dish: 4, need: [[SHRIMP, 16], [RICE, 14]] }] },
  { moves: 23, kinds: 5, stars: [8, 4], tip: 'combo', orders: [{ guest: 4, dish: 5, need: [[EGG, 14], [TOMATO, 14]] }, { guest: 1, dish: 6, need: [[LEEK, 12]] }] },
  { moves: 18, kinds: 5, stars: [8, 4], tip: 'ice', orders: [{ guest: 2, dish: 7, need: [[ICE, 0], [SHRIMP, 14]] }],
    map: ['.......', '.......', '.......', '.......', '..111..', '.11111.', '.......', '.......'] },
  { moves: 25, kinds: 5, stars: [8, 4], orders: [{ guest: 0, dish: 1, need: [[RICE, 14]] }, { guest: 3, dish: 4, need: [[SHRIMP, 14], [LEEK, 14]] }],
    map: ['#.....#', '.......', '.......', '.......', '.......', '.......', '.......', '#.....#'] },
  { moves: 21, kinds: 5, stars: [8, 4], orders: [{ guest: 1, dish: 0, need: [[TOMATO, 18], [ICE, 0]] }],
    map: ['.......', '.......', '1.....1', '11...11', '11...11', '1.....1', '.......', '.......'] },
  { moves: 33, kinds: 6, stars: [8, 4], orders: [{ guest: 4, dish: 8, need: [[NASU, 14]] }, { guest: 2, dish: 2, need: [[LEEK, 14]] }] },
  { moves: 17, kinds: 5, stars: [8, 4], tip: 'crate', orders: [{ guest: 0, dish: 9, need: [[CRATE, 0], [EGG, 14]] }],
    map: ['.......', '.......', '.......', '.......', '..aaa..', '..aaa..', '.......', '.......'] },
  { moves: 26, kinds: 5, stars: [8, 4], orders: [{ guest: 3, dish: 3, need: [[SHRIMP, 16]] }, { guest: 1, dish: 5, need: [[TOMATO, 14], [EGG, 14]] }],
    map: ['.......', '.......', '.......', 'a.....a', 'aa...aa', 'a.....a', '.......', '.......'] },
  { moves: 33, kinds: 6, stars: [8, 4], orders: [{ guest: 2, dish: 8, need: [[NASU, 14], [TOMATO, 14]] }, { guest: 4, dish: 6, need: [[RICE, 10]] }],
    map: ['##...##', '#.....#', '.......', '.......', '.......', '.......', '.......', '.......'] },
  { moves: 22, kinds: 5, stars: [8, 4], tip: 'thick', orders: [{ guest: 0, dish: 7, need: [[ICE, 0]] }, { guest: 3, dish: 4, need: [[SHRIMP, 12], [RICE, 12]] }],
    map: ['.......', '.......', '.......', '...2...', '..222..', '...2...', '.......', '.......'] },
  { moves: 24, kinds: 5, stars: [8, 4], orders: [{ guest: 1, dish: 9, need: [[CRATE, 0]] }, { guest: 2, dish: 2, need: [[LEEK, 16], [TOMATO, 14]] }],
    map: ['.......', '.......', '.......', '.a...a.', '.a.a.a.', '.a...a.', '.......', '.......'] },
  { moves: 29, kinds: 6, stars: [8, 4], orders: [{ guest: 4, dish: 5, need: [[EGG, 14], [TOMATO, 14]] }, { guest: 0, dish: 7, need: [[ICE, 0]] }],
    map: ['#.....#', '.......', '.......', '.......', '.......', '.......', '.11111.', '#.111.#'] },
  { moves: 32, kinds: 5, stars: [8, 4], orders: [{ guest: 3, dish: 3, need: [[SHRIMP, 16]] }, { guest: 2, dish: 1, need: [[RICE, 16]] }, { guest: 1, dish: 0, need: [[TOMATO, 16]] }] },
  { moves: 23, kinds: 5, stars: [8, 4], orders: [{ guest: 0, dish: 9, need: [[CRATE, 0], [ICE, 0]] }, { guest: 4, dish: 6, need: [[LEEK, 14]] }],
    map: ['.......', '.......', '.......', '1..a..1', '1.aaa.1', '1..a..1', '.......', '.......'] },
  { moves: 36, kinds: 6, stars: [8, 4], orders: [{ guest: 2, dish: 8, need: [[NASU, 16], [LEEK, 14]] }, { guest: 3, dish: 4, need: [[SHRIMP, 14]] }],
    map: ['#.....#', '.......', '.......', '.......', '...a...', '..aaa..', '.......', '#.....#'] },
  { moves: 29, kinds: 5, stars: [8, 4], orders: [{ guest: 1, dish: 7, need: [[ICE, 0], [EGG, 16]] }, { guest: 0, dish: 9, need: [[CRATE, 0], [RICE, 14]] }],
    map: ['.......', '.......', '.......', 'b.....b', '.......', '.22222.', '.......', 'a.....a'] },
  { moves: 43, kinds: 6, stars: [8, 4], tip: 'last', orders: [{ guest: 4, dish: 5, need: [[EGG, 12], [TOMATO, 12]] }, { guest: 3, dish: 3, need: [[SHRIMP, 14]] }, { guest: 2, dish: 9, need: [[CRATE, 0], [NASU, 12]] }],
    map: ['#.....#', '.......', '.......', '.......', '.a...a.', '..a.a..', '.......', '#.....#'] },
];

export { COLS, CRATE, ICE, KINDS, Kitchen, LEVELS, Night, ROWS };

// ───────── Words ─────────

type Lang = 'en' | 'ja' | 'zh';
type Line = [en: string, ja: string, zh: string];

const WORDS: Record<string, Line> = {
  title: ['Midnight Yatai', '深夜屋台', '深夜屋台'],
  subtitle: ['Match ingredients, feed the night', 'そろえて作る、夜の一皿', '凑齐食材，做出深夜的一盘'],
  open: ['Open the stall', '店を開ける', '开张'],
  back: ['Back', 'もどる', '返回'],
  nights: ['Nights', '夜をえらぶ', '选择夜晚'],
  ranking: ['Ranking', 'ランキング', '排行榜'],
  night: ['Night #', '第#夜', '第 # 夜'],
  moves: ['moves', 'のこり', '剩余步数'],
  keys: ['Arrows: choose. Enter: lift. Arrow: swap.', '矢印で選び、Enterで持ち上げ、矢印で入れかえ。', '方向键选择，回车拿起，再按方向键交换。'],
  paused: ['Taking a break', 'ひと休み', '休息一下'],
  resume: ['Back to work', 'つづける', '继续'],
  retry: ['Try again', 'もう一度', '再来一次'],
  next: ['Next night', '次の夜へ', '下一夜'],
  finish: ['All nights', '夜の一覧', '回到夜晚列表'],
  served: ['Everyone is full!', '全員まんぷく！', '客人都吃饱了！'],
  over: ['Out of moves', '手がなくなった', '步数用完了'],
  nearly: ['Still waiting for:', 'まだ足りないもの', '还差这些'],
  more: ['Watch an ad: +5 moves', '広告を見て +5手', '看广告 +5 步'],
  score: ['Score', 'スコア', '得分'],
  best: ['Best #', 'ベスト #', '最高 #'],
  record: ['New best!', '新記録！', '新纪录！'],
  shuffle: ['No moves left here. Mixing!', '動かせないので混ぜます', '没有可走的了，重新摆放'],
  closing: ['Closing-time feast!', '閉店前の大盤ぶるまい！', '打烊前大放送！'],
  yum: ['Delicious!', 'おいしい！', '好吃！'],
  goal: ['8 moves left = 3 stars', '8手のこせば 星3つ', '剩 8 步以上得 3 星'],
  tip_swap: ['Swap two neighbours to line up\nthree of the same ingredient.', 'となり同士を入れかえて、\n同じ食材を3つそろえよう。', '交换相邻的两个食材，\n把三个相同的连成一线。'],
  tip_four: ['Line up four for a skewer.\nIt clears a whole line.', '4つそろえると「串」になる。\n一列まとめて消せる。', '连成四个会变成“串”，\n能清掉一整行或一整列。'],
  tip_corner: ['Match an L or T shape for an ember.\nIt clears everything around it.', 'L字かT字にそろえると「炭火」。\nまわりをまとめて消せる。', '连成 L 形或 T 形会变成“炭火”，\n能清掉周围一圈。'],
  tip_five: ['Line up five for the big pot. Swap it\nwith an ingredient to take them all.', '5つそろえると「大鍋」。入れかえた\n食材をぜんぶ集められる。', '连成五个会变成“大锅”，和哪种食材\n交换，就收走全部那种食材。'],
  tip_combo: ['Swap two special pieces\nwith each other for a big effect.', '特別なもの同士を入れかえると、\nもっと大きな効果。', '把两个特殊食材互相交换，\n效果会更大。'],
  tip_ice: ['Frozen pieces do not move.\nMatch them, or right beside them.', '凍った食材は動かせない。\nそろえるか、となりでそろえよう。', '冻住的食材不能移动，\n连到它或在它旁边连线就能化开。'],
  tip_crate: ['Match right beside a crate\nto break it open.', '木箱はとなりでそろえると\nこわせる。', '在木箱旁边连线，\n就能把它打开。'],
  tip_thick: ['Thick ice needs two hits.', '厚い氷は2回でとける。', '厚冰要两次才能化开。'],
  tip_last: ['The last night of the festival.\nGood luck!', '祭りの最後の夜。\nがんばろう！', '祭典的最后一夜，\n加油！'],
};

const DISHES: Line[] = [
  ['Tomato salad', '冷やしトマト', '冰镇番茄'],
  ['Egg on rice', 'たまごかけごはん', '鸡蛋拌饭'],
  ['Grilled leek', '焼きねぎ', '烤大葱'],
  ['Fried shrimp', 'えびフライ', '炸虾'],
  ['Shrimp rice bowl', 'えび丼', '虾仁盖饭'],
  ['Tomato omelette', 'トマトオムレツ', '番茄蛋卷'],
  ['Leek rice ball', 'ねぎおにぎり', '葱香饭团'],
  ['Chilled hotpot', '冷やしおでん', '冰镇关东煮'],
  ['Braised aubergine', 'なすの煮びたし', '酱烧茄子'],
  ["Market chef's plate", '市場のおまかせ', '市场随心拼盘'],
];

// ───────── Look ─────────

/** Every picture with its size on screen, as listed in art.md. The files are up to three times larger. */
const PICTURES: Record<string, [width: number, height: number]> = {
  pot: [86, 86], ember: [92, 92], ice1: [88, 88], ice2: [90, 90], crate1: [88, 88], crate2: [90, 90], 'stick-row': [108, 34], 'stick-col': [34, 108],
  'bg-street': [760, 1400], 'stall-back': [760, 320], 'title-stall': [700, 600], awning: [780, 130], counter: [780, 64],
  frame: [240, 240], cell: [92, 92], pick: [104, 104], lantern: [120, 150], 'lantern-off': [120, 150], order: [352, 226], 'dish-plate': [92, 92],
  panel: [360, 360], sign: [460, 112], 'btn-red': [270, 92], 'btn-gold': [270, 92], 'btn-indigo': [270, 92], 'btn-green': [270, 92], 'btn-pause': [76, 76],
  star: [120, 120], 'star-off': [120, 120], hand: [100, 120],
  'p-ice': [44, 44], 'p-wood': [44, 44], 'p-steam': [128, 128], 'p-petal': [40, 40],
};
for (let k = 0; k < KINDS; k++) PICTURES['food' + k] = [80, 80];
for (let g = 0; g < 5; g++) PICTURES['guest' + g] = PICTURES['happy' + g] = [200, 270];
for (let d = 0; d < DISHES.length; d++) PICTURES['dish' + d] = [170, 130];

/** How much of each edge stays as it is when a picture is stretched: left, top, right, bottom. */
const EDGES: Record<string, [number, number, number, number]> = { btn: [46, 44, 46, 44], panel: [58, 58, 58, 58], frame: [60, 60, 60, 60], sign: [70, 50, 70, 50] };

const IMAGES: Record<string, string> = {};
for (const name of Object.keys(PICTURES)) IMAGES[name] = name + '.png';

const W = 720;
const H = 1360;
const CELL = 92;
const BOARD_Y = -128;
const BOARD_TOP = BOARD_Y + (ROWS * CELL) / 2;
const GUEST = { x: -252, y: 392 };
const CARD = { x: 30, y: 404, w: 336, h: 210 };
const LAMP = { x: 286, y: 402 };

const INK = '#3a2016';
const CREAM = '#fff0d2';
const RED = '#c8342a';
const GOLD = '#ffb648';
const EDGE = '#4a1a12';
const KIND_COLORS = ['#ff6a52', '#ffc24a', '#f4f1ea', '#7fd067', '#ff9a4d', '#a57bf0'];

/** Draw order. Falling pieces start above the board, so the stall front has to cover them. */
const L = { back: -20, board: 0, mark: 3, piece: 10, ice: 14, effect: 20, stall: 30, guest: 32, front: 36, card: 40, fly: 60, shade: 100, panel: 104 };

/** The pictures an ingredient, cover or guest is made of, back to front. */
const look = (name: string): string[] => [name];

/** Several actors that move, turn and scale as one. */
class Group {
  x = 0;
  y = 0;
  scale = 1;
  squash = 1;
  angle = 0;
  alpha = 1;
  parts: { a: Actor; x: number; y: number; angle: number }[] = [];

  constructor(ctx: Ctx, pictures: string[], x: number, y: number, layer: number, tags: string[] = []) {
    pictures.forEach((name, n) => {
      const [width, height] = PICTURES[name];
      this.parts.push({ a: ctx.world.spawn({ x: x, y: y, layer: layer, tags: n === 0 ? tags : [], image: name, size: { width: width, height: height } }), x: 0, y: 0, angle: 0 });
    });
    this.at(x, y);
  }

  add(other: Group): this {
    this.parts.push(...other.parts);
    this.at(this.x, this.y);
    return this;
  }

  at(x: number, y: number): void {
    this.x = x;
    this.y = y;
    const turn = (this.angle * Math.PI) / 180;
    const cos = Math.cos(turn);
    const sin = Math.sin(turn);
    const sx = this.scale / Math.sqrt(this.squash);
    const sy = this.scale * this.squash;
    for (const p of this.parts) {
      p.a.x = x + (p.x * cos - p.y * sin) * sx;
      p.a.y = y + (p.x * sin + p.y * cos) * sy;
      p.a.angle = this.angle + p.angle;
      // A turned part cannot be squashed along the screen axes, so it only scales.
      p.a.scaleX = p.angle ? this.scale : sx;
      p.a.scaleY = p.angle ? this.scale : sy;
    }
  }

  refresh(): void { this.at(this.x, this.y); }

  fade(alpha: number): void {
    this.alpha = alpha;
    for (const p of this.parts) p.a.alpha = alpha;
  }

  set layer(v: number) { for (const p of this.parts) p.a.layer = v; }

  kill(): void {
    for (const p of this.parts) if (p.a.alive) p.a.kill();
    this.parts = [];
  }
}

const clamp = (v: number, lo: number, hi: number): number => Math.max(lo, Math.min(hi, v));
const mix = (a: number, b: number, k: number): number => a + (b - a) * k;
const easeOut = (k: number): number => 1 - (1 - k) * (1 - k);
const easeIn = (k: number): number => k * k;
const easeBack = (k: number): number => 1 + 2.7 * Math.pow(k - 1, 3) + 1.7 * Math.pow(k - 1, 2);

type Paint = 'red' | 'gold' | 'indigo' | 'green';

/** Animation clock, pictures, buttons and words shared by all scenes. */
class Stage {
  ctx: Ctx;
  lang: Lang;
  private anims: { t: number; wait: number; span: number; fn: (k: number) => void; done: () => void }[] = [];
  private tickers: ((dt: number) => void)[] = [];
  fx: Fx;
  private sk: Skin;
  /** The keyboard on buttons. */
  keys: Keys;

  constructor(ctx: Ctx) {
    this.ctx = ctx;
    this.keys = new Keys(ctx, L.panel);
    this.fx = fx(ctx, { layer: L.effect, limit: 420 });
    this.sk = skin(ctx);
    const l = ctx.platform.lang.slice(0, 2);
    this.lang = l === 'ja' || l === 'zh' ? l : 'en';
    ctx.world.spawn({ x: 0, y: 0, update: (_self, dt) => { this.keys.update(dt); this.tick(dt); } });
  }

  say(key: string, value: string | number = ''): string {
    return this.pick(WORDS[key]).replace('#', String(value));
  }

  pick(line: Line): string {
    return line[this.lang === 'en' ? 0 : this.lang === 'ja' ? 1 : 2];
  }

  each(fn: (dt: number) => void): void { this.tickers.push(fn); }

  /** Calls fn with 0 to 1 over `span` seconds. */
  run(span: number, fn: (k: number) => void, wait = 0): Promise<void> {
    return new Promise((done) => { this.anims.push({ t: 0, wait: wait, span: span, fn: fn, done: done }); });
  }

  private tick(dt: number): void {
    for (const fn of this.tickers) fn(dt);
    const playing = this.anims;
    this.anims = [];
    for (const a of playing) {
      if (a.wait > 0) a.wait -= dt;
      else {
        a.t = Math.min(1, a.t + dt / a.span);
        a.fn(a.t);
      }
      if (a.t >= 1) a.done(); else this.anims.push(a);
    }
  }

  /** A picture at its listed size times `scale`. */
  pic(name: string, x: number, y: number, layer: number, scale = 1): Actor {
    const [width, height] = PICTURES[name];
    return this.ctx.world.spawn({ x: x, y: y, image: name, size: { width: width * scale, height: height * scale }, layer: layer });
  }

  /** A picture stretched to any size; its edges keep their thickness. */
  skin(name: string, x: number, y: number, w: number, h: number, layer: number): Actor {
    // The files hold three pixels for every pixel on screen.
    const inset = EDGES[name.split('-')[0]].map((v) => v * 3) as [number, number, number, number];
    return this.sk.panel({ x: x, y: y, width: w, height: h, layer: layer, style: { image: name, inset: inset, scale: 1 / 3 } });
  }

  /** Quiet words: hints, names, small print. */
  text(x: number, y: number, text: string, size: number, color: string, layer: number, tags: string[] = []): Actor {
    return this.ctx.world.spawn({ x: x, y: y, text: { text: text, size: size, color: color, font: 'body', align: 'center', ...(color === CREAM || color === GOLD ? { outline: { color: '#24121a', width: 2 } } : {}) }, layer: layer, tags: tags });
  }

  /** Words painted on the stall: titles, buttons, numbers. Light letters get a dark brown edge and a short shadow. */
  sign(x: number, y: number, text: string, size: number, color: string, layer: number, font = this.signFont(text)): Actor {
    const dark = color === INK;
    return this.ctx.world.spawn({ x: x, y: y, layer: layer, text: {
      text: text, size: size, color: color, font: font, align: 'center',
      ...(dark ? {} : { outline: { color: EDGE, width: Math.max(2, Math.round(size / 11)) }, shadow: { color: '#1a0a08aa', dy: -Math.max(2, Math.round(size / 14)), blur: 2 } }),
    } });
  }

  /** The brush letters exist for Japanese and Latin; Chinese signs have their own. */
  private signFont(text: string): string {
    return this.lang === 'zh' && /[^\x20-\x7e]/.test(text) ? 'sign-zh' : 'sign';
  }

  box(x: number, y: number, w: number, h: number, color: string, layer: number, radius = 0, angle = 0): Actor {
    const a = this.ctx.world.spawn({ x: x, y: y, shape: { kind: 'rect', width: w, height: h, color: color, radius: radius }, layer: layer });
    a.angle = angle;
    return a;
  }

  dot(x: number, y: number, radius: number, color: string, layer: number): Actor {
    return this.ctx.world.spawn({ x: x, y: y, shape: { kind: 'circle', radius: radius, color: color }, layer: layer });
  }

  /** Big words that pop up over the board and drift away. */
  shout(x: number, y: number, text: string, size: number, color: string, hold = 0.45): void {
    // Long cries shrink to the screen. Latin letters are about 0.62 as wide as they are high.
    let wide = 0;
    for (const c of text) wide += c < '\u2000' ? 0.62 : 1.02;
    const a = this.sign(x, y, text, Math.min(size, (W - 60) / wide), color, L.fly + 5);
    void this.run(0.2, (k) => { a.scaleX = a.scaleY = Math.max(0.01, easeBack(k)); })
      .then(() => this.run(0.35, (k) => { a.y += 1; a.alpha = 1 - k; }, hold))
      .then(() => a.kill());
  }

  button(x: number, y: number, w: number, h: number, label: string, paint: Paint, layer: number, tag: string, fn: () => void): Actor[] {
    const face = this.skin('btn-' + paint, x, y, w, h, layer);
    // Letters are about 0.62 as wide as they are high, kana and characters about 1.
    let wide = 0;
    for (const c of label) wide += c < '\u2000' ? 0.62 : 1.02;
    const text = this.sign(x, y + h * 0.04, label, Math.min(46, h * 0.46, (w - 56) / wide), paint === 'gold' ? INK : CREAM, layer);
    // The marker only tells an automatic playtest where the button is.
    const mark = this.ctx.world.spawn({ x: x, y: y, tags: ['button', tag] });
    let used = false;
    const go = (): void => {
      if (used) return;
      used = true;
      hear(this.ctx, 'tap', { volume: 0.85 });
      const press = (k: number): void => { face.scaleX = face.scaleY = text.scaleX = text.scaleY = 1 - 0.06 * k; };
      void this.run(0.07, press).then(() => this.run(0.09, (k) => press(1 - k)))
        .then(() => { used = false; if (face.alive) fn(); });
    };
    face.onTap(go);
    this.keys.add(face, tag, w, h, go);
    return [face, text, mark];
  }
}

// ───────── Shared scenery ─────────

/** The alley behind everything. `dim` darkens it where a board or a list needs quiet. */
function street(s: Stage, dim: number): void {
  s.pic('bg-street', 0, 0, L.back);
  if (dim) s.box(0, 0, W + 40, H + 40, '#140d20', L.back + 1).alpha = dim;
}

/** A paper lantern whose light swells very slowly. */
function lantern(s: Stage, x: number, y: number, scale: number, layer: number): Actor {
  const paper = s.pic('lantern', x, y, layer, scale);
  s.fx.emitter(FX.lamplight, { follow: paper, rate: 0.6, scale: scale, layer: layer + 1 });
  return paper;
}

let musicOn = false;
function startMusic(ctx: Ctx): void {
  if (musicOn) return;
  musicOn = true;
  ctx.audio.music('night', { volume: 0.42 });
}

interface Progress { best: number[]; stars: number[]; open: number }

function progress(ctx: Ctx): Progress {
  return ctx.save.get<Progress>('progress', { best: [], stars: [], open: 1 });
}

function total(p: Progress): number {
  return p.best.reduce((sum, v) => sum + (v || 0), 0);
}

// ───────── Scenes ─────────

function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx);
  s.keys.free = true;
  s.keys.sheet = Infinity;
  startMusic(ctx);
  street(s, 0);
  const saved = progress(ctx);

  s.pic('title-stall', 0, 24, L.stall);
  const guests = [0, 3, 1].map((g, i) => new Group(ctx, look('happy' + g), -170 + i * 170, 30, L.guest));
  guests.forEach((g, i) => {
    g.scale = 0.72;
    let hop = 0;
    g.parts[0].a.onTap(() => { hop = 1; hear(ctx, 'tap', { volume: 0.85 }); s.fx.burst(FX.arrive, g.x, 120, { layer: L.panel - 1 }); });
    s.each((dt) => {
      hop = Math.max(0, hop - dt * 2);
      g.squash = 1 + 0.012 * Math.sin(ctx.time.now * 1.3 + i * 1.7) + 0.05 * Math.sin(hop * Math.PI);
      g.at(g.x, 24 + (g.squash - 1) * 97 + 22 * Math.sin(hop * Math.PI));
    });
  });
  s.pic('counter', 0, -86, L.front, 0.86);
  for (let k = 0; k < KINDS; k++) s.pic('food' + k, -230 + k * 92, -56, L.front + 1, 0.86);
  s.fx.emitter(FX.steam(1, 120), { x: 40, y: 10, rate: 1.4, layer: L.front });
  s.fx.emitter(FX.petals, { x: 60, y: H / 2, rate: 0.7, layer: L.panel - 2 });

  const size = s.lang === 'en' ? 78 : 128;
  // The name of the stall is written the same way in Chinese and Japanese.
  const name = s.sign(0, 446, s.say('title'), size, CREAM, L.panel, 'sign');
  s.text(0, 340, s.say('subtitle'), 32, GOLD, L.panel);
  void s.run(0.5, (k) => { name.scaleX = name.scaleY = Math.max(0.01, easeBack(k)); });

  const next = clamp(saved.open, 1, LEVELS.length);
  s.button(0, -290, 420, 104, s.say('open'), 'red', L.panel, 'open', () => ctx.goto('play', { level: next }));
  s.button(-112, -412, 206, 84, s.say('nights'), 'indigo', L.panel, 'nights', () => ctx.goto('nights'));
  s.button(112, -412, 206, 84, s.say('ranking'), 'indigo', L.panel, 'ranking', () => ctx.platform.rank.show());
  s.text(-14, -520, s.say('night', next) + '   ' + saved.stars.reduce((sum, v) => sum + (v || 0), 0) + ' / ' + LEVELS.length * 3, 30, CREAM, L.panel);
  s.pic('star', 146, -518, L.panel, 0.34);
}

function nightsScene(ctx: Ctx): void {
  const s = new Stage(ctx);
  s.keys.free = true;
  s.keys.sheet = Infinity;
  street(s, 0.35);
  s.pic('awning', 0, 616, L.stall, 1.14);
  s.skin('sign', 0, 530, 420, 100, L.panel - 1);
  const saved = progress(ctx);
  s.keys.first = 'night-' + clamp(saved.open, 1, LEVELS.length);
  s.sign(0, 533, s.say('nights'), 44, CREAM, L.panel);
  LEVELS.forEach((_, n) => {
    const x = -249 + (n % 4) * 166;
    const y = 392 - Math.floor(n / 4) * 178;
    const open = n < saved.open;
    const lamp = open ? lantern(s, x, y, 0.86, L.front) : s.pic('lantern-off', x, y, L.front, 0.86);
    const label = s.sign(x, y - 5, String(n + 1), 40, open ? '#ffffff' : '#8d82a8', L.panel);
    if (!open) return;
    const stars = saved.stars[n] || 0;
    for (let i = 0; i < 3; i++) s.pic(i < stars ? 'star' : 'star-off', x - 32 + i * 32, y - 78, L.panel, 0.26);
    ctx.world.spawn({ x: x, y: y, tags: ['button', 'night-' + (n + 1)] });
    const go = (): void => {
      hear(ctx, 'tap', { volume: 0.85 });
      for (const a of [lamp, label]) void a.tween({ scaleX: 1.12, scaleY: 1.12 }, 0.09);
      ctx.time.after(0.12, () => ctx.goto('play', { level: n + 1 }));
    };
    lamp.onTap(go);
    s.keys.add(lamp, 'night-' + (n + 1), 118, 128, go);
  });
  s.button(0, -560, 260, 84, s.say('back'), 'indigo', L.panel, 'back', () => ctx.goto('title'));
}

interface PieceView { body: Group; mark: Group | null; sp: Special; kind: number; cell: number }

function playScene(ctx: Ctx, data?: unknown): void {
  const levelNo = clamp((data as { level?: number } | undefined)?.level ?? 1, 1, LEVELS.length);
  const level = LEVELS[levelNo - 1];
  const s = new Stage(ctx);
  const night = new Night(level, () => ctx.random.next());
  const board = grid<number>(ctx, { cols: COLS, rows: ROWS, cell: CELL, center: { x: 0, y: BOARD_Y } });
  const spot = (i: number): { x: number; y: number } => board.toWorld(colOf(i), rowOf(i));
  const sound = (name: string, volume = 0.95): void => hear(ctx, name, { volume: volume });

  let busy = true;
  let ended = false;
  let menuOpen = false;
  let continued = false;
  let touched = false;
  let idleFor = 0;
  let flying = 0;
  let selected = -1;
  let queued: { a: number; b: number; at: number } | null = null;

  startMusic(ctx);
  ctx.platform.event('level_start', { level: levelNo });

  // ── scenery ──
  street(s, 0.3);
  s.skin('frame', 0, BOARD_Y, COLS * CELL + 60, ROWS * CELL + 60, L.board);
  for (let i = 0; i < COLS * ROWS; i++) if (!night.kitchen.hole[i]) s.pic('cell', spot(i).x, spot(i).y, L.board + 1);
  s.pic('stall-back', 0, 404, L.stall);
  s.pic('awning', 0, 594, L.front, 1.14);
  s.pic('counter', 0, 274, L.front, 1.34);
  s.skin('sign', 0, 634, 250, 74, L.card);

  s.sign(-262, 636, s.say('night', levelNo), 32, CREAM, L.card);
  const scoreText = s.sign(0, 636, '0', 42, GOLD, L.card);

  // ── moves lantern ──
  const lamp = lantern(s, LAMP.x, LAMP.y, 0.98, L.card);
  const movesText = s.sign(LAMP.x, LAMP.y - 4, String(night.moves), 56, '#ffffff', L.card);
  s.sign(LAMP.x, LAMP.y - 90, s.say('moves'), 27, CREAM, L.card);
  s.each(() => {
    const low = night.moves <= 5 && !ended;
    const k = low ? 1.04 + 0.03 * Math.sin(ctx.time.now * 2.5) : 1;
    for (const a of [lamp, movesText]) a.scaleX = a.scaleY = k;
  });
  // Touched, it swings once on its string and the line below the board says what the moves are good for.
  lamp.onTap(() => {
    sound('tap', 0.6);
    tell('goal');
    void s.run(1.6, (k) => { const a = 7 * Math.sin(k * Math.PI * 3) * (1 - k); lamp.angle = a; lamp.x = LAMP.x + a * 1.2; movesText.x = lamp.x; });
  });

  // ── stars and hints under the board ──
  const starPics = [0, 1, 2].map((i) => { s.pic('star-off', -60 + i * 60, -552, L.card, 0.42); return s.pic('star', -60 + i * 60, -552, L.card + 1, 0.42); });
  const tipText = s.text(0, -624, level.tip ? s.say('tip_' + level.tip) : s.say('goal'), 28, CREAM, L.card);
  /** The line under the board says something else for once. */
  const tell = (key: string): void => {
    tipText.setText(s.say(key));
    void s.run(0.3, (k) => { tipText.scaleX = tipText.scaleY = 1 + 0.08 * Math.sin(k * Math.PI); });
  };
  let shownStars = 3;
  const showMoves = (): void => {
    movesText.setText(String(night.moves));
    const stars = night.stars;
    if (stars === shownStars) return;
    for (let i = 0; i < 3; i++) starPics[i].alpha = i < stars ? 1 : 0;
    shownStars = stars;
  };
  showMoves();

  // ── guest and order card ──
  let guest: Group | null = null;
  let guestHop = 0;
  /** Seconds the guest keeps smiling, whether they are eating, and how far they lean (degrees, now and wanted). */
  let smile = 0;
  let eating = false;
  let lean = 0;
  let steps = 0;
  let guestX = GUEST.x;
  const newGuest = (name: string, x: number): Group => {
    const g = new Group(ctx, look(name), x, GUEST.y, L.guest);
    g.parts[0].a.onTap(() => { if (menuOpen || ended) return; guestHop = Math.max(guestHop, 0.8); sound('tap', 0.6); });
    return g;
  };
  const please = (seconds: number): void => {
    if (!guest || ended) return;
    if (smile <= 0) guest.parts[0].a.setImage('happy' + night.order.guest);
    smile = Math.max(smile, seconds);
  };

  let card: Actor[] = [];
  let goals: { icon: Group; count: Actor; item: number; shown: number; x: number; y: number }[] = [];
  s.each((dt) => {
    guestHop = Math.max(0, guestHop - dt * 3);
    if (!guest) return;
    if (smile > 0 && !eating && !night.won) { smile -= dt; if (smile <= 0) guest.parts[0].a.setImage('guest' + night.order.guest); }
    // Leans over the counter while food flies to the order or the moves run low, and hangs the head when it is over.
    const to = ended && !night.won ? 7 : flying > 0 ? -5 : night.moves <= 5 && !eating ? -3 : 0;
    lean += (to - lean) * Math.min(1, dt * 5);
    const now = ctx.time.now;
    const chew = eating ? 0.022 * Math.sin(now * 7) : 0;
    guest.squash = 1 + 0.012 * Math.sin(now * 1.5) + chew + 0.05 * Math.sin(guestHop * Math.PI) - (ended && !night.won ? 0.04 : 0);
    guest.angle = lean + 2 * Math.sin(steps * Math.PI);
    // The feet stay where they are: only the upper body moves.
    guest.at(guestX - Math.sin((guest.angle * Math.PI) / 180) * 135, GUEST.y + (guest.squash - 1) * 135 + 26 * Math.sin(guestHop * Math.PI) + 9 * Math.abs(Math.sin(steps * Math.PI)));
  });

  const clearCard = (): void => {
    for (const a of card) a.kill();
    for (const g of goals) { g.icon.kill(); g.count.kill(); }
    card = [];
    goals = [];
  };

  const showOrder = async (): Promise<void> => {
    const order = night.order;
    if (guest) guest.kill();
    guestX = -W / 2 - 120;
    smile = 0;
    guest = newGuest('guest' + order.guest, guestX);
    // Three steps up to the stall.
    void s.run(0.75, (k) => { guestX = mix(-W / 2 - 120, GUEST.x, easeOut(k)); steps = 3 * k; }).then(() => { steps = 0; });
    clearCard();
    card = [
      s.pic('order', CARD.x, CARD.y, L.card),
      s.box(CARD.x, CARD.y + 52, CARD.w - 60, 2, '#cdb083', L.card),
      s.sign(CARD.x, CARD.y + 76, s.pick(DISHES[order.dish]), 28, INK, L.card),
    ];
    for (let i = 0; i < level.orders.length; i++) {
      if (level.orders.length > 1) card.push(s.dot(CARD.x + (i - (level.orders.length - 1) / 2) * 22, CARD.y - 88, 5, i < night.served ? '#5f8f3a' : i === night.served ? RED : '#d9c3a0', L.card));
    }
    goals = order.need.map(([item], n) => {
      const x = CARD.x + (n - (order.need.length - 1) / 2) * 140;
      const y = CARD.y + 2;
      card.push(s.pic('dish-plate', x, y, L.card, 0.96));
      const icon = new Group(ctx, look(item === ICE ? 'ice2' : item === CRATE ? 'crate1' : 'food' + item), x, y, L.card + 1);
      icon.scale = 0.74;
      icon.refresh();
      icon.parts[0].a.onTap(() => showWhere(item));
      return { icon: icon, count: s.sign(x, y - 62, String(night.left[n]), 34, INK, L.card + 1), item: item, shown: night.left[n], x: x, y: y };
    });
    await s.run(0.25, (k) => {
      const v = Math.max(0.01, easeBack(k));
      for (const a of card) a.scaleY = v;
      for (const x of goals) { x.icon.scale = 0.74 * v; x.icon.refresh(); }
    });
  };

  const tickGoal = (item: number): void => {
    const g = goals.find((x) => x.item === item);
    if (!g || g.shown <= 0) return;
    g.shown--;
    g.count.setText(g.shown ? String(g.shown) : '');
    if (g.shown === 0) {
      card.push(s.pic('star', g.x, g.y - 60, L.card + 1, 0.32));
      sound('goal'); s.fx.burst(FX.bloom, g.x, g.y, { layer: L.fly + 1 });
      please(1.4);
    }
    guestHop = Math.max(guestHop, 0.6);
    void s.run(0.16, (k) => {
      const v = 1 + 0.25 * Math.sin(k * Math.PI);
      if (g.count.alive) g.count.scaleX = g.count.scaleY = v;
      g.icon.scale = 0.74 * v;
      g.icon.refresh();
    });
  };

  // ── pieces ──
  const views = new Map<number, PieceView>();

  const dress = (v: PieceView, sp: Special): void => {
    if (v.mark) v.mark.kill();
    v.mark = sp === 1 || sp === 2 || sp === 3 ? new Group(ctx, look(sp === 1 ? 'stick-row' : sp === 2 ? 'stick-col' : 'ember'), v.body.x, v.body.y, sp === 3 ? L.piece - 1 : L.piece + 1) : null;
    if (v.mark) {
      // A warm bed of light under the food says at a glance that this piece can do more.
      const bed = s.box(v.body.x, v.body.y, 82, 82, GOLD, L.piece - 2, 18);
      bed.alpha = 0.42;
      v.mark.parts.push({ a: bed, x: 0, y: 0, angle: 0 });
    }
    v.sp = sp;
  };
  const makePiece = (id: number, kind: number, sp: Special, cell: number, x: number, y: number): PieceView => {
    const v: PieceView = { body: new Group(ctx, look(kind < 0 ? 'pot' : 'food' + kind), x, y, L.piece, ['piece', 'k' + kind, 's' + sp]), mark: null, sp: sp, kind: kind, cell: cell };
    if (sp) dress(v, sp);
    views.set(id, v);
    return v;
  };
  const place = (v: PieceView, x: number, y: number): void => {
    v.body.at(x, y);
    if (v.mark) { v.mark.scale = v.body.scale; v.mark.at(x, y); }
  };
  const size = (v: PieceView, scale: number): void => {
    v.body.scale = Math.max(0.01, scale);
    place(v, v.body.x, v.body.y);
  };
  const drop = (id: number): void => {
    const v = views.get(id);
    if (!v) return;
    if (v.mark) v.mark.kill();
    v.body.kill();
    views.delete(id);
  };
  // Special pieces breathe so that they stand out.
  s.each(() => {
    for (const v of views.values()) {
      if (!v.sp || !v.mark) continue;
      v.mark.parts[0].a.alpha = (0.93 + 0.07 * Math.sin(ctx.time.now * 1.5));
    }
  });

  const covers = new Map<number, Group>();
  const cover = (cell: number, name: string | null): void => {
    covers.get(cell)?.kill();
    covers.delete(cell);
    if (!name) return;
    const p = spot(cell);
    const g = new Group(ctx, look(name), p.x, p.y, L.ice, ['cover', name]);
    // The ice picture is almost clear, so a cold veil makes frozen food stand out at a glance.
    if (name.startsWith('ice')) {
      const veil = s.box(p.x, p.y, 80, 80, '#9fdcff', L.ice - 1, 16);
      veil.alpha = name === 'ice2' ? 0.46 : 0.32;
      g.parts.push({ a: veil, x: 0, y: 0, angle: 0 });
    }
    covers.set(cell, g);
  };

  night.kitchen.pieces.forEach((p, i) => {
    if (night.kitchen.ice[i]) cover(i, 'ice' + night.kitchen.ice[i]);
    if (night.kitchen.crate[i]) cover(i, 'crate' + night.kitchen.crate[i]);
    if (!p) return;
    const to = spot(i);
    const v = makePiece(p.id, p.kind, p.sp, i, to.x, to.y + 900);
    void s.run(0.42, (k) => place(v, to.x, mix(to.y + 900, to.y, easeOut(k))), 0.1 + colOf(i) * 0.03 + (ROWS - rowOf(i)) * 0.025);
  });

  /** A frozen or boxed cell was touched: it gives a little and the line below says how to open it. */
  const knock = (cell: number): void => {
    const g = covers.get(cell);
    if (!g) return;
    const p = spot(cell);
    const v = viewAt(cell);
    sound('nope', 0.8);
    tell(night.kitchen.crate[cell] ? 'tip_crate' : 'tip_ice');
    void s.run(0.3, (k) => {
      const x = p.x + 5 * Math.sin(k * Math.PI * 2) * (1 - k);
      g.at(x, p.y);
      if (v && v.cell === cell) place(v, x, p.y);
    });
  };
  /** Touching a dish on the order shows where its ingredient lies. */
  const showWhere = (item: number): void => {
    if (busy || ended || menuOpen) return;
    dropHint();
    sound('tap', 0.6);
    const swell = (k: number): number => 1 + 0.2 * Math.sin(k * Math.PI);
    if (item === ICE || item === CRATE) {
      for (const [cell, g] of covers) if ((item === ICE) === (night.kitchen.ice[cell] > 0)) void s.run(0.7, (k) => { g.scale = swell(k); g.refresh(); });
      return;
    }
    for (const v of views.values()) if (v.kind === item) void s.run(0.7, (k) => size(v, swell(k)));
  };
  /** A blast or a skewer pushes the food beside it away for a moment. */
  const push = (from: { x: number; y: number }, across: boolean, along: boolean, clear: number, reach: number, by: number): void => {
    for (const v of views.values()) {
      if (covers.has(v.cell)) continue;
      const p = spot(v.cell);
      const dx = along ? p.x - from.x : 0;
      const dy = across ? p.y - from.y : 0;
      const d = Math.hypot(dx, dy);
      if (d < clear || d > reach) continue;
      const far = by * (1 - (d - clear) / (reach - clear) * 0.7);
      void s.run(0.2, (k) => { if (views.get(night.kitchen.pieces[v.cell]?.id ?? -1) === v) place(v, p.x + (dx / d) * far * Math.sin(k * Math.PI), p.y + (dy / d) * far * Math.sin(k * Math.PI)); });
    }
  };

  // ── selection and hint ──
  const ring = s.pic('pick', 5000, 0, L.effect - 1);
  const select = (i: number): void => {
    // The chosen piece is held up a little.
    const old = selected >= 0 ? viewAt(selected) : undefined;
    if (old && selected !== i) void s.run(0.12, (k) => size(old, mix(1.12, 1, k)));
    const now = i >= 0 ? viewAt(i) : undefined;
    if (now) void s.run(0.16, (k) => size(now, 1 + 0.12 * easeBack(k)));
    selected = i;
    if (i < 0) { ring.x = 5000; return; }
    const p = spot(i);
    ring.x = p.x;
    ring.y = p.y;
    sound('tap', 0.6);
  };
  const hand = s.pic('hand', 5000, 0, L.effect + 5, 0.9);
  let hint: [number, number] | null = null;
  const lessonSwap = level.lesson ? LESSONS[level.lesson].swap.map(([c, r]) => cellOf(c, r)) as [number, number] : null;
  const viewAt = (cell: number): PieceView | undefined => {
    const p = night.kitchen.pieces[cell];
    return p ? views.get(p.id) : undefined;
  };
  const dropHint = (): void => {
    if (hint) for (const i of hint) { const v = viewAt(i); if (v) { v.body.angle = 0; v.body.refresh(); } }
    hint = null;
    idleFor = 0;
    hand.x = 5000;
  };
  /** The move that lines up the most, so a hint is worth taking. */
  const bestMove = (): [number, number] | null => {
    let best: [number, number] | null = null;
    let top = -1;
    for (const m of night.kitchen.moves()) {
      const step = night.kitchen.peek(m[0], m[1]);
      let value = step.born.length * 3 + step.cleared.length;
      night.order.need.forEach(([item], n) => { if (night.left[n] > 0) value += 2 * step.cleared.filter((c) => c.kind === item).length; });
      if (value > top) { top = value; best = m; }
    }
    return best;
  };
  s.each((dt) => {
    if (busy || ended || menuOpen || selected >= 0) return;
    idleFor += dt;
    const teach = !touched && level.tip !== undefined && levelNo <= 4;
    if (!hint && idleFor > (teach ? 0.4 : 7)) hint = teach && lessonSwap ? lessonSwap : bestMove();
    if (!hint) return;
    const a = spot(hint[0]);
    const b = spot(hint[1]);
    if (teach) {
      const t = (ctx.time.now % 1.9) / 1.9;
      const k = clamp((t - 0.2) / 0.45, 0, 1);
      // The finger tip is at the top of the picture, so the hand hangs below the cell it points at.
      hand.x = mix(a.x, b.x, easeOut(k)) + 8;
      hand.y = mix(a.y, b.y, easeOut(k)) - 52;
      hand.alpha = clamp((0.92 - t) * 12, 0, 1);
    }
    for (const i of hint) {
      const v = viewAt(i);
      if (v) { v.body.angle = 4 * Math.sin(ctx.time.now * 2.4); v.body.refresh(); }
    }
  });

  // ── showing a step ──
  /** A light that travels in a straight line or an arc and leaves particles behind. */
  const runner = (effect: Parameters<Fx['emitter']>[0], from: { x: number; y: number }, to: { x: number; y: number }, span: number, rate: number, bend = 0): void => {
    const e: Emitter = s.fx.emitter(effect, { x: from.x, y: from.y, rate: rate, layer: L.effect + 1 });
    void s.run(span, (k) => { e.x = mix(from.x, to.x, k); e.y = mix(from.y, to.y, k) + bend * Math.sin(k * Math.PI); }).then(() => e.stop());
  };

  const showBeam = (b: Beam): void => {
    const p = spot(b.cell);
    if (b.type === 'row' || b.type === 'col') {
      const across = b.type === 'row';
      const half = ((across ? COLS : ROWS) * CELL) / 2;
      const ends = across ? [{ x: -half, y: p.y }, { x: half, y: p.y }] : [{ x: p.x, y: BOARD_Y - half }, { x: p.x, y: BOARD_Y + half }];
      s.fx.burst(FX.streak(half * 2, across), across ? 0 : p.x, across ? p.y : BOARD_Y);
      for (const end of ends) runner(FX.afterglow, p, end, 0.24, 90);
      push(p, across, !across, CELL * 0.6, CELL * 2.6, 8);
      sound('skewer');
    } else if (b.type === 'ember') {
      s.fx.burst(FX.coals((b.size + 0.6) * CELL), p.x, p.y);
      sound('ember');
      ctx.camera.shake(2, 0.12);
      push(p, true, true, (b.size + 0.6) * CELL, (b.size + 3) * CELL, 12);
    } else {
      sound('pot');
      s.fx.burst(FX.lid, p.x, p.y);
      b.targets.slice(0, 14).forEach((t, n) => runner(FX.thread, p, spot(t), 0.26, 55, n % 2 ? 40 : -40));
    }
  };

  const flyToOrder = (v: PieceView, to: { x: number; y: number }, wait: number): void => {
    flying++;
    if (v.mark) { v.mark.kill(); v.mark = null; }
    const from = { x: v.body.x, y: v.body.y };
    const bend = from.x < to.x ? -90 : 90;
    v.body.layer = L.fly;
    const light = s.fx.trail(v.body.parts[0].a, { effect: FX.wake, rate: 40, layer: L.fly - 1 });
    void s.run(0.42, (k) => {
      const e = easeIn(k) * 0.6 + k * 0.4;
      v.body.scale = mix(1.1, 0.6, k);
      v.body.at(mix(from.x, to.x, e) + bend * Math.sin(k * Math.PI), mix(from.y, to.y, e));
    }, wait).then(() => {
      light.stop();
      v.body.kill();
      s.fx.burst(FX.arrive, to.x, to.y, { layer: L.fly + 1 });
      flying--;
      sound('collect', 0.85);
      tickGoal(v.kind);
    });
  };

  const showStep = async (step: Step): Promise<void> => {
    if (step.changed.length) {
      sound('special');
      for (const c of step.changed) {
        const v = views.get(c.id);
        if (!v) continue;
        dress(v, c.sp);
        void s.run(0.2, (k) => size(v, 1 + 0.3 * Math.sin(k * Math.PI)));
      }
      await s.run(0.26, () => undefined);
    }
    for (const b of step.beams) showBeam(b);
    if (step.beams.length) await s.run(0.08, () => undefined);

    if (step.cleared.length) sound('match' + Math.min(step.chain, 6));
    if (step.crate.length) sound('crate');
    if (step.ice.length) sound('ice');
    for (const x of step.ice) {
      const p = spot(x.cell);
      s.fx.burst(FX.iceBreak, p.x, p.y);
      cover(x.cell, x.left ? 'ice' + x.left : null);
      if (!x.left) tickGoal(ICE);
    }
    for (const x of step.crate) {
      const p = spot(x.cell);
      s.fx.burst(FX.crateBreak, p.x, p.y);
      cover(x.cell, x.left ? 'crate' + x.left : null);
      if (!x.left) tickGoal(CRATE);
    }

    if (step.chain >= 3 && step.cleared.length) { s.fx.burst(FX.warmth, 0, BOARD_Y); please(1.2); guestHop = Math.max(guestHop, 0.7); }
    const wanted = new Map<number, number>();
    for (const g of goals) wanted.set(g.item, night.left[goals.indexOf(g)]);
    let sumX = 0;
    let sumY = 0;
    step.cleared.forEach((c, n) => {
      const p = spot(c.cell);
      sumX += p.x;
      sumY += p.y;
      const v = views.get(c.id);
      if (!v) return;
      views.delete(c.id);
      const goal = goals.find((g) => g.item === c.kind);
      if (c.kind >= 0) {
        s.fx.burst(FX.juice(KIND_COLORS[c.kind], step.cleared.length > 14 ? 3 : 6), p.x, p.y);
        if (n % 2 === 0 && step.cleared.length < 15) s.fx.burst(FX.steam(1, 80), p.x, p.y);
        if (step.chain > 1 && step.cleared.length < 25) s.fx.burst(FX.chain(step.chain), p.x, p.y);
      }
      if (goal && (wanted.get(c.kind) ?? 0) > 0) {
        wanted.set(c.kind, wanted.get(c.kind)! - 1);
        flyToOrder(v, goal, Math.min(n * 0.02, 0.3));
        return;
      }
      const end = c.into >= 0 ? spot(c.into) : p;
      void s.run(0.16, (k) => {
        v.body.scale = c.into >= 0 ? mix(1, 0.5, k) : k < 0.35 ? 1 + 0.5 * k : Math.max(0.01, 1.18 * (1 - (k - 0.35) / 0.65));
        place(v, mix(p.x, end.x, easeIn(k)), mix(p.y, end.y, easeIn(k)));
      }).then(() => { if (v.mark) v.mark.kill(); v.body.kill(); });
    });
    if (step.cleared.length) {
      s.shout(sumX / step.cleared.length, sumY / step.cleared.length, '+' + step.points, clamp(36 + step.points / 25, 36, 62), '#ffffff', 0.15);
      if (step.chain === 3 || step.chain === 5) s.shout(0, BOARD_Y + 120, s.say('yum'), 84, GOLD);
    }

    night.take(step);
    scoreText.setText(String(night.score));
    void s.run(0.15, (k) => { scoreText.scaleX = scoreText.scaleY = 1 + 0.18 * Math.sin(k * Math.PI); });

    for (const b of step.born) {
      const p = spot(b.cell);
      const v = makePiece(b.id, b.kind, b.sp, b.cell, p.x, p.y);
      size(v, 0.01);
      void s.run(0.26, (k) => size(v, easeBack(k)), 0.1);
      sound('special');
      s.fx.burst(FX.bloom, p.x, p.y);
    }
    await s.run(step.born.length ? 0.24 : 0.16, () => undefined);
    await fall(step);
  };

  const fall = async (step: Step): Promise<void> => {
    let longest = 0;
    const go = (v: PieceView, to: number, fromY: number): void => {
      const p = spot(to);
      const far = fromY - p.y;
      const time = Math.sqrt((2 * far) / 5200);
      const wait = colOf(to) * 0.012;
      longest = Math.max(longest, time + wait);
      v.cell = to;
      void s.run(time, (k) => place(v, p.x, fromY - far * k * k), wait)
        .then(() => s.run(0.14, (k) => { v.body.squash = 1 - 0.16 * Math.sin(k * Math.PI); place(v, p.x, p.y - 5 * Math.sin(k * Math.PI)); }));
    };
    for (const m of step.moved) { const v = views.get(m.id); if (v) go(v, m.to, v.body.y); }
    for (const f of step.fresh) {
      const p = spot(f.to);
      const y = BOARD_TOP + (f.drop - 0.5) * CELL;
      go(makePiece(f.id, f.kind, 0, f.to, p.x, y), f.to, y);
    }
    if (longest) {
      await s.run(longest + 0.02, () => undefined);
      sound('land', 0.8);
      await s.run(0.08, () => undefined);
    }
  };

  // ── turns ──
  const slide = async (a: PieceView, b: PieceView, there: boolean): Promise<void> => {
    const p = spot(a.cell);
    const q = spot(b.cell);
    await s.run(there ? 0.13 : 0.11, (k) => {
      const e = there ? easeOut(k) : 1 - easeOut(k);
      // The one that was moved passes in front.
      a.body.scale = 1 + 0.12 * Math.sin(k * Math.PI);
      b.body.scale = 1 - 0.1 * Math.sin(k * Math.PI);
      place(a, mix(p.x, q.x, e), mix(p.y, q.y, e));
      place(b, mix(q.x, p.x, e), mix(q.y, p.y, e));
    });
  };

  const attempt = async (a: number, b: number): Promise<void> => {
    if (ended || menuOpen) return;
    if (busy) { queued = { a: a, b: b, at: ctx.time.now }; return; }
    dropHint();
    select(-1);
    touched = true;
    busy = true;
    const va = viewAt(a);
    const vb = viewAt(b);
    if (!va || !vb || !night.kitchen.canMove(a) || !night.kitchen.canMove(b)) {
      sound('nope');
      for (const i of [a, b]) if (!night.kitchen.canMove(i)) knock(i);
      const v = va && night.kitchen.canMove(a) ? va : undefined;
      if (v) { const x = v.body.x; await s.run(0.2, (k) => place(v, x + 5 * Math.sin(k * Math.PI), v.body.y)); }
      busy = false;
      return;
    }
    sound('swap');
    await slide(va, vb, true);
    const steps = night.kitchen.play(a, b);
    if (!steps) {
      sound('nope');
      await slide(va, vb, false);
      busy = false;
      return;
    }
    va.cell = b;
    vb.cell = a;
    night.moves--;
    showMoves();
    for (const step of steps) await showStep(step);
    await settle();
  };

  const settle = async (): Promise<void> => {
    while (night.ready) await serve();
    if (night.won) { await win(); return; }
    if (night.moves <= 0) { await lose(); return; }
    if (!night.kitchen.moves().length) await reshuffle();
    busy = false;
    idleFor = 0;
    const q = queued;
    queued = null;
    if (q && ctx.time.now - q.at < 0.7) void attempt(q.a, q.b);
  };

  const landed = async (): Promise<void> => {
    while (flying > 0 || menuOpen) await s.run(0.05, () => undefined);
  };

  const serve = async (): Promise<void> => {
    await landed();
    please(9);
    guestHop = 1;
    sound('serve');
    // The finished dish rises out of the order and stays a moment, steaming.
    const dish = s.pic('dish' + night.order.dish, CARD.x, CARD.y, L.fly + 2, 1.5);
    s.fx.burst(FX.bloom, CARD.x, CARD.y, { scale: 1.8, layer: L.fly + 1 });
    s.fx.burst(FX.steam(4, 150), CARD.x, CARD.y + 40, { layer: L.fly + 3 });
    void s.run(0.3, (k) => { dish.scaleX = dish.scaleY = Math.max(0.01, easeBack(k)); })
      .then(() => s.run(0.32, (k) => { dish.x = mix(CARD.x, GUEST.x + 20, easeIn(k)); dish.y = mix(CARD.y, GUEST.y - 90, easeIn(k)); dish.scaleX = dish.scaleY = 1 - 0.45 * k; }, 0.45))
      .then(() => { dish.kill(); s.fx.burst(FX.arrive, GUEST.x + 20, GUEST.y - 80, { amount: 2, layer: L.fly + 1 }); eating = true; s.shout(GUEST.x + 30, GUEST.y + 110, s.say('yum'), 50, GOLD, 0.35); });
    night.serve();
    scoreText.setText(String(night.score));
    await s.run(1.8, () => undefined);
    eating = false;
    if (night.won) return;
    await s.run(0.4, (k) => { guestX = mix(GUEST.x, -W / 2 - 120, easeIn(k)); steps = 2 * k; });
    await showOrder();
  };

  const reshuffle = async (): Promise<void> => {
    sound('shuffle');
    s.shout(0, BOARD_Y, s.say('shuffle'), s.lang === 'en' ? 40 : 44, CREAM, 0.8);
    const moves = night.kitchen.shuffle().map((m) => {
      let v = views.get(m.id)!;
      // Ingredients can change when the old mix had no solution at all.
      if (v.kind !== m.kind) { const c = v.cell; const p = spot(c); drop(m.id); v = makePiece(m.id, m.kind, m.sp, c, p.x, p.y); }
      return { v: v, x: v.body.x, y: v.body.y, to: m.to };
    });
    await s.run(0.5, (k) => {
      for (const m of moves) {
        const p = spot(m.to);
        m.v.body.scale = 1 - 0.35 * Math.sin(k * Math.PI);
        place(m.v, mix(m.x, p.x, easeOut(k)), mix(m.y, p.y, easeOut(k)));
      }
    }, 0.3);
    for (const m of moves) m.v.cell = m.to;
  };

  // ── panels ──
  const panel = (h: number, title: string): Actor[] => {
    const shade = s.box(0, 0, W + 60, H + 60, '#0b0714', L.shade);
    shade.alpha = 0;
    // The shade takes the taps, so nothing behind the panel can be pressed.
    shade.onTap(() => undefined);
    void s.run(0.2, (k) => { shade.alpha = 0.72 * k; });
    return [
      shade,
      s.skin('panel', 0, 0, 620, h + 40, L.panel - 1),
      s.skin('sign', 0, h / 2 + 6, 480, 112, L.panel - 1),
      s.sign(0, h / 2 + 8, title, 42, CREAM, L.panel),
    ];
  };
  const pop = (parts: Actor[]): void => {
    const home = parts.map((a) => a.y);
    void s.run(0.3, (k) => { parts.forEach((a, i) => { if (i > 0) a.y = home[i] - 60 * (1 - easeBack(k)); }); });
  };

  const leave = async (scene: string, to?: unknown): Promise<void> => {
    await ctx.platform.ads.break();
    ctx.goto(scene, to);
  };

  const pauseMenu = (): void => {
    if (menuOpen || ended) return;
    menuOpen = true; ctx.platform.mayLeave(true);
    dropHint();
    select(-1);
    const parts = panel(ctx.input.device === 'keys' ? 530 : 470, s.say('paused'));
    const close = (): void => { for (const a of parts) a.kill(); menuOpen = false; ctx.platform.mayLeave(false); };
    parts.push(...s.button(0, 100, 400, 88, s.say('resume'), 'red', L.panel, 'resume', close));
    parts.push(...s.button(0, -20, 400, 88, s.say('retry'), 'gold', L.panel, 'retry', () => ctx.goto('play', { level: levelNo })));
    parts.push(...s.button(0, -140, 400, 88, s.say('nights'), 'indigo', L.panel, 'nights', () => ctx.goto('nights')));
    if (ctx.input.device === 'keys') parts.push(s.text(0, -212, s.say('keys'), 25, INK, L.panel));
    pop(parts);
  };
  const pauseFace = s.pic('btn-pause', 310, 634, L.card);
  ctx.world.spawn({ x: 312, y: 634, tags: ['button', 'pause'] });
  const breakOff = (): void => { sound('tap'); pauseMenu(); };
  pauseFace.onTap(breakOff);
  s.keys.add(pauseFace, 'pause', 76, 76, breakOff);

  const win = async (): Promise<void> => {
    ended = true;
    await landed();
    const stars = night.stars;
    const kept = night.moves;
    if (kept > 0) {
      s.shout(0, BOARD_Y + 60, s.say('closing'), s.lang === 'en' ? 60 : 54, GOLD, 0.5);
      await s.run(0.6, () => undefined);
      night.moves = 0;
      movesText.setText('0');
      for (const step of night.kitchen.bonus(Math.min(kept, 12))) await showStep(step);
      // Moves beyond the twelve skewers still count.
      night.score += kept * 50;
      scoreText.setText(String(night.score));
      await s.run(0.4, () => undefined);
    }
    const saved = progress(ctx);
    const old = saved.best[levelNo - 1] || 0;
    for (let i = 0; i < levelNo; i++) { saved.best[i] = saved.best[i] || 0; saved.stars[i] = saved.stars[i] || 0; }
    saved.best[levelNo - 1] = Math.max(old, night.score);
    saved.stars[levelNo - 1] = Math.max(saved.stars[levelNo - 1], stars);
    saved.open = clamp(Math.max(saved.open, levelNo + 1), 1, LEVELS.length);
    ctx.save.set('progress', saved);
    ctx.platform.rank.submit(total(saved));
    ctx.platform.event('level_end', { level: levelNo, won: true, score: night.score, stars: stars, moves_left: kept });
    ctx.platform.event('game_over', { level: levelNo, score: night.score });

    sound('win');
    s.fx.emitter(FX.petals, { x: 60, y: H / 2, rate: 5, layer: L.panel - 2 });
    const last = levelNo === LEVELS.length;
    const parts = panel(640, s.say('served'));
    const pale = [0, 1, 2].map((i) => s.pic('star-off', -140 + i * 140, 170 + (i === 1 ? 20 : 0), L.panel));
    const scoreLine = s.sign(0, 40, s.say('score') + ' 0', 46, INK, L.panel);
    parts.push(...pale, scoreLine);
    parts.push(s.text(0, -16, night.score > old ? s.say('record') : s.say('best', old), 30, night.score > old ? RED : '#8a7460', L.panel));
    parts.push(...s.button(0, -110, 420, 96, s.say(last ? 'finish' : 'next'), 'red', L.panel, 'next', () => { void (last ? leave('nights') : leave('play', { level: levelNo + 1 })); }));
    parts.push(...s.button(-108, -228, 204, 80, s.say('retry'), 'gold', L.panel, 'retry', () => { void leave('play', { level: levelNo }); }));
    parts.push(...s.button(108, -228, 204, 80, s.say('ranking'), 'indigo', L.panel, 'ranking', () => ctx.platform.rank.show()));
    pop(parts);
    void s.run(0.8, (k) => scoreLine.setText(s.say('score') + ' ' + Math.round(night.score * easeOut(k))), 0.3);
    for (let i = 0; i < stars; i++) {
      await s.run(0.3, () => undefined);
      const y = 170 + (i === 1 ? 20 : 0);
      const star = s.pic('star', -140 + i * 140, y, L.panel + 1, 1.12);
      sound('star' + (i + 1));
      void s.run(0.25, (k) => { star.scaleX = star.scaleY = mix(2.2, 1, easeOut(k)); star.alpha = Math.min(1, k * 2); }).then(() => s.fx.burst(FX.starLands, star.x, star.y, { layer: L.panel + 2 }));
    }
  };

  const lose = async (): Promise<void> => {
    ended = true;
    await landed();
    sound('lose');
    // The light goes out.
    lamp.setImage('lantern-off');
    ctx.platform.rank.submit(total(progress(ctx)));
    ctx.platform.event('level_end', { level: levelNo, won: false, score: night.score, stars: 0, moves_left: 0 });
    ctx.platform.event('game_over', { level: levelNo, score: night.score });
    const offer = !continued && ctx.platform.ads.rewardReady;
    const parts = panel(offer ? 650 : 540, s.say('over'));
    const top = offer ? 50 : 0;
    parts.push(s.text(0, top + 180, s.say('nearly'), 30, '#8a7460', L.panel));
    const open = night.order.need.map(([item], n) => ({ item: item, left: night.left[n] })).filter((x) => x.left > 0);
    const icons = open.map((x, n) => {
      const px = (n - (open.length - 1) / 2) * 170;
      parts.push(s.sign(px + 48, top + 100, '×' + x.left, 40, INK, L.panel));
      parts.push(s.pic('dish-plate', px - 30, top + 100, L.panel - 1, 1.1));
      return new Group(ctx, look(x.item === ICE ? 'ice2' : x.item === CRATE ? 'crate1' : 'food' + x.item), px - 30, top + 100, L.panel);
    });
    if (offer) {
      parts.push(...s.button(0, 40, 460, 92, s.say('more'), 'green', L.panel, 'more', () => {
        void ctx.platform.ads.reward().then((seen) => {
          if (!seen) return;
          for (const a of parts) a.kill();
          for (const g of icons) g.kill();
          continued = true;
          ended = false;
          lamp.setImage('lantern');
          night.moves += 5;
          night.helped = true;
          showMoves();
          void settle();
        });
      }));
    }
    const low = offer ? -80 : -20;
    parts.push(...s.button(0, low, 420, 92, s.say('retry'), 'red', L.panel, 'retry', () => { void leave('play', { level: levelNo }); }));
    parts.push(...s.button(0, low - 118, 420, 80, s.say('nights'), 'indigo', L.panel, 'nights', () => { void leave('nights'); }));
    pop(parts);
  };

  // ── input ──
  const index = (c: Cell): number => cellOf(c.col, c.row);
  board.onDragCell((from, to) => { void attempt(index(from), index(to)); });
  board.onTapCell((c) => {
    const i = index(c);
    if (busy || ended || menuOpen) return;
    const near = selected >= 0 && Math.abs(colOf(i) - colOf(selected)) + Math.abs(rowOf(i) - rowOf(selected)) === 1;
    if (near) void attempt(selected, i);
    else if (i === selected || !night.kitchen.canMove(i)) { select(-1); if (!night.kitchen.canMove(i)) knock(i); }
    else { dropHint(); select(i); }
  });

  // The arrows move a paler ring over the counter, Enter or Space lifts what is in it, an arrow then swaps it that way.
  const cursor = s.pic('pick', 5000, 0, L.effect - 2);
  cursor.alpha = 0.6;
  let here = -1;
  s.each(() => {
    const input = ctx.input, on = (name: string): boolean => input.pressed('nav-' + name);
    if (input.device === 'touch' || input.pointer.pressed) { here = -1; cursor.x = 5000; return; }
    if (ended || menuOpen) return;
    const x = (on('right') ? 1 : 0) - (on('left') ? 1 : 0), y = (on('down') ? 1 : 0) - (on('up') ? 1 : 0);
    if (!x && !y && !on('ok')) return;
    if (here < 0) here = selected >= 0 ? selected : cellOf(COLS >> 1, ROWS >> 1);
    else if (x || y) {
      const col = clamp(colOf(here) + x, 0, COLS - 1), row = clamp(rowOf(here) + (x ? 0 : y), 0, ROWS - 1), to = cellOf(col, row);
      if (to !== here && selected === here) void attempt(here, to);
      here = to;
    } else if (!busy) {
      if (selected === here || !night.kitchen.canMove(here)) { select(-1); if (!night.kitchen.canMove(here)) knock(here); } else { dropHint(); select(here); }
    }
    cursor.x = spot(here).x;
    cursor.y = spot(here).y;
  });

  void showOrder();
  ctx.time.after(1, () => { busy = false; });
  if (level.tip) {
    void s.run(0.4, (k) => { tipText.scaleX = tipText.scaleY = 1 + 0.12 * Math.sin(k * Math.PI); }, 1);
  }
}

export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait' },
  assets: {
    images: IMAGES,
    fonts: { sign: 'sign.ttf', 'sign-zh': 'sign-zh.ttf', body: 'body.ttf' },
    sounds: SOUNDS,
    music: MUSIC,
  },
  // Everything can be done with the pointer; the keys are extra, so no pads are drawn.
  actions: NAV,
  start: 'title',
  scenes: {
    title: { enter: titleScene, controls: 'none' },
    nights: { enter: nightsScene, controls: 'none' },
    play: { enter: playScene, controls: 'none' },
  },
});
