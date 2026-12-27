// The hero and what he holds, when a wall has pushed the eye close behind him: he grows faint in two steps instead of standing in the way or
// being gone. Their files have every part twice more, see-through (art/faint.mjs); a file without them is left as it is.

import type { Thing } from '../../../engine/api/stage3d';
import { MODELS } from './models';

/** The parts of the files that have faint ones. */
const PARTS: Record<string, string[]> = {
  hero: ['part-head', 'part-body', 'part-hands', 'part-legs', 'sword'],
  ...Object.fromEntries(Object.keys(MODELS).filter((n) => n.startsWith('wear-')).map((n) => [n, [n.slice(5)]])),
  'held-lid': ['shield'], 'held-maul': ['sw-maul'], 'held-ladle': ['ladle', 'lead'], 'held-casting-spike': ['spike'], 'held-hand-scale': ['still', 'swung'], 'held-smoothing-iron': ['iron', 'sole'], 'held-prop-post': ['prop'],
  'held-lead-cutter': ['great'], 'held-kindling-axe': ['axe'], 'held-push-board': ['board'], 'held-rope-spool': ['spool', 'end'], 'held-rust-knife': ['knife'], 'held-quilt': ['quilt'], 'held-half-mold': ['mold', 'print'], 'held-paving-shield': ['slab'],
  'held-pole': ['sw-pole'], 'held-rule': ['great'], 'held-minute-hand': ['great'], 'held-hook': ['axe'], 'held-shears': ['knife'], 'held-dial': ['sw-dial'], 'held-plumb': ['held', 'line', 'bob'], 'held-pendulum': ['sw-pendulum'], 'held-coat-stand': ['sw-coatstand'], 'held-umbrella': ['closed', 'open'],
  'held-casement': ['frame', 'glass', 'shards'], 'held-pillow': ['sw-pillow'], 'held-flask': ['full', 'dry', 'full-cord', 'dry-cord'],
};
/** Metres between the eye and his head at which each step begins, how far it must go back before the step ends, and nearer than what the eye is inside him. */
const STEPS = [1.2, 0.8], BACK = 0.1, INSIDE = 0.25;

/** What is on his head, his own or worn. */
const HEAD = /-head$/;

/** Which step it is at `room` metres after it was `now`. 0: he is all there; 3: the eye is in his head, which is not drawn then, the rest of him as in 2. */
export function stepAt(room: number, now: number): number {
  if (room < INSIDE) return 3;
  let to = 0; STEPS.forEach((far, i) => { if (room < far + (now > i ? BACK : 0)) to = i + 1; }); return to;
}

/** One placed copy of such a file. */
export class Faint {
  private parts = new Map<string, boolean>(); private step = 0;
  constructor(readonly it: Thing, model: string) { for (const p of PARTS[model] ?? []) { try { it.show(p + '~1', false); it.show(p + '~2', false); this.parts.set(p, true); } catch { return; } } }
  show(part: string, on: boolean): void { if (!this.parts.has(part)) { this.it.show(part, on); return; } this.parts.set(part, on); this.draw(part, on); }
  at(step: number): void { if (step === this.step) return; this.step = step; for (const [p, on] of this.parts) this.draw(p, on); }
  private draw(part: string, on: boolean): void { const as = this.step < 3 ? this.step : HEAD.test(part) ? 3 : 2; this.it.show(part, on && !as); for (const s of [1, 2]) this.it.show(`${part}~${s}`, on && as === s); }
}
/** For a copy that never grows faint: what lies about. */
export const solid = (it: Thing, model: string): Thing => { new Faint(it, model); return it; };
