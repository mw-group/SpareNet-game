// Ten frames, counted as in real ten-pin bowling: a strike adds the next two balls, a spare the next one, and the
// tenth frame gives up to three balls.

/** Pins knocked down, ball by ball, of one player. */
export type Rolls = number[];
export interface Frame {
  /** What is written in the small boxes: 'X', '/', '-', '7' … */
  marks: string[];
  /** The running total, or null while balls are still owed. */
  total: number | null;
  strike: boolean; spare: boolean;
}

const mark = (n: number): string => (n === 0 ? '-' : String(n));

/** The whole sheet of one player: always ten frames, those to come are empty. */
export function sheet(rolls: Rolls): Frame[] {
  const out: Frame[] = [];
  let i = 0, sum: number | null = 0;
  for (let f = 0; f < 10; f++) {
    const [a, b, c] = [rolls[i], rolls[i + 1], rolls[i + 2]], strike = a === 10, spare = !strike && a !== undefined && b !== undefined && a + b === 10;
    const marks: string[] = [];
    if (f < 9) {
      if (strike) marks.push('', 'X');
      else { if (a !== undefined) marks.push(mark(a)); if (b !== undefined) marks.push(spare ? '/' : mark(b)); }
    } else {
      if (a !== undefined) marks.push(strike ? 'X' : mark(a));
      if (b !== undefined) marks.push(strike ? (b === 10 ? 'X' : mark(b)) : spare ? '/' : mark(b));
      // The third ball: a fresh rack after a strike or a spare, otherwise what the second one left.
      if (c !== undefined && (strike || spare)) marks.push(c === 10 ? 'X' : strike && b !== 10 && b + c === 10 ? '/' : mark(c));
    }
    const need = strike || spare ? 3 : 2, have = [a, b, c].slice(0, need);
    if (sum !== null && have.every((v) => v !== undefined)) sum += have.reduce((s, v) => s + v, 0); else sum = null;
    out.push({ marks, total: sum, strike, spare });
    i += f < 9 && strike ? 1 : 2;
  }
  return out;
}

/** Whose ball it is within the game of one player. */
export interface Place {
  /** 0 to 9; 10 when the game is over. */
  frame: number;
  /** 0, 1 or 2. */
  ball: number;
  /** A full rack has to be set up before this ball. */
  fresh: boolean;
}
export function place(rolls: Rolls): Place {
  let i = 0;
  for (let f = 0; f < 9; f++) {
    if (i >= rolls.length) return { frame: f, ball: 0, fresh: true };
    if (rolls[i] === 10) { i += 1; continue; }
    if (i + 1 >= rolls.length) return { frame: f, ball: 1, fresh: false };
    i += 2;
  }
  const [a, b, c] = [rolls[i], rolls[i + 1], rolls[i + 2]];
  if (a === undefined) return { frame: 9, ball: 0, fresh: true };
  if (b === undefined) return { frame: 9, ball: 1, fresh: a === 10 };
  if ((a === 10 || a + b === 10) && c === undefined) return { frame: 9, ball: 2, fresh: (a === 10 && b === 10) || (a !== 10 && a + b === 10) };
  return { frame: 10, ball: 0, fresh: true };
}

/** Points so far, counting only what is already certain. */
export function points(rolls: Rolls): number {
  const s = sheet(rolls); let best = 0;
  for (const f of s) if (f.total !== null) best = f.total;
  return best;
}
/** The best that can still be reached. */
export function possible(rolls: Rolls): number {
  const r = [...rolls];
  for (let p = place(r); p.frame < 10; p = place(r)) r.push(p.fresh ? 10 : 10 - r[r.length - 1]);
  return points(r);
}
/** Strikes in a row at the end of the rolls. */
export function streak(rolls: Rolls): number {
  let n = 0, i = 0, f = 0;
  while (i < rolls.length) { if (rolls[i] === 10) { n++; i++; } else { n = 0; i += f < 9 ? 2 : 1; } f++; }
  return n;
}

/** A split: the head pin is down and the pins left have a gap between them. */
const NEXT: number[][] = [[1, 2], [0, 2, 3, 4], [0, 1, 4, 5], [1, 4, 6, 7], [1, 2, 3, 5, 7, 8], [2, 4, 8, 9], [3, 7], [3, 4, 6, 8], [4, 5, 7, 9], [5, 8]];
export function split(left: number[]): boolean {
  if (left.length < 2 || left.includes(0)) return false;
  const seen = [left[0]];
  for (const p of seen) for (const q of NEXT[p]) if (left.includes(q) && !seen.includes(q)) seen.push(q);
  return seen.length < left.length;
}
