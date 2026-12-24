// What is remembered: finished films, the light of each window, the board as it was left, the easel.
import type { Ctx } from '../../../engine/api/core';
import { LIGHTS } from './art';
import { SHEETS } from './sheets';
import type { Spot } from './film';

/** A board on the easel. With `steps` it is a short film: where every peg stood, ten times a second. */
export interface Kept { pegs: Spot[]; air: [number, number, number][]; light: number; steps?: Spot[][] }
export interface Memory { done: Record<string, Spot[]>; left: Record<string, Spot[]>; drags: Record<string, number>; lights: number[]; room: number; free: Kept | null; easel: Kept[]; tips: number; music: boolean; last: number; told: boolean }
const PLAIN: Memory = { done: {}, left: {}, drags: {}, lights: [0, 1, 2, 3, 0, 1, 2, 5], room: 1, free: null, easel: [], tips: 0, music: true, last: -1, told: false };
let now: Memory | null = null;
export function memory(ctx: Ctx): Memory { return (now ??= { ...structured(PLAIN), ...ctx.save.get<Partial<Memory>>('soap', {}) }); }
export function keep(ctx: Ctx): void { ctx.save.set('soap', memory(ctx)); }
function structured<T>(v: T): T { return JSON.parse(JSON.stringify(v)) as T; }

export const doneIn = (m: Memory, group: number): number => [0, 1, 2].filter((i) => m.done[group * 3 + i]).length;
export const allDone = (m: Memory): number => SHEETS.filter((_, i) => m.done[i]).length;
/** Two of three films open the next window. */
export const isOpen = (m: Memory, group: number): boolean => group === 0 || (doneIn(m, group - 1) >= 2 && isOpen(m, group - 1));
/** What the finished windows bring: the empty board, twelve pegs, the straw, making riddles. */
export const gifts = (m: Memory): { board: boolean; pegs: number; straw: boolean; riddle: boolean } => { const full = (g: number): boolean => doneIn(m, g) === 3; return { board: doneIn(m, 0) >= 1, pegs: full(1) ? 12 : 6, straw: full(3), riddle: full(5) }; };
export const nextSheet = (m: Memory, from = -1): number => { for (let k = 1; k <= SHEETS.length; k++) { const i = (from + k + SHEETS.length) % SHEETS.length; if (!m.done[i] && isOpen(m, Math.floor(i / 3))) return i; } return -1; };
export const lightOf = (m: Memory, sheet: number): number => (m.lights[Math.floor(sheet / 3)] ?? 0) % LIGHTS.length;

// ───────── Riddles as a short code: where the pegs stand, the nailed ones first ─────────
const SIGNS = '23456789ABCDEFGHJKLMNPQRSTUVWXYZ';
/** `answer` marks the way a friend solved it. */
export function encode(nailed: readonly Spot[], own: readonly Spot[], answer = false): string {
  const bytes = [(nailed.length << 4) | own.length | (answer ? 8 : 0), ...[...nailed, ...own].map(([x, y]) => y * 17 + x)]; let sum = 7;
  for (const b of bytes) sum = (sum * 31 + b) & 255;
  bytes.push(sum);
  let bits = 0, n = 0, out = '';
  bytes.forEach((b, i) => { bits = (bits << 8) | (b ^ ((i * 73 + 41) & 255)); n += 8; while (n >= 5) { n -= 5; out += SIGNS[(bits >> n) & 31]; bits &= (1 << n) - 1; } });
  return n ? out + SIGNS[(bits << (5 - n)) & 31] : out;
}
export function decode(code: string): { nailed: Spot[]; own: Spot[]; answer: boolean } | null {
  let bits = 0, n = 0; const bytes: number[] = [];
  for (const c of code.toUpperCase().replace(/[^0-9A-Z]/g, '')) { const v = SIGNS.indexOf(c); if (v < 0) return null; bits = (bits << 5) | v; n += 5; if (n >= 8) { n -= 8; bytes.push(((bits >> n) & 255) ^ ((bytes.length * 73 + 41) & 255)); bits &= (1 << n) - 1; } }
  if (bytes.length < 4) return null;
  const a = bytes[0] >> 4, b = bytes[0] & 7, all = bytes.slice(1, 1 + a + b); let sum = 7;
  for (const v of bytes.slice(0, 1 + a + b)) sum = (sum * 31 + v) & 255;
  if (all.length !== a + b || bytes[1 + a + b] !== sum || all.some((v) => v >= 221)) return null;
  const spots = all.map((v): Spot => [v % 17, Math.floor(v / 17)]);
  return { nailed: spots.slice(0, a), own: spots.slice(a), answer: !!(bytes[0] & 8) };
}
