// The thinking of all foes around one hero. They notice, close in, take their places around him and strike in turns:
// at most one of a few and two of many are at it, and two blows never bite in the same moment, so that every one of
// them can be answered. A boss waits for nobody.

import type { Body, Field, HeroBody, Order } from '../types';
import type { Choice, Kin, Move, Sort } from './types';
import { rope } from '../fight/index';

const DEG = 180 / Math.PI;
/** Seconds that must lie between two blows of different foes. */
export const APART = 0.75;
/** When the last edge of a blow bites. */
const lastHit = (m: Move): number => Math.max(m.hit, ...(m.more ?? []).map((e) => e.hit));
/** With this many awake, two may be at it at once. */
export const MANY = 3;

/** Metres within which another foe keeps the hero busy. */
const BUSY = 7;

/** Metres from a boss's own place: towards the pit, to the sides (the way in); nearer to it than `near` he is fought all the same. */
const EDGE = { ahead: 4, side: 20, near: 3.5 };

interface Mind {
  awake: boolean; home: { x: number; z: number; face: number };
  wait: number; phase: number;
  /** Which way it goes round the hero, and when it thinks about that again. */
  round: number; roundFor: number;
  cool: Map<string, number>;
  last: string; again: number;
  /** The move whose follow-up is decided already. */
  linked: string;
  /** When its blow bites, on the pack's clock. */
  bites: number;
  /** And the last of its edges, for a blow with several. */
  lastBite: number;
  /** How many lumps of lead have fallen out of it. */
  shed: number;
  /** Seconds since its comrades woke it; it needs a moment. */
  startle: number;
  /** Blows it took since its move began, told by its life. */
  hp: number; struck: number;
  /** Which point of its round it walks to. */
  leg: number;
  /** Seconds it has backed away since its last blow: it does not run for ever. */
  ran: number;
  /** Seconds since the hero left its room. */
  away: number;
  /** Something fell there: it goes to look. `t`: seconds since it heard it, `there`: seconds it has stood and looked. */
  lure: { x: number; z: number; t: number; there: number; star?: boolean } | null;
  /** The beam star called it away: back to its place it looks for the way too, whatever the area. */
  led?: boolean;
  /** A blind one: where it heard him last, and seconds since. */
  heard: { x: number; z: number; ago: number } | null;
  /** Legs broken, and whether it stood open a step ago; pieces lost that it has not yet looked after. */
  broken: number; wasOpen: boolean; mend: boolean;
  /** Struck from behind: it is about to fall on its face; when it did so last. */
  tips: boolean; tipped: number;
  /** Until then it puts itself together into its new shape and does nothing else. */
  forms: number;
  /** On the ceiling, how high above the ground it hangs now; it has said good morning. */
  up: number; roofed: { x: number; z: number }; greeted: boolean;
  /** Ropes of others that were cut, as far as it has seen; how many it still has to look after; the one round him was drawing him in a step ago; it has turned away for good. */
  cords: number; grasps: number; mourns: number; pulls: boolean; ends: boolean;
  /** Carries his weight. */
  laden: boolean;
  /** A laden one struck into its open door and broke through the floor. */
  through: boolean;
  /** Something thrown cut it down from where it hung. */
  cut: boolean;
  /** A number changed and it must look; how often it has. Its call is out. */
  looks?: boolean; looked: number; said?: boolean;
  /** Seconds it has run against something, and where it was a step ago. */
  stuck: number; was: { x: number; z: number };
  /** One of two: the number of the other, 0 for none; what it is to begin with it; out of the beat; where the other fell, and its own life then. */
  mate: number; cue: string; jam: boolean; lost: { x: number; z: number; hp: number } | null;
  /** It lies apart and will come together in another shape; when it picked something up last. */
  apart: boolean; tidied: number;
  /** Lying there as a stone it was struck so often, and what it had left then. */
  poked: { n: number; hp: number };
  /** Seconds since it fell; blows since the page was dry. */
  lain: number; wrote: number;
  /** Its way round what stands between: how long it has walked against something; where it was a step ago and how fast it meant to go; the corners still to come and where they lead; until when it stands, when it looks again, when it turned round last; seconds without any way to him, and until when it does not care for the sight of him. */
  path?: { held: number; x: number; z: number; v: number; way: { x: number; z: number }[]; to: { x: number; z: number }; not: number; looked: number; flip: number; none: number; bored: number };
  /** The one who is he himself: how heavy it goes, since when he goes otherwise; what he has done how often, and from when on it does so too; the blow it saw him begin; how often it has lifted its hands; it has gone back; how often running it has been struck out of what it did, when last, and whether it is just now; whether it goes back before the blow he is swinging (1) or not (2). */
  self: { load: number; other: number; used: Record<Kin, number>; from: Record<Kin, number>; saw: string; asked: number; over: boolean; sore: number; soreAt: number; hurt: boolean; shy: number; row: number; rowAt: number; /** Seconds it still holds the blow back; the pace of that blow; it will break off if he rolls too soon; it has, and comes after him; what it makes of the flask in his hand. */ holds: number; pace: number; turns: boolean; after: boolean; flask: '' | 'lets' | 'leaps'; /** What it has just played on him, till its next blow: it held the blow back, or broke off and came after him. For the check that learns by it. */ trick: '' | 'holds' | 'turned' | 'leapt' } | null;
  /** Where it saw him last, before the rust; what is left of its bag. */
  seen: { x: number; z: number } | null; bag: number;
  /** So much heavier than it came, what it held a step ago, heaps it has fetched, floors that are gone; the one blow it turned aside; this move has let go of its lump. */
  /** 0 he has not been weighed yet, 1 he had something, 2 he had nothing and may pass; the heap it has weighed. */
  weighed: number; heap?: string;
  grade: number; held: number; fetched: number; sunk: number; spared: boolean; let: boolean;
}
/** How far a falling piece of lead is heard, and how long one stands over it. */
const DROP = 8, LOOK = 3;
/** The same for the weight he lays down while he wears the beam star. Longer than most of them see, or it would only call those who have found him anyway. */
const STAR = 14, STARES = 5;
/** Something came down. `star`: the hero's own heap, laid down with the beam star on him. */
interface Thud { at: { x: number; y: number; z: number }; who: Body | null; star?: boolean }
/** Metres within which a blind one hears somebody land, and seconds of silence after which it has lost him. */
/** From this many seconds before it lands a blow counts as a slow one (only for the one that fights like him). */
const SLOW = 0.36;
const THUD = 12, SILENCE = 5;
/**
 * The first three areas are as the player knows them: there nobody looks for a way round.
 * The second and third are switched on (the player chose so on 27 December), the first stays as it is.
 * Switched on, one who would walk on the spot stands instead, nothing else: no way round, no giving up, bosses left out.
 */
export const STANDS: { [area: string]: boolean } = { gate: false, field: true, pillar: true };
/** 0: as the player knows it, 1: stands, 2: looks for the way round. */
const ways = (key: string): number => { const on = STANDS[key.slice(0, key.indexOf('-'))]; return on === undefined ? 2 : on ? 1 : 0; };
/** Side of a square of the search, how far it looks, the highest step, and seconds without a way until it turns back. */
const CELL = 0.5, SEEKS = 13, STEP = 0.55, BORED = 7;
/** Whether those that carry things off may take the weight he left. */
export const STEALS = false;

/** How heavy he goes, 0 to 3: his own load and the lead on his legs. The same rule as in fight/. */
const laden = (h: HeroBody): number => Math.min(3, h.load + (h.mired === 2 || (h.mired === 1 && h.load < 2) ? 1 : 0));

export class Pack {
  now = 0;
  private dt = 1 / 60;
  private minds = new Map<number, Mind>();
  private sorts: Record<string, Sort>;
  private rnd: () => number;

  constructor(sorts: Record<string, Sort>, rnd: () => number) { this.sorts = sorts; this.rnd = rnd; }

  /** Everybody forgets everything: the hero rested or died. */
  reset(): void { this.minds.clear(); this.fell = []; this.called.clear(); this.grave.clear(); this.weighed = -1; this.now = 0; }
  /** These are no longer in the world. */
  forget(ids: number[]): void { for (const id of ids) this.minds.delete(id); }
  awake(id: number): boolean { return this.minds.get(id)?.awake ?? false; }
  phase(id: number): number { return this.minds.get(id)?.phase ?? 0; }
  /** Pieces it has lost: lumps, broken legs, those who stood in the ring. */
  shed(id: number): number { const m = this.minds.get(id); return m ? m.shed + m.broken : 0; }
  private born: { sort: string; count: number; x: number; y: number; z: number; face: number; lie: number }[] = [];
  private fell: Thud[] = [];
  /** Something was thrown and came down here; `who`: the one it struck. That one wakes, the others near by go and look. Bosses do not care. */
  hear(at: { x: number; y: number; z: number }, who: Body | null = null, star = false): void { this.fell.push({ at, who, star }); }
  wake(id: number): void { const m = this.minds.get(id); if (m) m.awake = true; }

  step(dt: number, hero: HeroBody, foes: Body[], field?: Field): Map<number, Order> {
    this.now += dt; this.dt = dt; let looks = false;
    if (field) { const w = field.weight, was = this.weighed; if (was < 0) this.weighed = w; else if (Math.abs(w - was) > Math.max(2, Math.max(was, w) * 0.25)) { this.weighed = w; looks = true; } }
    const orders = new Map<number, Order>();
    for (const f of foes) if (!this.minds.has(f.id)) this.minds.set(f.id, this.mind(f));
    const near = foes.find((f) => f.key); if (near) this.settled = ways(near.key as string);
    const alive = foes.filter((f) => f.stance !== 'dead');
    for (const f of alive) if (this.sorts[f.sort].pair) this.pairs(f, alive, field);
    this.senses(dt, hero, alive, field);
    const up = alive.filter((f) => (this.minds.get(f.id) as Mind).awake);
    if (looks) for (const f of up) (this.minds.get(f.id) as Mind).looks = true;
    for (const f of foes) { const o = this.one(dt, f, hero, up, field); if (field) this.goes(dt, f, hero, o, field); orders.set(f.id, o); }
    for (const f of alive) this.calls(f, alive, field);
    // Those that came out of one that fell apart: they lie there for a while first.
    for (const n of this.born.splice(0)) if (field) for (let i = 0; i < n.count; i++) {
      const a = (n.face + 360 / n.count * (i + 0.5)) / DEG, x = n.x + Math.sin(a) * 1.1, z = n.z + Math.cos(a) * 1.1, y = field.ground.floorAt(x, z, n.y + 0.5), near = y !== null && Math.abs(y - n.y) < 0.6;
      const b = field.call(n.sort, near ? { x, y: n.y, z } : { x: n.x, y: n.y, z: n.z }, a * DEG), m = this.mind(b); m.awake = true; m.forms = this.now + n.lie + i * 0.35; m.wait = 0.5 + i * 0.6;
      this.minds.set(b.id, m); orders.set(b.id, { vx: 0, vz: 0, face: b.face, turn: 0, lift: 0 });
    }
    return orders;
  }

  private mind(f: Body): Mind {
    return { awake: false, poked: { n: 0, hp: f.hp }, home: { x: f.x, z: f.z, face: f.face }, wait: 0.6 + this.rnd() * 0.6, phase: 0, round: this.rnd() < 0.5 ? -1 : 1, roundFor: 1 + this.rnd() * 2, cool: new Map(), last: '', again: 0, linked: '', bites: -9, lastBite: -9, shed: 0, startle: 0, hp: f.hp, struck: 0, leg: 0, ran: 1, away: 0, lure: null, heard: null, broken: 0, wasOpen: false, mend: false, tips: false, tipped: -99, forms: -99, laden: false, lain: 0, wrote: 0, self: null, seen: null, bag: 1, through: false, cut: false, looked: 0, stuck: 0, was: { x: f.x, z: f.z }, mate: 0, cue: '', jam: false, lost: null, apart: false, tidied: -99, grade: 0, held: 0, fetched: 0, sunk: 0, spared: false, let: false, weighed: 0, up: -1, roofed: { x: f.x, z: f.z }, greeted: false, cords: 0, grasps: 0, mourns: 0, pulls: false, ends: false };
  }

