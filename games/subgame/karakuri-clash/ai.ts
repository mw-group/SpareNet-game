// The computer opponent. It holds the same buttons a player has and sees the fight a little late, later on the
// lower levels, so it can be tricked like a person.

import { KEY, FULL_METER, type Fight, type Fig } from './rules';
import type { MoveId } from './fighters';

interface Skill {
  /** Steps before it notices what the other one does. */
  late: number;
  /** Chances: to block, to pick the right height, to punish, to run on into the next blow, to strike a jumper. */
  guard: number; height: number; punish: number; chain: number; antiAir: number;
  /** Chance to do something each time it makes up its mind, and how many steps that lasts. */
  drive: number; think: number;
  breaks: number; super: number;
}

export const SKILLS: Skill[] = [
  { late: 30, guard: 0.1, height: 0.5, punish: 0.1, chain: 0.05, antiAir: 0.05, drive: 0.3, think: 44, breaks: 0, super: 0.05 },
  { late: 24, guard: 0.3, height: 0.65, punish: 0.25, chain: 0.25, antiAir: 0.2, drive: 0.45, think: 34, breaks: 0.1, super: 0.2 },
  { late: 19, guard: 0.5, height: 0.8, punish: 0.45, chain: 0.5, antiAir: 0.4, drive: 0.6, think: 26, breaks: 0.25, super: 0.45 },
  { late: 15, guard: 0.68, height: 0.9, punish: 0.7, chain: 0.75, antiAir: 0.6, drive: 0.72, think: 20, breaks: 0.45, super: 0.7 },
  { late: 12, guard: 0.82, height: 0.96, punish: 0.9, chain: 0.92, antiAir: 0.8, drive: 0.84, think: 15, breaks: 0.6, super: 0.9 },
];

type Plan = 'wait' | 'near' | 'far' | 'jump' | 'dash' | 'hop' | 'duck';
interface Seen { state: Fig['state']; id: Fig['id']; t: number; x: number; y: number; vx: number; left: number }

/** How a move is entered: direction towards the other one, down, button. */
const HOW: Record<MoveId, [forward: number, down: boolean, button: number]> = {
  light: [0, false, KEY.light], kick: [0, false, KEY.kick], heavy: [0, false, KEY.heavy],
  lowLight: [0, true, KEY.light], lowKick: [0, true, KEY.kick], lowHeavy: [0, true, KEY.heavy],
  airLight: [0, false, KEY.light], airKick: [0, false, KEY.kick], airHeavy: [0, false, KEY.heavy],
  throw: [1, false, KEY.heavy], special: [0, false, KEY.special], special2: [1, false, KEY.special], super: [0, true, KEY.special],
};

export class Brain {
  private seen: Seen[] = [];
  private plan: Plan = 'wait';
  private left = 20;
  private blocking = '';
  private block = false; private right = true;
  private chained = '';
  private queue: number[] = [];
  private seed: number;
  readonly skill: Skill;

  constructor(level: number, seed: number) {
    this.skill = SKILLS[Math.max(0, Math.min(SKILLS.length - 1, Math.round(level)))];
    this.seed = seed >>> 0;
  }

  private luck(): number {
    this.seed = (this.seed + 0x6d2b79f5) >>> 0;
    let z = this.seed;
    z = Math.imul(z ^ (z >>> 15), z | 1);
    z ^= z + Math.imul(z ^ (z >>> 7), z | 61);
    return ((z ^ (z >>> 14)) >>> 0) / 4294967296;
  }

