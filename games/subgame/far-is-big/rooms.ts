// The twenty rooms, and what can be had for the rice they give. The numbers are proved by check.mjs.
import type { Kind, Room, Tool, Wave } from './rules';

const KINDS: Record<string, Kind> = { r: 'rice', b: 'bean', d: 'dash', s: 'spud', g: 'glass', o: 'oil', t: 'twin', p: 'gourd' };
/** "r6(0,1.5)": six grains of rice, the first at once, then one every one and a half seconds. */
const room = (walls: string, what: string, line: number, pay: number): Room => ({ walls: walls, line: line, pay: pay, waves: what.split(' ').map((w): Wave => { const m = /^(\w)(\d+)\(([\d.]+),([\d.]+)\)$/.exec(w)!; return [KINDS[m[1]], +m[2], +m[3], +m[4]]; }) });

export const ROOMS: Room[] = [
  room('none', 'r6(0,1.5)', 7, 3), room('none', 'r4(0,2) b7(3,2)', 12, 3), room('none', 's4(0,4) r9(3,1.8)', 14, 4), room('post', 'b10(0,2) r8(4,2)', 17, 4), room('none', 'g8(0,2.6) r6(6,3)', 19, 4),
  room('two', 'g6(0,3.4) b11(3,2.2)', 20, 4), room('none', 'd9(0,2.6)', 11, 5), room('none', 't5(0,3.6) o4(4,4)', 17, 5), room('gap', 's6(0,4) b7(2,3) o5(4,4)', 21, 5), room('four', 'd6(0,4) g5(3,4.5) o4(5,5)', 24, 6),
  room('none', 'p1(0,1) r8(4,3) o4(6,5)', 16, 6), room('post', 's6(0,4.5) t4(4,6) o4(6,6)', 22, 6), room('bars', 'd6(0,4) b4(3,5) g3(4,7) o4(6,6)', 26, 6), room('two', 'g8(0,3.6) o6(2,5) s3(5,8)', 26, 7), room('none', 'p2(0,20) b8(5,4) o5(7,6)', 20, 7),
  room('four', 'd10(0,2.8) o4(4,6)', 19, 7), room('none', 't7(0,4.4) g4(6,8) o4(9,8)', 25, 7), room('gap', 'p1(0,1) d5(4,7) g5(6,7) o4(9,9)', 24, 7), room('bars', 't4(0,8) s4(3,8) d5(6,7) g3(8,9) o3(10,9)', 33, 7), room('two', 'p3(0,18) s4(3,9) g4(8,9) o4(10,9) d5(12,8)', 29, 7),
];
/** Which tool opens after how many rooms, and what it costs. */
export const TOOLS: { id: Tool; after: number; price: number }[] = [{ id: 'big', after: 4, price: 10 }, { id: 'shoes', after: 7, price: 14 }, { id: 'bounce', after: 10, price: 16 }, { id: 'fast', after: 13, price: 20 }];
/** Tails for the bullet, only to look at: one more each room from the fifteenth on. */
export const TAILS = ['wheat', 'paper', 'bubble', 'wool', 'rail', 'bone'] as const;
export const TAIL_AFTER = 15, TAIL_PRICE = 6;
/** Hearts given on top when a room was lost several times in a row. */
export const extra = (lost: number): number => Math.max(0, Math.min(3, lost - 1));