  /** Those that were called: until when they stand and listen (by the number of the body), and where the noise came from. */
  private called = new Map<number, { until: number; x: number; z: number }>();
  /** Where one of two stood last. */
  private grave = new Map<number, { x: number; z: number }>();
  /** The weight he carried when somebody looked at the needle last. */
  private weighed = -1;

  /** The height from which the hero is falling just now. */
  private high: number | null = null;
  /** A blind one: steps, blows, somebody who lands, something that falls. The nearest noise wins, and a loud one over a soft one. */
  private listens(dt: number, f: Body, hero: HeroBody, noise: number, down: number, thuds: Thud[], field?: Field): void {
    const m = this.minds.get(f.id) as Mind, s = this.sorts[f.sort], d = Math.hypot(hero.x - f.x, hero.z - f.z), level = Math.abs(hero.y - f.y) < 3;
    if (m.heard) m.heard.ago += dt;
    const moves = Math.hypot(hero.vx, hero.vz) > 0.3 || hero.busy === 'swing' || hero.busy === 'roll' || hero.busy === 'drink';
    let at: { x: number; z: number } | null = null;
    if (hero.stance !== 'dead' && ((level && moves && d < s.hears * noise) || (level && f.stance === 'hurt') || (down > 1 && d < THUD))) at = hero;
    for (const n of thuds) if (n.star && m.awake) continue; else if (n.who === f || (Math.hypot(n.at.x - f.x, n.at.z - f.z) < THUD && Math.abs(n.at.y - f.y) < 3)) at = n.at;
    if (at) { m.heard = { x: at.x, z: at.z, ago: 0 }; if (!m.awake) { m.awake = true; field?.tell({ t: 'notice', who: f }); } }
    else if (m.awake && (!m.heard || m.heard.ago > SILENCE || hero.stance === 'dead')) { m.awake = false; m.heard = null; field?.tell({ t: 'lost', who: f }); }
  }

  /** Only what rings on its own sheet of iron: the last noise counts. */
  private harks(dt: number, f: Body, hero: HeroBody, thuds: Thud[], field?: Field): void {
    const m = this.minds.get(f.id) as Mind, q = this.sorts[f.sort].rings as NonNullable<Sort['rings']>, mine = field?.plate?.(f) ?? null; if (m.heard) m.heard.ago += dt; if (!field || mine === null) return;
    const r = field.rung; let at: { x: number; z: number } | null = r && r.plate === mine && field.now - r.now < this.dt * 1.5 && hero.stance !== 'dead' ? r : null;
    for (const n of thuds) if (field.plate?.(n.at) === mine && !(n.star && m.awake)) at = n.at;
    if (at) { m.heard = { x: at.x, z: at.z, ago: 0 }; if (!m.awake) { m.awake = true; m.wait = 0.15; field.tell({ t: 'notice', who: f }); } }
    else if (m.awake && (!m.heard || m.heard.ago > q.quiet || hero.stance === 'dead')) { m.awake = false; m.heard = null; field.tell({ t: 'lost', who: f }); }
  }
  /** Whether rust hangs between the two. */
  private hidden(a: { x: number; y: number; z: number }, b: { x: number; y: number; z: number }, field?: Field): boolean {
    const dx = b.x - a.x, dz = b.z - a.z, n = dx * dx + dz * dz || 1;
    return !!field?.dusts?.some((d) => { if (Math.abs(d.y - a.y) > 2) return false; const k = Math.max(0, Math.min(1, ((d.x - a.x) * dx + (d.z - a.z) * dz) / n)); return Math.hypot(a.x + dx * k - d.x, a.z + dz * k - d.z) < d.r * 0.85; });
  }

  private senses(dt: number, hero: HeroBody, alive: Body[], field?: Field): void {
    // Whoever creeps up slowly gets close enough to strike from behind; walking, running and rolling carry further.
    // Behind a raised shield one walks slowly too, so a keyboard can do it as well.
    const noise = hero.busy === 'roll' || hero.busy === 'swing' ? 2 : hero.running ? 1.6 : Math.hypot(hero.vx, hero.vz) > 2.5 ? 1 : 0.4;
    const down = this.high !== null && hero.way !== 'fall' ? this.high - hero.y : 0; this.high = hero.way === 'fall' ? Math.max(this.high ?? hero.y, hero.y) : null;
    const thuds = this.fell.splice(0);
    for (const f of alive) if (this.sorts[f.sort].rings) this.harks(dt, f, hero, thuds, field);
    for (const f of alive) if (this.sorts[f.sort].blind) this.listens(dt, f, hero, noise * (field?.loud ?? 1), down, thuds, field);
    for (const n of thuds) for (const f of alive) {
      if (this.sorts[f.sort].blind || this.sorts[f.sort].rings) continue;
      const m = this.minds.get(f.id) as Mind, s = this.sorts[f.sort], d = Math.hypot(n.at.x - f.x, n.at.z - f.z);
      if (s.hangs && n.who === f) m.cut = true;
      if (n.star && m.awake) continue;
      if (m.awake && s.tidies && d < s.tidies.far && Math.abs(n.at.y - f.y) < 1.5 && this.now > m.tidied + s.tidies.cool) { m.lure = { x: n.at.x, z: n.at.z, t: 0, there: 0 }; continue; }
      if (m.awake || s.boss) continue;
      if (n.who === f) { m.awake = true; m.lure = null; field?.tell({ t: 'notice', who: f }); }
      else if (d < (n.star ? STAR : DROP) && Math.abs(n.at.y - f.y) < 3) { m.lure = { x: n.at.x, z: n.at.z, t: 0, there: 0, star: n.star }; if (n.star) m.led = true; }
    }
    for (const f of alive) {
      if (this.sorts[f.sort].blind || this.sorts[f.sort].rings) continue;
      const m = this.minds.get(f.id) as Mind, s = this.sorts[f.sort], d = Math.hypot(hero.x - f.x, hero.z - f.z);
      if (s.paves) { if (f.hp < m.poked.hp && m.phase === 0) m.poked.n++; m.poked.hp = f.hp; }
      if (m.awake) {
        if (!s.tidies) m.lure = null;
        // It gives up when he is gone, far from where it stood, or on another storey for good.
        if (hero.stance === 'dead' || (!s.boss && d > (s.rests ? s.rests * 3 : s.sight ? s.sight * 2 : 16))) { m.awake = false; m.startle = 0; m.weighed = 0; field?.tell({ t: 'lost', who: f }); }
        continue;
      }
      if (hero.stance === 'dead' || Math.abs(hero.y - f.y) > 3) continue;
      if (s.under?.wakes && laden(hero) < s.under.wakes) continue;
      if (m.path && m.path.bored > this.now && f.stance !== 'hurt') continue;
      const room = s.stays ? field?.place(f)?.room : undefined; if (room && field?.room?.id !== room) continue;
      if (s.rests || !s.sight) { if (f.stance === 'hurt' || (s.rests && d < s.rests)) { m.awake = true; m.wait = 0.1; field?.tell({ t: 'notice', who: f }); } continue; }
      const told = (this.called.get(f.id)?.until ?? 0) > this.now ? 1.5 : 1;
      const seen = d < s.sight * told && Math.abs(angle(bearing(f, hero) - f.face)) < s.view;
      const woken = f.stance === 'hurt' || m.poked.n >= 3 || d < s.hears * told * (field?.loud ?? 1) * noise;
      if (woken || (seen && (!field || field.ground.ray(eye(f), eye(hero), 0, false, true) >= 1))) { m.awake = true; field?.tell({ t: 'notice', who: f }); continue; }
      // A comrade that fights nearby is heard, a moment later.
      const same = !field || !this.ways(f); if (alive.some((o) => o !== f && (same || Math.abs(o.y - f.y) < 3) && (this.minds.get(o.id) as Mind).awake && !this.sorts[o.sort].boss && Math.hypot(o.x - f.x, o.z - f.z) < 6)) { m.startle += dt; if (m.startle > 0.8) { m.awake = true; field?.tell({ t: 'notice', who: f }); } }
    }
  }

