// Midnight Yatai: a match-3 about a late-night food stall.
//
// The file has three parts: the rules (no drawing, also used by check-levels.mjs), the
// look of everything, and the scenes. Pictures replace the shapes one by one: a name
// listed in IMAGES is drawn from its file, every other name from shapes.
import { defineGame, type Actor, type Ctx } from '../../../engine/api/core';
import { grid, type Cell } from '../../../engine/api/grid';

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

/** Name → file in assets/. A name that is missing here is drawn from shapes. See art.md. */
const IMAGES: Record<string, string> = {
  food0: 'food0.png', food1: 'food1.png', food2: 'food2.png', food3: 'food3.png', food4: 'food4.png', food5: 'food5.png',
  pot: 'pot.png',
  guest1: 'guest1.png', guest2: 'guest2.png', guest4: 'guest4.png', happy1: 'happy1.png', happy2: 'happy2.png', happy4: 'happy4.png',
};

/** Guests without a good picture yet, and who comes in their place until they have one. */
const STAND_IN: Record<number, number> = { 0: 4, 3: 2 };
const visitor = (guest: number): number => STAND_IN[guest] ?? guest;

/** Size on screen of every picture, as listed in art.md. The files themselves may be larger. */
function sizeOf(name: string): { width: number; height: number } {
  if (name.indexOf('food') === 0) return { width: 80, height: 80 };
  if (name.indexOf('guest') === 0 || name.indexOf('happy') === 0) return { width: 200, height: 270 };
  const side = ({ pot: 86, ember: 92, ice1: 88, crate1: 88 } as Record<string, number>)[name] ?? 90;
  return { width: side, height: side };
}

const W = 720;
const H = 1360;
const CELL = 92;
const BOARD_Y = -128;
const BOARD_TOP = BOARD_Y + (ROWS * CELL) / 2;
const GUEST = { x: -252, y: 392 };
const CARD = { x: 30, y: 404, w: 336, h: 210 };
const LAMP = { x: 286, y: 402 };

const INK = '#2a1a18';
const CREAM = '#fff3dc';
const RED = '#d8432f';
const GOLD = '#ffc24a';
const KIND_COLORS = ['#ff6a52', '#ffc24a', '#f4f1ea', '#7fd067', '#ff9a4d', '#a57bf0'];

/** Draw order. Falling pieces start above the board, so the stall front has to cover them. */
const L = { back: -20, board: 0, mark: 3, piece: 10, ice: 14, effect: 20, stall: 30, guest: 32, front: 36, card: 40, fly: 60, shade: 100, panel: 104 };

/** One shape: circle [x, y, radius, colour] or box [x, y, width, height, colour, corner radius, angle]. */
type Part =
  | ['c', number, number, number, string]
  | ['r', number, number, number, number, string, number?, number?]
  | ['i', string];

const FOOD: Part[][] = [
  [['c', 0, -4, 33, '#e8402f'], ['c', -12, 8, 8, '#ff9a86'], ['r', 0, 27, 34, 9, '#3f9b4b', 4], ['r', 0, 31, 9, 16, '#2f7f3c', 4]],
  [['r', 0, 0, 74, 60, '#fff6e6', 29], ['c', 5, 1, 20, '#ffb02a'], ['c', -1, 8, 6, '#ffe3a3']],
  [['r', 0, 2, 64, 62, '#f7f4ee', 22], ['r', 0, -15, 34, 30, '#22342f', 5], ['r', -14, 18, 16, 6, '#ffffff', 3]],
  [['r', -17, 0, 16, 68, '#3f9b4b', 8, 8], ['r', 17, 0, 16, 68, '#3f9b4b', 8, -8], ['r', 0, 2, 18, 74, '#86d86c', 8], ['r', 0, -18, 52, 13, '#f4e4b4', 5]],
  [['r', 25, 23, 22, 26, '#e0402c', 7, 42], ['r', -2, -2, 70, 36, '#ff8b3d', 18, 42], ['r', -11, -11, 7, 32, '#ffd9b0', 3, 42], ['r', 5, 4, 7, 32, '#ffd9b0', 3, 42]],
  [['r', 4, -5, 68, 42, '#7d4fd0', 21, -42], ['r', 8, 1, 30, 8, '#b79af0', 4, -42], ['r', -21, 18, 20, 38, '#3f9b4b', 7, -42]],
];
const POT: Part[] = [['r', 0, 0, 84, 16, '#6b6f85', 8], ['c', 0, -4, 33, '#3a3d52'], ['r', 0, 12, 66, 18, '#565a72', 8], ['r', 0, 13, 52, 10, GOLD, 5], ['c', -12, 28, 5, '#ffffffaa'], ['c', 8, 32, 7, '#ffffffaa']];
const SKEWER_H: Part[] = [['r', 0, 0, 90, 38, '#ffe08a88', 19], ['r', 0, 0, 90, 13, '#5a3018', 6], ['r', 0, 0, 86, 8, '#ffe9b8', 4], ['c', -39, 0, 10, '#ffffff'], ['c', 39, 0, 10, '#ffffff']];
const SKEWER_V: Part[] = [['r', 0, 0, 38, 90, '#ffe08a88', 19], ['r', 0, 0, 13, 90, '#5a3018', 6], ['r', 0, 0, 8, 86, '#ffe9b8', 4], ['c', 0, -39, 10, '#ffffff'], ['c', 0, 39, 10, '#ffffff']];
const EMBER: Part[] = [['c', 0, 0, 46, '#ff4a1c'], ['c', 0, 0, 41, '#ffb04a'], ['c', -33, -25, 6, '#ffe3a3'], ['c', 34, -20, 5, '#ffe3a3'], ['c', 22, 34, 5, '#ffe3a3'], ['c', -27, 30, 4, '#ffe3a3']];

