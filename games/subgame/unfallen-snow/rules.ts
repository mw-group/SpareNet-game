// The Unfallen Snow, the rules of a fight. No drawing here, and no chance: every number can be known beforehand.
//
// A round: every foe shows what it is about to do. Each hero acts once, in any order, and one of them may give a
// word ("nobody gets hurt this round"). Then the foes act, and the word is looked at: kept, it is worth knots, and
// knots pay for arts; broken, whoever gave it is shaken for a round. Foes give words too, and can be made to break them.

import { FOES, type FoeDef, type Move } from './foes';
import { GOODS } from './goods';

export type HeroId = 'iori' | 'doran' | 'piri' | 'pell';
export const HERO_IDS: HeroId[] = ['iori', 'doran', 'piri', 'pell'];

/** What a hero carries: names of goods, or ''. */
export interface Gear { weapon: string; coat: string; charm: string }
export interface Member { id: HeroId; gear: Gear }

const BASE: Record<HeroId, { hp: number; up: number; power: number; guard: number }> = {
  iori: { hp: 30, up: 4, power: 7, guard: 5 },
  doran: { hp: 44, up: 6, power: 8, guard: 9 },
  piri: { hp: 32, up: 4, power: 7, guard: 5 },
  pell: { hp: 36, up: 5, power: 6, guard: 6 },
};
export const XP_LEVEL = 10;
export const levelOf = (xp: number): number => 1 + Math.floor(xp / XP_LEVEL);
export const MAX_KNOTS = 6;

export interface Stats { hp: number; power: number; guard: number; knots: number; mend: number; shell: number; word: number }
/** The numbers of a hero with everything worn. */
export function statsOf(m: Member, level: number): Stats {
  const b = BASE[m.id], s: Stats = { hp: b.hp + b.up * (level - 1), power: b.power + (level - 1), guard: b.guard + (level - 1), knots: 0, mend: 0, shell: 0, word: 0 };
  for (const name of [m.gear.weapon, m.gear.coat, m.gear.charm]) {
    const g = GOODS[name];
    if (g?.gives) for (const k of Object.keys(g.gives) as (keyof Stats)[]) s[k] += g.gives[k] ?? 0;
  }
  return s;
}

export type Need = 'foe' | 'ally' | 'none';
export interface Act { id: string; who: HeroId | 'any'; cost: number; need: Need; level: number }
/** Everything a hero can do with his turn. `level` is the party's level from which it is known. */
export const ACTS: Act[] = [
  { id: 'strike', who: 'any', cost: 0, need: 'foe', level: 1 },
  { id: 'guard', who: 'any', cost: 0, need: 'none', level: 1 },
  { id: 'stitch', who: 'iori', cost: 1, need: 'ally', level: 1 },
  { id: 'hold', who: 'iori', cost: 2, need: 'foe', level: 1 },
  { id: 'undo', who: 'iori', cost: 3, need: 'foe', level: 3 },
  { id: 'join', who: 'iori', cost: 2, need: 'none', level: 6 },
  { id: 'cover', who: 'doran', cost: 1, need: 'ally', level: 1 },
  { id: 'drive', who: 'doran', cost: 3, need: 'foe', level: 1 },
  { id: 'bridge', who: 'doran', cost: 2, need: 'none', level: 4 },
  { id: 'point', who: 'piri', cost: 1, need: 'foe', level: 1 },
  { id: 'needles', who: 'piri', cost: 2, need: 'none', level: 1 },
  { id: 'pocket', who: 'piri', cost: 0, need: 'foe', level: 1 },
  { id: 'mail', who: 'pell', cost: 2, need: 'none', level: 1 },
  { id: 'return', who: 'pell', cost: 2, need: 'foe', level: 1 },
  { id: 'express', who: 'pell', cost: 2, need: 'ally', level: 8 },
];
/** The number in the explanation of an act. */
export const amountOf = (id: string, st: Stats): number =>
  Math.round(id === 'stitch' ? 12 + st.power * 1.2 + st.mend : id === 'cover' ? st.guard * 1.6 : id === 'bridge' ? st.guard * 1.1 : id === 'mail' ? 8 + st.power + st.mend : st.guard);
export const actOf = (id: string): Act => ACTS.filter((a) => a.id === id)[0];