  private one(dt: number, f: Body, him: HeroBody, up: Body[], field?: Field): Order {
    // A blind one has to do with the noise, not with him.
    const ear = (this.minds.get(f.id) as Mind).heard, m = this.minds.get(f.id) as Mind, s = this.sorts[f.sort];
    // In the rust it goes by where it saw him last. Who touches it is found all the same.
    const blur = !ear && !s.boss && this.hidden(f, him, field) && Math.hypot(him.x - f.x, him.z - f.z) > f.r + 0.7 && f.stance !== 'hurt'; if (!blur) m.seen = { x: him.x, z: him.z };
    const at = ear ?? (blur ? m.seen : null), hero = at ? { ...him, x: at.x, z: at.z, y: f.y } : him;
    const share = f.hp / s.hp, p = s.phases[m.phase];
    const o: Order = { vx: 0, vz: 0, face: f.face, turn: 0, lift: p.lift };
    if (f.hp < m.hp) { m.struck++; if (s.fells && f.stance !== 'act' && f.stance !== 'open' && this.now > m.tipped + s.fells.cool && Math.abs(angle(bearing(f, him) - f.face)) > (s.plate?.front ?? 90)) m.tips = true; }
    if (s.legs) {
      if (f.stance === 'open' && !m.wasOpen && m.phase === 0) m.broken = Math.min(s.legs, m.broken + 1);
      m.wasOpen = f.stance === 'open'; if (f.stance === 'hurt' && f.move === 'killed' && him.load >= 2 && m.phase === 0) m.through = true;
    }
    if (m.phase && s.phases[m.phase].tall) f.tall = s.phases[m.phase].tall as number;
    if (m.phase && s.phases[m.phase].radius) f.r = (s.phases[m.phase].radius as number) - m.shed * (s.phases[m.phase].less ?? 0);
    if (m.phase && s.phases[m.phase].front) { const at = Math.max(0, Math.cos((bearing(f, him) - f.face) / DEG)); const own = s.phases[m.phase].radius ?? s.radius; f.r = own + ((s.phases[m.phase].front as number) - own) * at * at; }
    if (s.shapes) this.shape(f, m, s);
    if (s.paves) { const lies = m.phase === 0 && f.move !== s.paves.heave; o.shell = lies ? { taken: 0.05, plate: f.move === s.paves.pinned ? null : { back: 180, front: 180, taken: 0.05 } } : {}; f.tall = p.tall ?? f.tall; f.r = p.radius ?? f.r; }
    if (s.weighs) { const n = Math.round((f.holds ?? 0) / 5); m.grade = n; if (n) o.pace = f.pace > 0 ? 1 - s.weighs.slower * Math.min(3, n) : 1; if (m.struck && m.weighed === 2) m.weighed = 1; if (m.struck && !m.weighed) m.weighed = 1; }
    if (s.bears) this.bears(f, m, s, s.bears, hero, o, field);
    if (s.mirrors) this.mirrors(dt, f, m, s, s.mirrors, him, o, field);
    if (s.rusts) this.rusts(f, m, s, s.rusts, him, o);
    if (s.ceils) this.ceils(f, m, s, s.ceils, o, field);
    if (s.broom && f.stance === 'act' && f.move === s.broom.do && field?.heap) { const mv = s.moves[f.move], a = f.face / DEG; if (f.t > (mv.from ?? 0) && f.t < (mv.to ?? 0) && Math.hypot(field.heap.x - f.x, field.heap.z - f.z) < f.r + 1.6) o.sweeps = { x: f.x + Math.sin(a) * (f.r + 0.9), z: f.z + Math.cos(a) * (f.r + 0.9) }; }
    if (s.under) o.shell = { hidden: f.stance === 'idle' || (f.stance === 'act' && f.t < s.moves[f.move].hit && f.move === s.under.do) };
    if (s.weighs && f.stance === 'act' && f.move === s.weighs.weigh && !m.weighed && f.t >= s.moves[f.move].hit) m.weighed = field && field.weight <= 0 ? 2 : 1;
    if (s.paves && f.stance === 'act' && f.t >= s.moves[f.move].hit) { if (f.move === s.paves.heave) m.phase = 1; else if (f.move === s.paves.shell) { m.phase = 0; m.wait = Math.max(m.wait, 1.4); } }
    if (s.dips && f.stance === 'act' && f.t >= s.moves[f.move].hit) { if (f.move === s.dips.pour) m.phase = 1; else if (f.move === s.dips.fill) m.phase = 0; }
    m.hp = f.hp;
    // What hangs on a rope hangs on when it is dead.
    if (f.stance === 'dead' && s.sinks?.again && (m.lain += dt) > s.sinks.again && Math.hypot(him.x - f.x, him.z - f.z) > 2.5) { m.lain = 0; m.awake = false; m.wait = 1; m.hp = s.hp; o.again = true; return o; }
    // Killed before it could come apart by itself: what held on to it lets go all the same.
    if (f.stance === 'dead' && s.joined && !m.let) { m.let = true; this.born.push({ sort: s.joined.into, count: s.joined.count, x: f.x, y: f.y, z: f.z, face: f.face, lie: s.joined.lie.cut }); }
    if (f.stance === 'dead') { if (!s.hangs || m.phase) o.lift = 0; return o; }
    while (s.sheds && m.shed < s.sheds.length && share <= s.sheds[m.shed]) { m.shed++; o.drop = (o.drop ?? 0) + 1; m.mend = !!s.mends; }
    // In the short halt of a blow that landed the fight listens to nobody.
    if (f.stop > 0) return o;
    if (f.stance !== 'act') m.linked = '';
    if (at && f.stance === 'act') o.aim = bearing(f, hero);
    // One hears it as far as a pace or two: who stopped there stands there still.
    if (s.rings && ear && f.stance === 'act' && Math.hypot(him.x - ear.x, him.z - ear.z) < 2.6) o.aim = bearing(f, him);
    if (s.pair && m.jam && this.jammed(f, m, s, s.pair, up, o)) return o;
    if (m.lost && f.stance === 'act' && f.hp >= m.lost.hp) o.aim = bearing(f, m.lost);
    if (s.sinks && this.sinks(f, m, s, s.sinks, o, field)) return o;
    if (s.blows && f.stance === 'act' && f.move === s.blows.do && f.t >= s.moves[f.move].hit && m.wrote) { m.wrote = 0; o.dries = true; }
    if (s.mirrors && m.self && this.itself(dt, f, m, s, s.mirrors, m.self, him, share, o, field)) return o;
    if (s.joined && this.joined(f, m, s, s.joined, him, o)) return o;
    if (s.reels && this.reels(f, m, s, s.reels, share, o, field)) return o;
    if (o.begin) return o;
    if (f.stance === 'act') { this.follow(f, m, s, p.pace, share, hero, o, up); return o; }
    if (this.now < m.forms) { o.turn = 0; return o; }
    if (f.stance !== 'idle') { m.wait = Math.max(m.wait, 0.25); return o; }
    if (m.tips) { m.tips = false; m.tipped = this.now; this.begin(o, f, m, s, (s.fells as NonNullable<Sort['fells']>).do, 1); return o; }
    // Whoever comes down near one that waits for somebody from above is caught.
    if (s.blind && him.way === 'fall' && him.y > f.y + 0.4 && him.y < f.y + 7 && him.vy > 2 && Math.hypot(him.x - f.x, him.z - f.z) < s.blind.near) { m.awake = true; m.heard = { x: him.x, z: him.z, ago: 0 }; o.face = o.aim = bearing(f, him); this.begin(o, f, m, s, s.blind.catch, 1.15); return o; }

    // Whoever goes back to where he came from is let go: it stands there, and after a while it takes back what it lost.
    if (m.awake && s.boss && f.stance === 'idle' && field?.place(f)?.room && this.leaves(f, m, s, hero)) {
      m.away += dt; o.face = bearing(f, hero); o.turn = s.turn;
      if (m.away > 4 && f.hp < s.hp) { o.heal = s.hp * 0.12 * dt; while (m.shed > 0 && share > (s.sheds as number[])[m.shed - 1] + 0.02) m.shed--; if (m.phase > 0 && share > s.phases[m.phase].below + 0.05) m.phase--; }
      return o;
    }
    m.away = 0;

    if (!m.awake) {
      if (m.lure) { this.look(dt, f, m, s, p.speed * 0.6, o, field); return o; }
      const told = this.called.get(f.id);
      if (told && told.until > this.now) { o.face = field?.place(f)?.watch ?? bearing(f, told); o.turn = s.turn * 0.5; return o; }
      if (s.paves && m.phase && Math.hypot(m.home.x - f.x, m.home.z - f.z) < 0.5) { this.begin(o, f, m, s, s.paves.shell, 1); return o; }
      const round = field?.place(f)?.patrol, p0 = round?.length ? round[m.leg % round.length] : null;
      const goal = p0 ? { x: p0[0], z: p0[2] } : m.home, back = Math.hypot(goal.x - f.x, goal.z - f.z);
      if (p0 && back <= 0.4) m.leg++;
      if (back > 0.4) { o.face = bearing(f, goal); o.turn = s.turn; walk(o, o.face, p.speed * 0.6); }
      else { o.face = m.home.face; o.turn = s.turn * 0.5; }
      if (back <= 0.4) m.led = false;
      return o;
    }

    if (s.rings) {
      m.wait -= dt; o.turn = 0; if (m.wait <= 0 && ear && ear.ago < 1.2) { o.face = bearing(f, ear); this.begin(o, f, m, s, s.rings.do, 1); }
      return o;
    }
    if (s.blows && m.wrote >= s.blows.after) { this.begin(o, f, m, s, s.blows.do, 1); return o; }
    if (s.greets && !m.greeted) { m.greeted = true; o.face = bearing(f, hero); this.begin(o, f, m, s, s.greets, 1); return o; }
    o.face = bearing(f, hero); o.turn = s.turn;
    for (const [k, v] of m.cool) m.cool.set(k, v - dt);
    // A new phase begins as soon as it stands free.
    if (m.phase + 1 < s.phases.length && (share <= s.phases[m.phase + 1].below || m.cut || (s.legs && m.phase === 0 && (m.broken >= s.legs || m.through)))) {
      m.phase++; m.cool.clear(); m.wait = 0.4;
      const enter = s.phases[m.phase].enter;
      if (enter) this.begin(o, f, m, s, enter, 1);
      return o;
    }
    if (m.mend && m.phase > 0) { m.mend = false; this.begin(o, f, m, s, s.mends as string, 1); return o; }
    if (m.looks) { m.looks = false; const c = s.counts?.[m.looked]; if (c) { m.looked++; this.begin(o, f, m, s, c, 1); return o; } }
    if (s.tidies && m.lure && this.tidies(dt, f, m, s, s.tidies, o, up)) return o;
    if (s.pair && this.beats(dt, f, m, s, s.pair, hero, up, o)) return o;
    if (s.gathers && m.phase === 0 && this.gathers(f, m, s, s.gathers, o, field)) return o;
    if (s.steals && STEALS && this.steals(f, m, s, hero, o, field)) return o;
    m.wait -= dt * (hero.busy === 'drink' ? 3 : 1);
    if (s.bears && this.fetches(f, m, s, s.bears, o, field)) return o;
    if (s.weighs && this.weighs(f, m, s, s.weighs, hero, o, field)) return o;
    if (s.ceils) { this.crawls(f, m, s, s.ceils, hero, up, o, field); return o; }
    if (s.broom && this.brooms(f, m, s, s.broom, o, field)) return o;
    // Struck again and again it answers at once, if nobody else's blow is on its way.
    if (s.answer && m.struck >= s.answer.after && !(m.last === s.answer.do && m.again > 0) && this.clear(f, up, s.moves[s.answer.do])) { this.begin(o, f, m, s, s.answer.do, this.pace(p.pace, m.phase, s, share)); return o; }
    if (m.wait <= 0) {
      const pick = this.choose(f, m, s, hero, up, field);
      if (pick && s.bears) { m.cool.set(pick.do, pick.cool); this.begin(o, f, m, s, this.instead(f, m, s.bears, pick.do, hero, field), this.pace(p.pace, m.phase, s, share)); return o; }
      if (pick) { m.cool.set(pick.do, pick.cool); this.begin(o, f, m, s, pick.do, this.pace(p.pace, m.phase, s, share)); return o; }
    }
    if (s.paves && this.paves(dt, f, m, s, s.paves, hero, o)) return o;
    if (s.line) { this.slides(f, m, s, hero, o, field); return o; }
    if (s.under) { this.creeps(f, m, s, s.under, hero, o, field); return o; }
    if (s.dips && this.dips(f, m, s, s.dips, hero, o, field)) return o;
    if (s.digs && m.phase === 0) this.digs(dt, f, m, s, hero, up, o, field); else if (!ear || ear.ago < 1.5) this.place(dt, f, m, s, hero, up, o);
    else if (Math.hypot(ear.x - f.x, ear.z - f.z) > 1.2) walk(o, o.face, s.phases[m.phase].speed * 0.6);
    return o;
  }

