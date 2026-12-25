// The rules without a picture. By day one takes some animals out of a field; at night they eat, go hungry, multiply and spill over,
// always in the same order. check.mjs lets stand-ins keep all fourteen fields; the forecast beside the field runs the same `night`.

export type Kind = 'flower' | 'slime' | 'bug' | 'bee' | 'rabbit' | 'mole' | 'wolf' | 'fox' | 'owl' | 'bear' | 'dragon';
export const KINDS: Kind[] = ['flower', 'slime', 'bug', 'bee', 'rabbit', 'mole', 'wolf', 'fox', 'owl', 'bear', 'dragon'];
/** Strength to take one; how many each eats a night, and of what, in this order; how many fed ones make one more (0 never); boards of the fence for each that went hungry, for each that found no room. */
export interface Rule { cost: number; eats: number; food: Kind[]; per: number; hungry: number; spill: number }
export const RULE: Record<Kind, Rule> = {
  flower: { cost: 1, eats: 0, food: [], per: 2, hungry: 0, spill: 0 }, slime: { cost: 2, eats: 0, food: [], per: 2, hungry: 0, spill: 1 }, bug: { cost: 1, eats: 0, food: [], per: 1, hungry: 0, spill: 1 }, bee: { cost: 3, eats: 0, food: [], per: 4, hungry: 0, spill: 0 },
  rabbit: { cost: 3, eats: 1, food: ['flower'], per: 2, hungry: 1, spill: 1 }, mole: { cost: 3, eats: 1, food: ['bug'], per: 3, hungry: 1, spill: 1 }, wolf: { cost: 6, eats: 1, food: ['slime', 'rabbit'], per: 4, hungry: 2, spill: 0 }, fox: { cost: 5, eats: 1, food: ['rabbit', 'mole'], per: 4, hungry: 2, spill: 0 },
  owl: { cost: 7, eats: 2, food: ['bug', 'mole'], per: 4, hungry: 1, spill: 0 }, bear: { cost: 12, eats: 3, food: ['bee', 'rabbit', 'slime'], per: 0, hungry: 4, spill: 0 }, dragon: { cost: 20, eats: 1, food: ['wolf', 'fox', 'bear'], per: 0, hungry: 6, spill: 0 },
};
/** Who eats first. */
export const ORDER: Kind[] = ['dragon', 'bear', 'owl', 'fox', 'wolf', 'mole', 'rabbit'];
export type Count = Partial<Record<Kind, number>>;
export interface Field { have: Count; room: Count; days: number; want: Count; /** Day of the early seal. */ early: number; season: 0 | 1 | 2 | 3 | 4 }
const F = (have: Count, room: Count, days: number, want: Count, early: number, season: Field['season']): Field => ({ have, room, days, want, early, season });
export const FIELDS: Field[] = [
  F({ slime: 6 }, { slime: 12 }, 6, { slime: 10 }, 4, 0), F({ slime: 10, wolf: 2 }, { slime: 16 }, 7, { slime: 14 }, 5, 0), F({ flower: 16, rabbit: 6 }, { flower: 28, rabbit: 14 }, 7, { rabbit: 16 }, 6, 0), F({ slime: 10, wolf: 3 }, { slime: 18 }, 8, { slime: 14, wolf: 2 }, 5, 0),
  F({ bug: 8, mole: 3 }, { bug: 20, mole: 9 }, 8, { bug: 16, mole: 2 }, 5, 1), F({ flower: 16, rabbit: 6, slime: 10, wolf: 3 }, { flower: 26, rabbit: 14, slime: 16 }, 8, { rabbit: 6, slime: 8 }, 4, 1), F({ flower: 14, bee: 4, rabbit: 7 }, { flower: 30, bee: 10, rabbit: 14 }, 9, { rabbit: 14, flower: 12 }, 8, 1), F({ flower: 14, rabbit: 9, fox: 2 }, { flower: 28, rabbit: 16 }, 9, { rabbit: 8, fox: 1 }, 3, 1),
  F({ bug: 16, mole: 4, owl: 1 }, { bug: 30, mole: 10 }, 9, { bug: 18, mole: 3 }, 4, 2), F({ flower: 16, bee: 6, rabbit: 8, slime: 10, bear: 1 }, { flower: 30, bee: 12, rabbit: 16, slime: 20 }, 10, { rabbit: 6, slime: 9 }, 5, 2), F({ flower: 14, rabbit: 9, bug: 10, mole: 4, fox: 3 }, { flower: 28, rabbit: 16, bug: 22, mole: 10 }, 10, { rabbit: 7, mole: 5, fox: 1 }, 4, 2), F({ slime: 14, wolf: 4, bear: 1 }, { slime: 26 }, 10, { slime: 17, wolf: 3 }, 6, 3),
  F({ flower: 16, rabbit: 10, slime: 10, bug: 10, mole: 4, wolf: 2, fox: 2 }, { flower: 32, rabbit: 20, slime: 20, bug: 24, mole: 11 }, 11, { rabbit: 7, slime: 7, mole: 2, wolf: 1 }, 5, 2), F({ flower: 18, rabbit: 12, slime: 14, wolf: 5, fox: 3, dragon: 1 }, { flower: 34, rabbit: 20, slime: 24 }, 12, { rabbit: 8, slime: 9 }, 5, 4),
];
export const BOARDS = 6;
export interface Night {
  /** Who ate whom: eater, food, how many. */ ate: [Kind, Kind, number][]; hungry: Count; born: Count; /** Flowers more, thanks to the bees. */ bees: number; came: Count; spilt: Count; end: Count; fence: number; /** Boards lost by a kind for going hungry or spilling. */ loss: [Kind, 'hungry' | 'spill', number][]; gone: Kind[];
}
/** One night. `gone` names the kinds of which none was left already this morning. */
export function night(have: Count, room: Count, fence: number, gone: readonly Kind[]): Night {
  const c: Count = { ...have }, n: Night = { ate: [], hungry: {}, born: {}, bees: 0, came: {}, spilt: {}, end: c, fence, loss: [], gone: [] }, fed: Count = {}, kinds = KINDS.filter((k) => k in have);
  for (const k of ORDER) { const r = RULE[k], m = c[k] ?? 0; if (!m) continue; const took: Count = {}; let full = 0; for (let i = 0; i < m; i++) { let left = r.eats; for (const f of r.food) { const t = Math.min(left, c[f] ?? 0); if (t > 0) { c[f] = c[f]! - t; took[f] = (took[f] ?? 0) + t; left -= t; } } if (!left) full++; } fed[k] = full; for (const f of r.food) if (took[f]) n.ate.push([k, f, took[f]!]); if (m > full) { n.hungry[k] = m - full; n.loss.push([k, 'hungry', (m - full) * r.hungry]); } }
  const bees = Math.floor((c.bee ?? 0) / 2); for (const k of kinds) { const r = RULE[k], q = Math.min(c[k]!, r.eats ? (fed[k] ?? 0) : c[k]!); let more = r.per ? Math.floor(q / r.per) : 0; if (k === 'flower' && c.flower! + more > 0) { n.bees = bees; more += bees; } if (more) n.born[k] = more; }
  for (const k of kinds) { c[k] = c[k]! + (n.born[k] ?? 0); if (gone.includes(k) && RULE[k].per) { const m = RULE[k].eats ? 1 : 2; n.came[k] = m; c[k] = c[k]! + m; } const over = c[k]! - (room[k] ?? 1e9); if (over > 0) { n.spilt[k] = over; c[k] = room[k]!; if (RULE[k].spill) n.loss.push([k, 'spill', over * RULE[k].spill]); } if (!c[k]) n.gone.push(k); }
  n.fence = Math.max(0, fence - n.loss.reduce((a, l) => a + l[2], 0)); return n;
}
export type Up = 'force' | 'glass' | 'stick';
export type Kit = Record<Up, number>;
export const PRICE: Record<Up, number[]> = { force: [40, 80, 130, 190], glass: [60, 140], stick: [50, 110, 180] };
export const strength = (k: Kit): number => [9, 10, 12, 13, 15][k.force];
export const cost = (k: Kind, kit: Kit): number => RULE[k].cost - (RULE[k].cost >= 5 ? kit.stick : 0);
export const pay = (n: number, fence: number): number => 30 + 8 * n + fence * 3;
export const solace = (n: number, days: number): number => 8 + 2 * n + days * 2;

