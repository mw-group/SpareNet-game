// The Lost-Property Tower: the rules, without any drawing. check-tower.mjs plays them.
//
// Nothing is left to chance: a fight always ends the same way, so its cost can be read before it begins.

import { BEASTS, type Beast } from './beasts';
import { ZONES, type Floor } from './floors';

export const COLS = 9;
export const ROWS = 11;
export const CELLS = COLS * ROWS;
export type Level = 0 | 1 | 2;
export type Good = 'atk' | 'def' | 'hp';

export type What =
  | { kind: 'wall' | 'floor' | 'up' | 'down' | 'gate' | 'crack' | 'moth' | 'lantern' | 'sword' | 'shield' | 'button' | 'feather' | 'letter' }
  | { kind: 'key' | 'door'; color: 0 | 1 | 2 }
  | { kind: 'gem'; good: 'atk' | 'def' }
  | { kind: 'bottle'; large: boolean }
  | { kind: 'folk'; who: string }
  | { kind: 'beast'; beast: Beast };

export interface Hero { hp: number; atk: number; def: number; gold: number; light: number; keys: [number, number, number] }
export interface State extends Hero {
  floor: number; cell: number;
  /** Everything taken, opened or beaten, as floor * CELLS + cell. */
  gone: number[];
  level: Level;
  /** How often something was bought from Auntie Moth and from the lantern. */
  bought: number; lit: number;
  /** The highest floor seen; the feather flies to all below. */
  top: number;
  feather: boolean;
  buttons: number;
  letters: number[];
  /** What was said to whom, and other things of the story. */
  told: Record<string, number>;
  steps: number; beaten: number; time: number;
}

/** What a level changes: how hard the monsters hit and how much they stand. */
export const LEVELS: { hit: number; hold: number; hp: number }[] = [{ hit: 0.88, hold: 0.9, hp: 380 }, { hit: 1, hold: 1, hp: 300 }, { hit: 1.04, hold: 1.02, hp: 260 }];
/** Everybody climbs at this level; the others are for check-tower.mjs. */
export const LEVEL: Level = 1;
const START = { atk: 10, def: 6 };

export interface Place { zone: number; plan: What[]; def: Floor }
export const TOWER: Place[] = [];
export const START_CELL = { at: 0 };

ZONES.forEach((z, zone) => z.floors.forEach((f) => {
  const plan: What[] = [];
  f.plan.join('').split('').forEach((c, i) => plan.push(read(c, i)));
  if (plan.length !== CELLS) throw new Error('floor ' + (TOWER.length + 1) + ' has ' + plan.length + ' cells');
  TOWER.push({ zone: zone, plan: plan, def: f });
  function read(c: string, i: number): What {
    if (c === '@') { START_CELL.at = i; return { kind: 'floor' }; }
    if (c >= '1' && c <= '9') return { kind: 'beast', beast: BEASTS[z.beasts[+c - 1]] };
    const k = 'ygv'.indexOf(c), d = 'YGV'.indexOf(c);
    if (k >= 0) return { kind: 'key', color: k as 0 | 1 | 2 };
    if (d >= 0) return { kind: 'door', color: d as 0 | 1 | 2 };
    if (f.folk?.[c]) return { kind: 'folk', who: f.folk[c] };
    switch (c) {
      case '#': return { kind: 'wall' }; case '.': return { kind: 'floor' }; case '<': return { kind: 'down' }; case '>': return { kind: 'up' };
      case 'I': return { kind: 'gate' }; case '%': return { kind: 'crack' }; case 'M': return { kind: 'moth' }; case 'L': return { kind: 'lantern' };
      case 'S': return { kind: 'sword' }; case 'D': return { kind: 'shield' }; case 'o': return { kind: 'button' }; case 'f': return { kind: 'feather' };
      case 'n': return { kind: 'letter' }; case 'r': return { kind: 'gem', good: 'atk' }; case 'b': return { kind: 'gem', good: 'def' };
      case 'p': return { kind: 'bottle', large: false }; case 'P': return { kind: 'bottle', large: true }; case 'B': return { kind: 'beast', beast: BEASTS[z.lord] };
      default: throw new Error('unknown sign ' + c + ' on floor ' + (TOWER.length + 1));
    }
  }
}));

/** How much the things of a zone give. */
export const gem = (zone: number): number => [2, 3, 4, 5, 6][zone];
export const bottle = (zone: number, large: boolean): number => [30, 60, 90, 130, 180][zone] * (large ? 3 : 1);
export const blade = (zone: number): number => [6, 10, 15, 21, 28][zone];

