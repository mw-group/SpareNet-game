// Magpie Bridge, the rules without any drawing: the river, the pieces, bridges and chains, and the 15 stages.
// check-levels.mjs plays every stage with them.

export const COLS = 8;
export const ROWS = 12;
const COLORS = 4;
/** What a cell holds: a colour 0 to 3, or one of these. */
export const MOON = 8;
export const CLOUD = 9;
/** Stones the magpies must carry before they bring a moon piece. */
export const FLOCK = 24;

export interface Stone { id: number; kind: number }
export interface Spot { col: number; row: number }
/** Cells of a piece in its own small box, row 0 at the bottom. */
export interface Piece { shape: number; turn: number; kinds: number[]; col: number; row: number }

/** One beat of clearing: the bridges, the clouds they blew away and how the rest sank. */
export interface Beat {
  chain: number;
  bridges: { kind: number; stones: { id: number; kind: number; col: number; row: number }[] }[];
  clouds: { id: number; col: number; row: number }[];
  falls: { id: number; col: number; from: number; to: number }[];
  score: number;
}

/** Piece shapes. None has four cells; the diagonal ones only hold together because corners count. */
const SHAPES: { size: number; cells: [number, number][] }[] = [
  { size: 2, cells: [[0, 0], [1, 0]] },
  { size: 2, cells: [[0, 0], [1, 1]] },
  { size: 3, cells: [[0, 1], [1, 1], [2, 1]] },
  { size: 2, cells: [[0, 0], [1, 0], [0, 1]] },
  { size: 3, cells: [[0, 1], [1, 0], [2, 1]] },
  { size: 3, cells: [[0, 0], [1, 1], [2, 2]] },
  { size: 3, cells: [[0, 1], [0, 0], [1, 0], [2, 0], [2, 1]] },
  { size: 3, cells: [[1, 1], [0, 0], [2, 0], [0, 2], [2, 2]] },
];
const PAIR = 0, KITE = 1, LINE = 2, NEST = 3, WINGS = 4, SLOPE = 5, BOAT = 6, CROSS = 7;

export function cellsOf(shape: number, turn: number): [number, number][] {
  const { size, cells } = SHAPES[shape];
  return cells.map(([x, y]) => {
    let a = x, b = y;
    for (let i = 0; i < turn; i++) { const t = a; a = b; b = size - 1 - t; }
    return [a, b] as [number, number];
  });
}

export interface Level {
  /** Bridges to build. */
  bridges: number;
  /** Also blow away every cloud. */
  clouds?: string[];
  colors: number;
  shapes: number[];
  /** Seconds a piece takes to sink one cell. */
  pace: number;
  /** Chance that a piece has two colours. */
  mixed: number;
  /** Pieces for three stars and for two. */
  par: [three: number, two: number];
  tip?: string;
}

export class River {
  cells: (Stone | null)[] = Array(COLS * ROWS).fill(null);
  piece: Piece | null = null;
  next: { shape: number; kinds: number[] }[] = [];
  score = 0;
  bridges = 0;
  longest = 0;
  pieces = 0;
  flock = 0;
  over = false;
  level: Level;
  private rnd: () => number;
  private ids = 1;
  private bag: number[] = [];
  private hues: number[] = [];

  constructor(level: Level, rnd: () => number) {
    this.level = level;
    this.rnd = rnd;
    (level.clouds ?? []).forEach((line, n, all) => {
      for (let c = 0; c < COLS; c++) {
        const ch = line[c];
        if (ch !== '.') this.cells[(all.length - 1 - n) * COLS + c] = { id: this.ids++, kind: ch === '#' ? CLOUD : Number(ch) };
      }
    });
    while (this.next.length < 3) this.next.push(this.draw());
  }

  at(col: number, row: number): Stone | null { return this.cells[row * COLS + col] ?? null; }
  get cloudsLeft(): number { return this.cells.filter((s) => s && s.kind === CLOUD).length; }
  get done(): boolean { return this.bridges >= this.level.bridges && this.cloudsLeft === 0; }
  get ready(): boolean { return this.flock >= FLOCK; }

