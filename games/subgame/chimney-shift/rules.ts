// A day of two storks, without a picture: who sits, who flies, what comes home. All times in seconds, warmth and strength 0 to 100.
export type Weather = 'fair' | 'hot' | 'wind' | 'rain' | 'fog' | 'storm';
export interface Place { id: 'ditch' | 'meadow' | 'bend' | 'lake'; time: number; food: number; drafts: number; from: number }
export const PLACES: Place[] = [{ id: 'ditch', time: 18, food: 2, drafts: 0, from: 1 }, { id: 'meadow', time: 30, food: 4, drafts: 2, from: 2 }, { id: 'bend', time: 46, food: 7, drafts: 3, from: 7 }, { id: 'lake', time: 66, food: 11, drafts: 5, from: 19 }];
const W: Record<string, Weather> = { f: 'fair', h: 'hot', w: 'wind', r: 'rain', g: 'fog', s: 'storm' };
/** Portions asked and the weather, day by day; six days to a nest, five nests. */
export const NEED = [5, 9, 15, 19, 13, 14, 16, 17, 20, 18, 18, 20, 20, 21, 20, 21, 26, 23, 24, 24, 26, 23, 25, 25, 25, 24, 25, 28, 26, 27];
export const SKY: Weather[] = [...'ffrfwf' + 'ffrhgw' + 'wfhgrh' + 'fwrhsg' + 'fhwrsf'].map((c) => W[c]);
export const LONG = 240, FULL = 100, HUNGRY = 62, PORTION = 10;
export interface Kit { crop: number; wing: number; down: number }
export const EMPTY: Kit = { crop: 0, wing: 0, down: 0 };
export const PRICES = [45, 90, 150, 220], PLATE = 19;
export const carry = (k: Kit): number => 5 + 2 * k.crop;
/** Grown children who come back to help: Rice, Pod, Bell, Late, Wave, Lamp, Wheat, Whirl. -1 nobody. */
export const HELPERS = 8;
export const helpersAt = (day: number): number[] => (day < 13 ? [] : day < 19 ? [0, 1, 2, 3] : day < 25 ? [0, 1, 2, 3, 4, 5] : [0, 1, 2, 3, 4, 5, 6, 7]);
/** Troubles of the five chimneys; the last pages put two of them together. */
export interface Rules { nest: number; troubles: number[]; weather: Weather; need: number; age: number; helper: number; day: number; crows: number; suns: number; push: boolean; lake: boolean }
export function dayRules(day: number, helper: number): Rules {
  const nest = Math.floor((day - 1) / 6), age = ((day - 1) % 6) + 1, weather = SKY[day - 1], base = [0, day >= 8 ? 3 : 1, 3, 3, 3][nest] + (day === 26 ? 2 : 0) + (day === 6 ? 1 : 0);
  return { nest, troubles: [nest], weather, need: NEED[day - 1], age, helper, day, crows: helper === 2 ? Math.ceil(base / 2) : base, suns: weather === 'hot' ? 5 : weather === 'fair' && day > 9 ? 2 : 0, push: day === 27, lake: day >= 19 };
}
/** Ten pairs of troubles, three days each. */
export const PAIRS: [number, number][] = [[0, 1], [0, 2], [0, 3], [0, 4], [1, 2], [1, 3], [1, 4], [2, 3], [2, 4], [3, 4]];
export function pairRules(i: number, d: number): Rules { const t = PAIRS[i]; return { nest: t[1], troubles: t, weather: (['fair', 'wind', 'hot', 'rain', 'fog', 'storm'] as Weather[])[(i + d * 2) % 6], need: 99, age: 2 + d * 2, helper: -1, day: 30, crows: t.includes(1) ? 4 : 2, suns: (i + d * 2) % 6 === 2 ? 5 : 2, push: t.includes(4) && d === 1, lake: true }; }

export interface Thing { kind: 'food' | 'moth' | 'draft'; at: number; h: number; long: number; got: boolean; gone: boolean; sway: number }
export interface Bird { side: number; power: number; out: boolean; u: number; h: number; aim: number; bag: number; snap: number; sleep: number; hold: boolean; asleepFor: number; lift: boolean; guided: boolean; caught: number }
export type Note = 'catch' | 'miss' | 'moth' | 'full' | 'crow' | 'peck' | 'steal' | 'turn' | 'turned' | 'cool' | 'clack' | 'eat' | 'feed' | 'leave' | 'home' | 'tired' | 'sun' | 'burnt' | 'bell' | 'smoke' | 'moved' | 'blade' | 'dusk' | 'turnback';

