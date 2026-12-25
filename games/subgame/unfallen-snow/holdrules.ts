// The Unfallen Snow, the last trial without drawing: ten years of snow come down on one cord held by four.
// It cannot be beaten, only held until everybody has come. No chance in it: every weight is shown before it falls.
//
// A round: cords arrive, one from everybody whose promise was kept on the way, and the player ties each to one of the
// four. Then the snow presses on all four places. Where it is heavier than what holds there, it sinks by the difference.
// Each of the four can once say the words he has learned to say.

import type { Line } from './words';

export interface Helper {
  id: string;
  /** Story flags that bring this one; '' comes always. */
  when: string;
  /** The first of these pictures that exists. */
  pic: string[];
  name: Line;
  say: Line;
}
export interface Trials { helpers: Helper[]; weight: number[][] }
/** Filled by store.ts from content/hold.ts before anybody walks. */
export const TRIAL: Trials = { helpers: [], weight: [] };

export const TOP = 12;
export type SayId = 'whole' | 'stand' | 'back' | 'arrive';
/** Whose word it is: the places are Iori, Doran, Piri, Pell. */
export const SAYS: SayId[] = ['whole', 'stand', 'back', 'arrive'];

export class Hold {
  round = 0;
  height = TOP;
  strong: number[];
  /** Who is tied to which place. */
  tied: string[][] = [[], [], [], []];
  said: boolean[] = [false, false, false, false];
  now: SayId | '' = '';
  /** Piri's word: every place holds two more in the round after it. */
  private more = 0;
  /** Who comes in which round. */
  private list: Helper[][] = TRIAL.weight.map(() => []);

  /** How many came because of a promise kept: for them the snow is a little heavier in the end, though never by as much as they hold. */
  private extra = 0;

  /** `tries`: how often it has come down already; each time everybody holds a little better. */
  constructor(came: (when: string) => boolean, tries = 0) {
    this.strong = [4, 4, 4, 4].map((n) => n + tries);
    const all = TRIAL.helpers.filter((h) => came(h.when)), last = all.pop();
    this.extra = all.filter((h) => h.when).length;
    // Spread evenly, in the order of the story; Winter comes when everybody is there.
    all.forEach((h, i) => this.list[Math.floor((i * (TRIAL.weight.length - 1)) / all.length)].push(h));
    if (last) this.list[TRIAL.weight.length - 1].push(last);
  }
  get weight(): number[] { const more = Math.round((this.extra * this.round * 0.15) / (TRIAL.weight.length - 1)); return TRIAL.weight[this.round].map((n) => n + more); }
  coming(): Helper[] { return this.list[this.round]; }
  /** Those who come always are strong; everybody else helps as much as he can. */
  worth(h: Helper): number { return h.when ? 1 : 2; }
  holding(i: number): number { return this.strong[i] + this.more; }
  tie(h: Helper, i: number): void { this.tied[i].push(h.id); this.strong[i] += this.worth(h); }
  say(i: number): void { if (!this.said[i] && !this.now) { this.said[i] = true; this.now = SAYS[i]; } }
  /** By how much the snow would sink now, at each place. */
  over(): number[] {
    const w = this.weight, o = w.map((n, i) => Math.max(0, n - this.holding(i)));
    if (this.now === 'whole') return [0, 0, 0, 0];
    if (this.now === 'stand') {
      // Whoever has strength left lends it to the others.
      let spare = w.reduce((s, n, i) => s + Math.max(0, this.holding(i) - n), 0) + 3;
      return o.map((n) => { const t = Math.min(n, spare); spare -= t; return n - t; });
    }
    return o;
  }
  /** The snow presses. True when it was held to the end; false when it has come down; null while it goes on. */
  press(): boolean | null {
    const n = this.over().reduce((a, b) => a + b, 0);
    this.height = Math.min(TOP, this.height - n + (n ? 0 : 1));
    this.more = this.now === 'back' ? 2 : 0;
    if (this.height > 0 && this.now === 'arrive') this.height = Math.min(TOP, this.height + 4);
    this.now = '';
    if (this.height <= 0) { this.height = 0; return false; }
    if (this.round === TRIAL.weight.length - 1) return true;
    this.round++;
    return null;
  }
}
