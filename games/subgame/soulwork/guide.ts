// The lamplighter: whether she is at the lamp, how high she floats, what she says. Words: content/guide.ts, what is settled about her: docs/GUIDE.md.
// No picture (lamplighter.ts), no sound. She is only there now and then, and nothing waits for her.
// Kept in the save: the ids of the talks in `deeds.done`, and in `deeds.people` what stands under the keys below, so that opening the game again changes nothing.

import { MODELS } from './models';
import type { Area, Deeds, Rest } from './types';

type Words = [en: string, ja: string, zh: string];
interface Talk { id: string; after?: string; at?: string; area?: string; by?: string; deaths?: number; lamps?: number; carries?: true; pressed?: true; empty?: true; road?: true; lines: Words[] }
/** content/guide.ts. */
export interface GuideWords { meet: Words[]; lit: Words[]; flask: Words[]; took: Words; takes: Record<'more' | 'better', { first: Words; then: Words[]; last: Words }>; woke: [deaths: number, line: Words][]; lies: Words; ship: Words; basket: Words; talks: Talk[]; idle: Words[] }
/** Where he meets her, and how laden he is. */
export interface Seen { at: string; area: string; load: number }

/** NOW: she is there ('1') or not ('0'), as he sees it. NEXT: the same from the moment he does not look. MISSED: rests without her. LUCK: something happened that brings her sooner. */
const NOW = 'guide', NEXT = 'guide-next', MISSED = 'guide-missed', LUCK = 'guide-luck', BY = 'guide-by', ROAD = 'guide-road', WOKE = 'guide-woke', IDLE = 'guide-idle', HALF = 'half-guide', SHIP = 'guide-ship', BASKET = 'guide-basket';
/** Until there is a figure of her nobody hears of her. */
const MADE = !!MODELS.guide;
/** One rest in three, twice as likely after a lamp was lit or a boss is down; never twice running, and at the latest after so many without her. */
const CHANCE = 1 / 3, MOST = 4;
const count = (d: Deeds, k: string): number => Number(d.people[k] ?? 0);

/** Until he has sat down once she is there for certain. */
export const present = (d: Deeds): boolean => MADE && (d.people[NOW] ?? '1') === '1';
export const leaving = (d: Deeds): boolean => present(d) && d.people[NEXT] === '0';
/** Whether it is settled that this changes as soon as nobody sees it. */
export const turns = (d: Deeds): boolean => (d.people[NEXT] ?? d.people[NOW] ?? '1') !== (d.people[NOW] ?? '1');
export function turned(d: Deeds): void { if (d.people[NEXT] !== undefined) d.people[NOW] = d.people[NEXT]; }
/** He has sat down, or woken after a death: settled once each time. */
export function roll(d: Deeds, chance: () => number = Math.random): void {
  if (!MADE) return; delete d.people[SHIP]; const was = d.people[NEXT] ?? d.people[NOW] ?? '1', missed = count(d, MISSED), here = was !== '1' && (missed >= MOST || chance() < CHANCE * (d.people[LUCK] ? 2 : 1));
  d.people[NOW] ??= '1'; d.people[NEXT] = here ? '1' : '0'; if (was === '1') d.people[MISSED] = '1'; else if (here) { d.people[MISSED] = '0'; delete d.people[LUCK]; } else d.people[MISSED] = String(missed + 1);
}
/** He has been up on the High Pan. */
const high = (d: Deeds): boolean => d.done.includes('high-gatherer') || d.lit.some((l) => l.startsWith('high-'));
export function lucky(d: Deeds): void { d.people[LUCK] = '1'; }
export function fell(d: Deeds, by: string): void { d.people[BY] = by; }
/** He has laid down so much at once. */
export function laid(d: Deeds, weight: number, price: number): void { if (weight > price) d.people[ROAD] = '1'; }

/** Metres her toes hang above the ground: what burns in the lamps is hers, and with every one that is lit they come down a little. */
export const floats = (d: Deeds): number => 0.1 * Math.max(0, 1 - Math.max(0, d.lit.length - 1) / 9);
/** Whether she can stand at this lamp: where it burns, and at the very first one before that. */
export const waits = (a: Area, r: Rest, d: Deeds): boolean => MADE && (d.lit.includes(r.id) || (!!a.start && r === a.rests[0]));
/** Metres. */
const CLEAR = 0.3;
/** Where she stands and looks: beside the lamp, off the way he comes, if the map does not say it. */
export function stand(r: Rest): [x: number, y: number, z: number, yaw: number] {
  // A little farther from the post than the map says, so that the hem of her dress is clear of the stone at its foot.
  if (r.guide) { const [x, y, z, yaw] = r.guide, dx = x - r.at[0], dz = z - r.at[2], l = Math.hypot(dx, dz) || 1; return [x + dx / l * CLEAR, y, z + dz / l * CLEAR, yaw]; }
  const yaw = r.yaw ?? 0, a = (yaw + 90) / 57.29578; return [r.at[0] + Math.sin(a) * 1.5, r.at[1], r.at[2] + Math.cos(a) * 1.5, yaw];
}

