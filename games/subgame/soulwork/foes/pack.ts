// The thinking of all foes around one hero. They notice, close in, take their places around him and strike in turns:
// at most one of a few and two of many are at it, and two blows never bite in the same moment, so that every one of
// them can be answered. A boss waits for nobody.

import type { Body, Field, HeroBody, Order } from '../types';
import type { Choice, Sort } from './types';

const DEG = 180 / Math.PI;
/** Seconds that must lie between two blows of different foes. */
export const APART = 0.75;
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
  lure: { x: number; z: number; t: number; there: number } | null;
}
/** How far a falling piece of lead is heard, and how long one stands over it. */
const DROP = 8, LOOK = 3;

export class Pack {
  now = 0;
  private minds = new Map<number, Mind>();
  private sorts: Record<string, Sort>;
  private rnd: () => number;

  constructor(sorts: Record<string, Sort>, rnd: () => number) { this.sorts = sorts; this.rnd = rnd; }

  /** Everybody forgets everything: the hero rested or died. */
  reset(): void { this.minds.clear(); this.fell = []; this.now = 0; }
  /** These are no longer in the world. */
  forget(ids: number[]): void { for (const id of ids) this.minds.delete(id); }
  awake(id: number): boolean { return this.minds.get(id)?.awake ?? false; }
  phase(id: number): number { return this.minds.get(id)?.phase ?? 0; }
  private fell: { at: { x: number; y: number; z: number }; who: Body | null }[] = [];
  /** Something was thrown and came down here; `who`: the one it struck. That one wakes, the others near by go and look. Bosses do not care. */
  hear(at: { x: number; y: number; z: number }, who: Body | null = null): void { this.fell.push({ at, who }); }
  wake(id: number): void { const m = this.minds.get(id); if (m) m.awake = true; }

  step(dt: number, hero: HeroBody, foes: Body[], field?: Field): Map<number, Order> {
    this.now += dt;
    const orders = new Map<number, Order>();
    for (const f of foes) if (!this.minds.has(f.id)) this.minds.set(f.id, this.mind(f));
    const alive = foes.filter((f) => f.stance !== 'dead');
    this.senses(dt, hero, alive, field);
    const up = alive.filter((f) => (this.minds.get(f.id) as Mind).awake);
    for (const f of foes) orders.set(f.id, this.one(dt, f, hero, up, field));
    return orders;
  }

  private mind(f: Body): Mind {
    return { awake: false, home: { x: f.x, z: f.z, face: f.face }, wait: 0.6 + this.rnd() * 0.6, phase: 0, round: this.rnd() < 0.5 ? -1 : 1, roundFor: 1 + this.rnd() * 2, cool: new Map(), last: '', again: 0, linked: '', bites: -9, shed: 0, startle: 0, hp: f.hp, struck: 0, leg: 0, ran: 0, away: 0, lure: null };
  }

