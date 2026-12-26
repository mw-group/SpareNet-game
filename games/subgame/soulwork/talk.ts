// Who says what: chooses the next talk from content/people.ts by what the hero has done and what lies in the bag. No picture, no sound; play.ts shows the lines.
// That a talk was had is kept as its id in `deeds.done`, so nothing else needs saving.

import type { Deeds } from './types';

type Words = [en: string, ja: string, zh: string];
interface Talk { id: string; after?: string[]; /** Not once one of these marks is set. */ unless?: string[]; /** This mark must have been there when the hero last rested. */ slept?: string; /** Once the mark is set only so many of the lines are still true. */ cut?: [mark: string, lines: number]; holds?: string; takes?: boolean; /** Handed to the hero after it. */ gives?: string; /** How many of it, one if left out. */ many?: number; teaches?: string[]; lines: Words[]; again?: Words[] | 'all' }
interface Person { /** Not here before this mark, or all of these. */ from?: string | string[]; until?: string | string[]; /** But not before this has been heard, however late. */ stays?: string; /** Not here from the first of these marks to the second. */ away?: [string, string]; talks: Talk[] }
/** content/people.ts. */
export interface People { people: Record<string, Person>; cries: Record<string, { before: string | string[]; text: Words }>; /** Behind the windows of the street, and which stay dark until a mark is set (street.ts). */ ends: Record<string, Words>; voices?: Record<string, Words[]>; later?: Record<string, string> }

export class Folk {
  readonly all: People; /** How many of the lines for afterwards were said since the hero last rested. */ private said = new Map<string, number>(); /** The marks there were when he last rested. */ private then = new Set<string>(); /** The talk whose lines are being said. */ private now = '';
  constructor(all: People) { this.all = all; }
  /** Not here any more. */
  gone(who: string, d: Deeds): boolean {
    const p = this.all.people[who], has = (m: string): boolean => d.done.includes(m); return !!p && (![p.from ?? []].flat().every(has) || this.parted(who, d) || (!!p.away && has(p.away[0]) && !has(p.away[1])));
  }
  /** Gone for good. */
  parted(who: string, d: Deeds): boolean { const p = this.all.people[who]; return !!p && (!p.stays || d.done.includes(p.stays)) && [p.until ?? []].flat().some((m) => d.done.includes(m)); }
  private next(who: string, d: Deeds): Talk | undefined {
    return this.all.people[who]?.talks.find((t) => !d.done.includes(t.id) && (t.after ?? []).every((m) => d.done.includes(m)) && !(t.unless ?? []).some((m) => d.done.includes(m)) && (!t.slept || this.then.has(t.slept)) && (!t.holds || (d.bag[t.holds] ?? 0) > 0));
  }
  /** The talk that was had last: marks stand in the order they came. */
  private last(who: string, d: Deeds): Talk | undefined {
    const talks = this.all.people[who]?.talks ?? []; for (let i = d.done.length - 1; i >= 0; i--) { const t = talks.find((q) => q.id === d.done[i]); if (t) return t; } return undefined;
  }
  private left(who: string, d: Deeds): Words[] {
    const t = this.last(who, d); if (!t?.again) return []; if (t.again === 'all') return t.lines;
    const n = this.said.get(t.id) ?? 0; return t.again.slice(n, n + 1);
  }
  /** What was left unsaid when something broke in: the talk, and from which of its lines. */
  private half(who: string, d: Deeds): [Talk, number] | null {
    const [id, from] = (d.people['half-' + who] ?? '').split(':'), t = id ? this.all.people[who]?.talks.find((q) => q.id === id) : undefined; return t && Number(from) < t.lines.length ? [t, Number(from)] : null;
  }
  /** Something broke in while the last `left` lines had not been read to their end: they are said first the next time. */
  broke(who: string, d: Deeds, left: number): void { const t = this.all.people[who]?.talks.find((q) => q.id === this.now); this.now = ''; if (t && left > 0) d.people['half-' + who] = `${t.id}:${Math.max(0, this.whole(t, d) - left)}`; }
  private whole(t: Talk, d: Deeds): number { return t.cut && d.done.includes(t.cut[0]) ? t.cut[1] : t.lines.length; }
  /** Whether there is anything left to be said. */
  silent(who: string, d: Deeds): boolean { return !this.half(who, d) && !this.next(who, d) && !this.left(who, d).length; }
  /** The lines of this talk. It counts as had, and what is asked for changes hands. */
  speak(who: string, d: Deeds): Words[] {
    const rest = this.half(who, d); if (rest) { delete d.people['half-' + who]; this.now = rest[0].id; return rest[0].lines.slice(rest[1], Math.max(rest[1] + 1, this.whole(rest[0], d))); }
    const t = this.next(who, d); this.now = t?.id ?? '';
    if (t) { const lines = t.lines.slice(0, this.whole(t, d)); d.done.push(t.id); if (t.holds && t.takes) d.bag[t.holds]--; if (t.gives) d.bag[t.gives] = (d.bag[t.gives] ?? 0) + (t.many ?? 1); return lines; }
    const lines = this.left(who, d), was = this.last(who, d); if (was && was.again !== 'all') this.said.set(was.id, (this.said.get(was.id) ?? 0) + 1); return lines;
  }
  /** He has rested, woken, or begun to play. */
  rested(d: Deeds): void { this.said.clear(); this.then = new Set(d.done); }
  /** What a foe says before this blow, once somebody has taught the hero to hear it. */
  cry(sort: string, move: string, d: Deeds): Words | null {
    const c = this.all.cries[sort]; if (!c || ![c.before].flat().includes(move)) return null;
    return Object.values(this.all.people).some((p) => p.talks.some((t) => t.teaches?.includes(sort) && d.done.includes(t.id))) ? c.text : null;
  }
}
