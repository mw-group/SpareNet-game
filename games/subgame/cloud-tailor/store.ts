// The Tailor Above the Clouds, what is kept on the device: guests, parcels, pictures.
import type { Ctx } from '../../../engine/api/core';
import type { Caller } from './guests';
import { DYES, GARMENTS, later, PATTERNS, STUFF_NAMES, TRIMS, type Look } from './wardrobe';

export interface Picture { who: string; at: string; look: Look }
export interface Progress {
  /** What every guest wore in their picture. */
  done: Record<string, { look: Look }>;
  now: { guest: string; look: Look } | null;
  helped: boolean;
  freeWho: string; freeAt: string; freeLook: Look | null;
  /** Pictures made just for fun, the latest last. */
  fun: Picture[];
}
export const FUN = 24;

export const progress = (ctx: Ctx): Progress => ({ done: {}, now: null, helped: false, freeWho: 'linnet', freeAt: 'at-hill', freeLook: null, fun: [], ...ctx.save.get<Partial<Progress>>('shop', {}) });
export function save(ctx: Ctx, change: (p: Progress) => void): void {
  const p = progress(ctx);
  change(p);
  ctx.save.set('shop', p);
}

/** All guests as the shop knows them. How many have been sent off, and with how many golden buttons, the platform keeps. */
export const callers = (ctx: Ctx): Caller[] => Array.from({ length: ctx.content.count('guests') }, (_, i) => ctx.content.info<Caller>('guests', i)!);
export const sent = (ctx: Ctx): number => ctx.content.done('guests');

/** Everything that may be used: in the free mode all, with guests what the parcels have brought so far. */
export function openIds(ctx: Ctx, free: boolean): Set<string> {
  const all = new Set<string>([...GARMENTS, ...STUFF_NAMES, ...PATTERNS, ...TRIMS, ...DYES].map((v) => v.id));
  if (free) return all;
  const got = new Set(callers(ctx).slice(0, sent(ctx)).flatMap((g) => g.gift));
  for (const id of later()) if (!got.has(id)) all.delete(id);
  return all;
}

export const startLook = (): Look => ({
  top: { id: 't-smock', stuff: 'linen', pattern: 'plain', a: 'white', b: 'ink', trim: 'none' },
  bottom: { id: 'b-circle', stuff: 'cotton', pattern: 'flower', a: 'teal', b: 'cream', trim: 'none' },
  shoes: { id: 's-strap', stuff: 'cotton', pattern: 'plain', a: 'walnut', b: 'cream', trim: 'none' },
});