  /** The call is out: those above turn round, see and hear further, and stand so for a while. They do not come down. */
  private calls(f: Body, alive: Body[], field?: Field): void {
    const mv = f.stance === 'act' ? this.sorts[f.sort].moves[f.move] : null, m = this.minds.get(f.id) as Mind;
    if (!mv?.calls || f.t < mv.hit) { m.said = false; return; }
    if (m.said) return;
    m.said = true; const keys = field?.place(f)?.calls;
    for (const b of alive) if (b !== f && (keys ? keys.includes(b.key) : b.y - f.y > 2 && b.y - f.y < 9 && Math.hypot(b.x - f.x, b.z - f.z) < 16)) this.called.set(b.id, { until: this.now + 40, x: f.x, z: f.z });
  }
  /** First the pan at his feet. */
  private weighs(f: Body, m: Mind, s: Sort, q: NonNullable<Sort['weighs']>, hero: HeroBody, o: Order, field?: Field): boolean {
    const h = field?.heap, key = h ? h.x.toFixed(1) + ' ' + h.z.toFixed(1) : '', d = Math.hypot(hero.x - f.x, hero.z - f.z), v = s.phases[0].speed;
    if (h && m.heap !== key && Math.abs(h.y - f.y) < 1.5 && Math.hypot(h.x - f.x, h.z - f.z) < 9) {
      const far = Math.hypot(h.x - f.x, h.z - f.z); o.face = bearing(f, h);
      if (far > f.r + 0.7) walk(o, o.face, v); else { m.heap = key; this.begin(o, f, m, s, q.bend, 1); }
      return true;
    }
    if (m.weighed === 1) return false;
    if (m.weighed === 0) { if (d < f.r + 1.9) { if (m.wait <= 0) this.begin(o, f, m, s, q.weigh, 1); } else walk(o, o.face, v * 0.8); return true; }
    // He may pass; it goes on with its round.
    const round = field?.place(f)?.patrol, p = round?.length ? round[m.leg % round.length] : null, goal = p ? { x: p[0], z: p[2] } : m.home, back = Math.hypot(goal.x - f.x, goal.z - f.z);
    if (back <= 0.4) { if (p) m.leg++; o.face = m.home.face; o.turn = 60; } else { o.face = bearing(f, goal); o.turn = 90; walk(o, o.face, v * 0.6); }
    return true;
  }
  /** Along its line to the point nearest to him, slowly, as washing goes. */
  private slides(f: Body, m: Mind, s: Sort, hero: HeroBody, o: Order, field?: Field): void {
    const round = field?.place(f)?.patrol, a = round?.[0], b = round?.[1]; if (!a || !b) return;
    const dx = b[0] - a[0], dz = b[2] - a[2], n = dx * dx + dz * dz || 1, at = (p: { x: number; z: number }): number => Math.max(0, Math.min(1, ((p.x - a[0]) * dx + (p.z - a[2]) * dz) / n));
    const to = at(hero), x = a[0] + dx * to - f.x, z = a[2] + dz * to - f.z, d = Math.hypot(x, z); if (d < 0.05) return;
    const v = Math.min(s.phases[m.phase].speed, d * 2); o.vx = x / d * v; o.vz = z / d * v;
  }
  /** What it has on its back makes it heavier; what slides off it, what it runs into, and the ground that does not bear it. */
  private bears(f: Body, m: Mind, s: Sort, q: NonNullable<Sort['bears']>, hero: HeroBody, o: Order, field?: Field): void {
    const holds = f.holds ?? 0; if (holds > m.held + 0.5) m.grade = Math.min(2, m.grade + 1); m.held = holds;
    o.grown = q.grown[m.phase] * (1 + q.more * m.grade);
    if (f.stance !== 'act') { m.let = false; return; }
    const mv = s.moves[f.move];
    if (f.move === q.shed && !m.let && f.t >= mv.hit) { m.let = true; o.lump = { x: hero.x, z: hero.z, ...q.lump }; }
    if (f.move === q.stoop && !m.let && f.t >= mv.hit) { m.let = true; o.take = true; }
    if (f.move === s.phases[m.phase].enter && m.sunk < m.phase && f.t >= mv.hit) { m.sunk = m.phase; o.sinks = m.phase as 1 | 2; o.breaks = -1; }
    const hit = f.move === q.rush && f.t > (mv.from ?? 0) && f.t < mv.miss ? field?.lumps?.find((l) => l.down && Math.hypot(l.x - f.x, l.z - f.z) < f.r + l.r + 0.2) : undefined;
    if (hit && f.t >= mv.hit) { o.breaks = hit.id; this.begin(o, f, m, s, q.stub, 1); }
  }
  /** The empty hand for one who has nothing; and once, late, the blow that would have hit him if he did not stand beside a window, a kettle, somebody's umbrella. */
  private instead(f: Body, m: Mind, q: NonNullable<Sort['bears']>, id: string, hero: HeroBody, field?: Field): string {
    if (id === q.offer && field && field.weight <= 0) return q.empty;
    if (id === q.press && !m.spared && m.phase === q.grown.length - 1 && field?.place(f)?.things?.some((p) => Math.hypot(p[0] - hero.x, p[1] - hero.z) < 1.4)) { m.spared = true; return q.spare; }
    return id;
  }
  /** Weight that lies about, his as well as anybody's, it cannot leave lying. */
  private fetches(f: Body, m: Mind, s: Sort, q: NonNullable<Sort['bears']>, o: Order, field?: Field): boolean {
    const h = field?.heap; if (!h || m.fetched >= q.most || Math.abs(h.y - f.y) > 1.5) return false;
    const d = Math.hypot(h.x - f.x, h.z - f.z); if (d > 16) return false;
    o.face = bearing(f, h); if (d > f.r + 0.6) { walk(o, o.face, s.phases[m.phase].speed * 1.25); return true; }
    m.fetched++; this.begin(o, f, m, s, q.stoop, 1); return true;
  }
  /** A stone of the road until somebody stands on it. */
  private paves(dt: number, f: Body, m: Mind, s: Sort, q: NonNullable<Sort['paves']>, hero: HeroBody, o: Order): boolean {
    const d = Math.hypot(hero.x - f.x, hero.z - f.z);
    // Poked three times from out of reach it is awake as well.
    if (m.phase === 0) { o.face = f.face; m.ran = d < 3 ? m.ran + dt : 0; if (m.wait <= 0 && (d < 0.95 || m.ran > 2.6 || m.poked.n >= 3)) { m.poked.n = 0; m.ran = 0; this.begin(o, f, m, s, q.tremble, 1); } return true; }
    m.away = d > 4.5 ? m.away + dt : 0; if (m.away > 1.6) { m.away = 0; this.begin(o, f, m, s, q.shell, 1); return true; }
    return false;
  }
  /** Metres from the ground here to the ceiling, 0 where there is none that it could reach. From one of more than 4.2 metres its arms do not come down to him. */
  private roof(x: number, y: number, z: number, field?: Field): number {
    if (!field) return 0; const k = field.ground.ray({ x, y: y + 1.6, z }, { x, y: y + 6, z }), h = 1.6 + 4.4 * k; return k >= 1 || h > 4.2 ? 0 : h;
  }
  /** How high it hangs. In its own blows it comes down as far as its arms need, and struck off its hold it lies on the ground. */
  private ceils(f: Body, m: Mind, s: Sort, q: NonNullable<Sort['ceils']>, o: Order, field?: Field): void {
    const h = this.roof(f.x, f.y, f.z, field); if (m.up < 0) f.lift = h ? h - q.below : 0; if (h) m.up = Math.max(0, h - q.below); else if (m.up < 0) m.up = 0;
    const mv = f.stance === 'act' ? s.moves[f.move] : null; o.shell = { hidden: f.lift > 1.7 };
    if (f.stance === 'open' || f.stance === 'down' || f.stance === 'dead' || (f.stance === 'hurt' && f.lift < 1)) o.lift = 0;
    else if (mv && f.move === q.drop) o.lift = f.t > mv.hit - 0.75 && f.t < mv.free - 0.5 ? 0.9 : m.up;
    else if (mv && (f.move === q.leap || f.move === q.cling)) o.lift = f.move === q.leap && f.t < (mv.from ?? 0) ? m.up : 0.15;
    else if (mv && f.move === q.climb) o.lift = f.t < mv.hit ? 0 : m.up;
    else if (!m.awake) o.lift = h ? m.up : 0.15;
    // Up again only through the move: without a ceiling it stays below.
    else o.lift = h && f.lift > 0.6 ? m.up : f.lift < 0.6 ? 0 : h ? m.up : 0.15;
  }
  /** Along the ceiling to where he is, a little ahead of him when he walks. Over the open it does not go. */
  private crawls(f: Body, m: Mind, s: Sort, q: NonNullable<Sort['ceils']>, hero: HeroBody, up: Body[], o: Order, field?: Field): void {
    const v = s.phases[m.phase].speed, h = this.roof(f.x, f.y, f.z, field);
    if (f.lift < 0.6) {
      if (h) { this.begin(o, f, m, s, q.climb, 1); return; }
      // There already, and still nothing above it: the last ceiling it had was the very rim. It goes on towards where it lives.
      if (Math.hypot(m.roofed.x - f.x, m.roofed.z - f.z) < 0.4) m.roofed = { x: m.home.x, z: m.home.z };
      if (Math.hypot(m.roofed.x - f.x, m.roofed.z - f.z) > 0.1) { o.face = bearing(f, m.roofed); walk(o, o.face, v * 0.35); } return;
    }
    if (h) m.roofed = { x: f.x, z: f.z };
    if (Math.abs(hero.y - f.y) > 1.5 || hero.way === 'fall' || hero.stance === 'down') return;
    const to = bearing(f, hero), d = Math.hypot(hero.x - f.x, hero.z - f.z), x = f.x + Math.sin(to / DEG) * 0.7, z = f.z + Math.cos(to / DEG) * 0.7;
    if (d > 0.7 && !this.roof(x, f.y, z, field)) {
      const mv = s.moves[q.leap]; if (m.wait <= 0 && d < (mv.step ?? 2) + 1.4 && this.clear(f, up, mv)) this.begin(o, f, m, s, q.leap, 1); return;
    }
    if (d < 0.55 && m.wait <= 0 && this.clear(f, up, s.moves[q.drop])) { this.begin(o, f, m, s, q.drop, 1); return; }
    if (d > 0.3) walk(o, to, v * Math.min(1, d));
    for (const b of up) if (b !== f && this.sorts[b.sort].ceils) { const n = Math.hypot(b.x - f.x, b.z - f.z); if (n < 1.6 && n > 0.01) { o.vx += (f.x - b.x) / n * 1.4; o.vz += (f.z - b.z) / n * 1.4; } }
  }
  /** Round to the inner side of what lies there, and then before the board with it, out to the edge. */
  private brooms(f: Body, m: Mind, s: Sort, q: NonNullable<Sort['broom']>, o: Order, field?: Field): boolean {
    const h = field?.heap; if (!h || Math.abs(h.y - f.y) > 1.5 || Math.hypot(h.x - f.x, h.z - f.z) > q.far || m.fetched >= 3) return false;
    const round = field?.place(f)?.patrol ?? [], mid = round.length ? { x: round.reduce((n, p) => n + p[0], 0) / round.length, z: round.reduce((n, p) => n + p[2], 0) / round.length } : m.home;
    const out = Math.hypot(h.x - mid.x, h.z - mid.z) > 0.3 ? bearing(mid, h) : m.home.face, x = h.x - Math.sin(out / DEG) * (f.r + 1), z = h.z - Math.cos(out / DEG) * (f.r + 1), d = Math.hypot(x - f.x, z - f.z), v = s.phases[m.phase].speed;
    if (d > 0.35) {
      // Not straight through it.
      const to = bearing(f, { x, z }), way = bearing(f, h), near = Math.hypot(h.x - f.x, h.z - f.z), cut = near < f.r + 1.1 && Math.abs(angle(way - to)) < 60;
      o.face = to; walk(o, cut ? way + 90 * (angle(to - way) > 0 ? 1 : -1) : to, v); return true;
    }
    o.face = out; if (Math.abs(angle(out - f.face)) < 8) { m.fetched++; this.begin(o, f, m, s, q.do, 1); } return true;
  }
  /** Ropes, his and those of others. True: it has something else to do now than to fight. */
  private reels(f: Body, m: Mind, s: Sort, q: NonNullable<Sort['reels']>, share: number, o: Order, field?: Field): boolean {
    if (!field) return false;
    const r = rope(field.hero), pulls = !!r && r.by === f && !!r.hauls && (r.drawn === null || r.drawn > 0.3);
    const cut = m.pulls && !r && field.hero.stance !== 'dead'; m.pulls = pulls;
    const gone = field.cords?.filter((c) => c.cut).length ?? 0; if (gone > m.cords && !(f.stance === 'act' && f.move === q.grasp)) m.grasps = 1; m.cords = gone; // One at a time: what is cut while he still reaches after another he does not see.
    if (f.stance === 'act' && m.ends) { if (f.move === q.ties) { o.aim = f.face; if (f.t >= s.moves[f.move].hit) o.ends = true; } return true; }
    // In the middle of a blow it finishes that one first; the arm that holds a noose is free at once.
    const can = f.stance === 'idle' || (f.stance === 'act' && f.t >= s.moves[f.move].hit);
    if (!can) return false;
    if (m.awake && share <= q.last) { m.ends = true; this.begin(o, f, m, s, q.ties, 1); return true; }
    if (m.grasps > 0 && f.move !== q.grasp) {
      m.grasps--; m.mourns++; const g = s.moves[q.grasp], n = Math.max(0, m.mourns - 2), long = Math.max(1.2, g.free - q.less * n);
      if (m.mourns > q.most) this.begin(o, f, m, s, q.glance, 1); else this.begin(o, f, m, s, q.grasp, g.free / long);
      return true;
    }
    if (cut && f.stance === 'act' && f.move === q.noose) { this.begin(o, f, m, s, q.snapped, 1); return true; }
    if (f.stance === 'idle' && m.awake && m.phase === s.phases.length - 1 && !r && m.wait <= this.dt * 3 && (m.cool.get(q.tether) ?? 0) <= 0) { m.cool.set(q.tether, 4); this.begin(o, f, m, s, q.tether, 1); return true; }
    return false;
  }
  /** A handful of rust at the `hit`; and the bag on its back, as long as there is something in it. */
  private rusts(f: Body, m: Mind, s: Sort, q: NonNullable<Sort['rusts']>, him: HeroBody, o: Order): void {
    if (f.hp < m.hp && m.bag > 0 && f.stance !== 'dead' && Math.abs(angle(bearing(f, him) - f.face)) > 100) {
      m.bag -= (m.hp - f.hp) / q.holds; if (m.bag <= 0) { m.tips = false; m.phase = 1; m.shed = 1; m.cool.clear(); m.cue = q.burst; o.dust = { x: f.x, z: f.z, r: q.r, secs: q.secs }; }
    }
    if (m.cue && f.stop <= 0 && (f.stance === 'idle' || (f.stance === 'act' && f.t >= s.moves[f.move].hit))) { m.cue = ''; this.begin(o, f, m, s, q.burst, 1); return; }
    if (f.stance !== 'act' || f.move !== q.do) { m.let = false; return; }
    if (!m.let && f.t >= s.moves[q.do].hit) { m.let = true; const a = f.face / DEG; o.dust = { x: f.x + Math.sin(a) * 0.9, z: f.z + Math.cos(a) * 0.9, r: q.r, secs: q.secs }; }
  }
  /** Weight that lies before it: it takes hold of that and wants nothing more. */
  private sinks(f: Body, m: Mind, s: Sort, q: NonNullable<Sort['sinks']>, o: Order, field?: Field): boolean {
    if (f.stance === 'act' && f.move === q.do) { if (!m.let && f.t >= s.moves[q.do].hit) { m.let = true; o.settles = true; m.lain = -99999; } o.aim = f.face; return true; }
    m.let = false; const h = field?.heap; if (!h || f.stance !== 'idle' || Math.abs(h.y - f.y) > 1.2 || Math.hypot(h.x - f.x, h.z - f.z) > q.near + f.r) return false;
    o.face = bearing(f, h); o.turn = s.turn; if (Math.abs(angle(o.face - f.face)) < 25) this.begin(o, f, m, s, q.do, 1); return true;
  }
  /** What he weighs, and what he does: it looks on. */
  private mirrors(dt: number, f: Body, m: Mind, s: Sort, q: NonNullable<Sort['mirrors']>, him: HeroBody, o: Order, field?: Field): void {
    const none = (n: number): Record<Kin, number> => ({ far: n, near: n, light: n, heavy: n, parry: n });
    const anew = !m.self, w = m.self ??= { load: laden(him), other: 0, used: none(0), from: none(99999), saw: '', asked: 0, over: false, sore: 0, soreAt: -9, hurt: false, shy: 0, row: 0, rowAt: -9, holds: 0, pace: 1, turns: false, after: false, flask: '', trick: '' }, load = laden(him);
    if (load === w.load) w.other = 0; else if ((w.other += dt) > 2) { w.load = load; w.other = 0; }
    const parried = f.landed === 'parried', now = him.busy === 'swing' ? him.move : parried ? 'parried' : '';
    if (now && now !== w.saw && m.awake) {
      const gap = Math.hypot(him.x - f.x, him.z - f.z) - f.r - 0.35, k: Kin = now === 'parried' ? 'parry' : him.move === 'run-hit' || gap > 2.8 ? 'far' : him.move.startsWith('heavy') ? 'heavy' : gap < 0.6 || him.move === 'roll-hit' ? 'near' : 'light';
      if (++w.used[k] === 2) w.from[k] = this.now + 4;
    }
    // One slow blow after another, with no pause between: from the third on it will not stand there for it.
    if (him.busy === 'swing') { if (him.move !== w.saw) { w.row++; if (w.row >= 3 && (field?.blows?.light1?.hit ?? 0) >= SLOW) w.shy = 1; } w.rowAt = this.now; } else if (this.now - w.rowAt > 0.45) w.row = 0;
    // He has come back to one that had already sat down: it has not got up since.
    if (anew && f.hp <= 1) { w.over = true; this.begin(o, f, m, s, q.waits, 1); }
    w.saw = now; const g = q.grades[w.load], wards = f.stance === 'act' && f.move === q.kinds.parry[0] && f.t > 0.25 && f.t < 0.95 && (w.sore >= 2 || !(him.busy === 'swing' && him.move.startsWith('heavy')));
    // Struck out of what it did twice running, it will not have it a third time: its hands go up at once, and nothing gets past them.
    if (f.stance === 'hurt') { if (!w.hurt) { w.sore = this.now - w.soreAt < 3 ? w.sore + 1 : 1; w.soreAt = this.now; } w.hurt = true; } else w.hurt = false;
    o.shell = w.over ? { hidden: true } : { taken: g.taken, plate: wards ? { back: 0, front: 70, taken: 0.1 } : null };
    // Drawn back slowly, let loose as quickly as his own; on its feet again sooner than he, but not with the long ones, or nobody comes near it.
    if (f.stance === 'act' && q.kinds.parry[0] !== f.move && s.moves[f.move].reach > 0 && f.t >= s.moves[f.move].hit - 0.03) o.pace = f.t < s.moves[f.move].miss ? 0.9 : g.pace * ((field?.blows?.light1?.reach ?? 0) > 3 ? 1 : q.back);
    // Drawn back, and it does not come: who goes by the clock and not by his eyes has rolled already. From when it lets go he has `seen` seconds, so
    // that his eyes are enough: a short blow is stopped earlier, and what is left of it comes no faster than that. (The last 0.03 always go at 0.9.)
    if (f.stance === 'act' && w.holds > 0) {
      const hit = s.moves[f.move].hit, left = Math.max(0.05, (q.tricks?.seen ?? 0) - 0.034), from = Math.max(hit * 0.35, Math.min(hit * 0.5, hit - 0.03 - w.pace * left - w.holds * 0.06));
      if (f.t >= from) { w.holds -= dt; o.pace = w.holds > 0 ? 0.06 : Math.min(w.pace, (hit - 0.03 - f.t) / left); }
    }
    if (f.stance !== 'act' && w.holds) w.holds = 0;
    if (f.stance === 'act' && f.move === q.ask) o.pace = f.t > 1.2 && f.t < 4.2 ? 3 / q.asks[Math.min(q.asks.length, Math.max(1, w.asked)) - 1][1] : 1;
  }
  /** One blow of his, as it does it: with its own harm, and drawn back so long that he can see which it is. */
  private borrow(o: Order, f: Body, m: Mind, s: Sort, q: NonNullable<Sort['mirrors']>, id: string, seconds: number, field?: Field): void {
    const g = q.grades[(m.self as NonNullable<Mind['self']>).load], his = field?.blows?.[id], b = his && his.reach > 0 ? his : null, strong = id === 'heavy', quick = field?.blows?.light1?.hit ?? 0.28;
    // What he swings slowly hurts more when it comes back.
    const damage = Math.round((strong ? q.harm.heavy : q.harm.light) * g.damage * Math.min(q.most, Math.max(1, (quick / 0.3) ** 0.85)));
    if (b) s.moves[id] = { id, hit: b.hit, miss: b.miss, free: b.free, next: b.next, reach: b.reach, shape: b.shape, path: b.path, arc: b.arc, wide: b.wide, inner: b.inner, at: b.at, band: b.band, step: b.step, steps: b.steps, from: b.from, to: b.to, more: b.more, then: b.then, armour: id === q.kinds.parry[0] ? b.armour : [b.hit * 0.5, b.miss, 2], stop: b.stop, shove: b.shove,
      damage, push: damage, guard: Math.round(damage * 0.6), force: strong ? 3 : 2, parry: !strong, turn: 300, lock: Math.max(0.05, b.hit - 0.12), soft: b.miss, taken: g.taken * 1.1 };
    const w = m.self as NonNullable<Mind['self']>; w.pace = id === q.kinds.parry[0] ? 1 : Math.min(g.pace, s.moves[id].hit / seconds); w.holds = 0; w.turns = false; w.trick = '';
    this.begin(o, f, m, s, id, w.pace);
  }
  /** What he would do. True: that is all for this step. */
  private itself(dt: number, f: Body, m: Mind, s: Sort, q: NonNullable<Sort['mirrors']>, w: NonNullable<Mind['self']>, him: HeroBody, share: number, o: Order, field?: Field): boolean {
    const d = Math.hypot(him.x - f.x, him.z - f.z), gap = d - f.r - 0.35, g = q.grades[w.load];
    // With a long weapon it has him wherever he goes, with a slow one he has no time left for a blow of his own: there it makes half as much of what it has learnt.
    const t = q.tricks, half = (field?.blows?.light1?.reach ?? 0) > 3 || (field?.blows?.light1?.hit ?? 0) >= SLOW ? 0.5 : 1, press = (t?.presses ?? 0) * w.asked * half;
    if (!w.over && f.hp <= 1 && him.stance !== 'dead') w.over = true;
    if (w.over) {
      const back = Math.hypot(m.home.x - f.x, m.home.z - f.z); o.aim = f.face; if (o.begin) return true;
      // The blow it was in the middle of comes to nothing.
      if (f.stance === 'act' && f.move !== q.waits && f.move !== q.down) { o.halts = true; return true; }
      if (f.stance === 'act' && (f.move === q.waits || f.t < s.moves[f.move].hit)) return true;
      if (f.stance === 'act' && f.move === q.down) { this.begin(o, f, m, s, q.waits, 1); return true; } if (f.stance !== 'idle') return true;
      if (back > 0.25) { o.face = bearing(f, m.home); o.turn = 160; walk(o, o.face, Math.min(1.3, back * 2)); } else { o.face = m.home.face; o.turn = 120; if (Math.abs(angle(m.home.face - f.face)) < 6) this.begin(o, f, m, s, q.down, 1); }
      return true;
    }
    if (f.stance === 'act') {
      const mv = s.moves[f.move];
      if (w.turns && him.busy === 'roll' && f.t > mv.hit * 0.25 && f.t < mv.hit * 0.75) { w.turns = false; w.after = true; o.halts = true; return true; }
      if (f.move === q.kinds.parry[0]) { if (f.t > 1.2) w.sore = 0; if (f.t >= mv.hit && him.move === 'bounce' && gap < 2.2) this.borrow(o, f, m, s, q, 'light1', 0.42, field); return true; }
      // It may be struck while it asks, but not hammered upon: the third slow blow running meets its raised hands.
      if (f.move === q.ask && w.shy === 1 && w.row >= 3 && gap < 2.8 && him.busy === 'swing' && him.t < 0.12) { o.face = bearing(f, him); o.turn = 720; this.begin(o, f, m, s, q.kinds.parry[0], 1); return true; }
      // From three metres off nobody gets away between one blow and the next: with the long ones it goes on half as often.
      if (m.linked !== f.move && mv.reach > 0 && f.t >= Math.max(mv.miss, mv.next ?? 0)) { m.linked = f.move; const next = mv.then?.light; if (next && s.moves[next] && gap < s.moves[next].reach && this.rnd() < ((field?.blows?.[next]?.reach ?? s.moves[next].reach) > 3 ? 0.5 : 1) * (f.move === 'light1' ? 0.6 : 0.35) + 0.1 * Math.min(3, w.used.light / 6) + (him.stance === 'hurt' ? 0 : press)) this.borrow(o, f, m, s, q, next, 0.46, field); }
      return true;
    }
    if (f.stance !== 'idle' || !m.awake) return false;
    if (w.sore >= 2) { if (this.now - w.soreAt < 1.5 && gap < 2.8) { o.face = bearing(f, him); o.turn = 720; this.begin(o, f, m, s, q.kinds.parry[0], 1); m.wait = 0; return true; } w.sore = 0; }
    if (w.asked < q.asks.length && share <= q.asks[w.asked][0]) { while (w.asked < q.asks.length && share <= q.asks[w.asked][0]) w.asked++; this.begin(o, f, m, s, q.ask, 1); m.wait = 1; return true; }
    o.face = bearing(f, him); o.turn = s.turn; m.wait -= dt * (him.busy === 'drink' ? 3 : 1) * (1 + press); for (const [k, v] of m.cool) m.cool.set(k, v - dt);
    const there = (this.sorts[f.sort].moves[q.kinds.far[0]].reach) + 1.2, faces = Math.abs(angle(o.face - f.face)) < 30 && him.stance !== 'down' && Math.abs(him.y - f.y) < 1.5;
    // He has rolled from a blow that was not coming: here is the one that does, once he is on his feet: he can still get away from it.
    if (w.after) { if (gap > there + 1) w.after = false; else if (him.busy === 'roll') { walk(o, o.face, g.speed); return true; } else if (faces) { w.after = false; this.borrow(o, f, m, s, q, gap > 1.3 ? q.kinds.far[0] : q.kinds.near[0], 0.55, field); w.trick = 'turned'; return true; } }
    // The flask: it comes running, and strikes when he has just put it down: who looks up in time still gets away.
    if (him.busy !== 'drink') w.flask = ''; else if (!w.flask) w.flask = t && this.rnd() < t.leaps * half ? 'leaps' : 'lets';
    if (w.flask === 'leaps') { if (gap < there && faces) { w.flask = 'lets'; this.borrow(o, f, m, s, q, q.kinds.far[0], Math.max(0.5, 1.25 - him.t), field); w.trick = 'leapt'; } else walk(o, o.face, g.speed * 1.5); return true; }
    // A slow blow is seen coming, by it as by him: more often than not it goes back out of reach, and is there again before he has the thing up.
    const his = him.busy === 'swing' ? field?.blows?.[him.move] : undefined; if (!his) w.shy = 0; else if (!w.shy) w.shy = his.hit >= SLOW && gap < his.reach + 0.4 && this.rnd() < 0.6 ? 1 : 2;
    if (his && w.shy === 1) {
      if (him.t < his.miss) { walk(o, o.face + 180, Math.max(3.4, g.speed)); return true; }
      w.shy = 2; if (gap < 3.4) { this.borrow(o, f, m, s, q, gap > 1.6 ? q.kinds.far[0] : 'light1', 0.5, field); return true; }
    }
    if (m.wait <= 0 && him.stance !== 'down' && Math.abs(him.y - f.y) < 1.5 && Math.abs(angle(o.face - f.face)) < 30) {
      const all = Object.values(w.used).reduce((a, b) => a + b, 0) || 1, may = (k: Kin): number => (this.now >= w.from[k] ? 1 : 0) * (1 + 3 * w.used[k] / all), long = (id: string): number => { const b = field?.blows?.[id]?.reach ? field.blows[id] : s.moves[id]; return b.reach + Math.max(0, b.step ?? 0) * 0.8 - 0.3; };
      // Never from so far that it would fall short of one who only stands there (a reach is counted from its middle, `gap` from its side).
      const list: [string, number, number][] = [
        ['light1', gap < long('light1') ? 1 + may('light') : 0, 0.62], ['heavy', gap < long('heavy') - 0.2 ? 0.4 + may('heavy') : 0, 0.95],
        [q.kinds.far[0], gap > 1.8 && gap < long('run-hit') + 0.2 ? may('far') + (him.busy === 'drink' ? 2 : 0) : 0, 0.62], [q.kinds.near[0], gap < 1 ? may('near') : 0, 0.55], [q.kinds.parry[0], gap < 2.4 && (m.cool.get('ward') ?? 0) <= 0 ? may('parry') : 0, 1],
      ];
      let r = this.rnd() * list.reduce((n, l) => n + l[1], 0);
      for (const [id, k, secs] of list) { if (!k) continue; r -= k; if (r <= 0) { if (id === q.kinds.parry[0]) m.cool.set('ward', 6); this.borrow(o, f, m, s, q, id, secs, field); if (t && id !== q.kinds.parry[0]) { const n = this.rnd(); if (n < t.holds) { w.holds = t.hold[0] + this.rnd() * (t.hold[1] - t.hold[0]); w.trick = 'holds'; } else w.turns = n < t.holds + (1 - t.holds) * t.turns; } return true; } }
    }
    this.place(dt, f, m, s, him, [f], o); const k = g.speed / s.phases[0].speed * (m.wait <= 0 && gap > 1.6 ? 1.15 : 0.8); o.vx *= k; o.vz *= k; if (m.wait <= 0 && gap > 1.4) walk(o, o.face, g.speed);
    return true;
  }
  /** As long as they hold. True: they do not any more. */
  private joined(f: Body, m: Mind, s: Sort, q: NonNullable<Sort['joined']>, him: HeroBody, o: Order): boolean {
    const apart = f.stance === 'act' && (f.move === q.torn || f.move === q.pulled);
    if (apart) { if (!m.let && f.t >= s.moves[f.move].hit) { m.let = true; this.born.push({ sort: q.into, count: q.count, x: f.x, y: f.y, z: f.z, face: f.face, lie: f.move === q.pulled ? q.lie.pulled : q.lie.cut }); o.ends = true; } return true; }
    if (f.stance === 'act' && f.move === q.hands && f.landed === 'hit' && laden(him) >= 2 && f.t >= s.moves[q.hands].miss) { this.begin(o, f, m, s, q.pulled, 1); return true; }
    if (f.hp <= q.below && (f.stance === 'idle' || (f.stance === 'act' && f.landed !== 'hit' && f.t >= s.moves[f.move].hit))) { this.begin(o, f, m, s, q.torn, 1); return true; }
    return false;
  }
  /** Below the surface, straight at him, as far as the lead goes. */
  private creeps(f: Body, m: Mind, s: Sort, q: NonNullable<Sort['under']>, hero: HeroBody, o: Order, field?: Field): void {
    const d = Math.hypot(hero.x - f.x, hero.z - f.z), to = bearing(f, hero), x = f.x + Math.sin(to / DEG) * 0.5, z = f.z + Math.cos(to / DEG) * 0.5, look = field?.ground.under?.(x, z, f.y + 0.1)?.floor.look;
    if (Math.abs(hero.y - f.y) > 0.8 || hero.way === 'fall' || hero.stance === 'down') return;
    if (d < 0.75 && m.wait <= 0) { this.begin(o, f, m, s, q.do, 1); return; }
    if (d > 0.5 && (look === undefined || look === q.look)) walk(o, to, s.phases[0].speed * Math.min(1, d));
  }
  /** Fallen apart it lies there; as soon as it comes together it is one of the other shapes. */
  private shape(f: Body, m: Mind, s: Sort): void {
    if (f.stance === 'open') m.apart = true;
    else if (m.apart && (f.stance === 'idle' || (f.stance === 'down' && f.move === 'rise'))) { m.apart = false; m.phase = (m.phase + (this.rnd() < 0.5 ? 1 : 2)) % s.phases.length; m.cool.clear(); m.last = ''; m.wait = 0.95; m.forms = this.now + 0.95; }
    const p = s.phases[m.phase]; f.tall = p.tall ?? f.tall; f.r = p.radius ?? f.r;
  }
  /** What fell there must not lie there. Its back is turned to everybody. */
  private tidies(dt: number, f: Body, m: Mind, s: Sort, q: NonNullable<Sort['tidies']>, o: Order, up: Body[]): boolean {
    const l = m.lure as NonNullable<Mind['lure']>, d = Math.hypot(l.x - f.x, l.z - f.z); l.t += dt; l.there += dt;
    if (l.t > 4 || up.some((b) => b !== f && b.move === q.do && Math.hypot(b.x - l.x, b.z - l.z) < 1)) { m.lure = null; return false; }
    if (l.t < 0.25) { o.face = bearing(f, l); return true; }
    if (d > 0.7) { o.face = bearing(f, l); walk(o, o.face, s.phases[m.phase].speed * 1.15); return true; }
    m.lure = null; m.tidied = this.now; this.begin(o, f, m, s, q.do, 1); return true;
  }
  /** Empty it goes back to its pool and sees nothing else; full it does not go far from it. */
  private dips(f: Body, m: Mind, s: Sort, q: NonNullable<Sort['dips']>, hero: HeroBody, o: Order, field?: Field): boolean {
    const p = field?.place(f)?.patrol?.[0], pool = p ? { x: p[0], z: p[2] } : m.home, d = Math.hypot(pool.x - f.x, pool.z - f.z);
    if (m.phase === 1) { if (d < 0.8) { this.begin(o, f, m, s, q.fill, 1); m.wait = 0.5; } else { o.face = bearing(f, pool); walk(o, o.face, s.phases[1].speed); } return true; }
    if (d < q.far) return false;
    const to = Math.hypot(hero.x - pool.x, hero.z - pool.z); if (to < d) return false;
    walk(o, bearing(f, pool), s.phases[0].speed); return true;
  }
  /** Finds the other one, once; whoever notices tells it. A blow turned aside throws both out of the beat. */
  private pairs(f: Body, alive: Body[], field?: Field): void {
    const m = this.minds.get(f.id) as Mind;
    if (!m.mate && !m.lost) {
      let near: Body | null = null, least = 7;
      for (const b of alive) { const d = Math.hypot(b.x - f.x, b.z - f.z); if (b !== f && b.sort === f.sort && !(this.minds.get(b.id) as Mind).mate && !(this.minds.get(b.id) as Mind).lost && d < least) { near = b; least = d; } }
      if (near) { const o = this.minds.get(near.id) as Mind; m.mate = near.id; o.mate = f.id; m.phase = f.id < near.id ? 0 : 1; o.phase = 1 - m.phase; }
    }
    const b = alive.find((q) => q.id === m.mate), o = b && (this.minds.get(b.id) as Mind);
    if (o && m.awake && !o.awake) { o.awake = true; field?.tell({ t: 'notice', who: b }); }
    if (o && f.landed === 'parried' && (f.stance === 'hurt' || f.stance === 'open') && !m.jam) { m.jam = true; o.jam = true; }
  }
  /** Out of the beat: the hammer that is on its way comes down on the other one, then both stand there. */
  private jammed(f: Body, m: Mind, s: Sort, p: NonNullable<Sort['pair']>, up: Body[], o: Order): boolean {
    m.cue = '';
    if (f.stance === 'open') { m.jam = false; return false; }
    if (f.stance === 'act') {
      if (f.move === p.amiss) { m.jam = false; return false; }
      const mv = s.moves[f.move], b = up.find((q) => q.id === m.mate);
      if (f.t < mv.hit) { if (b) o.aim = bearing(f, b); return true; }
      if (f.t < mv.miss + 0.05) return true;
    } else if (f.stance !== 'idle') return false;
    m.jam = false; this.begin(o, f, m, s, p.amiss, 1); return true;
  }
  /** Two hammers of the same kind that come down at once sound like one: this one lifts its own only when it will be heard. */
  private offBeat(f: Body, up: Body[], s: Sort, id: string): boolean {
    const at = this.now + s.moves[id].hit;
    return up.every((e) => e === f || e.sort !== f.sort || (e.stance !== 'act' && e.stance !== 'idle') || Math.abs((this.minds.get(e.id) as Mind).bites - at) >= 0.3);
  }
  /** The two of them: to either side of him, and then in time. False: it is alone by now and fights like others. */
  private beats(dt: number, f: Body, m: Mind, s: Sort, p: NonNullable<Sort['pair']>, hero: HeroBody, up: Body[], o: Order): boolean {
    const b = up.find((q) => q.id === m.mate), v = s.phases[m.phase].speed;
    if (!b) {
      if (!m.lost) { const at = Math.hypot(hero.x - f.x, hero.z - f.z); m.lost = { x: f.x + (hero.x - f.x) / (at || 1) * 2, z: f.z + (hero.z - f.z) / (at || 1) * 2, hp: f.hp }; if (this.grave.has(m.mate)) Object.assign(m.lost, this.grave.get(m.mate)); m.wait = 0.9; }
      if (f.hp < m.lost.hp) return false;
      // It goes on where the other one stood, and leaves out the other one's blow.
      const d = Math.hypot(m.lost.x - f.x, m.lost.z - f.z); o.face = bearing(f, m.lost); o.turn = s.turn; m.wait -= dt;
      // Something may stand between: then it strikes from where it is, and goes on there.
      if (m.wait < -5 && d > 2.1) { m.lost.x = f.x + (m.lost.x - f.x) / d * 1.8; m.lost.z = f.z + (m.lost.z - f.z) / d * 1.8; }
      if (d > 2.1 && m.wait >= -5) walk(o, o.face, v * 0.7); else if (d < 1.4 && m.wait > 0) walk(o, o.face + 180, v * 0.5); else if (m.wait <= 0 && this.offBeat(f, up, s, p.alone)) { this.begin(o, f, m, s, p.alone, 1); m.wait = 0; }
      return true;
    }
    this.grave.set(f.id, { x: f.x, z: f.z });
    if (m.cue) { const c = m.cue; m.cue = ''; this.begin(o, f, m, s, c, 1); return true; }
    const q = this.minds.get(b.id) as Mind, gap = (e: Body): number => Math.hypot(hero.x - e.x, hero.z - e.z) - e.r - 0.35, mine = bearing(hero, f), apart = angle(mine - bearing(hero, b)), way = apart === 0 ? (m.phase ? 1 : -1) : Math.sign(apart);
    if (m.phase === 0) {
      m.wait -= dt * (hero.busy === 'drink' ? 2 : 1);
      const both = [f, b], ready = b.stance === 'idle' && !q.cue && !q.jam && q.awake && b.stop <= 0 && hero.stance !== 'down' && Math.abs(hero.y - f.y) < 1.5 && both.every((e) => gap(e) < 2.6);
      const seen = both.every((e) => Math.abs(angle(bearing(hero, e) - hero.face)) < 105), wide = Math.abs(apart) > 50 && Math.abs(apart) < 135;
      const free = up.every((e) => e === f || e === b || this.now > (this.minds.get(e.id) as Mind).lastBite + 0.3);
      if (m.wait <= 0 && ready && free && ((seen && wide) || m.wait < -3) && this.offBeat(f, up, s, p.first) && this.offBeat(f, up, s, p.second)) {
        const ring = m.last !== p.ring && both.every((e) => gap(e) < 1.9) && this.rnd() < 0.34;
        this.begin(o, f, m, s, ring ? p.ring : p.first, 1); q.cue = ring ? p.ring : p.second; return true;
      }
    }
    // Round him until they stand that far apart, both where he can see them.
    const d = gap(f), to = mine + 180; let x = 0, z = 0;
    const add = (a: number, k: number): void => { x += Math.sin(a / DEG) * k; z += Math.cos(a / DEG) * k; };
    if (d > p.keep[1]) add(to, 1); else if (d < p.keep[0]) add(to + 180, 0.7);
    const off = p.apart - Math.abs(apart), back = angle(mine - hero.face);
    if (d < 4) { if (Math.abs(back) > 100) add(mine - 90 * Math.sign(back), 0.8); else if (Math.abs(off) > 8) add(mine + 90 * way * Math.sign(off), Math.min(1, Math.abs(off) / 40)); }
    const n = Math.hypot(x, z); if (n > 0.05) { o.vx = x / n * v * Math.min(1, n); o.vz = z / n * v * Math.min(1, n); }
    return true;
  }
  /** Something comes down: it leaves everything and runs there, its back to whoever stands behind it. */
  private gathers(f: Body, m: Mind, s: Sort, g: NonNullable<Sort['gathers']>, o: Order, field?: Field): boolean {
    let best: { x: number; z: number; at: number } | null = null;
    for (const q of field?.falls ?? []) { const left = q.at - (field as Field).now, d = Math.hypot(q.x - f.x, q.z - f.z); if (left > -0.1 && left < 3.2 && d < g.speed * Math.max(0, left) + 1.4 && (!best || q.at < best.at)) best = q; }
    if (!best) return false;
    const d = Math.hypot(best.x - f.x, best.z - f.z), left = best.at - (field as Field).now;
    if (d > 0.4) { o.face = bearing(f, best); o.turn = 240; walk(o, o.face, Math.min(g.speed, d * 3)); }
    if (left < 0.05 && d < 1.6) { o.heal = s.hp * g.heal; m.broken = Math.max(0, m.broken - 1); this.begin(o, f, m, s, g.do, 1); }
    return true;
  }
  /** His weight lies there and he is not near it. */
  private steals(f: Body, m: Mind, s: Sort, hero: HeroBody, o: Order, field?: Field): boolean {
    const h = field?.heap; if (!h || m.laden || Math.abs(h.y - f.y) > 1.5) return false;
    const d = Math.hypot(h.x - f.x, h.z - f.z); if (d > 12 || Math.hypot(h.x - hero.x, h.z - hero.z) < 3) return false;
    o.face = bearing(f, h); if (d > 0.7) { walk(o, o.face, s.phases[0].speed * 0.8); return true; }
    o.take = true; m.laden = true; m.phase = 1; m.cool.clear(); return true;
  }
  /** Digs at one of its heaps with its back to him; when he comes near it is off to the one furthest from him. */
  private digs(dt: number, f: Body, m: Mind, s: Sort, hero: HeroBody, up: Body[], o: Order, field?: Field): void {
    const round = field?.place(f)?.patrol ?? [], heaps = round.length > 1 ? round.map((q) => ({ x: q[0], z: q[2] })) : [0, 120, 240].map((a) => ({ x: m.home.x + Math.sin((a + m.home.face) / DEG) * 4.5, z: m.home.z + Math.cos((a + m.home.face) / DEG) * 4.5 }));
    const p = s.phases[0], far = (q: { x: number; z: number }): number => Math.hypot(q.x - hero.x, q.z - hero.z), now = heaps[m.leg % heaps.length], d = Math.hypot(now.x - f.x, now.z - f.z);
    m.ran += dt; if (far(f) < 1.9) m.wait = Math.min(m.wait, 0.15);
    if ((far(f) < p.keep[0] || far(now) < p.keep[0]) && m.ran > 1.1) { m.ran = 0; let to = m.leg % heaps.length, most = -1; heaps.forEach((q, i) => { const off = far(q) - Math.hypot(q.x - f.x, q.z - f.z) * 0.3 - 3 * up.filter((b) => b !== f && Math.hypot(b.x - q.x, b.z - q.z) < 1.5).length; if (i !== m.leg % heaps.length && off > most) { most = off; to = i; } }); m.leg = to; }
    if (d > 0.5) { o.face = bearing(f, now); walk(o, o.face, p.speed); } else o.face = bearing(f, hero) + 180;
    for (const b of up) if (b !== f) { const q = Math.hypot(b.x - f.x, b.z - f.z); if (q < 1.2 && q > 0.01) { o.vx += (f.x - b.x) / q * 1.2; o.vz += (f.z - b.z) / q * 1.2; } }
  }