const person = (skin: string, cloth: string, before: Part[], hair: Part[], after: Part[]): Part[] => [
  ...before,
  ['r', 0, -84, 146, 104, cloth, 34], ['r', 0, -34, 34, 30, skin, 8], ['c', 0, 10, 50, skin],
  ...hair,
  ['c', -18, 6, 6, INK], ['c', 18, 6, 6, INK], ['c', -31, -10, 8, '#ff8a7366'], ['c', 31, -10, 8, '#ff8a7366'],
  ...after,
];
const GUESTS: Part[][] = [
  person('#f6cfa8', '#3c4a73', [], [['r', 0, 48, 96, 34, '#2b2430', 16], ['r', -40, 28, 16, 34, '#2b2430', 7]], [['r', 0, -62, 34, 30, '#ffffff', 6], ['r', 0, -76, 14, 50, RED, 4]]),
  person('#fbdcc0', '#2f7a78', [['r', 0, 0, 122, 118, '#7a4630', 48]], [['r', 0, 44, 98, 30, '#7a4630', 14]], [['r', 38, 48, 34, 16, '#ff7aa0', 7, 28], ['r', 0, -52, 70, 14, '#ffffff', 6]]),
  person('#efc39a', '#8a6a4a', [['c', -46, 14, 18, '#f1f1f1'], ['c', 46, 14, 18, '#f1f1f1']], [['r', 0, 40, 100, 18, '#3b6fc4', 7], ['r', -18, 20, 22, 7, '#f1f1f1', 3], ['r', 18, 20, 22, 7, '#f1f1f1', 3]], []),
  [['r', -32, 48, 36, 36, '#3a3548', 6, 20], ['r', 32, 48, 36, 36, '#3a3548', 6, -20], ['r', 0, -84, 128, 104, '#3a3548', 40], ['c', 0, 8, 54, '#3a3548'], ['c', -20, 12, 13, GOLD], ['c', 20, 12, 13, GOLD], ['r', -20, 12, 6, 20, INK, 3], ['r', 20, 12, 6, 20, INK, 3], ['c', 0, -5, 5, '#ff8a9a'], ['r', -44, -8, 34, 3, '#c9c2dd', 1, -6], ['r', 44, -8, 34, 3, '#c9c2dd', 1, 6], ['r', 0, -46, 88, 20, RED, 9]],
  person('#e9b98c', '#2c4fa0', [], [['r', 0, 52, 86, 26, '#2b2430', 12], ['r', 0, 36, 104, 18, '#ffffff', 7], ['r', -22, 36, 14, 18, RED, 2], ['r', 22, 36, 14, 18, RED, 2]], [['r', 0, -84, 20, 100, '#ffffff', 3], ['r', 50, 44, 26, 12, '#ffffff', 5, 40]]),
];

function look(name: string): Part[] {
  // The dark pot needs a light behind it on the dark board.
  if (name === 'pot' && IMAGES.pot) return [['c', 0, 0, 45, '#ff9a2e'], ['c', 0, 0, 40, '#ffd06a'], ['i', name]];
  if (IMAGES[name]) return [['i', name]];
  const n = Number(name.slice(-1));
  if (name.indexOf('food') === 0) return FOOD[n];
  if (name.indexOf('guest') === 0) return [...GUESTS[n], ['r', 0, -22, 18, 5, INK, 2]];
  if (name.indexOf('happy') === 0) return [...GUESTS[n], ['c', 0, -22, 11, '#8a2a22'], ['r', 0, -14, 26, 8, n === 3 ? '#3a3548' : ['#f6cfa8', '#fbdcc0', '#efc39a', '', '#e9b98c'][n], 2]];
  switch (name) {
    case 'pot': return POT;
    case 'skewer-row': return SKEWER_H;
    case 'skewer-col': return SKEWER_V;
    case 'ember': return EMBER;
    case 'ice1': return [['r', 0, 0, 84, 84, '#9fdcff58', 16], ['r', -20, 22, 30, 7, '#ffffffbb', 3, 40], ['r', -10, 8, 16, 6, '#ffffff99', 3, 40]];
    case 'ice2': return [['r', 0, 0, 88, 88, '#7cc8ffaa', 16], ['r', 0, 0, 72, 72, '#d5f1ff66', 12], ['r', -20, 22, 34, 8, '#ffffffdd', 4, 40], ['r', 22, -20, 34, 8, '#ffffffbb', 4, 40]];
    case 'crate1': return [['r', 0, 0, 86, 86, '#8a5a30', 8], ['r', 0, 0, 72, 72, '#b07a45', 5], ['r', 0, 0, 90, 12, '#8a5a30', 4, 45], ['r', 0, 20, 70, 4, '#8a5a30'], ['r', 0, -20, 70, 4, '#8a5a30']];
    case 'crate2': return [['r', 0, 0, 86, 86, '#6e4526', 8], ['r', 0, 0, 70, 70, '#99663a', 5], ['r', 0, 0, 90, 12, '#6e4526', 4, 45], ['r', 0, 0, 90, 12, '#6e4526', 4, -45], ['r', 0, 34, 88, 12, '#a9adbd', 4], ['r', 0, -34, 88, 12, '#a9adbd', 4]];
    default: return [];
  }
}

