// Small Weather: what is saved. The life of the cloud at hand, and the book that stays.
import type { Ctx } from '../../../engine/api/core';
import type { FormId, Life } from './rules';

export interface Book { forms: Partial<Record<FormId, number>>; known: string[]; keeps: string[]; last: { form: FormId; name: number } | null; helped: string[] }
export const loadLife = (ctx: Ctx): Life | null => ctx.save.get<Life | null>('life', null);
export function saveLife(ctx: Ctx, l: Life | null): void { ctx.save.set('life', l); }
export const loadBook = (ctx: Ctx): Book => ({ forms: {}, known: [], keeps: [], last: null, helped: [], ...ctx.save.get<Partial<Book>>('book', {}) });
export function saveBook(ctx: Ctx, b: Book): void { ctx.save.set('book', b); }
