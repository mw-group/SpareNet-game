// What is remembered: pages as they were left, books that are sewn, the pages of one's own book.
import type { Ctx } from '../../../engine/api/core';
import type { Piece } from './fold';

export interface Leaf { all: Piece[]; /** The angle one wants somebody to stop at. */ mark?: number }
export interface Memory { pages: Record<number, { at: [number, number][]; told: number; n: number }>; sewn: Record<number, [number, number][][]>; own: Leaf[]; shape: number[] | null; told: string[]; intro: boolean }
const PLAIN: Memory = { pages: {}, sewn: {}, own: [], shape: null, told: [], intro: false };
let now: Memory | null = null;
export function memory(ctx: Ctx): Memory { return (now ??= { ...(JSON.parse(JSON.stringify(PLAIN)) as Memory), ...ctx.save.get<Partial<Memory>>('book', {}) }); }
export function keep(ctx: Ctx): void { ctx.save.set('book', memory(ctx)); }
export const books = (m: Memory): number => { let n = 0; while (n < 4 && m.sewn[n]) n++; return n; };
/** Three pages for each sewn book; after the last book three more whenever all are filled. */
export function ownPages(m: Memory): number { const n = books(m) * 3; if (n < 12) return n; let full = 12; while (full < 60 && m.own.slice(0, full).filter((l) => l?.all.length).length >= full) full += 3; return full; }
export const weekNumber = (): number => Math.floor((Date.now() / 86400000 + 3) / 7);
