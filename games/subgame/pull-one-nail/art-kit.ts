// Pull One Nail, what all paintings share: colours, the list of pictures, short words for shapes.

import { blob, Brush, curve, type Path, type Pt } from './brush';

export const INK = '#3a2a26', CREAM = '#f8ecd2', TOMATO = '#cf4f38', MUSTARD = '#e3a834', TEAL = '#2f7a78', PLUM = '#84507a', SAGE = '#8ea886';
/** The enamel of the four nails; the number on each says the same without colour. */
export const ENAMEL = [TOMATO, MUSTARD, TEAL, PLUM];

export interface Item { w: number; h: number; /** Pixels per unit. */ k: number; draw: (b: Brush) => void }
export const ART: Record<string, Item> = {};
export const add = (name: string, w: number, h: number, draw: (b: Brush) => void, k = 2): void => { ART[name] = { w: w, h: h, k: k, draw: draw }; };
/** Points from a plain row of numbers; a soft line through them; a closed soft shape. */
export const seg = (...p: number[]): Pt[] => { const o: Pt[] = []; for (let i = 0; i < p.length; i += 2) o.push([p[i], p[i + 1]]); return o; };
export const bow = (...p: number[]): Pt[] => curve(seg(...p));
export const lump = (...p: number[]): Path => blob(...seg(...p));
/** A line with a dark edge. */
export const bar = (b: Brush, pts: Pt[], width: number, color: string, edge = 4): void => { b.line(pts, width + edge, INK); b.line(pts, width, color); };

const DIGIT: Pt[][] = [seg(-3, 6, 1, 9, 1, -9), bow(-6, 5, 0, 9, 6, 5, 2, -2, -6, -9, 6, -9), bow(-5, 8, 4, 8, 3, 1, -1, 1, 5, -2, 3, -9, -6, -7), seg(3, -9, 3, 9, -6, -3, 7, -3)];
export const digit = (b: Brush, n: number, x: number, y: number, k: number, color: string): void => { b.line(DIGIT[n].map(([u, v]): Pt => [x + u * k, y + v * k]), 3.6 * k, color); };