export interface Word { id: string; who: HeroId; need: Need; knots: number; /** A story flag that must be set, or must not be. */ flag?: string; not?: string }
export const VOWS: Word[] = [
  { id: 'whole', who: 'iori', need: 'none', knots: 2 },
  { id: 'mine', who: 'iori', need: 'foe', knots: 2 },
  { id: 'tome', who: 'doran', need: 'none', knots: 2 },
  { id: 'stand', who: 'doran', need: 'none', knots: 3, flag: 'doranWord' },
  { id: 'bluff', who: 'piri', need: 'foe', knots: 0 },
  { id: 'back', who: 'piri', need: 'none', knots: 3, flag: 'piriWord' },
  { id: 'arrive', who: 'pell', need: 'none', knots: 1 },
];
export const vowOf = (id: string): Word => VOWS.filter((v) => v.id === id)[0];

export interface Hero {
  id: HeroId; hp: number; max: number; stats: Stats; shield: number; acted: boolean;
  /** The last word was broken: half the strength in this round. */
  shaken: boolean;
  /** Piri keeping her word: away in this round, back with force in the next. */
  away: boolean; sharp: boolean; picked: boolean; bluffAt: number;
}
export interface FoeWord { move: Extract<Move, { k: 'word' }>; left: number; hurt: number }
export interface Foe {
  id: string; def: FoeDef; hp: number; max: number; shield: number; at: number;
  /** What it will do when the round ends; null when it is stunned or resting. */
  plan: Move | null; target: number;
  word: FoeWord | null;
  /** It broke its word: no action in this round, and every blow hurts half as much again. */
  stunned: boolean; open: boolean; held: boolean; fooled: boolean; mirrored: boolean; calmed: boolean;
  /** It has heard the memory once and stopped to think. */
  told: boolean;
}

/** Who something happens to: 0 to 3 is a hero, 10 and up a foe. */
export type Side = number;
export const FOE = 10;
export type Event =
  | { t: 'hit'; from: Side; to: Side; n: number; soaked: number; strong?: boolean }
  | { t: 'miss'; from: Side; to: Side }
  | { t: 'heal'; to: Side; n: number }
  | { t: 'shield'; to: Side; n: number }
  | { t: 'knots'; n: number; from: Side }
  | { t: 'down'; who: Side }
  | { t: 'act'; who: Side; id: string; to: Side }
  | { t: 'vow'; who: Side; id: string; to: Side }
  | { t: 'kept'; who: Side; id: string }
  | { t: 'broken'; who: Side; id: string }
  | { t: 'foevow'; who: Side }
  | { t: 'foekept'; who: Side }
  | { t: 'foebroken'; who: Side }
  | { t: 'mark'; who: Side; what: 'held' | 'open' | 'fooled' | 'mirrored' | 'joined' | 'again' | 'away' | 'back' | 'steal' }
  | { t: 'calm'; who: Side }
  | { t: 'rest'; who: Side }
  | { t: 'round' };

export interface FightOpts {
  level: number;
  /** Strength of the foes' blows. */
  force: number;
  /** Story flags that open words, and the memories found. */
  has(flag: string): boolean;
  /** Without the cord there are no words and no knots. */
  cordless?: boolean;
}

export class Battle {
  heroes: Hero[];
  foes: Foe[];
  knots = 0;
  round = 1;
  vow: { id: string; who: number; to: Side; hurt: boolean; done: boolean } | null = null;
  over: '' | 'won' | 'lost' = '';
  joined = 0;
  /** The healing Pell has sent on its way. */
  private parcel = 0;
  opts: FightOpts;
  private out: Event[] = [];

  constructor(party: Member[], foes: string[], opts: FightOpts) {
    this.opts = opts;
    this.heroes = party.map((m) => {
      const s = statsOf(m, opts.level);
      return { id: m.id, hp: s.hp, max: s.hp, stats: s, shield: s.shell, acted: false, shaken: false, away: false, sharp: false, picked: false, bluffAt: -9 };
    });
    this.foes = foes.map((id) => ({ id: id, def: FOES[id], hp: FOES[id].hp, max: FOES[id].hp, shield: 0, at: 0, plan: null, target: 0, word: null, stunned: false, open: false, held: false, fooled: false, mirrored: false, calmed: false, told: false }));
    if (!opts.cordless) this.knots = Math.min(MAX_KNOTS, 1 + this.heroes.reduce((n, h) => n + h.stats.knots, 0));
    this.plan();
  }