  /** A boss waits with its face to the side it guards (the pit). Beyond that edge, or out of the room, he is not followed. */
  private leaves(f: Body, m: Mind, s: Sort, hero: HeroBody): boolean {
    const dx = hero.x - m.home.x, dz = hero.z - m.home.z, sin = Math.sin(m.home.face / DEG), cos = Math.cos(m.home.face / DEG);
    const ahead = dx * sin + dz * cos, side = Math.abs(dx * cos - dz * sin);
    const e = s.edge ?? EDGE;
    return side > e.side || (ahead > e.ahead && Math.hypot(hero.x - f.x, hero.z - f.z) - f.r > e.near);
  }

  private pace(range: [number, number], phase: number, s: Sort, share: number): number {
    const top = s.phases[phase].below, low = s.phases[phase + 1]?.below ?? 0;
    return range[0] + (range[1] - range[0]) * Math.min(1, Math.max(0, (top - share) / (top - low)));
  }

  private begin(o: Order, f: Body, m: Mind, s: Sort, id: string, pace: number): void {
    const p = s.phases[m.phase];
    o.begin = id; o.pace = pace; m.linked = ''; m.struck = 0; m.ran = 0;
    m.again = m.last === id ? m.again + 1 : 0; m.last = id;
    m.bites = this.now + s.moves[id].hit / pace; m.lastBite = this.now + lastHit(s.moves[id]) / pace;
    m.wait = p.wait[0] + this.rnd() * (p.wait[1] - p.wait[0]); if (s.moves[id].reach > 0) m.wrote++;
  }