  private senses(dt: number, hero: HeroBody, alive: Body[], field?: Field): void {
    // Whoever creeps up slowly gets close enough to strike from behind; walking, running and rolling carry further.
    // Behind a raised shield one walks slowly too, so a keyboard can do it as well.
    const noise = hero.busy === 'roll' || hero.busy === 'swing' ? 2 : hero.running ? 1.6 : Math.hypot(hero.vx, hero.vz) > 2.5 ? 1 : 0.4;
    for (const n of this.fell.splice(0)) for (const f of alive) {
      const m = this.minds.get(f.id) as Mind, s = this.sorts[f.sort], d = Math.hypot(n.at.x - f.x, n.at.z - f.z);
      if (m.awake || s.boss) continue;
      if (n.who === f) { m.awake = true; m.lure = null; field?.tell({ t: 'notice', who: f }); }
      else if (d < DROP && Math.abs(n.at.y - f.y) < 3) m.lure = { x: n.at.x, z: n.at.z, t: 0, there: 0 };
    }
    for (const f of alive) {
      const m = this.minds.get(f.id) as Mind, s = this.sorts[f.sort], d = Math.hypot(hero.x - f.x, hero.z - f.z);
      if (m.awake) {
        m.lure = null;
        // It gives up when he is gone, far from where it stood, or on another storey for good.
        if (hero.stance === 'dead' || (!s.boss && d > s.sight * 2)) { m.awake = false; m.startle = 0; field?.tell({ t: 'lost', who: f }); }
        continue;
      }
      if (hero.stance === 'dead' || Math.abs(hero.y - f.y) > 3) continue;
      const seen = d < s.sight && Math.abs(angle(bearing(f, hero) - f.face)) < s.view;
      const woken = f.stance === 'hurt' || d < s.hears * (field?.loud ?? 1) * noise;
      if (woken || (seen && (!field || field.ground.ray(eye(f), eye(hero)) >= 1))) { m.awake = true; field?.tell({ t: 'notice', who: f }); continue; }
      // A comrade that fights nearby is heard, a moment later.
      if (alive.some((o) => o !== f && (this.minds.get(o.id) as Mind).awake && !this.sorts[o.sort].boss && Math.hypot(o.x - f.x, o.z - f.z) < 6)) { m.startle += dt; if (m.startle > 0.8) { m.awake = true; field?.tell({ t: 'notice', who: f }); } }
    }
  }

  private one(dt: number, f: Body, hero: HeroBody, up: Body[], field?: Field): Order {
    const m = this.minds.get(f.id) as Mind, s = this.sorts[f.sort];
    const share = f.hp / s.hp, p = s.phases[m.phase];
    const o: Order = { vx: 0, vz: 0, face: f.face, turn: 0, lift: p.lift };
    if (f.hp < m.hp) m.struck++;
    m.hp = f.hp;
    if (f.stance === 'dead') { o.lift = 0; return o; }
    while (s.sheds && m.shed < s.sheds.length && share <= s.sheds[m.shed]) { m.shed++; o.drop = (o.drop ?? 0) + 1; }
    // In the short halt of a blow that landed the fight listens to nobody.
    if (f.stop > 0) return o;
    if (f.stance !== 'act') m.linked = '';
    if (f.stance === 'act') { this.follow(f, m, s, p.pace, share, hero, o, up); return o; }
    if (f.stance !== 'idle') { m.wait = Math.max(m.wait, 0.25); return o; }

    // Whoever goes back to where he came from is let go: it stands there, and after a while it takes back what it lost.
    if (m.awake && s.boss && f.stance === 'idle' && field?.place(f)?.room && this.leaves(f, m, s, hero)) {
      m.away += dt; o.face = bearing(f, hero); o.turn = s.turn;
      if (m.away > 4 && f.hp < s.hp) { o.heal = s.hp * 0.06 * dt; while (m.shed > 0 && share > (s.sheds as number[])[m.shed - 1] + 0.02) m.shed--; if (m.phase > 0 && share > s.phases[m.phase].below + 0.05) m.phase--; }
      return o;
    }
    m.away = 0;

    if (!m.awake) {
      if (m.lure) { this.look(dt, f, m, s, p.speed * 0.6, o, field); return o; }
      const round = field?.place(f)?.patrol, p0 = round?.length ? round[m.leg % round.length] : null;
      const goal = p0 ? { x: p0[0], z: p0[2] } : m.home, back = Math.hypot(goal.x - f.x, goal.z - f.z);
      if (p0 && back <= 0.4) m.leg++;
      if (back > 0.4) { o.face = bearing(f, goal); o.turn = s.turn; walk(o, o.face, p.speed * 0.6); }
      else { o.face = m.home.face; o.turn = s.turn * 0.5; }
      return o;
    }

    o.face = bearing(f, hero); o.turn = s.turn;
    for (const [k, v] of m.cool) m.cool.set(k, v - dt);
    // A new phase begins as soon as it stands free.
    if (m.phase + 1 < s.phases.length && share <= s.phases[m.phase + 1].below) {
      m.phase++; m.cool.clear(); m.wait = 0.4;
      const enter = s.phases[m.phase].enter;
      if (enter) this.begin(o, f, m, s, enter, 1);
      return o;
    }
    m.wait -= dt * (hero.busy === 'drink' ? 3 : 1);
    // Struck again and again it answers at once, if nobody else's blow is on its way.
    if (s.answer && m.struck >= s.answer.after && !(m.last === s.answer.do && m.again > 0) && this.clear(f, up, s.moves[s.answer.do].hit)) { this.begin(o, f, m, s, s.answer.do, this.pace(p.pace, m.phase, s, share)); return o; }
    if (m.wait <= 0) {
      const pick = this.choose(f, m, s, hero, up);
      if (pick) { m.cool.set(pick.do, pick.cool); this.begin(o, f, m, s, pick.do, this.pace(p.pace, m.phase, s, share)); return o; }
    }
    this.place(dt, f, m, s, hero, up, o);
    return o;
  }