/** One field, morning after morning. */
export interface Log { day: number; left: Count; took: Count; night: Night }
export class Watch {
  day = 1; fence = BOARDS; have: Count; took: Count = {}; left: number; gone: Kind[] = []; over: '' | 'won' | 'fence' | 'late' = ''; log: Log[] = []; private today: Count = {};
  readonly n: number; readonly field: Field; readonly kit: Kit;
  constructor(n: number, kit: Kit) { this.n = n; this.field = FIELDS[n]; this.kit = kit; this.have = { ...this.field.have }; this.left = strength(kit); }
  /** Takes one animal, all its blows at once. */
  take(k: Kind): boolean { const c = cost(k, this.kit); if (!this.have[k] || this.left < c) return false; this.left -= c; this.caught(k); return true; }
  /** One blow has been struck; the strength is spent whether or not it was enough. */
  hit(): boolean { if (this.left < 1) return false; this.left--; return true; }
  caught(k: Kind): void { this.have[k] = this.have[k]! - 1; this.took[k] = (this.took[k] ?? 0) + 1; this.today[k] = (this.today[k] ?? 0) + 1; }
  enough(): boolean { return KINDS.every((k) => (this.took[k] ?? 0) >= (this.field.want[k] ?? 0)); }
  /** Everybody who lived here is still here; those who only pass through do not count. */
  all(c: Count = this.have): boolean { return KINDS.every((k) => !(k in this.field.have) || !RULE[k].per || (c[k] ?? 0) > 0); }
  /** What would come, night after night, if nothing more were taken. */
  ahead(nights: number): Night[] { const o: Night[] = []; let h = this.have, f = this.fence, g = this.gone; for (let i = 0; i < nights; i++) { const n = night(h, this.field.room, f, g); o.push(n); h = n.end; f = n.fence; g = n.gone; } return o; }
  sleep(): Night { const n = night(this.have, this.field.room, this.fence, this.gone); this.log.push({ day: this.day, left: { ...this.have }, took: this.today, night: n }); this.today = {}; this.have = { ...n.end }; this.fence = n.fence; this.gone = n.gone; this.left = strength(this.kit); if (this.fence <= 0) this.over = 'fence'; else if (this.enough() && this.all()) this.over = 'won'; else if (this.day >= this.field.days) this.over = 'late'; else this.day++; return n; }
}