  /** In the middle of a move: does another one follow? */
  private follow(f: Body, m: Mind, s: Sort, range: [number, number], share: number, hero: HeroBody, o: Order, up: Body[]): void {
    if (m.linked === f.move) return;
    // How long it has been running without getting on.
    const mv = s.moves[f.move], due = ((mv.step ?? 0) / Math.max(0.01, (mv.to ?? mv.hit) - (mv.from ?? 0))) * f.pace, on = Math.hypot(f.x - m.was.x, f.z - m.was.z);
    m.stuck = f.t > (mv.from ?? 0) + 0.1 && f.t < (mv.to ?? mv.hit) && on < due * this.dt * 0.35 && Math.hypot(hero.x - f.x, hero.z - f.z) - f.r - 0.35 > 0.25 ? m.stuck + this.dt : 0; m.was = { x: f.x, z: f.z };
    const gap = Math.hypot(hero.x - f.x, hero.z - f.z) - f.r;
    for (const l of s.links) {
      if (l.passes !== undefined && l.passes !== (m.weighed === 2)) continue;
      if (l.load && (laden(hero) < l.load[0] || laden(hero) > l.load[1])) continue;
      if (l.after !== f.move || f.t < l.at || (l.phase !== undefined && l.phase !== m.phase)) continue;
      const next = s.moves[l.do];
      const fits = l.when === 'blocked' ? m.stuck > 0.06 : l.when === 'always' ? true : l.when === 'any' ? gap < next.reach + 1.5
        : l.when === 'missed' ? f.landed === '' || f.landed === 'dodged'
        : l.when === 'greedy' ? m.struck >= (l.struck ?? 2)
        : l.when === 'near' ? gap < Math.max(0.6, next.reach + (s.reels ? next.at?.[1] ?? 0 : 0) - f.r)
        : f.landed === l.when;
      if (!fits) continue;
      m.linked = f.move;
      const pace = this.pace(range, m.phase, s, share);
      // A blow that would bite together with a comrade's is left out.
      if (next.damage > 0 && !s.boss && !this.clear(f, up, next, pace)) return;
      if (this.rnd() < l.chance) this.begin(o, f, m, s, l.do, pace);
      return;
    }
  }