  private pull(from: number[], refill: () => number[]): number {
    if (!from.length) from.push(...refill());
    return from.splice(Math.floor(this.rnd() * from.length), 1)[0];
  }

  /** Shapes and colours come from bags, so nothing stays away for long. */
  private draw(): { shape: number; kinds: number[] } {
    const lv = this.level;
    const shape = this.pull(this.bag, () => [...lv.shapes]);
    const hue = (): number => this.pull(this.hues, () => {
      const all: number[] = [];
      for (let i = 0; i < lv.colors; i++) all.push(i, i);
      return all;
    });
    const main = hue();
    const kinds = SHAPES[shape].cells.map(() => main);
    if (this.rnd() < lv.mixed) {
      let other = hue();
      if (other === main) other = (main + 1) % lv.colors;
      const from = Math.ceil(kinds.length / 2);
      for (let i = from; i < kinds.length; i++) kinds[i] = other;
    }
    return { shape: shape, kinds: kinds };
  }

  spots(p: Piece): Spot[] {
    return cellsOf(p.shape, p.turn).map(([x, y]) => ({ col: p.col + x, row: p.row + y }));
  }

  /** Cells above the top row are allowed; walls, the floor and stones are not. */
  fits(p: Piece): boolean {
    return this.spots(p).every((s) => s.col >= 0 && s.col < COLS && s.row >= 0 && (s.row >= ROWS || !this.at(s.col, s.row)));
  }

  /** Bring the next piece in. Returns false when there is no room: the game is over. */
  enter(): boolean {
    const n = this.next.shift()!;
    this.next.push(this.draw());
    const cells = cellsOf(n.shape, 0);
    const top = Math.max(...cells.map((c) => c[1]));
    this.piece = { shape: n.shape, turn: 0, kinds: n.kinds, col: Math.floor((COLS - SHAPES[n.shape].size) / 2), row: ROWS - 1 - top };
    if (!this.fits(this.piece)) { this.piece = null; this.over = true; return false; }
    this.pieces++;
    return true;
  }

  move(dx: number, dy: number): boolean {
    if (!this.piece) return false;
    const p = { ...this.piece, col: this.piece.col + dx, row: this.piece.row + dy };
    if (!this.fits(p)) return false;
    this.piece = p;
    return true;
  }

  /** Turn clockwise; near a wall or a stone the piece steps aside. */
  turn(): boolean {
    if (!this.piece) return false;
    for (const [dx, dy] of [[0, 0], [1, 0], [-1, 0], [0, 1], [2, 0], [-2, 0]]) {
      const p = { ...this.piece, turn: (this.piece.turn + 1) % 4, col: this.piece.col + dx, row: this.piece.row + dy };
      if (this.fits(p)) { this.piece = p; return true; }
    }
    return false;
  }

  /** Where each stone of the piece ends up: every stone sinks on its own. */
  landing(p: Piece | null = this.piece): Spot[] {
    if (!p) return [];
    const spots = this.spots(p);
    const order = spots.map((_, i) => i).sort((a, b) => spots[a].row - spots[b].row);
    const taken = new Set<number>();
    const out: Spot[] = [];
    for (const i of order) {
      const { col } = spots[i];
      let row = Math.min(spots[i].row, ROWS + 4);
      while (row > 0 && !(row - 1 < ROWS && this.at(col, row - 1)) && !taken.has((row - 1) * COLS + col)) row--;
      taken.add(row * COLS + col);
      out[i] = { col: col, row: row };
    }
    return out;
  }

  /** Change the falling piece into moon stones, which join every colour. */
  call(): boolean {
    if (!this.ready || !this.piece) return false;
    this.flock = 0;
    this.piece = { ...this.piece, kinds: this.piece.kinds.map(() => MOON) };
    return true;
  }

  /** Put the piece down. Returns the new stones in the order of the piece's cells. */
  drop(): { id: number; kind: number; col: number; row: number }[] {
    const p = this.piece;
    if (!p) return [];
    const out = this.landing(p).map((s, i) => ({ id: this.ids++, kind: p.kinds[i], col: s.col, row: s.row }));
    for (const s of out) {
      if (s.row >= ROWS) this.over = true;
      else this.cells[s.row * COLS + s.col] = { id: s.id, kind: s.kind };
    }
    this.piece = null;
    return out;
  }