/** Auntie Moth sells for gold and grows dearer; the lantern asks for light, always the same. */
export const mothPrice = (n: number): number => 20 + 8 * n;
export const mothGives = (good: Good, zone: number): number => (good === 'hp' ? [70, 130, 200, 280, 380][zone] : gem(zone) + 1);
export const lanternPrice = (zone: number): number => [18, 34, 60, 95, 140][zone];
export const lanternGives = (good: Good, zone: number): number => (good === 'hp' ? [80, 150, 230, 320, 430][zone] : gem(zone));

/** A monster as strong as the level makes it. */
export function grown(b: Beast, level: Level): Beast {
  const l = LEVELS[level];
  return { ...b, hp: Math.round(b.hp * l.hold), atk: Math.round(b.atk * l.hit) };
}

export interface Fight { /** What the hero loses; Infinity when he cannot even scratch it. */ loss: number; /** The hero's blows. */ blows: number; hit: number; /** The monster's blows and what each costs. */ back: number; hurt: number }
export function fight(h: Hero, b: Beast, level: Level): Fight {
  const m = grown(b, level), hit = h.atk - m.def;
  const hurt = Math.max(0, m.atk - (m.trait === 'sharp' ? h.def >> 1 : h.def)) * (m.trait === 'twice' ? 2 : 1);
  if (hit <= 0) return { loss: Infinity, blows: 0, hit: 0, back: 0, hurt: hurt };
  const blows = Math.ceil(m.hp / hit), back = blows - 1 + (m.trait === 'quick' ? 1 : 0);
  return { loss: back * hurt, blows: blows, hit: hit, back: back, hurt: hurt };
}
/** How much attack is missing to need one blow less, or to scratch it at all. */
export function nextHit(h: Hero, b: Beast, level: Level): number {
  const m = grown(b, level), f = fight(h, b, level);
  if (!f.blows) return m.def + 1 - h.atk;
  return f.blows === 1 ? 0 : Math.ceil(m.hp / (f.blows - 1)) + m.def - h.atk;
}

export function begin(level = LEVEL): State {
  return {
    ...START, hp: LEVELS[level].hp, gold: 0, light: 0, keys: [0, 0, 0], floor: 0, cell: START_CELL.at, gone: [], level: level, bought: 0, lit: 0, top: 0,
    feather: false, buttons: 0, letters: [], told: {}, steps: 0, beaten: 0, time: 0,
  };
}
export const copy = (s: State): State => ({ ...s, keys: [...s.keys], gone: [...s.gone], letters: [...s.letters], told: { ...s.told } });

/** One move of the hero, told to the picture. */
export type Event =
  | { kind: 'bump' | 'step' | 'poor' }
  | { kind: 'need'; color: number } | { kind: 'open'; color: number } | { kind: 'break' } | { kind: 'take'; what: What; amount: number }
  | { kind: 'fight'; beast: Beast; result: Fight; cell: number; won: boolean; gates: number[] }
  | { kind: 'talk'; who: string } | { kind: 'stairs'; to: number } | { kind: 'shut' };

/** What stands in a cell for this hero: the Demon King strikes more weakly at somebody who knows his name. */
const SHAKEN: What[] = [];
export function meets(w: What, told: Record<string, number>): What {
  if (w.kind !== 'beast' || w.beast.id !== 'gloam' || !told.name) return w;
  return (SHAKEN[0] ??= { kind: 'beast', beast: { ...w.beast, atk: Math.round(w.beast.atk * 0.85) } });
}

export class Game {
  s: State;
  private gone: Set<number>;
  constructor(s: State) { this.s = s; this.gone = new Set(s.gone); }

  /** What stands in a cell now. */
  at(floor: number, cell: number): What {
    const w = TOWER[floor].plan[cell];
    return this.gone.has(floor * CELLS + cell) ? FLOOR : meets(w, this.s.told);
  }
  here(cell: number): What { return this.at(this.s.floor, cell); }
  get zone(): number { return TOWER[this.s.floor].zone; }
  private remove(cell: number): void { const id = this.s.floor * CELLS + cell; this.gone.add(id); this.s.gone.push(id); }