  /** No blow of anybody else bites near that moment. */
  private clear(f: Body, up: Body[], move: Move, pace = 1): boolean {
    const first = move.hit / pace, last = lastHit(move) / pace;
    return up.every((b) => {
      if (b === f || b.id === (this.minds.get(f.id) as Mind).mate) return true;
      const other = this.minds.get(b.id) as Mind;
      return this.now > other.lastBite + 0.3 || -(other.lastBite - this.now - first) >= APART || other.bites - this.now - last >= APART;
    });
  }

  /** Degrees this one stands off the one the hero has to deal with, the nearest of the others; 0 when nobody else is near.
   *  The picture turns to that one. The hero's own face is no help: he rolls and walks away from what he looks at. */
  private aside(f: Body, hero: HeroBody, up: Body[]): number {
    let near: Body | null = null, least = BUSY;
    for (const b of up) { const d = Math.hypot(hero.x - b.x, hero.z - b.z); if (b !== f && d < least) { near = b; least = d; } }
    return near ? angle(bearing(hero, f) - bearing(hero, near)) : 0;
  }

  private choose(f: Body, m: Mind, s: Sort, hero: HeroBody, up: Body[], field?: Field): Choice | null {
    if (Math.abs(hero.y - f.y) > 1.5 || hero.stance === 'down' || hero.stance === 'dead') return null;
    const small = up.filter((b) => !this.sorts[b.sort].boss);
    if (!s.boss) {
      const at = small.filter((b) => b !== f && this.now < (this.minds.get(b.id) as Mind).lastBite + 0.2).length;
      if (at >= (small.length >= MANY ? 2 : 1)) return null;
      if (s.digs && small.some((b) => b !== f && this.sorts[b.sort].digs && this.now < (this.minds.get(b.id) as Mind).bites + 0.5)) return null;
      // Whoever stands behind the hero's back lets the others go first, for a while.
      if (!s.digs && small.length > 1 && Math.abs(angle(bearing(hero, f) - hero.face)) > 100 && m.wait > -2) return null;
    }
    const gap = Math.hypot(hero.x - f.x, hero.z - f.z) - f.r - 0.35, turned = angle(bearing(f, hero) - f.face), side = Math.abs(turned), off = Math.abs(this.aside(f, hero, up));
    const list = s.choices.filter((c) => (c.phase ?? m.phase) === m.phase && (m.cool.get(c.do) ?? 0) <= 0 && gap >= c.gap[0] && gap <= c.gap[1]
      && side >= (c.side?.[0] ?? 0) && side <= (c.side?.[1] ?? 35)
      && (c.seen === undefined || off <= c.seen) && (c.flank === undefined || turned * c.flank > 0)
      && (!c.when || c.when === (hero.guard ? 'guard' : hero.busy === 'swing' ? 'swing' : 'still'))
      && (!c.waits || hero.stance !== 'hurt') && (!c.lane || up.every((e) => e === f || e.sort !== f.sort || (e.stance === 'act' && e.move === c.do ? Math.abs(angle(bearing(hero, e) - bearing(hero, f))) > c.lane! : Math.hypot(e.x - f.x, e.z - f.z) > 2))) && (!c.open || !field || field.ground.ray(eye(f), eye(hero), 0, false, true) >= 1));
    // Not the same three times running, unless there is nothing else to do from here.
    const other = list.filter((c) => m.last !== c.do || m.again < 1 || s.choices.length <= 2), may = other.length ? other : list;
    const open = s.boss ? may : may.filter((c) => this.clear(f, up, s.moves[c.do]));
    const w = (c: Choice): number => c.weight * (hero.busy === 'drink' ? c.thirst ?? 1 : 1) * (s.bears?.offer === c.do && hero.load > 0 ? 1 + 4 * hero.load : 1);
    let r = this.rnd() * open.reduce((n, c) => n + w(c), 0);
    for (const c of open) { r -= w(c); if (r <= 0) return c; }
    return null;
  }

