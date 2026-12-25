// Pot in the Dark, the rules without pictures: what is in the hands, what a pot does with it, how the nine guests think, points.

/** A sequence of chance that can be repeated. */
export const dice = (seed: number): (() => number) => { let a = seed >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };

/** Sour, hot, sweet, salty. */
export type Taste = 0 | 1 | 2 | 3;
export type Four = [number, number, number, number];
export type Odd = '' | 'tofu' | 'rice' | 'soda' | 'ice' | 'shroom' | 'duck' | 'tea' | 'jelly' | 'pudding' | 'jar';
export interface Food { id: string; e: Four; odd: Odd }
const f = (id: string, sour: number, hot: number, sweet: number, salty: number, odd: Odd = ''): Food => ({ id: id, e: [sour, hot, sweet, salty], odd: odd });
/** The twelve plain ones (three of each taste, one to three steps), then twelve odd ones. */
export const FOODS: Food[] = [
  f('tomato', 1, 0, 0, 0), f('plum', 2, 0, 0, 0), f('lemon', 3, 0, 0, 0), f('leek', 0, 1, 0, 0), f('ginger', 0, 2, 0, 0), f('chili', 0, 3, 0, 0),
  f('corn', 0, 0, 1, 0), f('yam', 0, 0, 2, 0), f('honey', 0, 0, 3, 0), f('kelp', 0, 0, 0, 1), f('radish', 0, 0, 0, 2), f('fish', 0, 0, 0, 3),
  f('choco', 0, 1, 2, 0), f('kimchi', 1, 1, 0, 1), f('tofu', 0, 0, 0, 0, 'tofu'), f('rice', 0, 0, 0, 0, 'rice'), f('soda', 0, 0, 1, 0, 'soda'), f('ice', 0, 0, 0, 0, 'ice'),
  f('shroom', 0, 0, 0, 0, 'shroom'), f('duck', 0, 0, 0, 0, 'duck'), f('tea', 0, 0, 0, 0, 'tea'), f('jelly', 0, 0, 0, 0, 'jelly'), f('pudding', 0, 0, 3, 0, 'pudding'), f('jar', 0, 0, 0, 0, 'jar'),
];
export const FOOD = (id: string): number => FOODS.findIndex((q) => q.id === id);
const YAM = 7;
export const weight = (food: number): number => FOODS[food].e.reduce((a, b) => a + b, 0) + (FOODS[food].odd === 'jar' ? 2 : 0);

export type Kind = 'you' | 'cat' | 'owl' | 'rabbit' | 'bear' | 'magpie' | 'pie' | 'turtle' | 'fox' | 'granny';
export const GUESTS: Kind[] = ['owl', 'rabbit', 'bear', 'turtle', 'cat', 'fox', 'magpie', 'pie', 'granny'];
/** What each one brings along when everybody brings something. */
export const SPECIAL: Record<Kind, string> = { you: 'soda', cat: 'pudding', owl: 'tea', rabbit: 'rice', bear: 'shroom', magpie: 'choco', pie: 'choco', turtle: 'jelly', fox: 'duck', granny: 'jar' };