export class Day {
  t = 0; birds: [Bird, Bird]; things: Thing[] = []; place = -1; time = 1; warm = FULL; coldest = FULL; fed = 0; brought = 0; pecked = 0; stolen = 0; over = false; notes: { n: Note; side: number }[] = []; trips: number[] = []; both = false;
  egg = -1; private eggIn = 20; eggLeft = 0; crow: { t: number; side: number; hit: boolean } | null = null; private crowAt: number[] = []; sunLeft = 0; sunBad = 0; private sunAt: number[] = []; guide = { h: 0.5, left: 0 }; meet = 0; smoke = 0; smoked = false; private bellIn = 50; bell = 0; readonly long: number; private away = 0;
  /** `left` = portions that were still in the nest from a day that was not enough. */
  constructor(readonly r: Rules, readonly kit: Kit, private rnd: () => number, readonly left = 0) {
    this.fed = left;
    const b = (side: number): Bird => ({ side, power: FULL, out: false, u: 0, h: 0.5, aim: 0.5, bag: 0, snap: 0, sleep: 0, hold: false, asleepFor: 0, lift: false, guided: false, caught: 0 }); this.birds = [b(0), b(1)]; this.long = LONG - (r.weather === 'storm' ? 20 : 0) + (r.helper === 3 ? 15 : 0); for (let i = 0; i < r.crows; i++) this.crowAt.push(34 + ((this.long - 60) * (i + 0.2 + rnd() * 0.6)) / r.crows); for (let i = 0; i < r.suns; i++) this.sunAt.push(24 + ((this.long - 50) * (i + 0.15 + rnd() * 0.5)) / r.suns); if (r.helper === 0) this.eggIn = 9e9;
  }
  has(trouble: number): boolean { return this.r.troubles.includes(trouble); }
  get flying(): Bird | null { return this.birds[0].out ? this.birds[0] : this.birds[1].out ? this.birds[1] : null; }
  get home(): Bird[] { return this.birds.filter((b) => !b.out); }
  open(p: number): boolean { return p === 3 ? this.r.lake : this.r.day >= PLACES[p].from; }
  lasts(p: number): number { const q = PLACES[p]; return q.time * (1 - 0.06 * this.kit.wing) * (p === 3 && this.r.helper !== 7 ? 1.05 : 1); }
  /** What the flight will cost the one who stays. */
  cost(p: number): number { return this.lasts(p) * 0.6 * (1 - 0.1 * this.kit.down); }
  leave(sides: number[], p: number): boolean {
    if (this.flying || !this.open(p) || this.meet > 0 || this.over) return false; const q = PLACES[p], T = (this.time = this.lasts(p)); this.place = p; this.both = sides.length === 2; this.trips.push(p); for (const s of sides) { const b = this.birds[s]; b.out = true; b.u = 0; b.h = b.aim = 0.5; b.bag = 0; b.snap = 0; b.caught = 0; }
    let food = q.food; if (p === 1 && (this.r.weather === 'rain' || this.r.day === 4)) food += 2; if (p === 1 && this.r.helper === 6) food += 1; if (this.r.weather === 'storm' && this.t > this.long - 62) food = Math.round(food * 1.5); if (p === 0 && this.r.day === 22) food = 1; food = this.both ? food * 2 : food;
    const drafts = Math.max(0, q.drafts - (this.r.weather === 'rain' ? 1 : 0)); this.things = []; for (let i = 0; i < drafts; i++) this.things.push({ kind: 'draft', at: T * (0.12 + (0.76 * (i + 0.5)) / drafts) + (this.rnd() - 0.5) * 2, h: 0.5 + this.rnd() * 0.42, long: 5.5, got: false, gone: false, sway: this.has(2) ? 0.14 : 0 });
    for (let i = 0; i < food; i++) this.things.push({ kind: 'food', at: T * 0.1 + (T * 0.82 * (i + 0.5)) / food, h: 0.08 + this.rnd() * 0.26, long: 0, got: false, gone: false, sway: 0 }); for (let u = 2; u < T - 2; u += 2.6) if (!this.things.some((k) => k.kind === 'food' && Math.abs(k.at - u) < 1.3)) this.things.push({ kind: 'moth', at: u, h: 0.3 + this.rnd() * 0.55, long: 0, got: false, gone: false, sway: 0 });
    this.things.sort((a, b) => a.at - b.at); this.notes.push({ n: 'leave', side: sides[0] }); return true;
  }
  heightOf(k: Thing): number { return k.sway ? k.h + Math.sin(this.t * 0.9 + k.at) * k.sway : k.h; }
  /** The mill: for a moment every few seconds the way through the sails is shut. */
  get shut(): boolean { return this.has(3) && this.t % 4 < 1.5; }
  snap(s: number): void {
    const b = this.birds[s]; if (this.over || b.asleepFor > 0) return;
    if (!b.out) { if (this.crow && !this.crow.hit && this.crow.t > 1.6) { this.crow.hit = true; this.pecked++; this.notes.push({ n: 'peck', side: s }); } else if (this.egg >= 0) { this.egg = -1; this.eggIn = 22 + this.rnd() * 8; this.notes.push({ n: 'turned', side: s }); } return; }
    if (b.snap > 0 || b.power <= 0) return; b.snap = 0.45; const k = this.things.find((q) => q.kind === 'food' && !q.got && Math.abs(q.at - b.u) < 0.45 && Math.abs(q.h - b.h) < 0.17); if (!k) { this.notes.push({ n: 'miss', side: s }); return; } if (b.bag >= carry(this.kit)) { this.notes.push({ n: 'full', side: s }); return; } k.got = true; b.bag++; b.caught++; this.notes.push({ n: 'catch', side: s });
  }
  point(h: number): void { if (this.guide.left < 2.4 || Math.abs(this.guide.h - h) > 0.04) this.guide = { h, left: 3 }; }
  /** Turning for home early: the way back is as long as the way out was. */
  turn(s: number): void { const b = this.birds[s]; if (!b.out || b.u >= this.time / 2 || b.u < 2) return; for (const q of this.birds) if (q.out) q.u = this.time - q.u; this.notes.push({ n: 'turnback', side: s }); }
  step(dt: number): void {
    if (this.over) return; const { r } = this; this.t += dt; const homes = this.home, calm = this.meet > 0;
    for (const b of this.birds) {
      b.snap = Math.max(0, b.snap - dt); if (b.asleepFor > 0) { b.asleepFor -= dt; if (b.asleepFor <= 0) b.power = Math.max(b.power, 8); }
      if (b.out) {
        b.u += dt; const d = b.aim - b.h, v = 1.15 * dt * (b.power <= 0 ? 0.4 : 1); b.h += Math.max(-v, Math.min(v, d)); b.lift = this.things.some((k) => k.kind === 'draft' && Math.abs(k.at - b.u) < k.long / 2 && Math.abs(this.heightOf(k) - b.h) < 0.15); b.guided = b.lift && this.guide.left > 0 && Math.abs(this.guide.h - b.h) < 0.2; b.power += dt * (b.lift ? (b.guided ? 1 : 0) : -0.45);
        for (const k of this.things) if (!k.got && k.kind === 'moth' && Math.abs(k.at - b.u) < 0.25 && Math.abs(k.h - b.h) < 0.1) { k.got = true; b.power = Math.min(FULL, b.power + 1); this.notes.push({ n: 'moth', side: b.side }); } if (b.power <= 0 && b.power > -1) { b.power = 0; this.notes.push({ n: 'tired', side: b.side }); } b.power = Math.max(b.power <= 0 ? -2 : 0, b.power);
      } else if (!calm && this.flying) { b.power -= dt * (0.6 * (1 - 0.1 * this.kit.down) + (b.hold && this.sunLeft > 0 ? 0.3 : 0)); if (b.power <= 0 && b.asleepFor <= 0) { b.power = 0; b.asleepFor = 6; this.notes.push({ n: 'tired', side: b.side }); } }
      b.power = Math.min(FULL, b.power);
    }
    this.guide.left = Math.max(0, this.guide.left - dt); const out = this.birds.filter((b) => b.out); if (out.length && out[0].u >= this.time && !(this.shut && this.meet <= 0)) this.land(out);
    // The nest.
    const awake = homes.some((b) => b.asleepFor <= 0), eggs = r.age <= 3; if (!homes.length) { this.away += dt; this.warm -= dt * (eggs ? 4 : 2) * (this.has(0) ? 0.5 : 1) * ((r.weather === 'wind' || this.has(2)) && r.helper !== 4 ? 1.5 : 1); } else if (awake) this.warm += 8 * dt; else this.warm -= 2 * dt; this.warm = Math.max(0, Math.min(FULL, this.warm)); this.coldest = Math.min(this.coldest, this.warm);
    if (this.egg < 0) { this.eggIn -= dt; if (this.eggIn <= 0) { this.egg = Math.floor(this.rnd() * 3); this.eggLeft = 9; this.notes.push({ n: 'turn', side: -1 }); } } else { this.eggLeft -= dt; if (this.eggLeft <= 0) { this.egg = -1; this.eggIn = 24; if (eggs) { this.warm = Math.max(0, this.warm - 22); this.coldest = Math.min(this.coldest, this.warm); } else this.fed = Math.max(0, this.fed - 1); this.notes.push({ n: 'cool', side: -1 }); } }
    if (this.has(1)) { this.bellIn -= dt; this.bell = Math.max(0, this.bell - dt); if (this.bellIn <= 0) { this.bellIn = 60; this.bell = 3; this.notes.push({ n: 'bell', side: -1 }); if (this.crow && !this.crow.hit) this.crow.hit = true; } }
    if (this.crow) { this.crow.t += dt; if (!this.crow.hit && this.crow.t >= 5) { this.crow.hit = true; this.stolen++; if (this.fed > 0) this.fed--; this.notes.push({ n: 'steal', side: this.crow.side }); } if (this.crow.t > 6.4) this.crow = null; } else if (this.crowAt.length && this.t >= this.crowAt[0]) { this.crowAt.shift(); if (this.bell <= 0) { this.crow = { t: 0, side: this.rnd() < 0.5 ? -1 : 1, hit: false }; this.notes.push({ n: 'crow', side: this.crow.side }); } }
    if (this.sunLeft > 0) { this.sunLeft -= dt; if (!homes.some((b) => b.hold && b.asleepFor <= 0)) this.sunBad += dt; if (this.sunBad > 5) { this.sunBad = 0; this.sunLeft = 0; this.fed = Math.max(0, this.fed - 1); this.notes.push({ n: 'burnt', side: -1 }); } } else if (this.sunAt.length && this.t >= this.sunAt[0]) { this.sunAt.shift(); this.sunLeft = 10; this.sunBad = 0; this.notes.push({ n: 'sun', side: -1 }); }
    if (r.push && !this.smoked && this.t > 90 && !this.flying) { this.smoked = true; this.smoke = 4; this.notes.push({ n: 'smoke', side: -1 }); } if (this.smoke > 0 && this.birds.every((b) => b.hold && !b.out)) { this.smoke -= dt; if (this.smoke <= 0) this.smoke = 0; if (!this.smoke) this.notes.push({ n: 'moved', side: -1 }); }
    if (this.meet > 0) { if (this.birds.every((b) => b.hold)) this.meet -= dt * (this.meet > 0 ? 1 : 0); if (this.meet <= 0) { this.meet = 0; this.share(); } }
    if (this.t >= this.long && !this.flying && this.meet <= 0) { this.over = true; this.notes.push({ n: 'dusk', side: -1 }); }
  }
  private landed: Bird[] = [];
  private land(out: Bird[]): void { for (const b of out) { b.out = false; b.lift = b.guided = false; b.hold = false; } for (const b of this.birds) b.hold = false; this.landed = out; this.meet = 1; this.place = -1; this.things = []; this.notes.push({ n: 'home', side: out[0].side }); }
  /** Who is tired eats first; the rest is for the little ones. After dark only half counts. */
  private share(): void {
    let food = this.landed.reduce((s, b) => s + b.bag, 0); this.brought += food; this.notes.push({ n: 'clack', side: this.landed[0]?.side ?? 0 }); const ate = [0, 0]; for (const b of [...this.birds].sort((x, y) => x.power - y.power)) while (food > 0 && b.power < HUNGRY && !this.fast[b.side]) { food--; ate[b.side]++; b.power = Math.min(FULL, b.power + PORTION); } this.ate = ate; if (this.t > this.long) food = Math.floor(food / 2); this.fed += food; this.last = food; for (const b of this.landed) b.bag = 0; if (food) this.notes.push({ n: 'feed', side: -1 }); if (ate[0] + ate[1]) this.notes.push({ n: 'eat', side: ate[0] ? 0 : 1 }); this.landed = [];
  }
  /** A bird that would rather wait: it does not eat at the next meeting. */
  fast: [boolean, boolean] = [false, false]; ate = [0, 0]; last = 0;
  get enough(): boolean { return this.fed >= this.r.need; }
  get feathers(): number { return (this.fed - this.left) * 2 + (this.coldest > 75 ? 4 : this.coldest < 40 && this.r.age <= 3 ? -4 : 0) + (this.enough ? 3 : 0); }
}