  /** Turns to where something fell, goes there, stands over it for a while and then goes back. Not over an edge, and not for ever against a wall. */
  private look(dt: number, f: Body, m: Mind, s: Sort, pace: number, o: Order, field?: Field): void {
    const l = m.lure as NonNullable<Mind['lure']>, far = Math.hypot(l.x - f.x, l.z - f.z), to = bearing(f, l);
    l.t += dt; o.turn = s.turn; if (far > 0.2) o.face = to;
    const x = f.x + Math.sin(to / DEG) * (s.radius + 0.5), z = f.z + Math.cos(to / DEG) * (s.radius + 0.5), floor = field ? field.ground.floorAt(x, z, f.y + 0.5) : f.y;
    const goes = far > s.radius + 0.5 && (l.star ? l.t < 2 + STAR * 1.5 / pace && !(m.path && m.path.not > this.now) : l.t < 1.5 + DROP / pace) && floor !== null && Math.abs(floor - f.y) < 0.6;
    if (l.t < 0.5) return;
    // On its way round something: `goes` says where to.
    if (l.star && !l.there && m.path?.way.length && far > s.radius + 0.5 && l.t < 2 + STAR * 1.5 / pace) { walk(o, to, pace); return; }
    if (goes && !l.there) { if (Math.abs(angle(to - f.face)) < 40) walk(o, to, pace); } else if ((l.there += dt) > (l.star ? STARES : LOOK)) m.lure = null;
  }

  /** Those of the first three areas, and whatever came out of them. */
  private settled = 2;
  private ways(f: Body): number { return f.key ? ways(f.key) : this.settled; }
  /** Whether it can walk straight from a to b: no wall, no pit, no step too high. */
  private straight(f: Body, a: { x: number; y: number; z: number }, b: { x: number; z: number }, g: Field['ground']): boolean {
    const n = Math.ceil(Math.hypot(b.x - a.x, b.z - a.z) / 0.3); let y = a.y;
    for (let i = 1; i <= n; i++) { const x = a.x + (b.x - a.x) * i / n, z = a.z + (b.z - a.z) * i / n, q = g.floorAt(x, z, y); if (q === null || q < y - STEP || g.blocked(x, z, q, f.r)) return false; y = q; }
    return true;
  }
  /** The corners on the way to a place, or to the nearest one it can get to; none if that is no nearer than here. */
  private seeks(f: Body, to: { x: number; z: number }, g: Field['ground']): { x: number; z: number }[] {
    interface Cell { i: number; j: number; x: number; y: number; z: number; n: number; from: Cell | null; done: boolean }
    const first: Cell = { i: 0, j: 0, x: f.x, y: f.y, z: f.z, n: 0, from: null, done: false }, seen = new Map<number, Cell>([[0, first]]), open: Cell[][] = [], off = (c: Cell): number => Math.hypot(c.x - to.x, c.z - to.z);
    const put = (c: Cell): void => { (open[Math.floor((c.n + off(c)) * 4)] ??= []).push(c); }; put(first);
    let best = first;
    for (let k = 0, n = 0; k < open.length && n < 600;) {
      const c = open[k]?.pop(); if (!c) { k++; continue; } if (c.done) continue; c.done = true; n++;
      if (off(c) < off(best)) best = c; if (off(c) < 0.6) break;
      for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) if (i || j) {
        const x = c.x + i * CELL, z = c.z + j * CELL, id = (c.i + i) * 256 + c.j + j, was = seen.get(id), long = c.n + (i && j ? 1.414 : 1) * CELL; if ((was && was.n <= long + 0.01) || Math.hypot(x - f.x, z - f.z) > SEEKS) continue;
        const y = g.floorAt(x, z, c.y); if (y === null || y < c.y - STEP || y > c.y + STEP || g.blocked(x, z, y, f.r) || g.blocked((x + c.x) / 2, (z + c.z) / 2, Math.max(y, c.y), f.r)) continue;
        const q: Cell = { i: c.i + i, j: c.j + j, x, y, z, n: long, from: c, done: false }; seen.set(id, q); const at = Math.floor((long + off(q)) * 4); put(q); if (at < k) k = at;
      }
    }
    if (off(best) > off(first) - 0.6) return [];
    const all: Cell[] = []; for (let c: Cell | null = best; c; c = c.from) all.unshift(c);
    const way: Cell[] = []; for (let i = 0; i < all.length - 1;) { let j = i + 1; while (j + 1 < all.length && j - i < 12 && this.straight(f, all[i], all[j + 1], g)) j++; way.push(all[j]); i = j; }
    return way;
  }
  /** Who walks against a wall, a box, a stair looks for the way round it; who finds none stands still, and after a while lets him go. */
  private goes(dt: number, f: Body, hero: HeroBody, o: Order, field: Field): void {
    const m = this.minds.get(f.id) as Mind, s = this.sorts[f.sort], led = !!m.led && !m.awake, how = led ? 2 : this.ways(f); if (!how || (s.under && !led) || s.rings || s.paves || (how < 2 && s.boss)) return;
    const w = m.path ??= { held: 0, x: f.x, z: f.z, v: 0, way: [], to: { x: f.x, z: f.z }, not: 0, looked: 0, flip: -9, none: 0, bored: 0 }, v = Math.hypot(o.vx, o.vz), on = Math.hypot(f.x - w.x, f.z - w.z);
    const free = f.stance === 'idle' && f.way === 'ground' && f.stop <= 0; if (!free) { w.held = 0; w.v = 0; w.x = f.x; w.z = f.z; if (f.stance === 'act') w.none = 0; return; }
    w.held = w.v > 0.3 && on < w.v * dt * 0.3 ? w.held + dt : Math.max(0, w.held - dt * 2); w.x = f.x; w.z = f.z;
    const round = m.awake || m.lure ? undefined : field.place(f)?.patrol, p = round?.length ? round[m.leg % round.length] : null;
    const to = m.awake ? m.heard ?? hero : m.lure ?? (p ? { x: p[0], z: p[2] } : m.home), far = Math.hypot(to.x - f.x, to.z - f.z);
    if (how > 1 && m.awake && !s.boss && w.none > BORED) { m.awake = false; m.startle = 0; w.none = 0; w.way = []; w.bored = this.now + 6; field.tell({ t: 'lost', who: f }); }
    if (v < 0.05) { w.v = 0; return; }
    if (w.way.length && (Math.hypot(w.to.x - to.x, w.to.z - to.z) > 2 || w.held > 0.5)) { if (w.held > 0.5) w.looked = this.now + 0.6; w.way = []; if (w.held <= 0.5) w.held = 0.4; }
    if (!w.way.length && w.held > 0.35 && this.now > w.looked) {
      w.looked = this.now + 0.7; w.held = 0;
      // On a rope, a line or a ceiling there is no other way.
      if (s.ceils || s.line || s.hangs) w.not = this.now + 1;
      // Nothing in between, it only goes round him along a wall: the other way then.
      else if (far < 6 && this.straight(f, f, { x: f.x + (to.x - f.x) * Math.max(0, 1 - (f.r + 0.6) / far), z: f.z + (to.z - f.z) * Math.max(0, 1 - (f.r + 0.6) / far) }, field.ground)) { if (this.now < w.flip + 2) w.not = this.now + 1; w.flip = this.now; m.round = -m.round; m.roundFor = 2; if (Math.abs(hero.y - f.y) < 1.5) w.none = 0; }
      else { w.way = how < 2 && m.awake ? [] : this.seeks(f, to, field.ground); w.to = { x: to.x, z: to.z }; if (!w.way.length) w.not = this.now + 1.5; }
    }
    if (w.way.length) {
      w.none = 0; while (w.way.length && Math.hypot(w.way[0].x - f.x, w.way[0].z - f.z) < 0.25) w.way.shift();
      const q = w.way[0]; if (q) { const a = bearing(f, q), pace = Math.max(v, s.phases[m.phase].speed * (m.awake ? 0.8 : 0.6)); walk(o, a, pace); o.face = a; }
    } else if (w.not > this.now) { o.vx = o.vz = 0; if (m.awake && !s.ceils && !s.line && !s.hangs) w.none += dt; }
    w.v = Math.hypot(o.vx, o.vz);
  }

  /** Walks to its distance and round the hero, clear of the others. */
  private place(dt: number, f: Body, m: Mind, s: Sort, hero: HeroBody, up: Body[], o: Order): void {
    const p = s.phases[m.phase], d = Math.hypot(hero.x - f.x, hero.z - f.z), gap = d - f.r - 0.35, to = bearing(f, hero);
    // Only one who is about to strike comes close; the others wait a little further off.
    const turnComes = s.boss || m.wait < 0.5;
    const near = turnComes || s.back ? p.keep[0] : Math.max(p.keep[0], 2.8), far = turnComes || s.back ? p.keep[1] : Math.max(p.keep[1], 3.8);
    m.roundFor -= dt;
    if (m.roundFor <= 0) { m.round = -m.round; m.roundFor = 1.6 + this.rnd() * 2.4; }
    let x = 0, z = 0;
    const add = (face: number, k: number): void => { x += Math.sin(face / DEG) * k; z += Math.cos(face / DEG) * k; };
    if (gap > far) add(to, 1); else if (gap < near && m.ran < 1.4) { add(to + 180, 0.8); m.ran += dt; } else {
      // One whose blow must be seen walks round to the side where the fight is, before it thinks of striking.
      const off = this.aside(f, hero, up), seek = s.choices.find((c) => c.seen !== undefined)?.seen;
      if (seek !== undefined && Math.abs(off) > seek * 0.75) { m.round = off > 0 ? 1 : -1; add(to + 90 * m.round, 1); } else add(to + 90 * m.round, 0.45);
    }
    for (const b of up) {
      if (b === f) continue;
      const q = Math.hypot(b.x - f.x, b.z - f.z), room = 1.6 + s.radius;
      if (q < room) add(bearing(b, f), (1 - q / room) * 1.4);
    }
    const n = Math.hypot(x, z);
    if (n < 0.05) return;
    const v = p.speed * Math.min(1, n);
    o.vx = x / n * v; o.vz = z / n * v;
  }
}

function walk(o: Order, face: number, v: number): void { o.vx = Math.sin(face / DEG) * v; o.vz = Math.cos(face / DEG) * v; }
const eye = (b: Body): { x: number; y: number; z: number } => ({ x: b.x, y: b.y + b.tall * 0.8, z: b.z });
export const bearing = (a: { x: number; z: number }, b: { x: number; z: number }): number => Math.atan2(b.x - a.x, b.z - a.z) * DEG;
export const angle = (a: number): number => ((a % 360) + 540) % 360 - 180;