export interface Rules { guests: Kind[]; odd: string[]; rounds?: number; more?: number; two?: boolean; dark?: number[]; knock?: boolean; halves?: boolean; special?: boolean; apart?: boolean; reverse?: boolean }
export interface Table extends Rules { need: number }
export const TABLES: Table[] = [
  { need: 50, guests: ['owl', 'rabbit'], odd: [], apart: true, more: 1 },
  { need: 60, guests: ['rabbit', 'bear'], odd: [], apart: true, more: 1 },
  { need: 60, guests: ['owl', 'turtle'], odd: [] },
  { need: 60, guests: ['rabbit', 'bear', 'turtle'], odd: ['choco', 'kimchi'], more: 1 },
  { need: 60, guests: ['cat', 'owl', 'rabbit'], odd: ['choco', 'kimchi', 'pudding'] },
  { need: 60, guests: ['cat', 'fox', 'rabbit'], odd: ['choco', 'duck', 'pudding'] },
  { need: 60, guests: ['cat', 'bear', 'owl'], odd: ['tofu', 'rice', 'kimchi'], more: -1 },
  { need: 60, guests: ['fox', 'turtle', 'rabbit'], odd: ['tofu', 'duck', 'choco'], two: true, more: -2 },
  { need: 60, guests: ['owl', 'cat', 'turtle'], odd: ['soda', 'rice', 'shroom'], dark: [0, 2], more: 2 },
  { need: 60, guests: ['cat', 'rabbit', 'bear', 'fox'], odd: ['ice', 'tofu', 'soda'], knock: true, more: -3 },
  { need: 60, guests: ['magpie', 'owl', 'pie', 'rabbit'], odd: ['tea', 'rice', 'choco'], knock: true, more: -3 },
  { need: 60, guests: ['granny', 'cat', 'bear', 'owl'], odd: ['jelly', 'tofu', 'jar'], knock: true, more: -3 },
  { need: 60, guests: ['cat', 'fox', 'turtle', 'rabbit'], odd: ['jelly', 'ice', 'duck'], knock: true, halves: true, more: -3 },
  { need: 70, guests: ['magpie', 'cat', 'granny', 'pie', 'owl'], odd: ['tofu', 'rice', 'shroom', 'tea'], knock: true, special: true, more: -3 },
  { need: 70, guests: ['cat', 'fox', 'bear', 'granny', 'owl'], odd: ['tofu', 'rice', 'ice', 'jelly', 'duck', 'soda'], knock: true, special: true, rounds: 5, more: -3 },
];

/** One thing that went in. `as` is what floats in the light (-1: covered); `food` -1 is a tap on the bowl. */
export interface Drop { round: number; who: number; food: number; as: number; side: number; d: Four; late: boolean; caught: number }
export interface Pick { slot: number; side: number }
export interface Person { kind: Kind; wish: number[]; hand: number[]; knocked: boolean; gave: Four; points: number; open: number }
/** What the shelves of the player are good for. */
export interface Gear { cup: number; ladle: number; memory: number; mat: number }
export const NOGEAR: Gear = { cup: 0, ladle: 0, memory: 0, mat: 0 };
export const PRICES: Record<keyof Gear, number[]> = { ladle: [22, 60, 111], memory: [29, 72, 98], cup: [38, 132], mat: [48, 84] };
export const OPENS: Record<keyof Gear, number> = { ladle: 1, memory: 2, cup: 3, mat: 5 };
export const pay = (table: number, won: boolean): number => Math.round((26 + 6 * table) * (won ? 1 : 0.5));
/** Granny's wish: nothing too strong. */
export const EVEN = 4;