  /** Groups of one colour (moon stones join any), as cell numbers. */
  groups(kind: number): number[][] {
    const seen = new Set<number>();
    const out: number[][] = [];
    const joins = (i: number): boolean => { const s = this.cells[i]; return !!s && (s.kind === kind || s.kind === MOON); };
    for (let i = 0; i < this.cells.length; i++) {
      if (seen.has(i) || !joins(i)) continue;
      const group = [i];
      seen.add(i);
      for (let k = 0; k < group.length; k++) {
        const c = group[k] % COLS, r = Math.floor(group[k] / COLS);
        for (let dc = -1; dc <= 1; dc++) for (let dr = -1; dr <= 1; dr++) {
          const nc = c + dc, nr = r + dr, n = nr * COLS + nc;
          if (nc < 0 || nc >= COLS || nr < 0 || nr >= ROWS || seen.has(n) || !joins(n)) continue;
          seen.add(n);
          group.push(n);
        }
      }
      out.push(group);
    }
    return out;
  }

  found(): { kind: number; cells: number[] }[] {
    const out: { kind: number; cells: number[] }[] = [];
    const used = new Set<string>();
    for (let k = 0; k < COLORS; k++) {
      for (const g of this.groups(k)) {
        if (!g.some((i) => i % COLS === 0) || !g.some((i) => i % COLS === COLS - 1)) continue;
        // A bridge of moon stones alone would otherwise count once for every colour.
        const key = [...g].sort((a, b) => a - b).join();
        if (used.has(key)) continue;
        used.add(key);
        out.push({ kind: k, cells: g });
      }
    }
    return out;
  }

  /** Clear the bridges standing now and let the rest sink. Null when there is none. */
  beat(chain: number): Beat | null {
    const found = this.found();
    if (!found.length) return null;
    const gone = new Set<number>();
    const bridges = found.map((b) => ({
      kind: b.kind,
      stones: b.cells.filter((i) => { const fresh = !gone.has(i); gone.add(i); return fresh; })
        .map((i) => ({ id: this.cells[i]!.id, kind: this.cells[i]!.kind, col: i % COLS, row: Math.floor(i / COLS) })),
    }));
    const clouds: Beat['clouds'] = [];
    for (const i of [...gone]) {
      const c = i % COLS, r = Math.floor(i / COLS);
      for (const [dc, dr] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
        const s = c + dc >= 0 && c + dc < COLS && r + dr >= 0 && r + dr < ROWS ? this.at(c + dc, r + dr) : null;
        const n = (r + dr) * COLS + c + dc;
        if (s && s.kind === CLOUD && !gone.has(n)) { gone.add(n); clouds.push({ id: s.id, col: c + dc, row: r + dr }); }
      }
    }
    const stones = gone.size - clouds.length;
    for (const i of gone) this.cells[i] = null;
    const falls: Beat['falls'] = [];
    for (let c = 0; c < COLS; c++) {
      let to = 0;
      for (let r = 0; r < ROWS; r++) {
        const s = this.at(c, r);
        if (!s) continue;
        if (r !== to) {
          this.cells[to * COLS + c] = s;
          this.cells[r * COLS + c] = null;
          falls.push({ id: s.id, col: c, from: r, to: to });
        }
        to++;
      }
    }
    const score = (stones * 10 + clouds.length * 20) * chain * found.length;
    this.score += score;
    this.bridges += found.length;
    this.longest = Math.max(this.longest, chain);
    this.flock = Math.min(FLOCK, this.flock + stones);
    return { chain: chain, bridges: bridges, clouds: clouds, falls: falls, score: score };
  }

  /** Whether putting the piece down where it is now would finish a bridge. */
  willBridge(): boolean {
    if (!this.piece) return false;
    const kept = this.cells;
    this.cells = [...kept];
    this.landing().forEach((s, i) => { if (s.row < ROWS) this.cells[s.row * COLS + s.col] = { id: 0, kind: this.piece!.kinds[i] }; });
    const yes = this.found().length > 0;
    this.cells = kept;
    return yes;
  }

