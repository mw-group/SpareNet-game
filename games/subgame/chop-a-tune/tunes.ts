// The forty-five tunes. 4 is one beat, 2 half a beat, 1 a quarter, 8 two beats; (4) is silence of that length;
// l4 is a slice of lotus root, which sounds at its start and at its middle; c in front of a line: carrots.
// After the bar the second pan. `pitch` holds one number per sounding note, in steps of the scale.
import type { Veg } from './art';

export interface Note { len: number; kind: Veg }
export interface Tune { no: number; who: string; second?: string; rows: Note[][]; pitch: number[][]; beat: number }

const RAW: [string, string, string, number][] = [
  ['ding', '4 4 4 4', '0 2 4 2', 0.62], ['pupil', '4 4 8', '0 2 4', 0.6], ['cat', '8 4 4', '4 2 0', 0.7],
  ['post', '4 2 2 4 4', '0 1 2 4 0', 0.6], ['twins', '2 2 4 2 2 4', '2 3 4 2 3 0', 0.56], ['mother', '4 4 2 2 4', '4 2 1 2 0', 0.62],
  ['runner', '2 2 2 2 8', '0 1 2 3 4', 0.5], ['cobbler', '4 2 2 2 2 4 4 4 4 4', '0 2 2 1 1 0 2 4 2 0', 0.52], ['choir', '4 4 4 2 2 4 4 8', '0 2 4 5 4 2 1 0', 0.58],
  ['hiccup', '4 (4) 4 4', '4 2 0', 0.56], ['watch', '4 4 (4) 4 4 4 (8)', '0 2 4 2 0', 0.56], ['brother', '2 2 (4) 2 2 4', '2 4 2 4 5', 0.56],
  ['uncle', '(4) 4 (4) 4 4 4 4 (4)', '0 2 4 2 0', 0.56], ['umbrella', '4 2 2 (4) 4 2 2 4 8', '4 5 4 2 1 2 3 0', 0.54], ['chess', '2 (2) 2 (2) 4 4', '0 4 2 0', 0.6],
  ['rope', '(2) 2 (2) 2 (2) 2 4', '2 3 4 5', 0.52], ['mate', '4 (2) 2 4 4 (2) 2 4 8', '0 2 4 2 3 4 0', 0.52], ['coach', '2 2 (2) 2 4 (4) 2 2 2 2 8', '4 4 4 2 0 1 2 3 4', 0.5],
  ['farmer', 'c 4 4 4 4', '0 2 4 0', 0.62], ['driver', 'c 6 2 4 4', '4 3 2 0', 0.6], ['donkey', 'c 6 2 6 2', '4 0 4 0', 0.62],
  ['boat', 'c 4 4 6 2 8', '0 2 4 3 0', 0.6], ['pianist', 'c 3 1 3 1 4 4', '0 1 2 3 4 0', 0.66], ['tuner', 'c 6 2 (4) 4', '4 4 0', 0.6],
  ['troupe', 'c 6 2 4 4 3 1 4 8', '0 2 4 5 4 3 2 0', 0.54], ['clown', 'c 3 1 4 (4) 4 6 2 8', '4 5 4 0 2 1 0', 0.54], ['drum', 'c 3 3 2 4 4', '0 2 4 2 0', 0.6],
  ['typist', 'c 1 1 2 4 4 4', '4 4 5 4 2 0', 0.7], ['cashier', 'c 2 1 1 2 1 1 4 4', '2 3 2 4 5 4 2 0', 0.7], ['lotus', 'l4 l4 l4 l4', '0 0 2 2 4 4 2 0', 0.64],
  ['rain', 'l4 (4) l4 l4 l8 (8)', '4 2 4 2 3 1 2 0', 0.56], ['dancer', '3 3 2 3 3 2', '0 2 4 4 2 0', 0.6], ['partner', '3 3 2 (4) 4', '4 2 0 4', 0.6],
  ['carpenter', '3 3 4 2 4', '0 0 2 4 0', 0.6], ['tofu', 'l4 2 2 l4 l4 l8 l4 2 2', '0 2 4 4 0 2 4 2 3 1 4 2 1 0', 0.56], ['host', '1 1 1 1 4 2 2 4 3 3 2 8', '4 4 4 4 5 4 2 0 2 3 4 0', 0.62],
  ['twins', '4 4 4 4 | 8 8', '4 5 4 2 | 0 -2', 0.6], ['mother', '4 2 2 4 4 | 4 4 8', '4 5 4 2 2 | 0 -1 0', 0.6], ['ding', '2 2 4 2 2 4 | 8 4 4', '2 3 4 2 3 4 | 0 -2 0', 0.58],
  ['driver', 'c 6 2 4 4 | l4 l4 l4 l4', '4 3 2 4 | 0 0 -1 -1 -2 -2 0 0', 0.62], ['quarrel', '4 (4) 4 4 | (4) 4 (4) 4', '4 5 4 | 0 -2', 0.58], ['drum', '3 3 2 4 4 | c 4 4 4 4', '4 4 5 4 2 | 0 -1 -2 0', 0.6],
  ['tower', '4 4 4 4 | 5.3333 5.3333 5.3334', '4 3 2 4 | 0 -2 0', 0.66], ['watch', '2 2 (4) 2 2 4 | l8 (4) 4', '4 5 4 5 4 | 0 -1 0', 0.6], ['ding', '3 3 2 (4) 4 6 2 4 4 | 4 4 4 4 8 4 4', '0 2 4 4 5 4 2 0 | 0 -1 -2 -1 0 -2 0', 0.56],
];
const SECOND: Record<number, string> = { 37: 'twins', 38: 'pupil', 39: 'pupil', 40: 'lotus', 41: 'cobbler', 42: 'farmer', 43: 'watch', 44: 'rain', 45: 'cat' };

function read(text: string): Note[] {
  let base: Veg = 'r';
  const out: Note[] = [];
  for (const w of text.trim().split(/\s+/)) {
    if (w === 'c') { base = 'c'; continue; }
    if (w[0] === '(') out.push({ len: Number(w.slice(1, -1)), kind: 't' });
    else if (w[0] === 'l') out.push({ len: Number(w.slice(1)), kind: 'l' });
    else out.push({ len: Number(w), kind: base });
  }
  return out;
}
export const TUNES: Tune[] = RAW.map(([who, tune, pitch, beat], i) => ({ no: i + 1, who, second: SECOND[i + 1], beat, rows: tune.split('|').map(read), pitch: pitch.split('|').map((p) => p.trim().split(/\s+/).map(Number)) }));
/** The base food of a row: what lies on the board before anything is swapped. */
export const baseOf = (row: Note[]): Veg => (row.some((n) => n.kind === 'c') ? 'c' : row.some((n) => n.kind === 'r') ? 'r' : 'l');
/** What a piece of this row can be swapped for, the base food first. */
export const kindsOf = (row: Note[]): Veg[] => { const b = baseOf(row), out: Veg[] = [b]; for (const n of row) if (!out.includes(n.kind)) out.push(n.kind); return out; };
/** The same tune for carrots only. */
export const inCarrot = (t: Tune): Tune => ({ ...t, rows: t.rows.map((r) => r.map((n) => ({ ...n, kind: n.kind === 'r' ? 'c' : n.kind }))) });