export class Pot {
  readonly n: number;
  readonly rim: number;
  readonly rounds: number;
  readonly halves: number;
  readonly rules: Rules;
  people: Person[] = [];
  /** The true steps and the ones that can be seen in the light. */
  g: Four[];
  seen: Four[];
  round = 0;
  log: Drop[] = [];
  broken: boolean[];
  soda = false;
  mats: number;
  saved = false;
  r: () => number;
  constructor(rules: Rules, seed: number, gear: Gear = NOGEAR, kinds?: Kind[]) {
    this.r = dice(seed); this.rules = rules; const all: Kind[] = kinds ?? ['you', ...rules.guests]; this.n = all.length;
    this.halves = rules.halves ? 2 : 1; this.rounds = rules.rounds ?? 4; this.rim = (rules.halves ? this.n + 3 : this.n * 2 + 2) + (rules.more ?? 0); this.mats = gear.mat;
    this.g = Array.from({ length: this.halves }, (): Four => [0, 0, 0, 0]); this.seen = this.g.map((q): Four => [...q]); this.broken = this.g.map(() => false);
    const bag = [0, 1, 2, 3].sort(() => this.r() - 0.5), pair = Math.floor(this.r() * 4);
    all.forEach((kind, i) => {
      let wish = rules.apart ? [bag[i % 4]] : [Math.floor(this.r() * 4)];
      if (kind === 'magpie' || kind === 'pie') wish = [pair];
      if (kind === 'granny') wish = [EVEN]; else if (rules.two) { wish = [wish[0], (wish[0] + 1 + Math.floor(this.r() * 3)) % 4].sort(); }
      this.people.push({ kind: kind, wish: wish, hand: [], knocked: false, gave: [0, 0, 0, 0], points: 0, open: -1 });
    });
    this.people.forEach((p, i) => { const size = 5 + (kinds ? 0 : i ? 0 : gear.cup); if (rules.special) p.hand.push(FOOD(SPECIAL[p.kind])); while (p.hand.length < size) p.hand.push(this.draw(p)); });
  }
  /** Nobody ever sits without anything he likes, or without anything light. */
  private draw(p: Person): number {
    const odd = this.rules.odd, has = (fn: (q: number) => boolean): boolean => p.hand.some(fn);
    for (let k = 0; k < 40; k++) {
      const q = odd.length && this.r() < 0.24 ? FOOD(odd[Math.floor(this.r() * odd.length)]) : Math.floor(this.r() * 12);
      if (has((v) => v === q)) continue;
      if (p.hand.length === 3 && p.wish[0] < 4 && !has((v) => p.wish.some((t) => FOODS[v].e[t] > 0)) && !p.wish.some((t) => FOODS[q].e[t] > 0)) continue;
      if (p.hand.length === 4 && !has((v) => weight(v) < 2) && weight(q) > 1) continue;
      return q;
    }
    return Math.floor(this.r() * 12);
  }
  /** Everybody's things go in together. Slot -1 is a tap on the bowl. Returns what went in, in the order in which it floats. */
  play(picks: Pick[]): Drop[] {
    const round = this.round++, soda = this.soda; this.soda = false;
    const order = picks.map((_, i) => i).sort(() => this.r() - 0.5), drops: Drop[] = order.map((i) => { const p = this.people[i], q = picks[i], food = q.slot < 0 ? -1 : p.hand[q.slot]; if (food < 0) p.knocked = true; else { p.hand.splice(q.slot, 1); p.hand.splice(q.slot, 0, this.draw(p)); } return { round: round, who: i, food: food, as: food, side: q.side, d: [0, 0, 0, 0], late: false, caught: -1 }; });
    const odd = (d: Drop): Odd => d.food < 0 ? '' : FOODS[d.food].odd;
    for (let side = 0; side < this.halves; side++) {
      const here = drops.filter((d) => d.side === side && d.food >= 0), g = this.g[side], start = [...g], cold = here.filter((d) => odd(d) === 'ice').map((d) => d.who), firm = here.some((d) => odd(d) === 'jelly') ? start.indexOf(Math.max(...start)) : -1;
      const lead = here.find((d) => odd(d) !== 'shroom');
      for (const d of here) {
        let e: Four = [...FOODS[d.food].e];
        if (odd(d) === 'shroom' && lead) e = [...FOODS[lead.food].e];
        if (odd(d) === 'jar') { e[Math.floor(this.r() * 4)] = 2; d.late = true; }
        if (odd(d) === 'soda') this.soda = true;
        for (let t = 0; t < 4; t++) if (e[t] > 0) { if (soda) e[t]++; if (cold.some((w) => w !== d.who)) e[t]--; if (t === firm) e[t] = 0; g[t] += e[t]; this.people[d.who].gave[t] += e[t]; }
        d.d = e; if (odd(d) === 'duck') d.as = YAM; if (odd(d) === 'pudding') d.as = -1;
      }
      // What pulls down comes last.
      for (const d of here) {
        const top = g.indexOf(Math.max(...g)), low = g.indexOf(Math.min(...g)), was = [...g];
        if (odd(d) === 'tofu') g[top] = Math.max(0, g[top] - 2);
        if (odd(d) === 'rice') for (let t = 0; t < 4; t++) g[t] = Math.max(0, g[t] - 1);
        if (odd(d) === 'tea' && g[top] - g[low] > 1) { g[top]--; g[low]++; }
        if (g.some((v, t) => v !== was[t])) d.d = g.map((v, t) => v - was[t]) as Four;
      }
      const see = this.seen[side], late = this.log.concat(drops).filter((d) => d.side === side && d.late), ducks = this.log.concat(drops).filter((d) => d.side === side && d.food >= 0 && FOODS[d.food].odd === 'duck').length;
      for (let t = 0; t < 4; t++) see[t] = g[t] - late.reduce((a, d) => a + d.d[t], 0) + (t === 2 ? ducks * 2 : 0);
      const over = Math.max(...g) - this.rim;
      if (over > 0 && !this.broken[side]) { if (this.mats > 0 && over === 1) { this.mats--; this.saved = true; g[g.indexOf(Math.max(...g))]--; } else this.broken[side] = true; }
    }
    this.log.push(...drops);
    for (const p of this.people) p.open = Math.max(-1, p.open - 1);
    return drops;
  }
  get lost(): boolean { return this.broken.every((v) => v); }
  get done(): boolean { return this.lost || this.round >= this.rounds; }
  /** The steps of a taste that count for the points: both halves together, a broken one gives nothing. */
  level(t: number): number { return this.g.reduce((a, g, i) => a + (this.broken[i] ? 0 : Math.max(0, g[t])), 0); }
  /** Points for the food alone: ten a step, eighty at most; twenty for the one who gave most to the strongest. */
  meal(i: number): { base: number; most: boolean } {
    const p = this.people[i]; if (this.lost) return { base: 0, most: false };
    if (p.wish[0] === EVEN) { const bad = [0, 1, 2, 3].reduce((a, t) => a + Math.max(0, 4 - this.level(t), this.level(t) - 8), 0); return { base: Math.max(0, 100 - 15 * bad), most: false }; }
    const all = [0, 1, 2, 3].map((t) => this.level(t));
    if (this.rules.reverse) return { base: Math.max(0, 100 - 12 * all[p.wish[0]]), most: false };
    const low = Math.min(...p.wish.map((t) => all[t])), t = p.wish[0], top = all[t] === Math.max(...all) && p.wish.length === 1;
    const rivals = this.people.map((_, k) => k).filter((k) => this.people[k].wish.includes(t)), best = Math.max(...rivals.map((k) => this.people[k].gave[t]));
    const first = rivals.filter((k) => this.people[k].gave[t] === best).sort((a, b) => this.begun(a, t) - this.begun(b, t))[0];
    return { base: Math.min(80, low * 10 + (p.wish.length > 1 ? 20 : 0)), most: top && best > 0 && first === i };
  }
  private begun(i: number, t: number): number { const k = this.log.findIndex((d) => d.who === i && d.d[t] > 0); return k < 0 ? 999 : k; }
  score(i: number): number { const m = this.meal(i); return m.base + (m.most ? 20 : 0) + this.people[i].points; }
  /** Somebody says who a thing came from. */
  accuse(who: number, drop: Drop, whom: number): boolean { const ok = drop.who === whom; if (ok) { drop.caught = who; this.people[who].points += 10; } else this.people[who].open = 1; return ok; }
  /** The heaviest thing in a hand, which everybody sees after a wrong guess. */
  heavy(i: number): number { return [...this.people[i].hand].sort((a, b) => weight(b) - weight(a))[0]; }