  /** A boss waits with its face to the side it guards (the pit). Beyond that edge, or out of the room, he is not followed. */
  private leaves(f: Body, m: Mind, s: Sort, hero: HeroBody): boolean {
    const dx = hero.x - m.home.x, dz = hero.z - m.home.z, sin = Math.sin(m.home.face / DEG), cos = Math.cos(m.home.face / DEG);
    const ahead = dx * sin + dz * cos, side = Math.abs(dx * cos - dz * sin);
    return side > EDGE.side || (ahead > EDGE.ahead && Math.hypot(hero.x - f.x, hero.z - f.z) - s.radius > EDGE.near);
  }

  private pace(range: [number, number], phase: number, s: Sort, share: number): number {
    const top = s.phases[phase].below, low = s.phases[phase + 1]?.below ?? 0;
    return range[0] + (range[1] - range[0]) * Math.min(1, Math.max(0, (top - share) / (top - low)));
  }

  private begin(o: Order, f: Body, m: Mind, s: Sort, id: string, pace: number): void {
    const p = s.phases[m.phase];
    o.begin = id; o.pace = pace; m.linked = ''; m.struck = 0; m.ran = 0;
    m.again = m.last === id ? m.again + 1 : 0; m.last = id;
    m.bites = this.now + s.moves[id].hit / pace;
    m.wait = p.wait[0] + this.rnd() * (p.wait[1] - p.wait[0]);
  }

  /** In the middle of a move: does another one follow? */
  private follow(f: Body, m: Mind, s: Sort, range: [number, number], share: number, hero: HeroBody, o: Order, up: Body[]): void {
    if (m.linked === f.move) return;
    const gap = Math.hypot(hero.x - f.x, hero.z - f.z) - s.radius;
    for (const l of s.links) {
      if (l.after !== f.move || f.t < l.at || (l.phase !== undefined && l.phase !== m.phase)) continue;
      const next = s.moves[l.do];
      const fits = l.when === 'any' ? gap < next.reach + 1.5
        : l.when === 'missed' ? f.landed === '' || f.landed === 'dodged'
        : l.when === 'greedy' ? m.struck >= (l.struck ?? 2)
        : l.when === 'near' ? gap < next.reach - s.radius
        : f.landed === l.when;
      if (!fits) continue;
      m.linked = f.move;
      const pace = this.pace(range, m.phase, s, share);
      // A blow that would bite together with a comrade's is left out.
      if (next.damage > 0 && !s.boss && !this.clear(f, up, next.hit / pace)) return;
      if (this.rnd() < l.chance) this.begin(o, f, m, s, l.do, pace);
      return;
    }
  }

  /** No blow of anybody else bites near that moment. */
  private clear(f: Body, up: Body[], inSeconds: number): boolean {
    return up.every((b) => b === f || this.now > (this.minds.get(b.id) as Mind).bites + 0.3 || Math.abs((this.minds.get(b.id) as Mind).bites - this.now - inSeconds) >= APART);
  }

