// Seven Keys Till Dawn, everything a hand can be laid on: where it is, how it should be, what can be wrong with it.

/**
 * switch: goes to and fro between two states at every touch (doors, lamps, wardrobes).
 * mend:   can only be touched while it is wrong; one touch puts it right (beds, pictures, chairs).
 * ask:    is only there while something happens; the house rules know the right answer (knocking, shoes, guests).
 * plain:  always there and never wrong (the bell, the lift, the bedside tables).
 */
export type Sort = 'switch' | 'mend' | 'ask' | 'plain';
export interface Place { x: number; y: number; z: number; ry: number; room: string }
export interface Spot extends Place {
  id: string; kind: string; sort: Sort;
  /** How it should be; '' for what should not be there at all. */
  right: string;
  /** The ways in which it can be wrong. */
  wrong: string[];
  /** Where it stands when it is wrong in that way. */
  off: Record<string, Place>;
  /** The ground it takes. */
  size?: [number, number];
}
/** Empty until the house has come from the platform: content/house.ts. */
export const SPOTS: Spot[] = [];
/** Where something lost can lie: seen by whoever looks, but nowhere it belongs. */
export const LAIR: Place[] = [];
const byId = new Map<string, Spot>();
export const spotOf = (id: string): Spot => byId.get(id)!;
export function furnish(spots: Spot[], lairs: Place[]): void { SPOTS.push(...spots); LAIR.push(...lairs); for (const s of spots) byId.set(s.id, s); }