  copy(): Battle {
    const b = Object.create(Battle.prototype) as Battle;
    Object.assign(b, this);
    b.heroes = this.heroes.map((h) => ({ ...h }));
    b.foes = this.foes.map((f) => ({ ...f, word: f.word ? { ...f.word } : null }));
    b.vow = this.vow ? { ...this.vow } : null;
    b.out = [];
    return b;
  }

  // ───────── what can be seen ─────────

  up(i: number): boolean { const h = this.heroes[i]; return !!h && h.hp > 0; }
  living(): number[] { return this.heroes.map((_, i) => i).filter((i) => this.up(i) && !this.heroes[i].away); }
  standing(): number[] { return this.foes.map((_, i) => i).filter((i) => this.foes[i].hp > 0 && !this.foes[i].calmed); }
  ready(i: number): boolean { return this.up(i) && !this.heroes[i].acted && !this.over; }

  acts(i: number): { act: Act; ok: boolean }[] {
    const h = this.heroes[i];
    return ACTS.filter((a) => (a.who === 'any' || a.who === h.id) && a.level <= this.opts.level && !(this.opts.cordless && a.cost > 0))
      .map((a) => ({ act: a, ok: this.ready(i) && this.knots >= a.cost && !(a.id === 'pocket' && h.picked) && !(a.id === 'join' && this.standing().length < 2) }));
  }

  vows(i: number): { vow: Word; ok: boolean }[] {
    if (this.opts.cordless) return [];
    const h = this.heroes[i];
    return VOWS.filter((v) => v.who === h.id && (!v.flag || this.opts.has(v.flag)))
      .map((v) => ({ vow: v, ok: !this.vow && this.ready(i) && this.sensible(v, i) }));
  }
  /** A word that cannot fail, or cannot mean anything, is not offered. */
  private sensible(v: Word, i: number): boolean {
    if (v.id === 'bluff') return this.round - this.heroes[i].bluffAt >= 3 && this.foes.some((f) => f.hp > 0 && !f.calmed && f.plan?.k === 'hit' && f.plan.at !== 'all');
    if (v.id === 'whole' || v.id === 'tome' || v.id === 'stand' || v.id === 'arrive') return this.threat().length > 0;
    return true;
  }

  /** The blows announced for this round: foe, hero (-1 all) and strength. */
  threat(): { foe: number; to: number; n: number }[] {
    const out: { foe: number; to: number; n: number }[] = [];
    this.foes.forEach((f, k) => {
      if (f.hp <= 0 || f.calmed || f.fooled) return;
      if (f.plan?.k === 'hit') out.push({ foe: k, to: f.plan.at === 'all' ? -1 : this.aim(k), n: this.blow(k) });
      if (f.word && f.word.left <= 1 && f.word.move.then.all) out.push({ foe: k, to: -1, n: Math.round(f.word.move.then.all * this.opts.force) });
    });
    return out;
  }
  /** Whom a foe's blow will reach as things stand. */
  aim(k: number): number {
    const v = this.vow;
    if (v && (v.id === 'tome' || v.id === 'stand') && this.up(v.who)) return v.who;
    const f = this.foes[k];
    if (this.up(f.target) && !this.heroes[f.target].away) return f.target;
    return this.living()[0] ?? 0;
  }
  /** How strong a foe's blow is as things stand. */
  blow(k: number): number {
    const f = this.foes[k];
    if (f.plan?.k !== 'hit') return 0;
    return Math.max(1, Math.round(f.plan.n * this.opts.force * (f.held ? 0.5 : 1)));
  }
  private strength(i: number): number {
    const h = this.heroes[i];
    return h.stats.power * (h.shaken ? 0.5 : 1) * (h.sharp ? 2.5 : 1);
  }
  /** What an act would take from this foe, before its shield. */
  force(i: number, id: string, k: number): number {
    const times: Record<string, number> = { strike: 1, undo: 3, drive: 2.4, point: 0.8, needles: 1.1, pocket: 0.5 };
    const f = this.foes[k];
    if (!times[id]) return 0;
    let n = this.strength(i) * times[id];
    if (f.open || f.stunned) n *= 1.5;
    return Math.max(1, Math.round(n));
  }

  // ───────── what is done ─────────