  /** The buttons it holds in this step. */
  keys(fight: Fight, side: 0 | 1): number {
    const me = fight.figs[side], foe = fight.figs[side ? 0 : 1], k = this.skill;
    const m = foe.move;
    this.seen.push({ state: foe.state, id: foe.id, t: foe.t, x: foe.x, y: foe.y, vx: foe.vx, left: m ? m.s + m.a + m.r - foe.t : 0 });
    if (this.seen.length > k.late) this.seen.shift();
    if (fight.phase !== 'fight') { this.queue = []; return 0; }
    const it = this.seen[0], toward = foe.x > me.x ? KEY.right : KEY.left, away = toward === KEY.right ? KEY.left : KEY.right;
    const gap = Math.abs(foe.x - me.x) - (me.def.wide + foe.def.wide) / 2;
    const enter = (id: MoveId): number => { const [f, d, b] = HOW[id]; return (f ? toward : 0) | (d ? KEY.down : 0) | b; };

    // Held: break free now and then.
    if (me.state === 'held') return foe.t === 5 && this.luck() < k.breaks ? KEY.heavy : 0;
    if (this.queue.length) return this.queue.shift()!;

    // A blow that touched may run on into the next one.
    if (me.state === 'attack') {
      const mark = `${me.id}${fight.round}`;
      if (me.touched && me.t < me.move!.s + 6 && this.chained !== mark) {
        this.chained = mark;
        if (this.luck() < k.chain && !me.move!.air) {
          const landed = foe.state === 'hurt' || foe.state === 'fly';
          const next: MoveId | null = me.id === 'light' || me.id === 'lowLight' ? 'kick' : me.id === 'kick' || me.id === 'lowKick' ? 'heavy'
            : me.id === 'heavy' && landed ? (me.meter >= FULL_METER && this.luck() < k.super ? 'super' : me.def.id === 'iwao' ? 'special2' : this.luck() < 0.5 ? 'special' : 'special2') : null;
          if (next) { this.queue = [0]; return enter(next); }
        }
      }
      return 0;
    }
    this.chained = '';
    if (['hurt', 'fly', 'down', 'hold', 'dash', 'hop', 'squat'].includes(me.state)) return away;
    if (me.state === 'air') {
      if (me.vy < 1 && gap < 90 && me.y < 118 && !me.airUsed) return this.luck() < 0.5 ? KEY.heavy : KEY.kick;
      return 0;
    }

    // Something is coming: block it, low or high.
    const danger = this.danger(fight, side, it, gap);
    if (danger) {
      if (danger.mark !== this.blocking) { this.blocking = danger.mark; this.block = this.luck() < k.guard; this.right = this.luck() < k.height; }
      if (this.block) return away | ((danger.low === this.right) ? KEY.down : 0);
    } else if (me.state !== 'guard') this.blocking = '';
    if (me.state === 'guard') return away | (me.low ? KEY.down : 0);

    // He is in the air in front of me.
    if ((it.state === 'air' || it.id.startsWith('air')) && gap < 120 && foe.y > 40 && this.left % 9 === 0 && this.luck() < k.antiAir) {
      const id: MoveId = me.def.id === 'tsubame' ? 'special' : me.def.id === 'hibana' || me.def.id === 'sao' ? 'special2' : 'heavy';
      return this.send(enter(id));
    }
    // He has missed and cannot act yet.
    if (it.state === 'attack' && it.left - k.late > 6 && it.t > 8 && this.left % 7 === 0 && this.luck() < k.punish) {
      const id = this.within(me, gap, me.meter >= FULL_METER && this.luck() < k.super ? ['super', 'heavy', 'kick', 'special2'] : ['heavy', 'lowHeavy', 'kick', 'light', 'special2', 'special']);
      if (id) return this.send(enter(id));
    }

    if (--this.left <= 0) {
      this.left = Math.round(k.think * (0.6 + this.luck() * 0.9));
      const id = this.luck() < k.drive ? this.pick(me, foe, gap) : null;
      if (id) return this.send(enter(id));
      this.plan = this.decide(me, foe, gap);
      if (this.plan === 'jump') { this.queue = [KEY.up | toward, KEY.up | toward, KEY.up | toward, toward, toward]; return KEY.up | toward; }
      if (this.plan === 'dash' || this.plan === 'hop') { const d = this.plan === 'dash' ? toward : away; this.queue = [d, 0, 0, d, d]; return 0; }
    }
    if (this.plan === 'near') return gap < 6 ? 0 : toward;
    if (this.plan === 'far') return away;
    if (this.plan === 'duck') return away | KEY.down;
    return 0;
  }