/** What is still there on the next morning after a hungry day. */
export const keep = (fed: number): number => Math.floor(fed * 0.5);

/** Plays one stork by itself: `sharp` 0 to 1 is how well it catches, pecks and finds the drafts. */
export class Self {
  private next = 0; private late = 0; private missed = new Set<Thing>(); private crowSeen: object | null = null; private pecks = true; private said = 0; private wants = 0.5;
  constructor(private day: Day, readonly side: number, public sharp: number, private rnd: () => number, public pecking = sharp) {}
  step(): void {
    const { day } = this, b = day.birds[this.side]; b.hold = day.meet > 0 || day.smoke > 0 || (!b.out && day.sunLeft > 0 && day.sunLeft < 9.4); if (b.out) {
      const near = day.things.find((k) => k.kind === 'food' && !k.got && k.at > b.u - 0.4 && k.at < b.u + 2 && !this.missed.has(k)); if (near && b.bag < carry(day.kit)) { this.wants = near.h; if (this.next !== near.at) { this.next = near.at; this.late = (this.rnd() + this.rnd() - 1) * (1.15 - this.sharp) * 0.9; if (this.rnd() > 0.55 + this.sharp * 0.5) this.missed.add(near); } if (b.u >= near.at + this.late) { day.snap(this.side); if (!near.got) this.missed.add(near); } }
      else { const d = day.things.find((k) => k.kind === 'draft' && k.at + k.long / 2 > b.u && k.at - k.long / 2 < b.u + 1.5); if (d && (this.sharp > 0.45 || Math.floor(d.at) % 2)) this.wants = day.heightOf(d); else { const m = day.things.find((k) => k.kind === 'moth' && !k.got && k.at > b.u + 0.1); if (m && m.at < b.u + 1.4 && this.sharp > 0.5) this.wants = m.h; } } b.aim = this.wants; return;
    }
    if (day.crow && !day.crow.hit) { if (this.crowSeen !== day.crow) { this.crowSeen = day.crow; this.pecks = this.rnd() < this.pecking; } if (day.crow.t > 3 && this.pecks) day.snap(this.side); } else if (day.egg >= 0 && day.eggLeft < 9 - (1.2 - this.sharp) * 5) day.snap(this.side);
    const f = day.flying; if (f && day.t - this.said > 6) { const d = day.things.find((k) => k.kind === 'draft' && k.at + k.long / 2 > f.u && k.at < f.u + 8); if (d) { this.said = day.t; day.point(day.heightOf(d)); } }
  }
}
/** Which way a sensible stork would go now, and whether both should. */
export function advise(day: Day, both = true): { side: number; place: number; pair: boolean } {
  const [a, b] = day.birds, side = a.power === b.power ? 1 : a.power > b.power ? 0 : 1, sit = day.birds[1 - side].power, left = day.long - day.t, cap = carry(day.kit); let best = 0, top = -1; for (let p = 0; p < 4; p++) { if (!day.open(p)) continue; const T = day.lasts(p); let food = PLACES[p].food + (p === 1 && day.r.weather === 'rain' ? 2 : 0); if (p === 0 && day.r.day === 22) food = 1; food = Math.min(cap, food * 0.93); const net = food - (T * (0.6 * (1 - 0.1 * day.kit.down) + 0.32)) / PORTION; let v = net / (T + 5); if (day.cost(p) > sit - 6) v -= 0.2; if (T > left + 2) v -= 0.12; if (v > top || top === -1) { top = v; best = p; } }
  const T0 = day.lasts(0), pair = both && day.warm > 90 && day.r.need - day.fed > 0 && left > T0 && left < 40 && day.r.age > 3; return { side, place: pair ? 0 : best, pair };
}