  private hurtFoe(from: Side, k: number, n: number, strong = false, linked = false): void {
    const f = this.foes[k];
    if (f.hp <= 0 || f.calmed) return;
    const soaked = Math.min(f.shield, n);
    f.shield -= soaked;
    const real = Math.min(f.hp, n - soaked);
    f.hp -= real;
    this.out.push({ t: 'hit', from: from, to: FOE + k, n: real, soaked: soaked, strong: strong });
    if (f.word) {
      f.word.hurt += real;
      if (f.hp > 0 && f.word.hurt >= f.word.move.want) {
        f.word = null;
        f.stunned = true;
        f.plan = null;
        this.out.push({ t: 'foebroken', who: FOE + k });
      }
    }
    if (f.hp <= 0) {
      this.out.push({ t: 'down', who: FOE + k });
      const v = this.vow;
      if (v && !v.done && v.id === 'mine' && v.to === FOE + k) this.keep();
    }
    if (this.joined > 0 && !linked && real > 1) for (const o of this.standing()) if (o !== k) this.hurtFoe(from, o, Math.round(real / 2), false, true);
    this.look();
  }

  private hurtHero(from: Side, i: number, n: number): void {
    const h = this.heroes[i];
    if (h.hp <= 0 || h.away) return;
    const soaked = Math.min(h.shield, n);
    h.shield -= soaked;
    const real = Math.min(h.hp, n - soaked);
    h.hp -= real;
    if (real > 0 && this.vow && (this.vow.id !== 'arrive' || this.vow.who === i)) this.vow.hurt = true;
    this.out.push({ t: 'hit', from: from, to: i, n: real, soaked: soaked, strong: real >= h.max * 0.35 });
    if (h.hp <= 0) this.out.push({ t: 'down', who: i });
  }

  private heal(i: number, n: number): void {
    const h = this.heroes[i];
    if (h.hp <= 0) return;
    const real = Math.min(h.max - h.hp, Math.round(n));
    h.hp += real;
    this.out.push({ t: 'heal', to: i, n: real });
  }
  private cover(i: number, n: number): void {
    this.heroes[i].shield += Math.round(n);
    this.out.push({ t: 'shield', to: i, n: Math.round(n) });
  }
  private gain(n: number, from: Side): void {
    const was = this.knots;
    this.knots = Math.max(0, Math.min(MAX_KNOTS, this.knots + n));
    if (this.knots !== was) this.out.push({ t: 'knots', n: this.knots - was, from: from });
  }
  private look(): void {
    if (!this.over && !this.standing().length) this.over = 'won';
    if (!this.over && !this.heroes.some((h) => h.hp > 0)) this.over = 'lost';
  }
  private take(): Event[] { const e = this.out; this.out = []; return e; }

  /** One hero's act. `to` is a hero (0 to 3) or a foe (10 and up). Null when it cannot be done. */
  do(i: number, id: string, to: Side = 0): Event[] | null {
    const a = this.acts(i).filter((x) => x.act.id === id)[0];
    if (!a?.ok) return null;
    const need = a.act.need, k = to - FOE;
    if (need === 'foe' && this.standing().indexOf(k) < 0) return null;
    if (need === 'ally' && !(to < FOE && this.up(to))) return null;
    if (id === 'express' && (to === i || !this.heroes[to].acted)) return null;
    const h = this.heroes[i], s = h.stats;
    h.acted = true;
    if (a.act.cost) this.gain(-a.act.cost, i);
    this.out.push({ t: 'act', who: i, id: id, to: to });
    if (id === 'strike' || id === 'undo' || id === 'drive' || id === 'point' || id === 'pocket') {
      const n = this.force(i, id, k), f = this.foes[k];
      if (id === 'point') { f.open = true; this.out.push({ t: 'mark', who: to, what: 'open' }); }
      this.hurtFoe(i, k, n, id === 'undo' || id === 'drive');
      if (id === 'pocket') { h.picked = true; this.out.push({ t: 'mark', who: to, what: 'steal' }); if (this.opts.cordless !== true) this.gain(1, i); }
      if (id === 'drive' && f.word && f.hp > 0) f.word.left++;
      h.sharp = false;
    } else if (id === 'needles') {
      for (const o of this.standing()) this.hurtFoe(i, o, this.force(i, id, o), false, true);
      h.sharp = false;
    } else if (id === 'guard') this.cover(i, s.guard * (h.shaken ? 0.5 : 1));
    else if (id === 'stitch') this.heal(to, 12 + s.power * 1.2 + s.mend);
    else if (id === 'hold') { this.foes[k].held = true; this.out.push({ t: 'mark', who: to, what: 'held' }); this.hurtFoe(i, k, this.force(i, 'pocket', k)); }
    else if (id === 'join') { this.joined = 2; for (const o of this.standing()) this.out.push({ t: 'mark', who: FOE + o, what: 'joined' }); }
    else if (id === 'cover') this.cover(to, s.guard * 1.6);
    else if (id === 'bridge') for (const o of this.living()) this.cover(o, s.guard * 1.1);
    else if (id === 'mail') for (const o of this.living()) this.heal(o, 8 + s.power + s.mend);
    else if (id === 'return') { this.foes[k].mirrored = true; this.out.push({ t: 'mark', who: to, what: 'mirrored' }); }
    else if (id === 'express') { this.heroes[to].acted = false; this.out.push({ t: 'mark', who: to, what: 'again' }); }
    this.look();
    return this.take();
  }