  /** Stones joined to a bank by their own colour. */
  lit(): Set<number> {
    const out = new Set<number>();
    for (let k = 0; k < COLORS; k++) {
      for (const g of this.groups(k)) {
        if (g.length > 1 && g.some((i) => i % COLS === 0 || i % COLS === COLS - 1)) for (const i of g) out.add(this.cells[i]!.id);
      }
    }
    return out;
  }

  /** A second chance: everything above the fifth row is carried away. */
  rescue(): number[] {
    const out: number[] = [];
    this.cells.forEach((s, i) => { if (s && i >= 5 * COLS) { out.push(s.id); this.cells[i] = null; } });
    this.over = false;
    this.piece = null;
    return out;
  }

  /** Stars for a won stage. */
  get stars(): number {
    return this.pieces <= this.level.par[0] ? 3 : this.pieces <= this.level.par[1] ? 2 : 1;
  }
}

const SMALL = [PAIR, KITE, NEST, WINGS];
const MOST = [PAIR, KITE, LINE, NEST, WINGS, SLOPE];
const ALL = [PAIR, KITE, LINE, NEST, WINGS, SLOPE, BOAT, CROSS];

export const LEVELS: Level[] = [
  { bridges: 2, colors: 2, shapes: [PAIR, LINE, NEST], pace: 0.9, mixed: 0, par: [12, 18], tip: 'tip1' },
  { bridges: 3, colors: 2, shapes: [PAIR, KITE, WINGS], pace: 0.85, mixed: 0, par: [16, 22], tip: 'tip2' },
  { bridges: 3, colors: 3, shapes: SMALL, pace: 0.8, mixed: 0, par: [24, 32], tip: 'tip3' },
  { bridges: 2, colors: 2, shapes: MOST, pace: 0.8, mixed: 0, par: [16, 24], clouds: ['##....##'], tip: 'tip4' },
  { bridges: 4, colors: 3, shapes: MOST, pace: 0.75, mixed: 0, par: [28, 38], tip: 'tip5' },
  { bridges: 4, colors: 3, shapes: ALL, pace: 0.7, mixed: 0.2, par: [28, 38], tip: 'tip6' },
  { bridges: 3, colors: 3, shapes: MOST, pace: 0.7, mixed: 0.2, par: [28, 38], clouds: ['#..##..#', '#..##..#'] },
  { bridges: 5, colors: 3, shapes: ALL, pace: 0.65, mixed: 0.3, par: [32, 44] },
  { bridges: 3, colors: 3, shapes: ALL, pace: 0.62, mixed: 0.3, par: [32, 44], clouds: ['#......#', '##....##', '###..###'] },
  { bridges: 6, colors: 3, shapes: ALL, pace: 0.58, mixed: 0.4, par: [38, 52] },
  { bridges: 2, colors: 4, shapes: MOST, pace: 0.65, mixed: 0, par: [22, 32], tip: 'tip7' },
  { bridges: 3, colors: 3, shapes: ALL, pace: 0.55, mixed: 0.4, par: [32, 46], clouds: ['#......#', '##.##.##', '##.##.##'] },
  { bridges: 3, colors: 4, shapes: MOST, pace: 0.6, mixed: 0, par: [28, 40] },
  { bridges: 8, colors: 3, shapes: ALL, pace: 0.5, mixed: 0.4, par: [44, 60], clouds: ['########'] },
  { bridges: 4, colors: 4, shapes: MOST, pace: 0.55, mixed: 0, par: [34, 48] },
];

/** The endless river gets faster and gains colours as bridges are built. */
export function endless(bridges: number): Level {
  const step = Math.floor(bridges / 4);
  return {
    bridges: Infinity, colors: bridges < 16 ? 3 : 4, shapes: step < 1 ? MOST : ALL,
    pace: Math.max(0.12, 0.75 * Math.pow(0.88, step)), mixed: Math.min(0.35, step * 0.07), par: [0, 0],
  };
}