export class Guide {
  private all: GuideWords; /** The talk whose lines are being said. */ private now = '';
  constructor(all: GuideWords) { this.all = all; }
  /** He comes near the first lamp for the first time. */
  meet(d: Deeds): Words[] { if (d.done.includes('guide-met')) return []; d.done.push('guide-met'); return d.lit.length ? this.all.meet.slice(0, 1) : this.all.meet; }
  lit(d: Deeds): Words[] { return d.lit.length === 1 && present(d) ? this.all.lit : []; }
  /** The next talk. When all is said, a short line. */
  speak(d: Deeds, q: Seen): Words[] {
    const has = (m: string): boolean => d.done.includes(m), holds = (o: Talk): boolean => (!o.at || o.at === q.at) && (!o.area || o.area === q.area) && (!o.carries || d.weight > 0) && (!o.pressed || q.load >= 3) && (!o.empty || d.weight === 0);
    // What was left unsaid the last time comes first, if it still holds here.
    const [id, from] = (d.people[HALF] ?? '').split(':'), half = id ? this.all.talks.find((o) => o.id === id) : undefined; delete d.people[HALF]; if (half && holds(half) && Number(from) < half.lines.length) { this.now = half.id; return half.lines.slice(Number(from)); }
    const may = (o: Talk): boolean => !has(o.id) && (!o.after || has(o.after)) && (!o.by || o.by === d.people[BY]) && (!o.deaths || d.deaths >= o.deaths) && (!o.lamps || d.lit.length >= o.lamps) && (!o.road || !!d.people[ROAD]) && holds(o);
    // How to get past what struck him down comes before all the rest.
    const t = this.all.talks.find((o) => !!o.by && may(o)) ?? this.all.talks.find(may);
    this.now = t?.id ?? ''; if (t) { d.done.push(t.id); if (t.by) delete d.people[BY]; if (t.road) delete d.people[ROAD]; return t.lines; }
    const n = count(d, IDLE); d.people[IDLE] = String(n + 1); return this.all.idle.slice(n % this.all.idle.length, (n % this.all.idle.length) + 1);
  }
  /** Whether she has something to say about what struck him down last. */
  tells(d: Deeds): boolean { const by = d.people[BY]; return !!by && this.all.talks.some((o) => o.by === by && !d.done.includes(o.id)); }
  /** Said once, when he wakes and what he carried lies where he fell. */
  get lies(): Words { return this.all.lies; }
  /** After the Low Pan, until he has been up on the High Pan: that a basket hangs in the Dropfields, unless she has told him already. */
  private hangs(d: Deeds): boolean { return !d.people[BASKET] && !d.done.includes('guide-allbearer'); }
  /** What she says in passing. The basket once; then, each time he meets her, that somebody waits at the foundry with words the end needs, until he has heard them. */
  ships(d: Deeds): boolean {
    if (d.people[SHIP] || !d.done.includes('low-bearer')) return false;
    return high(d) ? !d.done.includes('ahead-foundry-ship') : this.hangs(d);
  }
  ship(d: Deeds): Words[] {
    const up = high(d); d.people[up ? SHIP : BASKET] = '1'; return [up ? this.all.ship : this.all.basket];
  }
  /** Something broke in, or he went, while the last `left` lines had not been read to their end. */
  broke(d: Deeds, left: number): void { const t = this.all.talks.find((o) => o.id === this.now); this.now = ''; if (t && left > 0) d.people[HALF] = `${t.id}:${Math.max(0, t.lines.length - left)}`; }
  /** She hands him the flask. */
  hands(): Words[] { return this.all.flask; }
  /** He has just given her this; `full`: no more goes in. */
  takes(d: Deeds, of: 'more' | 'better', full: boolean): Words[] {
    const q = this.all.takes[of], key = 'guide-took-' + of, n = count(d, key), fresh = !count(d, 'guide-took-more') && !count(d, 'guide-took-better'); d.people[key] = String(n + 1);
    return [...(fresh ? [this.all.took] : []), full ? q.last : n ? q.then[(n - 1) % q.then.length]! : q.first];
  }
  /** He comes floating back to her lamp. */
  woke(d: Deeds): Words[] {
    if (!present(d) || !d.lit.length) return []; const l = [...this.all.woke].reverse().find(([n]) => d.deaths >= n); if (!l || l[0] <= count(d, WOKE)) return []; d.people[WOKE] = String(l[0]); return [l[1]];
  }
}