  private send(keys: number): number { this.queue = [keys, 0]; return keys; }

  /** The first of these moves that reaches him from here. */
  private within(me: Fig, gap: number, ids: MoveId[]): MoveId | null {
    for (const id of ids) {
      const m = me.def.moves[id], way = (m.go ?? []).reduce((n, [a, b, v]) => n + Math.max(0, Math.min(b, m.s) - a) * v, 0);
      const reach = m.grab ? m.reach! : m.box ? m.box[2] - me.def.wide / 2 : m.shot ? 260 : 0;
      if (gap < reach * 0.94 + way) return id;
    }
    return null;
  }

  private pick(me: Fig, foe: Fig, gap: number): MoveId | null {
    const r = this.luck(), full = me.meter >= FULL_METER && this.luck() < this.skill.super * 0.5, up = foe.y > 0;
    if (['down', 'rise', 'fly'].includes(foe.state)) return me.def.id === 'hibana' && gap > 200 && r < 0.5 ? 'special' : null;
    if (full && this.within(me, gap, ['super'])) return 'super';
    if (!up && gap < me.def.moves.throw.reach! && r < 0.3) return 'throw';
    if (me.def.id === 'iwao' && !up && gap < 54 && r < 0.55) return 'special';
    if (me.def.id === 'hibana' && gap > 130) return r < 0.62 ? 'special' : null;
    if (me.def.id === 'sao' && gap > 150 && gap < 260 && r < 0.4) return 'special';
    if (me.def.id !== 'hibana' && gap > 110 && gap < 200 && r < 0.18) return 'special2';
    const near: MoveId[] = r < 0.34 ? ['light', 'lowLight', 'kick', 'heavy'] : r < 0.55 ? ['lowKick', 'kick', 'heavy'] : r < 0.75 ? ['kick', 'heavy'] : r < 0.88 ? ['lowHeavy', 'heavy'] : ['heavy'];
    return this.within(me, gap, near);
  }

  private decide(me: Fig, foe: Fig, gap: number): Plan {
    const r = this.luck(), like = me.def.like - (me.def.wide + foe.def.wide) / 2;
    if (['down', 'rise', 'fly'].includes(foe.state)) return me.def.id === 'hibana' || me.def.id === 'sao' ? (r < 0.6 ? 'far' : 'wait') : 'near';
    if (gap > like + 60) return r < 0.12 ? 'jump' : r < 0.3 ? 'dash' : r < 0.85 ? 'near' : 'wait';
    if (gap < like - 60) return r < 0.4 ? 'far' : r < 0.55 ? 'hop' : r < 0.7 ? 'jump' : 'duck';
    return r < 0.3 ? 'near' : r < 0.45 ? 'far' : r < 0.55 ? 'jump' : r < 0.8 ? 'duck' : 'wait';
  }

  private danger(fight: Fight, side: 0 | 1, it: Seen, gap: number): { mark: string; low: boolean } | null {
    const me = fight.figs[side], foe = fight.figs[side ? 0 : 1];
    for (const s of fight.shots) if (s.owner !== side && s.age > this.skill.late / 2 && Math.abs(s.x - me.x) < 130 && (s.vx > 0) === (me.x > s.x)) return { mark: `s${s.id}`, low: false };
    if (it.state !== 'attack' || !it.id || it.left - this.skill.late < 0) return null;
    const m = foe.def.moves[it.id], way = (m.go ?? []).reduce((n, [a, b, v]) => n + (b - a) * v, 0);
    if (!m.box || gap > m.box[2] - foe.def.wide / 2 + way + 24) return null;
    return { mark: `${it.id}${fight.frame - it.t}`.slice(0, 5), low: m.level === 'low' };
  }
}
