// Windows: a hand that sells through one (docs/STREET.md, part three), and people who are heard behind others. What is offered stands in
// content/gear.ts, the words in content/people.ts, where the windows are in the areas. No picture: that is hud.offer and hud.voice.
// In the save: how much has gone over a sill in `deeds.people` under the shop's id; in `deeds.done` `<shop>-1` to `-3` for every step the
// house has sunk, and `sold-<shop>-<thing>`. The map shows the house, and what is left over in the street, by these marks (borders.ts).

import type { Area, Deeds, Spot } from './types';

export interface Good { item: string; price: number; count?: number }
/** `step`: so much weight sinks the house by one stair; three of them, and by the next rest it has risen for good. */
export type Shops = Record<string, { step: number; goods: Good[] }>;
type Words = [en: string, ja: string, zh: string];

/** Steps until they have enough. */
export const ENOUGH = 3;
/** Metres from the sill, and how much farther before the hand is drawn back. */
const NEAR = 1.7, BACK = 0.5;
const sold = (shop: string, item: string): string => `sold-${shop}-${item}`;

/** The window he stands before. `was`: the one of the frame before. */
export function sill(areas: Area[], h: Spot & { face: number }, was = ''): string {
  let best = '', gap = Infinity;
  for (const a of areas) for (const q of a.shops ?? []) {
    const dx = q.at[0] - h.x, dz = q.at[2] - h.z, d = Math.hypot(dx, dz); if (d > NEAR + (q.id === was ? BACK : 0) || Math.abs(q.at[1] - h.y - 1) > 1.6 || d > gap) continue;
    if (d > 0.4 && (dx * Math.sin(h.face / 57.29578) + dz * Math.cos(h.face / 57.29578)) / d < 0.2) continue; best = q.id; gap = d;
  }
  return best;
}
/** What the hand holds out: always one thing. Every time he comes to the window it is the next one of those that are still there. */
export function held(shops: Shops, id: string, d: Deeds, turn: number): Good | null { const left = shops[id]?.goods.filter((g) => !d.done.includes(sold(id, g.item))) ?? []; return left[turn % left.length] ?? null; }
/** He pays. False if he does not carry so much. */
export function pay(shops: Shops, id: string, g: Good, d: Deeds): boolean {
  if (d.weight < g.price) return false; const s = shops[id]!, all = Number(d.people[id] ?? 0) + g.price;
  d.weight -= g.price; d.bag[g.item] = (d.bag[g.item] ?? 0) + (g.count ?? 1); d.people[id] = String(all); d.done.push(sold(id, g.item));
  for (let i = 1; i <= ENOUGH; i++) if (all >= s.step * i && !d.done.includes(`${id}-${i}`)) d.done.push(`${id}-${i}`); return true;
}

/** From how far a voice is heard, and from where they fall silent. */
const FAR = 12, HUSH = 5;
/** Behind lit windows people talk, one window at a time. Whoever comes close hears nothing any more. */
export class Voices {
  private at = ''; private line = 0; private t = 0; private wait = 0; private told = new Map<string, number>();
  private words: Record<string, Words[]>; private later: Record<string, string>;
  constructor(words: Record<string, Words[]> = {}, later: Record<string, string> = {}) { this.words = words; this.later = later; }
  /** What is heard now and from where. */
  update(dt: number, areas: Area[], h: Spot, d: Deeds): { id: string; words: Words; at: [number, number, number] } | null {
    this.wait -= dt; const all = areas.flatMap((a) => a.windows ?? []).filter((q) => this.words[q.id] && (!this.later[q.id] || d.done.includes(this.later[q.id]))), far = (q: { at: [number, number, number] }): number => Math.hypot(q.at[0] - h.x, (q.at[1] - h.y - 1.5) * 1.5, q.at[2] - h.z);
    let now = all.find((q) => q.id === this.at); if (now && (far(now) < HUSH || far(now) > FAR + 2)) { this.leave(); now = undefined; }
    if (!now) { if (this.wait > 0) return null; now = all.filter((q) => far(q) >= HUSH && far(q) <= FAR).sort((a, b) => (this.told.get(a.id) ?? 0) - (this.told.get(b.id) ?? 0) || far(a) - far(b))[0]; if (!now) return null; this.at = now.id; this.line = 0; this.t = 0; }
    const l = this.words[now.id]; this.t += dt; if (this.t > 3.6) { this.t = 0; if (++this.line >= l.length) { this.told.set(now.id, (this.told.get(now.id) ?? 0) + 1); this.leave(); this.wait = 9; return null; } }
    // Between two lines there is a breath.
    return this.t < 3.1 ? { id: now.id, words: l[this.line], at: now.at } : null;
  }
  private leave(): void { this.at = ''; this.wait = 2.5; }
}