  /** Degrees this one stands off the one the hero has to deal with, the nearest of the others; 0 when nobody else is near.
   *  The picture turns to that one. The hero's own face is no help: he rolls and walks away from what he looks at. */
  private aside(f: Body, hero: HeroBody, up: Body[]): number {
    let near: Body | null = null, least = BUSY;
    for (const b of up) { const d = Math.hypot(hero.x - b.x, hero.z - b.z); if (b !== f && d < least) { near = b; least = d; } }
    return near ? angle(bearing(hero, f) - bearing(hero, near)) : 0;
  }

  private choose(f: Body, m: Mind, s: Sort, hero: HeroBody, up: Body[]): Choice | null {
    if (Math.abs(hero.y - f.y) > 1.5 || hero.stance === 'down' || hero.stance === 'dead') return null;
    const small = up.filter((b) => !this.sorts[b.sort].boss);
    if (!s.boss) {
      const at = small.filter((b) => b !== f && this.now < (this.minds.get(b.id) as Mind).bites + 0.2).length;
      if (at >= (small.length >= MANY ? 2 : 1)) return null;
      // Whoever stands behind the hero's back lets the others go first, for a while.
      if (small.length > 1 && Math.abs(angle(bearing(hero, f) - hero.face)) > 100 && m.wait > -2) return null;
    }
    const gap = Math.hypot(hero.x - f.x, hero.z - f.z) - s.radius - 0.35, side = Math.abs(angle(bearing(f, hero) - f.face)), off = Math.abs(this.aside(f, hero, up));
    const list = s.choices.filter((c) => (c.phase ?? m.phase) === m.phase && (m.cool.get(c.do) ?? 0) <= 0 && gap >= c.gap[0] && gap <= c.gap[1]
      && side >= (c.side?.[0] ?? 0) && side <= (c.side?.[1] ?? 35)
      && (c.seen === undefined || off <= c.seen));
    // Not the same three times running, unless there is nothing else to do from here.
    const other = list.filter((c) => m.last !== c.do || m.again < 1 || s.choices.length <= 2), may = other.length ? other : list;
    const open = s.boss ? may : may.filter((c) => this.clear(f, up, s.moves[c.do].hit));
    const w = (c: Choice): number => c.weight * (hero.busy === 'drink' ? c.thirst ?? 1 : 1);
    let r = this.rnd() * open.reduce((n, c) => n + w(c), 0);
    for (const c of open) { r -= w(c); if (r <= 0) return c; }
    return null;
  }

  /** Turns to where something fell, goes there, stands over it for a while and then goes back. Not over an edge, and not for ever against a wall. */
  private look(dt: number, f: Body, m: Mind, s: Sort, pace: number, o: Order, field?: Field): void {
    const l = m.lure as NonNullable<Mind['lure']>, far = Math.hypot(l.x - f.x, l.z - f.z), to = bearing(f, l);
    l.t += dt; o.turn = s.turn; if (far > 0.2) o.face = to;
    const x = f.x + Math.sin(to / DEG) * (s.radius + 0.5), z = f.z + Math.cos(to / DEG) * (s.radius + 0.5), floor = field ? field.ground.floorAt(x, z, f.y + 0.5) : f.y;
    const goes = far > s.radius + 0.5 && l.t < 1.5 + DROP / pace && floor !== null && Math.abs(floor - f.y) < 0.6;
    if (l.t < 0.5) return;
    if (goes && !l.there) { if (Math.abs(angle(to - f.face)) < 40) walk(o, to, pace); } else if ((l.there += dt) > LOOK) m.lure = null;
  }

  /** Walks to its distance and round the hero, clear of the others. */
  private place(dt: number, f: Body, m: Mind, s: Sort, hero: HeroBody, up: Body[], o: Order): void {
    const p = s.phases[m.phase], d = Math.hypot(hero.x - f.x, hero.z - f.z), gap = d - s.radius - 0.35, to = bearing(f, hero);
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
