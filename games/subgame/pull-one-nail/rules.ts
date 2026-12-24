// Pull One Nail, the rules alone: a rope as a row of steps, and what is left of it when nails go.
//
// Nails are counted from 0. A step is n + 1 when the rope crosses above nail n to the right and -(n + 1)
// to the left; passing below a nail is no step.

export type Word = number[];

/** Takes neighbours that undo each other away until none are left. */
export function loosen(word: Word): Word {
  const out: Word = [];
  for (const s of word) if (out.length && out[out.length - 1] === -s) out.pop(); else out.push(s);
  return out;
}
/** What stays of the rope when the nails of `gone` (one bit each) are pulled. */
export const without = (word: Word, gone: number): Word => word.filter((s) => !(gone >> (Math.abs(s) - 1) & 1));
export const falls = (word: Word, gone: number): boolean => loosen(without(word, gone)).length === 0;

/** The same, pair by pair, for the eye: at each turn which two neighbours slip off. The outermost pair last. */
export function slips(word: Word): number[] {
  const out: number[] = [], w = word.slice();
  for (;;) {
    let at = -1;
    for (let i = 0; i + 1 < w.length; i++) if (w[i] === -w[i + 1]) { at = i; break; }
    if (at < 0) return out;
    out.push(at);
    w.splice(at, 2);
  }
}

export interface Task { nails: number; /** The smallest groups of nails, as bits, whose loss lets the picture fall. */ needs: number[] }
export const mustFall = (t: Task, gone: number): boolean => t.needs.some((n) => (gone & n) === n);
/** Every way to pull some nails, few nails first. Pulling all of them is left out with two or more: it always falls. */
export function ways(nails: number): number[] {
  const all = (1 << nails) - 1, count = (m: number): number => m ? (m & 1) + count(m >> 1) : 0, out: number[] = [];
  for (let m = 1; m <= all; m++) if (nails === 1 || m !== all) out.push(m);
  return out.sort((a, b) => count(a) - count(b) || a - b);
}
/** The first way of pulling that goes wrong, 0 when all are right. A picture that does not even hang is wrong at once: -1. */
export function wrongWay(t: Task, word: Word): number {
  if (!loosen(word).length) return -1;
  for (const m of ways(t.nails)) if (falls(word, m) !== mustFall(t, m)) return m;
  return 0;
}
/** The task a given rope sets. */
export function taskOf(nails: number, word: Word): Task {
  const down: number[] = [], list = ways(nails);
  if (nails > 1) list.push((1 << nails) - 1);
  for (const m of list) if (falls(word, m) && !down.some((d) => (m & d) === d)) down.push(m);
  return { nails: nails, needs: down };
}

/** Steps as letters: a to d to the right, A to D to the left. */
export const toWord = (s: string): Word => [...s].map((c) => c < 'a' ? -(c.charCodeAt(0) - 64) : c.charCodeAt(0) - 96);
export const toText = (w: Word): string => w.map((s) => String.fromCharCode(s > 0 ? 96 + s : 64 - s)).join('');

/** A task as a short code for a friend. It holds the task and the length of the author's rope, never the way. */
const LETTERS = '23456789ABCDEFGHJKLMNPQRSTUVWXYZ';
export function toCode(t: Task, length: number): string {
  let bits = 0;
  ways(t.nails).forEach((m, i) => { if (mustFall(t, m)) bits += 2 ** i; });
  let v = (bits * 4 + t.nails - 1) * 16 + Math.min(16, length) - 1, sum = 7;
  let s = '';
  for (let i = 0; i < 5; i++) { s += LETTERS[v % 32]; sum = (sum * 5 + v % 32) % 31; v = Math.floor(v / 32); }
  return s + LETTERS[sum];
}
export function fromCode(code: string): { task: Task; length: number } | null {
  const c = [...code.toUpperCase().replace(/[^0-9A-Z]/g, '')].map((k) => LETTERS.indexOf(k));
  if (c.length !== 6 || c.includes(-1)) return null;
  let v = 0, sum = 7;
  for (let i = 4; i >= 0; i--) v = v * 32 + c[i];
  for (let i = 0; i < 5; i++) sum = (sum * 5 + c[i]) % 31;
  if (sum !== c[5]) return null;
  const length = v % 16 + 1, nails = Math.floor(v / 16) % 4 + 1, bits = Math.floor(v / 64), list = ways(nails), down: number[] = [];
  if (bits >= 2 ** list.length) return null;
  list.forEach((m, i) => { if (Math.floor(bits / 2 ** i) % 2 && !down.some((d) => (m & d) === d)) down.push(m); });
  const all = (1 << nails) - 1;
  if (!down.some((d) => (all & d) === d)) down.push(all);
  const task = { nails: nails, needs: down };
  return list.every((m, i) => mustFall(task, m) === (Math.floor(bits / 2 ** i) % 2 === 1)) ? { task: task, length: length } : null;
}