  /** Goes to the cell beside the hero, or does what has to be done there. `across`: he walks on, so stairs are only stepped over. */
  go(cell: number, across = false): Event {
    const { s } = this, w = this.here(cell);
    const step = (): void => { s.cell = cell; s.steps++; };
    switch (w.kind) {
      case 'wall': return { kind: 'bump' };
      case 'floor': step(); return { kind: 'step' };
      case 'up': case 'down': {
        if (across) { step(); return { kind: 'step' }; }
        const to = s.floor + (w.kind === 'up' ? 1 : -1);
        if (!TOWER[to]) return { kind: 'shut' };
        s.steps++; this.enter(to, w.kind === 'up' ? 'down' : 'up');
        return { kind: 'stairs', to: to };
      }
      case 'crack': this.remove(cell); return { kind: 'break' };
      case 'gate': return { kind: 'shut' };
      case 'door':
        if (!s.keys[w.color]) return { kind: 'need', color: w.color };
        s.keys[w.color]--; this.remove(cell);
        return { kind: 'open', color: w.color };
      case 'moth': case 'lantern': return { kind: 'talk', who: w.kind };
      case 'folk': return { kind: 'talk', who: w.who };
      case 'beast': {
        const f = fight(s, w.beast, s.level);
        if (f.loss >= s.hp) return { kind: 'fight', beast: w.beast, result: f, cell: cell, won: false, gates: [] };
        s.hp -= f.loss; s.gold += w.beast.gold; s.light += w.beast.light; s.beaten++;
        if (w.beast.lord) s.told[w.beast.id] = 1;
        this.remove(cell);
        const gates: number[] = [], guards = TOWER[s.floor].def.guards;
        if (guards?.every((g) => this.here(g).kind === 'floor')) TOWER[s.floor].plan.forEach((p, i) => { if (p.kind === 'gate' && this.here(i).kind === 'gate') { this.remove(i); gates.push(i); } });
        return { kind: 'fight', beast: w.beast, result: f, cell: cell, won: true, gates: gates };
      }
      default: {
        const amount = this.take(w);
        this.remove(cell); step();
        return { kind: 'take', what: w, amount: amount };
      }
    }
  }

  /** Sets the hero on a floor, beside the stairs he came by. */
  enter(floor: number, stairs: 'up' | 'down'): void {
    const { s } = this;
    s.floor = floor; s.top = Math.max(s.top, floor);
    const at = TOWER[floor].plan.findIndex((w) => w.kind === stairs);
    s.cell = at < 0 ? START_CELL.at : at;
  }

  private take(w: What): number {
    const { s } = this, z = this.zone;
    switch (w.kind) {
      case 'key': s.keys[w.color]++; return 1;
      case 'gem': s[w.good] += gem(z); return gem(z);
      case 'bottle': { const n = bottle(z, w.large); s.hp += n; return n; }
      case 'sword': s.atk += blade(z); return blade(z);
      case 'shield': s.def += blade(z); return blade(z);
      case 'button': s.buttons++; return s.buttons;
      case 'feather': s.feather = true; return 1;
      case 'letter': s.letters.push(s.floor); return 1;
      default: return 0;
    }
  }

  buy(from: 'moth' | 'lantern', good: Good): boolean {
    const { s } = this, z = this.zone;
    if (from === 'moth') {
      const p = mothPrice(s.bought);
      if (s.gold < p) return false;
      s.gold -= p; s.bought++; s[good] += mothGives(good, z);
    } else {
      const p = lanternPrice(z);
      if (s.light < p) return false;
      s.light -= p; s.lit++; s[good] += lanternGives(good, z);
    }
    return true;
  }

  /** The king's key at the gate. */
  gift(): void { this.s.keys[0]++; }

  /** The shortest way to a cell over free floor and past nothing that must be fought or opened; null when there is none. */
  way(to: number): number[] | null {
    const { s } = this, from: number[] = Array(CELLS).fill(-1), queue = [s.cell];
    from[s.cell] = s.cell;
    for (let n = 0; n < queue.length; n++) {
      const c = queue[n];
      if (c === to) break;
      if (c !== s.cell && !/^(floor|up|down)$/.test(this.here(c).kind) && !takes(this.here(c))) continue;
      for (const d of beside(c)) if (from[d] < 0 && this.here(d).kind !== 'wall') { from[d] = c; queue.push(d); }
    }
    if (from[to] < 0) return null;
    const path: number[] = [];
    for (let c = to; c !== s.cell; c = from[c]) path.unshift(c);
    return path;
  }
}
const FLOOR: What = { kind: 'floor' };

/** Things picked up in passing. */
export const takes = (w: What): boolean => /^(key|gem|bottle|sword|shield|button|feather|letter)$/.test(w.kind);

export const beside = (c: number): number[] => {
  const x = c % COLS, l: number[] = [];
  if (c >= COLS) l.push(c - COLS);
  if (c < CELLS - COLS) l.push(c + COLS);
  if (x) l.push(c - 1);
  if (x < COLS - 1) l.push(c + 1);
  return l;
};