  /** One hero gives a word for this round. It does not cost the turn. */
  give(i: number, id: string, to: Side = 0): Event[] | null {
    const v = this.vows(i).filter((x) => x.vow.id === id)[0];
    if (!v?.ok) return null;
    if (v.vow.need === 'foe' && this.standing().indexOf(to - FOE) < 0) return null;
    this.vow = { id: id, who: i, to: to, hurt: false, done: false };
    this.out.push({ t: 'vow', who: i, id: id, to: to });
    const h = this.heroes[i];
    if (id === 'bluff') {
      const f = this.foes[to - FOE];
      h.bluffAt = this.round;
      this.vow.done = true;
      if (f.plan?.k === 'hit' && f.plan.at !== 'all') { f.fooled = true; this.out.push({ t: 'mark', who: to, what: 'fooled' }); }
    }
    if (id === 'back') { h.away = true; h.acted = true; this.out.push({ t: 'mark', who: i, what: 'away' }); }
    return this.take();
  }

  /** A thing out of the bag; it takes the hero's turn. */
  use(i: number, name: string, to: Side): Event[] | null {
    const g = GOODS[name];
    if (!this.ready(i) || !g?.use) return null;
    const u = g.use;
    if (u.raise ? !(this.heroes[to] && this.heroes[to].hp <= 0) : u.heal && !this.up(to)) return null;
    this.heroes[i].acted = true;
    this.out.push({ t: 'act', who: i, id: 'item', to: to });
    if (u.raise) { this.heroes[to].hp = Math.round(this.heroes[to].max * u.raise); this.out.push({ t: 'heal', to: to, n: this.heroes[to].hp }); }
    if (u.heal) this.heal(to, u.heal);
    if (u.all) for (const o of this.living()) this.heal(o, u.all);
    if (u.knots) this.gain(u.knots, i);
    if (u.shell) for (const o of this.living()) this.cover(o, u.shell);
    return this.take();
  }

  /** Whether a memory can be told to this foe, and whether it is worn enough to listen to the end. */
  memory(k: number): '' | 'listens' | 'rests' {
    const f = this.foes[k], m = f.def.memory;
    if (!m || f.hp <= 0 || f.calmed || !this.opts.has(m)) return '';
    return f.hp <= f.max / 2 ? 'rests' : f.told ? '' : 'listens';
  }
  /** Tell a foe what it has forgotten. Worn enough, it comes to rest; otherwise it stops to think for this round. */
  tell(i: number, k: number): Event[] | null {
    const how = this.memory(k), f = this.foes[k];
    if (!how || !this.ready(i) ) return null;
    f.told = true;
    this.heroes[i].acted = true;
    this.out.push({ t: 'act', who: i, id: 'tell', to: FOE + k });
    if (how === 'rests') { f.calmed = true; f.word = null; f.plan = null; this.out.push({ t: 'calm', who: FOE + k }); const v = this.vow; if (v && v.id === 'mine' && v.to === FOE + k && !v.done) this.keep(); }
    else { f.stunned = true; f.plan = null; f.word = null; this.out.push({ t: 'foebroken', who: FOE + k }); }
    this.look();
    return this.take();
  }

  private keep(): void {
    const v = this.vow;
    if (!v || v.done) return;
    v.done = true;
    this.out.push({ t: 'kept', who: v.who, id: v.id });
    this.gain(vowOf(v.id).knots + this.heroes[v.who].stats.word, v.who);
  }