  // ── How the guests think ──
  /** How good it looks to put one thing in: `nerve` 1 is sober, more fears less. */
  value(i: number, slot: number, side: number, nerve = 1): number {
    const p = this.people[i], q = slot < 0 ? null : FOODS[p.hand[slot]], left = this.rounds - this.round - 1; let sum = 0;
    for (let h = 0; h < this.halves; h++) {
      const g = [...this.seen[h]]; let own = 0;
      if (q && h === side) { const top = g.indexOf(Math.max(...g)), low = g.indexOf(Math.min(...g)); for (let t = 0; t < 4; t++) { const e = q.e[t] + (q.e[t] && this.soda ? 1 : 0); g[t] += e; if (p.wish.includes(t)) own += e; } if (q.odd === 'tofu') g[top] = Math.max(0, g[top] - 2); if (q.odd === 'rice') for (let t = 0; t < 4; t++) g[t] = Math.max(0, g[t] - 1); if (q.odd === 'tea' && g[top] - g[low] > 1) { g[top]--; g[low]++; } if (q.odd === 'jar') for (let t = 0; t < 4; t++) g[t] += 0.5; if (q.odd === 'ice') for (let t = 0; t < 4; t++) g[t] -= (this.n - 1) / 6; if (q.odd === 'shroom') for (let t = 0; t < 4; t++) g[t] += 0.4; if (q.odd === 'jelly') g[top] -= (this.n - 1) / 4; }
      // Somebody's heaviest thing was shown: it will probably come.
      this.people.forEach((o, k) => { if (k !== i && o.open >= 0) FOODS[this.heavy(k)].e.forEach((e, t) => { g[t] += e * 0.45 / this.halves; }); });
      const hands = (this.n - 1) * (left + 1) / this.halves, mean = hands * 0.42, sd = Math.sqrt(hands * 0.85 + 0.1); let ok = 1;
      for (let t = 0; t < 4; t++) { const z = (this.rim + 0.5 - g[t] - mean) / (sd * 1.25) * nerve + (nerve - 1) * 1.2; ok *= 1 / (1 + Math.exp(-2.1 * z)); }
      const end = g.map((v) => Math.min(this.rim, v + mean)); let v: number;
      if (p.wish[0] === EVEN) v = Math.max(0, 100 - 15 * end.reduce((a, e) => a + Math.max(0, 4 - e, e - 8), 0));
      else if (this.rules.reverse) v = Math.max(5, 100 - 12 * end[p.wish[0]]);
      else { v = 10 * Math.min(8, ...p.wish.map((t) => end[t])) + own * 2; if (p.wish.length === 1 && end[p.wish[0]] >= Math.max(...end) - 0.5) v += 8; if (p.wish.length > 1) v += p.wish.reduce((a, t) => a + 3 * Math.min(8, end[t]), 0); }
      sum += ok * v;
    }
    return sum;
  }
  best(i: number, nerve = 1, slip = 0): Pick {
    const p = this.people[i]; let top: Pick = { slot: 0, side: 0 }, most = -Infinity;
    for (let side = 0; side < this.halves; side++) for (let s = this.rules.knock && !p.knocked ? -1 : 0; s < p.hand.length; s++) { const v = this.value(i, s, side, nerve) * (1 + slip * (this.r() - 0.5)) - (s < 0 ? 1 : 0); if (v > most) { most = v; top = { slot: s, side: side }; } }
    return top;
  }
  think(i: number): Pick {
    const p = this.people[i], side = Math.floor(this.r() * this.halves), by = (fn: (q: number) => number): Pick => { let at = 0; p.hand.forEach((q, s) => { if (fn(q) > fn(p.hand[at])) at = s; }); return { slot: at, side: side }; }, mine = (q: number): number => p.wish.reduce((a, t) => a + (t < 4 ? FOODS[q].e[t] : 0), 0), nowhere = this.rules.reverse;
    if (p.kind === 'cat' && !nowhere) return by((q) => mine(q) * 10 - weight(q) * 0.1);
    if (p.kind === 'rabbit') return this.rules.knock && !p.knocked && Math.max(...this.seen[side]) >= this.rim - 3 ? { slot: -1, side: side } : by((q) => -weight(q) * 10 + (nowhere ? -1 : 1) * mine(q));
    if (p.kind === 'bear') return { slot: Math.floor(this.r() * p.hand.length), side: side };
    if (p.kind === 'turtle' && this.r() < 0.35) return { slot: Math.floor(this.r() * p.hand.length), side: side };
    if (p.kind === 'fox' && this.round === 0) return by((q) => (mine(q) ? -9 : 0) + weight(q));
    return this.best(i, p.kind === 'magpie' || p.kind === 'pie' ? 1.12 : 1, 0.1);
  }
  /** How much a thing looks like somebody, for those who watch from outside. */
  looks(d: Drop, i: number): number {
    const p = this.people[i], q = d.as < 0 ? FOOD('pudding') : d.as, w = weight(q); let v = 1;
    if (this.rules.special && FOODS[q].id === SPECIAL[p.kind]) v += 1.5;
    if (p.kind === 'rabbit') v *= w <= 1 ? 2.2 : 0.3; if (p.kind === 'cat') v *= w >= 3 ? 1.7 : w === 1 ? 0.6 : 1;
    // What he gave before tells what he likes.
    for (const b of this.log) if (b.who === i && b.round < d.round && b.caught >= 0 && b.food >= 0) for (let t = 0; t < 4; t++) if (FOODS[b.food].e[t] && FOODS[q].e[t]) v *= 1.6;
    return v;
  }
  /** The best guess of somebody who watches; `slip` 1 is blind. */
  guess(i: number, slip = 0.4): { drop: Drop; whom: number; sure: number } | null {
    const all = this.log.filter((d) => d.round === this.round - 1 && d.food >= 0 && d.who !== i && d.caught < 0); let out: { drop: Drop; whom: number; sure: number } | null = null, top = -1;
    for (const d of all) { const v = this.people.map((_, k) => k === i ? 0 : this.looks(d, k)), sum = v.reduce((a, b) => a + b, 0); v.forEach((q, k) => { const s = q / sum * (1 + slip * (this.r() - 0.5)); if (k !== i && s > top) { top = s; out = { drop: d, whom: k, sure: q / sum }; } }); }
    return out;
  }
}