/** Several actors that move, turn and scale as one. */
class Group {
  x = 0;
  y = 0;
  scale = 1;
  squash = 1;
  angle = 0;
  alpha = 1;
  parts: { a: Actor; x: number; y: number; angle: number }[] = [];

  constructor(ctx: Ctx, parts: Part[], x: number, y: number, layer: number, tags: string[] = []) {
    parts.forEach((p, n) => {
      const def = { x: x, y: y, layer: layer, tags: n === 0 ? tags : [] };
      if (p[0] === 'i') this.parts.push({ a: ctx.world.spawn({ ...def, image: p[1], size: sizeOf(p[1]) }), x: 0, y: 0, angle: 0 });
      else if (p[0] === 'c') this.parts.push({ a: ctx.world.spawn({ ...def, shape: { kind: 'circle', radius: p[3], color: p[4] } }), x: p[1], y: p[2], angle: 0 });
      else this.parts.push({ a: ctx.world.spawn({ ...def, shape: { kind: 'rect', width: p[3], height: p[4], color: p[5], radius: p[6] ?? 0 } }), x: p[1], y: p[2], angle: p[7] ?? 0 });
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

interface Spark { a: Actor; color: string; life: number; span: number; gravity: number }

/** Animation clock, sparks, buttons and words shared by all scenes. */
class Stage {
  ctx: Ctx;
  lang: Lang;
  private anims: { t: number; wait: number; span: number; fn: (k: number) => void; done: () => void }[] = [];
  private tickers: ((dt: number) => void)[] = [];
  private sparks: Spark[] = [];
  private idle: Spark[] = [];

  constructor(ctx: Ctx) {
    this.ctx = ctx;
    const l = ctx.platform.lang.slice(0, 2);
    this.lang = l === 'ja' || l === 'zh' ? l : 'en';
    ctx.world.spawn({ x: 0, y: 0, update: (_self, dt) => this.tick(dt) });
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
    this.sparks = this.sparks.filter((s) => {
      s.life -= dt;
      if (s.life <= 0) {
        s.a.vx = 0; s.a.vy = 0; s.a.x = 5000;
        this.idle.push(s);
        return false;
      }
      s.a.vy -= s.gravity * dt;
      const k = s.life / s.span;
      s.a.alpha = Math.min(1, k * 2);
      s.a.scaleX = s.a.scaleY = 0.3 + 0.7 * k;
      return true;
    });
  }

  spark(x: number, y: number, color: string, count: number, speed: number, gravity = 900): void {
    const r = this.ctx.random;
    for (let i = 0; i < count && this.sparks.length < 160; i++) {
      const n = this.idle.findIndex((s) => s.color === color);
      const s = n >= 0 ? this.idle.splice(n, 1)[0] : { a: this.ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'circle', radius: 8, color: color }, layer: L.effect + 2 }), color: color, life: 0, span: 0, gravity: 0 };
      const turn = r.range(0, Math.PI * 2);
      const v = speed * r.range(0.3, 1);
      s.a.x = x; s.a.y = y; s.a.vx = Math.cos(turn) * v; s.a.vy = Math.sin(turn) * v;
      s.life = s.span = r.range(0.3, 0.6);
      s.gravity = gravity;
      this.sparks.push(s);
    }
  }

  text(x: number, y: number, text: string, size: number, color: string, layer: number, tags: string[] = []): Actor {
    return this.ctx.world.spawn({ x: x, y: y, text: { text: text, size: size, color: color, align: 'center' }, layer: layer, tags: tags });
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
    // Four dark copies make an outline, so the words read on any ingredient.
    const edge = Math.max(2, size / 18);
    const both = [[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([dx, dy]) => this.text(x + dx * edge, y + dy * edge - 1, text, size, '#1a0f14', L.fly + 4));
    both.push(this.text(x, y, text, size, color, L.fly + 5));
    void this.run(0.2, (k) => { for (const a of both) a.scaleX = a.scaleY = Math.max(0.01, easeBack(k)); })
      .then(() => this.run(0.35, (k) => { for (const a of both) { a.y += 1.2; a.alpha = 1 - k; } }, hold))
      .then(() => { for (const a of both) a.kill(); });
  }

  button(x: number, y: number, w: number, h: number, label: string, color: string, layer: number, tag: string, fn: () => void): Actor[] {
    const edge = this.box(x, y - 7, w, h, INK, layer, h / 3);
    const face = this.box(x, y, w, h, color, layer, h / 3);
    const text = this.text(x, y, label, Math.min(34, h * 0.42), color === CREAM || color === GOLD ? INK : '#ffffff', layer);
    // The marker only tells an automatic playtest where the button is.
    const mark = this.ctx.world.spawn({ x: x, y: y, tags: ['button', tag] });
    let used = false;
    face.onTap(() => {
      if (used) return;
      used = true;
      this.ctx.audio.play('tap');
      void this.run(0.07, (k) => { face.y = text.y = y - 6 * k; })
        .then(() => this.run(0.07, (k) => { face.y = text.y = y - 6 * (1 - k); }))
        .then(() => { used = false; if (face.alive) fn(); });
    });
    return [edge, face, text, mark];
  }
}

// ───────── Shared scenery ─────────

function nightSky(s: Stage): void {
  s.box(0, 0, W + 40, H + 40, '#17122b', L.back);
  s.box(0, 80, W + 40, 1200, '#1d1636', L.back);
  s.box(0, -240, W + 40, 880, '#241a3f', L.back);
  s.box(0, -480, W + 40, 440, '#2d1d42', L.back);
  const glow = ['#ff8a4d', '#ffc24a', '#ff6a7a'];
  for (let i = 0; i < 14; i++) {
    const a = s.dot(s.ctx.random.range(-W / 2, W / 2), s.ctx.random.range(-H / 2, H / 2), s.ctx.random.range(14, 46), glow[i % 3], L.back + 1);
    const phase = s.ctx.random.range(0, 6);
    s.each(() => { a.alpha = 0.07 + 0.05 * Math.sin(s.ctx.time.now * 0.8 + phase); });
  }
}

function awning(s: Stage, y: number, layer: number): void {
  for (let i = 0; i < 9; i++) {
    const color = i % 2 ? CREAM : RED;
    s.box(-320 + i * 80, y, 80, 60, color, layer);
    s.box(-320 + i * 80, y - 28, 80, 44, color, layer, 20);
  }
  s.box(0, y + 30, W, 10, '#8f2a20', layer);
}

function lantern(s: Stage, x: number, y: number, size: number, layer: number): Actor[] {
  const glow = s.dot(x, y, size * 0.95, '#ff9a4d', layer);
  const parts = [
    glow,
    s.box(x, y, size * 1.16, size * 1.3, '#f0573c', layer, size * 0.42),
    s.box(x, y, size * 0.72, size * 1.3, '#ff7a55', layer, size * 0.3),
    s.box(x, y + size * 0.66, size * 0.62, size * 0.16, INK, layer, 4),
    s.box(x, y - size * 0.66, size * 0.62, size * 0.16, INK, layer, 4),
  ];
  s.each(() => { if (glow.alive) glow.alpha = 0.2 + 0.07 * Math.sin(s.ctx.time.now * 2 + x); });
  return parts;
}

let musicOn = false;
function startMusic(ctx: Ctx): void {
  if (musicOn) return;
  musicOn = true;
  ctx.audio.music('night', { volume: 0.35 });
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
  startMusic(ctx);
  nightSky(s);
  const saved = progress(ctx);

  // The stall: roof, guests in the warm light, counter.
  s.box(0, 40, 640, 330, '#4a2c22', L.stall, 10);
  s.dot(0, 90, 150, '#8a4a2a', L.stall).alpha = 0.5;
  awning(s, 236, L.front + 1);
  const guests = [0, 3, 1].map((g, i) => new Group(ctx, look('happy' + visitor(g)), -200 + i * 200, 70, L.guest));
  guests.forEach((g, i) => { s.each(() => g.at(g.x, 66 + 5 * Math.sin(ctx.time.now * 2 + i * 1.7))); });
  s.box(0, -86, 700, 84, '#7a4a2c', L.front, 10);
  s.box(0, -52, 720, 20, '#a8693e', L.front, 6);
  lantern(s, -290, 150, 62, L.front + 2);
  lantern(s, 290, 150, 62, L.front + 2);
  for (let k = 0; k < KINDS; k++) {
    const g = new Group(ctx, look('food' + k), -260 + k * 104, -88, L.front + 1);
    g.scale = 0.92;
    s.each(() => { g.angle = 5 * Math.sin(ctx.time.now * 1.6 + k); g.at(g.x, -88 + 4 * Math.sin(ctx.time.now * 2.2 + k)); });
  }

  const size = s.lang === 'en' ? 88 : 128;
  const back = s.text(5, 440, s.say('title'), size, '#8f2a20', L.panel);
  const name = s.text(0, 447, s.say('title'), size, CREAM, L.panel);
  s.text(0, 340, s.say('subtitle'), 32, GOLD, L.panel);
  void s.run(0.5, (k) => { for (const a of [back, name]) a.scaleX = a.scaleY = Math.max(0.01, easeBack(k)); });

  const next = clamp(saved.open, 1, LEVELS.length);
  s.button(0, -260, 420, 104, s.say('open'), RED, L.panel, 'open', () => ctx.goto('play', { level: next }));
  s.button(-112, -392, 200, 80, s.say('nights'), '#5a4a8a', L.panel, 'nights', () => ctx.goto('nights'));
  s.button(112, -392, 200, 80, s.say('ranking'), '#5a4a8a', L.panel, 'ranking', () => ctx.platform.rank.show());
  s.text(0, -500, s.say('night', next) + '   ' + saved.stars.reduce((sum, v) => sum + (v || 0), 0) + ' / ' + LEVELS.length * 3 + ' ★', 30, '#cfc4ea', L.panel);
}

function nightsScene(ctx: Ctx): void {
  const s = new Stage(ctx);
  nightSky(s);
  awning(s, 640, L.stall);
  const saved = progress(ctx);
  s.text(0, 530, s.say('nights'), 56, CREAM, L.panel);
  LEVELS.forEach((_, n) => {
    const x = -249 + (n % 4) * 166;
    const y = 396 - Math.floor(n / 4) * 178;
    const open = n < saved.open;
    const parts = open ? lantern(s, x, y, 68, L.front) : [s.box(x, y, 80, 88, '#3a3052', L.front, 28)];
    const label = s.text(x, y, String(n + 1), 40, open ? CREAM : '#6d6190', L.panel);
    if (!open) return;
    const stars = saved.stars[n] || 0;
    for (let i = 0; i < 3; i++) s.text(x - 30 + i * 30, y - 72, '★', 28, i < stars ? GOLD : '#4b3f6b', L.panel);
    ctx.world.spawn({ x: x, y: y, tags: ['button', 'night-' + (n + 1)] });
    parts[1].onTap(() => {
      ctx.audio.play('tap');
      for (const a of [parts[1], parts[2], label]) void a.tween({ scaleX: 1.12, scaleY: 1.12 }, 0.09);
      ctx.time.after(0.12, () => ctx.goto('play', { level: n + 1 }));
    });
  });
  s.button(0, -560, 260, 84, s.say('back'), '#5a4a8a', L.panel, 'back', () => ctx.goto('title'));
}

interface PieceView { body: Group; mark: Group | null; sp: Special; kind: number; cell: number }

function playScene(ctx: Ctx, data?: unknown): void {
  const levelNo = clamp((data as { level?: number } | undefined)?.level ?? 1, 1, LEVELS.length);
  const level = LEVELS[levelNo - 1];
  const s = new Stage(ctx);
  const night = new Night(level, () => ctx.random.next());
  const board = grid<number>(ctx, { cols: COLS, rows: ROWS, cell: CELL, center: { x: 0, y: BOARD_Y } });
  const spot = (i: number): { x: number; y: number } => board.toWorld(colOf(i), rowOf(i));
  const sound = (name: string, volume = 1): void => ctx.audio.play(name, { volume: volume });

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
  nightSky(s);
  s.box(0, BOARD_Y, COLS * CELL + 28, ROWS * CELL + 28, '#1a0f14', L.board, 24);
  s.box(0, BOARD_Y, COLS * CELL + 14, ROWS * CELL + 14, '#4a2f26', L.board, 20);
  for (let i = 0; i < COLS * ROWS; i++) {
    const p = spot(i);
    if (night.kitchen.hole[i]) s.box(p.x, p.y, CELL + 1, CELL + 1, '#1a0f14', L.board + 1);
    else if ((colOf(i) + rowOf(i)) % 2) s.box(p.x, p.y, CELL, CELL, '#58392d', L.board + 1);
  }
  s.box(0, 400, W + 40, 300, '#4a2c22', L.stall);
  s.dot(GUEST.x, GUEST.y, 130, '#8a4a2a', L.stall).alpha = 0.55;
  s.box(0, 640, W + 40, 120, '#1a1226', L.stall);
  awning(s, 560, L.front);
  s.box(0, 262, W + 40, 34, '#7a4a2c', L.front);
  s.box(0, 276, W + 40, 10, '#a8693e', L.front);

  s.text(-268, 632, s.say('night', levelNo), 32, CREAM, L.card);
  const scoreText = s.text(0, 632, '0', 46, GOLD, L.card);

  // ── moves lantern ──
  const lampParts = lantern(s, LAMP.x, LAMP.y, 78, L.card);
  const movesText = s.text(LAMP.x, LAMP.y + 4, String(night.moves), 58, '#ffffff', L.card);
  s.text(LAMP.x, LAMP.y - 84, s.say('moves'), 22, CREAM, L.card);
  s.each(() => {
    const low = night.moves <= 5 && !ended;
    const k = low ? 1 + 0.06 * Math.sin(ctx.time.now * 9) : 1;
    for (const a of [...lampParts, movesText]) a.scaleX = a.scaleY = k;
  });

  // ── stars and hints under the board ──
  const starTexts = [0, 1, 2].map((i) => s.text(-56 + i * 56, -544, '★', 50, GOLD, L.card));
  const tipText = s.text(0, -624, level.tip ? s.say('tip_' + level.tip) : s.say('goal'), 28, '#e6dcf7', L.card);
  let shownStars = 3;
  const showMoves = (): void => {
    movesText.setText(String(night.moves));
    const stars = night.stars;
    if (stars === shownStars) return;
    for (let i = 0; i < 3; i++) starTexts[i].alpha = i < stars ? 1 : 0.2;
    shownStars = stars;
  };
  showMoves();

  // ── guest and order card ──
  let guest: Group | null = null;
  let guestHop = 0;
  let card: Actor[] = [];
  let goals: { icon: Group; count: Actor; item: number; shown: number; x: number; y: number }[] = [];
  s.each((dt) => {
    guestHop = Math.max(0, guestHop - dt * 3);
    if (guest) guest.at(guest.x, GUEST.y + 4 * Math.sin(ctx.time.now * 2.2) + 26 * Math.sin(guestHop * Math.PI));
  });

  const clearCard = (): void => {
    for (const a of card) a.kill();
    for (const g of goals) { g.icon.kill(); g.count.kill(); }
    card = [];
    goals = [];
  };

  const goalLabel = (n: number): string => (n > 0 ? String(n) : '✓');

  const showOrder = async (): Promise<void> => {
    const order = night.order;
    if (guest) guest.kill();
    guest = new Group(ctx, look('guest' + visitor(order.guest)), -W / 2 - 120, GUEST.y, L.guest);
    const g = guest;
    void s.run(0.35, (k) => { g.at(mix(-W / 2 - 120, GUEST.x, easeOut(k)), g.y); });
    clearCard();
    card = [
      s.box(CARD.x + 4, CARD.y - 6, CARD.w, CARD.h, '#1a0f1488', L.card, 18),
      s.box(CARD.x, CARD.y, CARD.w, CARD.h, CREAM, L.card, 18),
      s.box(CARD.x, CARD.y + 58, CARD.w - 40, 3, '#d9c3a0', L.card),
      s.text(CARD.x, CARD.y + 80, s.pick(DISHES[order.dish]), 28, INK, L.card),
    ];
    for (let i = 0; i < level.orders.length; i++) {
      if (level.orders.length > 1) card.push(s.dot(CARD.x + (i - (level.orders.length - 1) / 2) * 22, CARD.y - 90, 6, i < night.served ? '#4fae54' : i === night.served ? RED : '#d9c3a0', L.card));
    }
    goals = order.need.map(([item], n) => {
      const x = CARD.x + (n - (order.need.length - 1) / 2) * 140;
      const y = CARD.y + 10;
      card.push(s.dot(x, y, 40, '#ecd0a0', L.card));
      const icon = new Group(ctx, look(item === ICE ? 'ice2' : item === CRATE ? 'crate1' : 'food' + item), x, y, L.card + 1);
      icon.scale = 0.74;
      icon.refresh();
      return { icon: icon, count: s.text(x, y - 64, goalLabel(night.left[n]), 36, night.left[n] ? INK : '#3f9b4b', L.card + 1), item: item, shown: night.left[n], x: x, y: y };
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
    g.count.setText(goalLabel(g.shown));
    if (g.shown === 0) { sound('goal'); s.spark(g.x, g.y, GOLD, 10, 300); }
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
    v.mark = sp === 1 || sp === 2 || sp === 3 ? new Group(ctx, look(sp === 1 ? 'skewer-row' : sp === 2 ? 'skewer-col' : 'ember'), v.body.x, v.body.y, sp === 3 ? L.piece - 1 : L.piece + 1) : null;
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
      v.mark.fade(0.86 + 0.14 * Math.sin(ctx.time.now * 5));
    }
  });

  const covers = new Map<number, Group>();
  const cover = (cell: number, name: string | null): void => {
    covers.get(cell)?.kill();
    covers.delete(cell);
    if (!name) return;
    const p = spot(cell);
    covers.set(cell, new Group(ctx, look(name), p.x, p.y, L.ice, ['cover', name]));
  };

  night.kitchen.pieces.forEach((p, i) => {
    if (night.kitchen.ice[i]) cover(i, 'ice' + night.kitchen.ice[i]);
    if (night.kitchen.crate[i]) cover(i, 'crate' + night.kitchen.crate[i]);
    if (!p) return;
    const to = spot(i);
    const v = makePiece(p.id, p.kind, p.sp, i, to.x, to.y + 900);
    void s.run(0.42, (k) => place(v, to.x, mix(to.y + 900, to.y, easeOut(k))), 0.1 + colOf(i) * 0.03 + (ROWS - rowOf(i)) * 0.025);
  });

  // ── selection and hint ──
  const ring = s.box(5000, 0, CELL - 4, CELL - 4, '#fff3dcaa', L.mark, 18);
  const select = (i: number): void => {
    selected = i;
    if (i < 0) { ring.x = 5000; return; }
    const p = spot(i);
    ring.x = p.x;
    ring.y = p.y;
    sound('tap', 0.6);
  };
  const hand = [s.dot(5000, 0, 30, '#ffffff', L.effect + 5), s.dot(5000, 0, 20, GOLD, L.effect + 5)];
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
    for (const a of hand) a.x = 5000;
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
      const t = (ctx.time.now % 1.5) / 1.5;
      const k = clamp((t - 0.2) / 0.45, 0, 1);
      for (const h of hand) {
        h.x = mix(a.x, b.x, easeOut(k));
        h.y = mix(a.y, b.y, easeOut(k)) - 14;
        h.alpha = t < 0.85 ? 0.85 : 0;
      }
    }
    for (const i of hint) {
      const v = viewAt(i);
      if (v) { v.body.angle = 8 * Math.sin(ctx.time.now * 12); v.body.refresh(); }
    }
  });

  // ── showing a step ──
  const beamLine = (cell: number, horizontal: boolean): void => {
    const p = spot(cell);
    const mid = horizontal ? { x: 0, y: p.y } : { x: p.x, y: BOARD_Y };
    const long = horizontal ? COLS * CELL : ROWS * CELL;
    const outer = horizontal ? s.box(mid.x, mid.y, long, 64, GOLD, L.effect, 32) : s.box(mid.x, mid.y, 64, long, GOLD, L.effect, 32);
    const inner = horizontal ? s.box(mid.x, mid.y, long, 24, '#ffffff', L.effect, 12) : s.box(mid.x, mid.y, 24, long, '#ffffff', L.effect, 12);
    void s.run(0.32, (k) => {
      for (const a of [outer, inner]) {
        const grow = Math.max(0.05, easeOut(Math.min(1, k * 2)));
        a.x = mix(p.x, mid.x, grow);
        a.y = mix(p.y, mid.y, grow);
        if (horizontal) { a.scaleX = grow; a.scaleY = 1 - k * 0.8; } else { a.scaleY = grow; a.scaleX = 1 - k * 0.8; }
        a.alpha = 1 - k * k;
      }
    }).then(() => { outer.kill(); inner.kill(); });
  };

  const showBeam = (b: Beam): void => {
    const p = spot(b.cell);
    if (b.type === 'row' || b.type === 'col') {
      beamLine(b.cell, b.type === 'row');
      sound('skewer');
      ctx.camera.shake(4, 0.12);
    } else if (b.type === 'ember') {
      const reach = (b.size + 0.6) * CELL;
      const blast = [s.dot(p.x, p.y, reach, '#ff7a3d', L.effect), s.dot(p.x, p.y, reach * 0.7, '#ffd27a', L.effect)];
      void s.run(0.34, (k) => { for (const a of blast) { a.scaleX = a.scaleY = Math.max(0.05, easeOut(k)); a.alpha = 0.85 * (1 - k); } }).then(() => { for (const a of blast) a.kill(); });
      s.spark(p.x, p.y, '#ffc24a', 14, 620);
      sound('ember');
      ctx.camera.shake(9, 0.22);
    } else {
      sound('pot');
      ctx.camera.shake(8, 0.3);
      for (const t of b.targets.slice(0, 30)) {
        const q = spot(t);
        const length = Math.max(1, Math.hypot(q.x - p.x, q.y - p.y));
        const ray = s.box((p.x + q.x) / 2, (p.y + q.y) / 2, length, 9, '#ffe9b0', L.effect, 4, (Math.atan2(q.y - p.y, q.x - p.x) * 180) / Math.PI);
        void s.run(0.3, (k) => { ray.alpha = 1 - k; ray.scaleY = 1 - 0.7 * k; }).then(() => ray.kill());
      }
    }
  };

  const flyToOrder = (v: PieceView, to: { x: number; y: number }, wait: number): void => {
    flying++;
    if (v.mark) { v.mark.kill(); v.mark = null; }
    const from = { x: v.body.x, y: v.body.y };
    const bend = from.x < to.x ? -90 : 90;
    v.body.layer = L.fly;
    void s.run(0.42, (k) => {
      const e = easeIn(k) * 0.6 + k * 0.4;
      v.body.scale = mix(1.1, 0.6, k);
      v.body.at(mix(from.x, to.x, e) + bend * Math.sin(k * Math.PI), mix(from.y, to.y, e));
    }, wait).then(() => {
      v.body.kill();
      flying--;
      sound('collect', 0.5);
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
      s.spark(p.x, p.y, '#bfe8ff', 6, 260);
      cover(x.cell, x.left ? 'ice' + x.left : null);
      if (!x.left) tickGoal(ICE);
    }
    for (const x of step.crate) {
      const p = spot(x.cell);
      s.spark(p.x, p.y, '#b07a45', 7, 320);
      cover(x.cell, x.left ? 'crate' + x.left : null);
      if (!x.left) tickGoal(CRATE);
    }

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
      if (c.kind >= 0) s.spark(p.x, p.y, KIND_COLORS[c.kind], step.cleared.length > 14 ? 2 : 4, 260);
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
      s.spark(p.x, p.y, GOLD, 8, 340);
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
      sound('land', 0.35);
      await s.run(0.08, () => undefined);
    }
  };

  // ── turns ──
  const slide = async (a: PieceView, b: PieceView, there: boolean): Promise<void> => {
    const p = spot(a.cell);
    const q = spot(b.cell);
    await s.run(there ? 0.13 : 0.11, (k) => {
      const e = there ? easeOut(k) : 1 - easeOut(k);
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
      const v = va && night.kitchen.canMove(a) ? va : undefined;
      if (v) { const x = v.body.x; await s.run(0.2, (k) => place(v, x + 7 * Math.sin(k * Math.PI * 4), v.body.y)); }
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
    const g = guest!;
    guest = new Group(ctx, look('happy' + visitor(night.order.guest)), g.x, g.y, L.guest);
    g.kill();
    guestHop = 1;
    sound('serve');
    s.shout(CARD.x, CARD.y + 6, s.say('yum'), 60, RED, 0.5);
    s.spark(GUEST.x, GUEST.y + 40, GOLD, 16, 480, 500);
    night.serve();
    scoreText.setText(String(night.score));
    await s.run(0.75, () => undefined);
    if (night.won) return;
    const leaving = guest;
    guest = null;
    await s.run(0.25, (k) => leaving.at(mix(GUEST.x, -W / 2 - 120, easeIn(k)), leaving.y));
    leaving.kill();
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
  const panel = (h: number, title: string, color: string): Actor[] => {
    const shade = s.box(0, 0, W + 60, H + 60, '#0b0714', L.shade);
    shade.alpha = 0;
    // The shade takes the taps, so nothing behind the panel can be pressed.
    shade.onTap(() => undefined);
    void s.run(0.2, (k) => { shade.alpha = 0.72 * k; });
    return [
      shade,
      s.box(0, -10, 580, h, '#1a0f14', L.panel - 1, 36),
      s.box(0, 0, 580, h, CREAM, L.panel - 1, 36),
      s.box(0, h / 2, 440, 92, color, L.panel - 1, 30),
      s.text(0, h / 2, title, 42, '#ffffff', L.panel),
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
    menuOpen = true;
    dropHint();
    select(-1);
    const parts = panel(470, s.say('paused'), '#5a4a8a');
    const close = (): void => { for (const a of parts) a.kill(); menuOpen = false; };
    parts.push(...s.button(0, 100, 400, 88, s.say('resume'), RED, L.panel, 'resume', close));
    parts.push(...s.button(0, -20, 400, 88, s.say('retry'), GOLD, L.panel, 'retry', () => ctx.goto('play', { level: levelNo })));
    parts.push(...s.button(0, -140, 400, 88, s.say('nights'), '#5a4a8a', L.panel, 'nights', () => ctx.goto('nights')));
    pop(parts);
  };
  const pauseFace = s.box(312, 634, 68, 68, '#5a4a8a', L.card, 20);
  s.box(302, 634, 9, 30, CREAM, L.card, 3);
  s.box(322, 634, 9, 30, CREAM, L.card, 3);
  ctx.world.spawn({ x: 312, y: 634, tags: ['button', 'pause'] });
  pauseFace.onTap(() => { sound('tap'); pauseMenu(); });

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
    const last = levelNo === LEVELS.length;
    const parts = panel(640, s.say('served'), RED);
    const pale = [0, 1, 2].map((i) => s.text(-130 + i * 130, 170 + (i === 1 ? 20 : 0), '★', 120, '#e3d2b4', L.panel));
    const scoreLine = s.text(0, 40, s.say('score') + ' 0', 48, INK, L.panel);
    parts.push(...pale, scoreLine);
    parts.push(s.text(0, -16, night.score > old ? s.say('record') : s.say('best', old), 30, night.score > old ? RED : '#8a7460', L.panel));
    parts.push(...s.button(0, -110, 420, 96, s.say(last ? 'finish' : 'next'), RED, L.panel, 'next', () => { void (last ? leave('nights') : leave('play', { level: levelNo + 1 })); }));
    parts.push(...s.button(-108, -228, 204, 80, s.say('retry'), GOLD, L.panel, 'retry', () => { void leave('play', { level: levelNo }); }));
    parts.push(...s.button(108, -228, 204, 80, s.say('ranking'), '#5a4a8a', L.panel, 'ranking', () => ctx.platform.rank.show()));
    pop(parts);
    void s.run(0.8, (k) => scoreLine.setText(s.say('score') + ' ' + Math.round(night.score * easeOut(k))), 0.3);
    for (let i = 0; i < stars; i++) {
      await s.run(0.3, () => undefined);
      const y = 170 + (i === 1 ? 20 : 0);
      const star = s.text(-130 + i * 130, y, '★', 120, '#f5a623', L.panel + 1);
      sound('star' + (i + 1));
      void s.run(0.25, (k) => { star.scaleX = star.scaleY = mix(2.2, 1, easeOut(k)); star.alpha = Math.min(1, k * 2); });
    }
  };

  const lose = async (): Promise<void> => {
    ended = true;
    await landed();
    sound('lose');
    ctx.platform.rank.submit(total(progress(ctx)));
    ctx.platform.event('level_end', { level: levelNo, won: false, score: night.score, stars: 0, moves_left: 0 });
    ctx.platform.event('game_over', { level: levelNo, score: night.score });
    const offer = !continued && ctx.platform.ads.rewardReady;
    const parts = panel(offer ? 650 : 540, s.say('over'), '#5a4a8a');
    const top = offer ? 50 : 0;
    parts.push(s.text(0, top + 180, s.say('nearly'), 30, '#8a7460', L.panel));
    const open = night.order.need.map(([item], n) => ({ item: item, left: night.left[n] })).filter((x) => x.left > 0);
    const icons = open.map((x, n) => {
      const px = (n - (open.length - 1) / 2) * 170;
      parts.push(s.text(px + 48, top + 100, '×' + x.left, 40, INK, L.panel));
      parts.push(s.dot(px - 30, top + 100, 46, '#ecd0a0', L.panel - 1));
      return new Group(ctx, look(x.item === ICE ? 'ice2' : x.item === CRATE ? 'crate1' : 'food' + x.item), px - 30, top + 100, L.panel);
    });
    if (offer) {
      parts.push(...s.button(0, 40, 460, 92, s.say('more'), '#3f9b4b', L.panel, 'more', () => {
        void ctx.platform.ads.reward().then((seen) => {
          if (!seen) return;
          for (const a of parts) a.kill();
          for (const g of icons) g.kill();
          continued = true;
          ended = false;
          night.moves += 5;
          night.helped = true;
          showMoves();
          void settle();
        });
      }));
    }
    const low = offer ? -80 : -20;
    parts.push(...s.button(0, low, 420, 92, s.say('retry'), RED, L.panel, 'retry', () => { void leave('play', { level: levelNo }); }));
    parts.push(...s.button(0, low - 118, 420, 80, s.say('nights'), '#5a4a8a', L.panel, 'nights', () => { void leave('nights'); }));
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
    else if (i === selected || !night.kitchen.canMove(i)) select(-1);
    else { dropHint(); select(i); }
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
    sounds: {
      tap: 'tap.wav', swap: 'swap.wav', nope: 'nope.wav', land: 'land.wav', collect: 'collect.wav', goal: 'goal.wav',
      match1: 'match1.wav', match2: 'match2.wav', match3: 'match3.wav', match4: 'match4.wav', match5: 'match5.wav', match6: 'match6.wav',
      special: 'special.wav', skewer: 'skewer.wav', ember: 'ember.wav', pot: 'pot.wav', ice: 'ice.wav', crate: 'crate.wav',
      serve: 'serve.wav', shuffle: 'shuffle.wav', win: 'win.wav', lose: 'lose.wav', star1: 'star1.wav', star2: 'star2.wav', star3: 'star3.wav',
    },
    music: { night: 'night.wav' },
  },
  // Everything is played with the pointer, so no action keys and no on-screen pads.
  actions: {},
  start: 'title',
  scenes: {
    title: { enter: titleScene },
    nights: { enter: nightsScene },
    play: { enter: playScene },
  },
});