  /** The foes act, then the word is looked at, then the next round begins. */
  end(): Event[] {
    if (this.over) return [];
    for (const k of this.standing()) {
      if (this.over) break;
      this.foeActs(k);
      this.look();
    }
    // Words of the foes come true, or come closer.
    if (!this.over) for (const k of this.standing()) {
      const f = this.foes[k];
      if (!f.word) continue;
      if (--f.word.left > 0) continue;
      const then = f.word.move.then;
      f.word = null;
      this.out.push({ t: 'foekept', who: FOE + k });
      if (then.all) for (const i of this.living()) this.hurtHero(FOE + k, i, Math.round(then.all * this.opts.force));
      if (then.heal) { const n = Math.min(f.max - f.hp, then.heal); f.hp += n; this.out.push({ t: 'heal', to: FOE + k, n: n }); }
      if (then.knots) this.gain(-then.knots, FOE + k);
      this.look();
      if (this.over) break;
    }
    const v = this.vow;
    for (const h of this.heroes) h.shaken = false;
    if (v && !v.done && !this.over) {
      const h = this.heroes[v.who];
      const ok = v.id === 'whole' ? !v.hurt : v.id === 'mine' ? false : v.id === 'arrive' ? !v.hurt && h.hp > 0
        : v.id === 'back' ? this.heroes.every((x) => x.hp > 0) : h.hp > 0;
      if (ok) {
        this.keep();
        if (v.id === 'arrive') this.parcel = 10 + h.stats.power + h.stats.mend;
      } else {
        v.done = true;
        this.out.push({ t: 'broken', who: v.who, id: v.id });
        h.shaken = true;
        this.gain(-1, v.who);
      }
    }
    if (this.over) return this.take();
    this.round++;
    this.vow = null;
    this.joined = Math.max(0, this.joined - 1);
    this.out.push({ t: 'round' });
    this.heroes.forEach((h, i) => {
      h.acted = false;
      h.shield = h.stats.shell;
      if (h.away) { h.away = false; h.sharp = true; this.out.push({ t: 'mark', who: i, what: 'back' }); }
    });
    for (const f of this.foes) { f.open = f.held = f.fooled = f.mirrored = false; if (f.plan?.k !== 'guard') f.shield = 0; }
    if (this.parcel) { for (const i of this.living()) this.heal(i, this.parcel); this.parcel = 0; }
    this.plan();
    return this.take();
  }

  private foeActs(k: number): void {
    const f = this.foes[k], p = f.plan;
    if (f.stunned || !p) { this.out.push({ t: 'rest', who: FOE + k }); return; }
    if (p.k === 'hit') {
      const n = this.blow(k), all = p.at === 'all';
      if (f.fooled) { this.out.push({ t: 'miss', from: FOE + k, to: this.vow?.who ?? 0 }); return; }
      if (f.mirrored) { this.hurtFoe(FOE + k, k, n * (all ? 2 : 1), true); return; }
      const v = this.vow;
      // "This one stands": whoever says it takes every blow, even those meant for all.
      if (all && !(v?.id === 'stand')) { for (const i of this.living()) this.hurtHero(FOE + k, i, n); return; }
      this.hurtHero(FOE + k, this.aim(k), n);
    } else if (p.k === 'word') {
      f.word = { move: p, left: p.rounds, hurt: 0 };
      this.out.push({ t: 'foevow', who: FOE + k });
    } else if (p.k === 'guard') { f.shield += p.n; this.out.push({ t: 'shield', to: FOE + k, n: p.n }); }
    else if (p.k === 'mend') {
      // The weakest of them is mended.
      const o = this.standing().sort((a, b) => this.foes[a].hp / this.foes[a].max - this.foes[b].hp / this.foes[b].max)[0];
      const g = this.foes[o], n = Math.min(g.max - g.hp, p.n);
      g.hp += n;
      this.out.push({ t: 'heal', to: FOE + o, n: n });
    } else if (p.k === 'snag') this.gain(-p.n, FOE + k);
  }

  /** Every foe makes up its mind for the round that begins. */
  private plan(): void {
    this.foes.forEach((f, k) => {
      if (f.hp <= 0 || f.calmed) { f.plan = null; return; }
      if (f.stunned) { f.stunned = false; f.open = false; }
      const list = f.def.moves;
      let m = list[f.at++ % list.length];
      // While a word is running no second one is given.
      if (f.word && m.k === 'word') m = list[f.at++ % list.length];
      f.plan = m;
      if (m.k === 'hit' && m.at !== 'all') {
        const l = this.living();
        const by = (dir: number): number => [...l].sort((a, b) => dir * (this.heroes[a].hp - this.heroes[b].hp) || a - b)[0];
        f.target = m.at === 'weak' ? by(1) : m.at === 'strong' ? by(-1) : l[(this.round - 1 + k) % l.length];
      }
    });
  }
}
