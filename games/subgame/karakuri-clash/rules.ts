// The rules of a fight, without pictures or sound. One step is 1/60 second. The same inputs always give the same
// fight, so test players can measure the balance and two machines can play one fight from their inputs alone.
//
// Pixels, x to the right, y up from the floor (0). The stage is centred on x = 0.

import { FIGHTERS, type FighterDef, type Move, type MoveId } from './fighters';

export const STAGE = 560;
/** The two never stand further apart than this, so both stay on the screen. */
export const FAR = 800;
export const ROUND_FRAMES = 60 * 60;
export const FULL_HP = 1000;
export const FULL_METER = 100;

/** Buttons held in one step, as bits. */
export const KEY = { left: 1, right: 2, up: 4, down: 8, light: 16, heavy: 32, kick: 64, special: 128 } as const;
const BUTTONS = KEY.light | KEY.heavy | KEY.kick | KEY.special;

export type State =
  | 'stand' | 'walk' | 'back' | 'crouch' | 'squat' | 'air' | 'dash' | 'hop' | 'attack' | 'guard' | 'hurt'
  | 'fly' | 'down' | 'rise' | 'hold' | 'held' | 'win' | 'lose';

export interface Fig {
  def: FighterDef;
  x: number; y: number; vx: number; vy: number;
  /** 1 looks to the right, -1 to the left. */
  face: 1 | -1;
  state: State;
  /** Steps since the state began. */
  t: number;
  move: Move | null;
  id: MoveId | '';
  /** Hits this attack has already landed or had blocked. */
  hits: number;
  /** The attack has touched the other one: it may now run on into a stronger one. */
  touched: boolean;
  hp: number;
  /** Health lost in the running combo is shown by this slower value. */
  shown: number;
  meter: number;
  stun: number;
  low: boolean;
  /** Hits taken in the running combo, and their damage. */
  combo: number; comboDamage: number;
  wins: number;
  /** Knocked upwards once in this combo already. */
  lifted: boolean;
  /** Pushed back over the next steps. */
  slide: number;
  keys: number; last: number;
  /** A pressed button waits a few steps for its chance. */
  want: number; wantAge: number;
  tapDir: number; tapAge: number;
  /** An unblocked throw takes this long; the other may break it. */
  throwing: Move | null;
  /** Steps in which nothing can hit it, after getting up. */
  safe: number;
  airUsed: boolean;
}

export interface Shot { id: number; owner: 0 | 1; x: number; y: number; vx: number; vy: number; age: number; hits: number; gap: number; move: Move; dead: boolean }

/** What happened in a step, for sound and light. */
export interface Happening {
  kind: 'hit' | 'guard' | 'swing' | 'jump' | 'land' | 'dash' | 'throw' | 'break' | 'slam' | 'shot' | 'burst' | 'clash' | 'super' | 'ko' | 'round' | 'fight' | 'time' | 'over' | 'rise';
  x: number; y: number;
  side: 0 | 1;
  power: number;
  move?: Move;
  /** Hits in the combo so far. */
  combo?: number;
}

/** A whole fight at one step, see Fight.save(). */
export interface Moment {
  figs: [Fig, Fig]; shots: Shot[]; phase: Phase;
  t: number; clock: number; round: number; stop: number; winner: 0 | 1 | 2 | null; frame: number; nextShot: number;
}

export type Phase = 'intro' | 'fight' | 'ko' | 'over';

const FREE: State[] = ['stand', 'walk', 'back', 'crouch'];
const LIGHT_ORDER: Partial<Record<MoveId, number>> = { light: 1, lowLight: 1, kick: 2, lowKick: 2, heavy: 3, lowHeavy: 3, special: 4, special2: 4, super: 5 };
const GRAVITY = 0.68;

function fresh(def: FighterDef, side: 0 | 1): Fig {
  return {
    def, x: side ? 170 : -170, y: 0, vx: 0, vy: 0, face: side ? -1 : 1, state: 'stand', t: 0, move: null, id: '', hits: 0, touched: false,
    hp: FULL_HP, shown: FULL_HP, meter: 0, stun: 0, low: false, combo: 0, comboDamage: 0, wins: 0, lifted: false, slide: 0,
    keys: 0, last: 0, want: 0, wantAge: 99, tapDir: 0, tapAge: 99, throwing: null, safe: 0, airUsed: false,
  };
}

export interface FightOpts {
  /** Rounds needed to win. Default 2. */
  rounds?: number;
  /** Practice: health and meter come back, no clock. */
  practice?: boolean;
}

export class Fight {
  figs: [Fig, Fig];
  shots: Shot[] = [];
  phase: Phase = 'intro';
  /** Steps since the phase began. */
  t = 0;
  clock = ROUND_FRAMES;
  round = 1;
  /** Both stand still for a moment after a blow. */
  stop = 0;
  /** Who won the last round or the whole fight; 2 is a draw. */
  winner: 0 | 1 | 2 | null = null;
  frame = 0;
  events: Happening[] = [];
  readonly rounds: number;
  readonly practice: boolean;
  private nextShot = 1;

  constructor(a: string, b: string, opts: FightOpts = {}) {
    this.rounds = opts.rounds ?? 2;
    this.practice = opts.practice ?? false;
    this.figs = [fresh(FIGHTERS[a], 0), fresh(FIGHTERS[b], 1)];
  }

  private say(kind: Happening['kind'], side: 0 | 1, x: number, y: number, power = 1, more: Partial<Happening> = {}): void {
    this.events.push({ kind, side, x, y, power, ...more });
  }

  /** One step with the buttons both hold. What happened is in `events` afterwards. */
  step(keysA: number, keysB: number): void {
    this.events = [];
    this.frame++;
    this.t++;
    if (this.phase === 'intro') {
      if (this.t === 1) this.say('round', 0, 0, 0, this.round);
      if (this.t < 95) { for (const f of this.figs) f.t++; return; }
      this.phase = 'fight'; this.t = 0;
      this.say('fight', 0, 0, 0);
    }
    if (this.phase === 'over') { for (const f of this.figs) f.t++; return; }
    const live = this.phase === 'fight';
    this.listen(0, live ? keysA : 0);
    this.listen(1, live ? keysB : 0);
    if (this.stop > 0) { this.stop--; return; }
    for (const f of this.figs) {
      f.shown = f.combo && f.state !== 'stand' ? f.shown : Math.max(f.hp, f.shown - 8);
      if (f.safe > 0) f.safe--;
    }
    // Whoever moves first has a tiny edge, so they take turns at it.
    const first = (this.frame & 1) as 0 | 1;
    this.act(first); this.act(first ? 0 : 1);
    this.glide(this.figs[0]); this.glide(this.figs[1]);
    this.apart();
    this.strike();
    this.fly();
    if (live) this.referee(); else if (this.t >= 150) this.nextRound();
  }

  // ───────── Buttons ─────────

  private listen(side: 0 | 1, keys: number): void {
    const f = this.figs[side];
    // Left and right together, or up and down, cancel out.
    if ((keys & 3) === 3) keys &= ~3;
    if ((keys & 12) === 12) keys &= ~12;
    f.last = f.keys;
    f.keys = keys;
    const pressed = keys & ~f.last;
    if (pressed & BUTTONS) { f.want = pressed & BUTTONS; f.wantAge = 0; } else if (f.wantAge < 99) f.wantAge++;
    const dir = pressed & KEY.left ? -1 : pressed & KEY.right ? 1 : 0;
    if (f.tapAge < 99) f.tapAge++;
    if (dir) {
      const twice = f.tapDir === dir && f.tapAge <= 13;
      f.tapDir = dir; f.tapAge = twice ? 99 : 0;
      if (twice && FREE.includes(f.state) && !(keys & KEY.down)) this.begin(f, dir === f.face ? 'dash' : 'hop');
    }
  }

  private begin(f: Fig, state: State): void {
    f.state = state; f.t = 0;
    if (state === 'dash' || state === 'hop') this.say('dash', this.side(f), f.x, f.y);
    if (state !== 'attack') { f.move = null; f.id = ''; }
  }

  private side(f: Fig): 0 | 1 { return f === this.figs[0] ? 0 : 1; }
  private other(f: Fig): Fig { return this.figs[f === this.figs[0] ? 1 : 0]; }

  // ───────── What one fighter does ─────────

  private act(side: 0 | 1): void {
    const f = this.figs[side], foe = this.figs[side ? 0 : 1], d = f.def;
    f.t++;
    const dir = f.keys & KEY.left ? -1 : f.keys & KEY.right ? 1 : 0, down = Boolean(f.keys & KEY.down), up = Boolean(f.keys & KEY.up);
    if (this.phase !== 'fight' && FREE.includes(f.state)) { f.vx = 0; return; }
    switch (f.state) {
      case 'stand': case 'walk': case 'back': case 'crouch': {
        f.combo = 0; f.comboDamage = 0; f.lifted = false;
        f.face = foe.x === f.x ? f.face : foe.x > f.x ? 1 : -1;
        if (this.tryAttack(f, foe, dir, down)) return;
        if (up) { this.begin(f, 'squat'); f.vx = 0; return; }
        const next: State = down ? 'crouch' : dir === 0 ? 'stand' : dir === f.face ? 'walk' : 'back';
        if (next !== f.state) this.begin(f, next);
        f.vx = next === 'walk' ? d.walk * f.face : next === 'back' ? -d.back * f.face : 0;
        f.low = down;
        return;
      }
      case 'squat':
        f.vx = 0;
        if (f.t >= 4) {
          this.begin(f, 'air');
          f.vy = d.jump; f.vx = dir * d.jumpSide; f.airUsed = false;
          this.say('jump', side, f.x, 0);
        }
        return;
      case 'air':
        if (!f.airUsed) this.tryAir(f);
        return;
      case 'dash':
        f.vx = d.dash * f.face * (f.t < 11 ? 1 : 0.35);
        if (f.t > 5 && this.tryAttack(f, foe, dir, down)) return;
        if (f.t >= 16) this.begin(f, 'stand');
        return;
      case 'hop':
        f.vx = -d.dash * 0.95 * f.face * (f.t < 11 ? 1 : 0.2);
        if (f.t >= 21) this.begin(f, 'stand');
        return;
      case 'attack': this.attack(f, foe, dir, down); return;
      case 'guard':
        f.low = down;
        if (--f.stun <= 0) this.begin(f, down ? 'crouch' : 'stand');
        f.vx = 0;
        return;
      case 'hurt':
        f.vx = 0;
        if (--f.stun <= 0) { f.combo = 0; this.begin(f, 'stand'); }
        return;
      case 'down':
        f.vx *= 0.8;
        if (f.t >= (f.hp > 0 ? 26 : 9999)) { this.begin(f, 'rise'); f.combo = 0; this.say('rise', side, f.x, 0); }
        return;
      case 'rise':
        f.vx = 0;
        if (f.t >= 18) { this.begin(f, 'stand'); f.safe = 6; }
        return;
      case 'hold': {
        const m = f.throwing!;
        f.vx = 0; foe.vx = 0;
        // The one who is held may break free with the same button, early on.
        if (!m.grab && f.t <= 9 && foe.wantAge <= 1 && foe.want & KEY.heavy) {
          this.begin(f, 'stand'); this.begin(foe, 'stand');
          f.slide = -11 * f.face; foe.slide = 11 * f.face; foe.want = 0;
          this.say('break', side, (f.x + foe.x) / 2, 110);
          return;
        }
        foe.x = f.x + f.face * (d.wide * 0.5 + 26); foe.y = Math.min(70, Math.max(0, (f.t - 8) * 5));
        if (f.t >= (m.hold ?? 26)) {
          foe.y = 40;
          this.hurt(foe, f, m, true);
          foe.vx = 5.2 * f.face; foe.vy = 6; foe.state = 'fly'; foe.t = 0; foe.lifted = true;
          this.say('slam', side, foe.x, 40, m.dmg / 100, { move: m, combo: 1 });
          this.stop = 10;
          this.begin(f, 'attack'); f.move = { ...m, s: 0, a: 0, r: 22, shot: undefined, box: undefined }; f.id = 'throw'; f.hits = 9;
        }
        return;
      }
      case 'held': case 'fly': case 'win': case 'lose': return;
    }
  }

  /** Which attack the pressed button means now, if any. */
  private choose(f: Fig, dir: number, down: boolean): MoveId | null {
    if (f.wantAge > 7 || !f.want) return null;
    if (f.want & KEY.special) return down && f.meter >= FULL_METER ? 'super' : dir ? 'special2' : 'special';
    if (f.want & KEY.heavy) return down ? 'lowHeavy' : 'heavy';
    if (f.want & KEY.kick) return down ? 'lowKick' : 'kick';
    return down ? 'lowLight' : 'light';
  }

  private start(f: Fig, id: MoveId): void {
    const m = f.def.moves[id];
    f.want = 0; f.wantAge = 99;
    this.begin(f, 'attack');
    f.move = m; f.id = id; f.hits = 0; f.touched = false; f.vx = 0;
    f.low = id.startsWith('low');
    if (id === 'super') { f.meter = 0; this.stop = 26; this.say('super', this.side(f), f.x, f.y + 100, 3, { move: m }); }
    else this.say('swing', this.side(f), f.x, f.y + 90, m.dmg / 60, { move: m });
  }

  private tryAttack(f: Fig, foe: Fig, dir: number, down: boolean): boolean {
    const id = this.choose(f, dir, down);
    if (!id) return false;
    if (id === 'heavy' && dir && this.canHold(f, foe, f.def.moves.throw)) { this.hold(f, foe, f.def.moves.throw); return true; }
    this.start(f, id);
    return true;
  }

  private tryAir(f: Fig): void {
    if (f.wantAge > 7 || !f.want || f.y < 24) return;
    const id: MoveId = f.want & (KEY.heavy | KEY.special) ? 'airHeavy' : f.want & KEY.kick ? 'airKick' : 'airLight';
    f.airUsed = true; f.want = 0; f.wantAge = 99;
    const m = f.def.moves[id];
    f.state = 'attack'; f.t = 0; f.move = m; f.id = id; f.hits = 0; f.touched = false; f.low = false;
    this.say('swing', this.side(f), f.x, f.y + 90, m.dmg / 60, { move: m });
  }

  private attack(f: Fig, foe: Fig, dir: number, down: boolean): void {
    const m = f.move!, end = m.s + m.a + m.r;
    if (m.air) { if (f.t >= end) { f.state = 'air'; f.t = 0; f.move = null; } return; }
    if (f.y <= 0) f.vx = 0;
    for (const [from, to, speed] of m.go ?? []) if (f.t >= from && f.t <= to) f.vx = speed * f.face;
    if (m.rise && f.t === m.rise[0]) { f.vy = m.rise[1]; f.y = 1; }
    if (m.shot && f.t === m.s) {
      const s = m.shot;
      for (let i = 0; i < (s.count ?? 1); i++) {
        this.shots.push({ id: this.nextShot++, owner: this.side(f), x: f.x + f.face * (s.x + i * (s.every ?? 0)), y: s.y, vx: s.vx * f.face, vy: s.vy ?? 0, age: -i * (s.wait ?? 0), hits: 0, gap: 0, move: m, dead: false });
      }
      this.say('shot', this.side(f), f.x + f.face * s.x, s.y, m.dmg / 60, { move: m });
    }
    if (m.grab && f.t >= m.s && f.t < m.s + m.a && this.canHold(f, foe, m)) { this.hold(f, foe, m); return; }
    // Light runs into kick, kick into heavy, and all of them into a special, once the blow has touched.
    if (f.touched && f.y <= 0 && f.t <= m.s + m.a + 12) {
      const id = this.choose(f, dir, down);
      if (id && id !== f.id && (LIGHT_ORDER[id] ?? 0) > (LIGHT_ORDER[f.id as MoveId] ?? 9)) { this.start(f, id); return; }
    }
    if (f.t >= end && f.y <= 0) { this.begin(f, down ? 'crouch' : 'stand'); f.vx = 0; }
  }

  private canHold(f: Fig, foe: Fig, m: Move): boolean {
    if (foe.y > 0 || foe.safe > 0 || ['hurt', 'guard', 'fly', 'down', 'rise', 'hold', 'held', 'squat', 'hop'].includes(foe.state)) return false;
    if (this.unhittable(foe)) return false;
    return (foe.x - f.x) * f.face > -8 && Math.abs(foe.x - f.x) <= (m.reach ?? 0) + (f.def.wide + foe.def.wide) / 2;
  }

  private hold(f: Fig, foe: Fig, m: Move): void {
    f.want = 0; f.wantAge = 99;
    this.begin(f, 'hold'); f.throwing = m;
    this.begin(foe, 'held'); foe.vx = foe.vy = 0;
    foe.face = f.face === 1 ? -1 : 1;
    this.say('throw', this.side(f), (f.x + foe.x) / 2, 100, m.dmg / 60, { move: m });
  }

  // ───────── Movement ─────────

  private glide(f: Fig): void {
    const side = this.side(f);
    f.x += f.vx + f.slide;
    f.slide = Math.abs(f.slide) < 0.4 ? 0 : f.slide * 0.8;
    if (f.state === 'held' || f.state === 'hold') return;
    if (f.y > 0 || f.vy > 0) {
      f.y += f.vy;
      f.vy -= f.state === 'fly' ? 0.6 : GRAVITY;
      if (f.y <= 0) {
        f.y = 0; f.vy = 0;
        if (f.state === 'fly') { this.begin(f, 'down'); this.say('land', side, f.x, 0, 2); }
        else if (f.state === 'air' || f.move?.air) { this.begin(f, 'stand'); f.vx = 0; f.stun = 0; this.say('land', side, f.x, 0); }
        else if (f.state === 'attack') this.say('land', side, f.x, 0);
      }
    } else if (f.state === 'fly') this.begin(f, 'down');
  }

  /** Keep the two from standing in each other, inside the stage and within one screen. */
  private apart(): void {
    const [a, b] = this.figs, near = (a.def.wide + b.def.wide) / 2;
    const solid = (f: Fig): boolean => !['down', 'fly', 'held', 'hold'].includes(f.state);
    if (solid(a) && solid(b) && Math.abs(a.y - b.y) < 105) {
      const gap = b.x - a.x, over = near - Math.abs(gap);
      if (over > 0) { const s = gap === 0 ? (a.face as number) : Math.sign(gap); a.x -= (s * over) / 2; b.x += (s * over) / 2; }
    }
    const wide = Math.abs(a.x - b.x) - FAR;
    if (wide > 0) { const s = Math.sign(b.x - a.x); const am = Math.abs(a.vx + a.slide), bm = Math.abs(b.vx + b.slide), k = am + bm ? am / (am + bm) : 0.5; a.x += s * wide * k; b.x -= s * wide * (1 - k); }
    for (const [f, o] of [[a, b], [b, a]]) {
      const edge = STAGE - f.def.wide / 2;
      if (Math.abs(f.x) > edge) {
        f.x = Math.sign(f.x) * edge;
        // At the wall the other one gives way instead.
        if (solid(f) && solid(o) && Math.abs(a.y - b.y) < 105 && Math.abs(f.x - o.x) < near) o.x = f.x - Math.sign(f.x) * near;
      }
    }
  }

  // ───────── Blows ─────────

  /** The parts of a fighter that can be hit: [left, bottom, right, top]. */
  bodies(f: Fig): [number, number, number, number][] {
    const w = f.def.wide / 2, tall = f.def.tall;
    const h = f.state === 'crouch' || (f.low && (f.state === 'attack' || f.state === 'guard')) ? tall * 0.64 : tall;
    const list: [number, number, number, number][] = [f.y > 0 ? [f.x - w, f.y + 26, f.x + w, f.y + tall * 0.92] : [f.x - w, f.y, f.x + w, f.y + h]];
    // An arm or pole that has been thrust out can be struck too.
    const m = f.move;
    if (f.state === 'attack' && m?.box && f.t >= m.s && f.t < m.s + m.a + m.r * 0.6) {
      const [x1, y1, x2, y2] = m.box, r = x1 + (x2 - x1) * 0.72;
      list.push(f.face === 1 ? [f.x, f.y + y1, f.x + r, f.y + y2] : [f.x - r, f.y + y1, f.x, f.y + y2]);
    }
    return list;
  }

  private unhittable(f: Fig): boolean {
    return f.safe > 0 || f.state === 'down' || f.state === 'rise' || f.state === 'held' || f.state === 'hold' || (f.state === 'hop' && f.t < 6)
      || (f.state === 'attack' && Boolean(f.move?.safe && f.t >= f.move.safe[0] && f.t <= f.move.safe[1])) || (f.state === 'fly' && f.combo >= 14);
  }

  private meets(f: Fig, box: [number, number, number, number]): boolean {
    return this.bodies(f).some((b) => box[0] < b[2] && box[2] > b[0] && box[1] < b[3] && box[3] > b[1]);
  }

  /** Where an attack strikes in this step, if it does. */
  blow(f: Fig): [number, number, number, number] | null {
    const m = f.move;
    if (f.state !== 'attack' || !m?.box) return null;
    const n = m.hits ?? 1, k = f.t - m.s;
    if (k < 0 || k >= m.a || f.hits >= n || k < Math.floor((f.hits * m.a) / n)) return null;
    const [x1, y1, x2, y2] = m.box;
    return f.face === 1 ? [f.x + x1, f.y + y1, f.x + x2, f.y + y2] : [f.x - x2, f.y + y1, f.x - x1, f.y + y2];
  }

  private strike(): void {
    // Both are looked at before either is hurt, so two blows at once hit both.
    const boxes = [this.blow(this.figs[0]), this.blow(this.figs[1])] as const;
    const lands = ([0, 1] as const).map((s) => { const foe = this.figs[s ? 0 : 1]; return Boolean(boxes[s] && !this.unhittable(foe) && this.meets(foe, boxes[s]!)); });
    const moves = this.figs.map((f) => f.move);
    for (const s of [0, 1] as const) if (lands[s]) { this.figs[s].hits++; this.figs[s].touched = true; }
    for (const s of [0, 1] as const) {
      if (!lands[s]) continue;
      const f = this.figs[s], foe = this.figs[s ? 0 : 1], b = boxes[s]!;
      const top = foe.y + foe.def.tall * (foe.low ? 0.64 : 1);
      this.land(foe, f, moves[s]!, (Math.max(b[0], foe.x - foe.def.wide / 2) + Math.min(b[2], foe.x + foe.def.wide / 2)) / 2, Math.min(top - 14, (b[1] + b[3]) / 2));
    }
  }

  /** A blow meets a body: blocked, taken on the armour, or a hit. */
  private land(foe: Fig, by: Fig, m: Move, x: number, y: number): void {
    const side = this.side(by), away = foe.x > by.x ? 1 : -1;
    const held = foe.keys & (foe.face === 1 ? KEY.left : KEY.right), low = Boolean(foe.keys & KEY.down);
    const ready = foe.y <= 0 && (FREE.includes(foe.state) || foe.state === 'guard') && this.phase === 'fight';
    const good = m.level === 'low' ? low : m.level === 'over' ? !low : true;
    const push = (f: Fig, n: number): void => {
      // Someone with the wall behind does not move: the other one does.
      const wall = Math.abs(f.x) >= STAGE - f.def.wide / 2 - 4 && Math.sign(f.x) === away;
      if (wall && !m.shot) by.slide = -n * away; else f.slide = n * away;
    };
    if (ready && held && good) {
      this.begin(foe, 'guard');
      foe.stun = m.bs; foe.low = low;
      const chip = by.id.startsWith('special') || by.id === 'super' || m.shot ? Math.round(m.dmg / 8) : 0;
      // Blocking alone never ends a round.
      foe.hp = Math.max(1, foe.hp - chip);
      this.charge(by, m.dmg / 34 / (m.hits ?? 1)); this.charge(foe, m.dmg / 44 / (m.hits ?? 1));
      push(foe, m.push * 1.1);
      this.stop = Math.max(this.stop, Math.round(m.stop * 0.7));
      this.say('guard', side, x, y, m.dmg / 60, { move: m });
      return;
    }
    const armour = foe.state === 'attack' && foe.move?.armour && foe.t >= foe.move.armour[0] && foe.t <= foe.move.armour[1] && foe.hits === 0;
    if (armour && by.id !== 'super') {
      foe.hp = Math.max(1, foe.hp - Math.round(m.dmg * 0.6));
      this.stop = Math.max(this.stop, m.stop);
      this.say('guard', side, x, y, 1.5, { move: m });
      return;
    }
    const air = foe.y > 0 || foe.state === 'fly';
    this.hurt(foe, by, m, false);
    this.stop = Math.max(this.stop, m.stop);
    this.say('hit', side, x, y, m.dmg / 60, { move: m, combo: foe.combo });
    // Of a move with several hits only the last one throws him up.
    const last = !m.hits || by.hits >= m.hits || m.shot;
    if ((m.launch && last) || air || foe.hp <= 0) {
      const [vx, vy] = (last && m.launch) || (m.hits ? [2, 3.4] : [3.2, 5.4]);
      foe.vx = vx * away; foe.vy = foe.lifted && m.launch && last ? vy * 0.62 : vy;
      if (m.launch && last) foe.lifted = true;
      foe.y = Math.max(foe.y, 1);
      foe.state = 'fly'; foe.t = 0; foe.move = null; foe.id = ''; foe.slide = 0;
      if (Math.abs(foe.x) >= STAGE - foe.def.wide / 2 - 4) by.slide = -m.push * away;
    } else {
      foe.state = 'hurt'; foe.t = 0; foe.move = null; foe.id = '';
      // The longer the combo, the shorter each blow holds.
      foe.stun = Math.max(6, m.hs - Math.max(0, foe.combo - 3) * 2);
      foe.low = low;
      push(foe, m.push);
    }
  }

  private hurt(foe: Fig, by: Fig, m: Move, thrown: boolean): void {
    foe.combo++;
    const fade = Math.max(0.28, 1 - (foe.combo - 1) * 0.13);
    const n = Math.max(1, Math.round(((m.dmg / (thrown ? 1 : m.hits ?? m.shot?.count ?? 1)) * fade) / foe.def.tough));
    foe.hp = Math.max(0, foe.hp - n);
    foe.comboDamage += n;
    if (m !== by.def.moves.super) this.charge(by, n / 13);
    this.charge(foe, n / 22);
  }

  private charge(f: Fig, n: number): void { f.meter = Math.min(FULL_METER, f.meter + n); }

  // ───────── Things in the air ─────────

  shotBox(s: Shot): [number, number, number, number] {
    const [w, h] = s.move.shot!.size;
    return [s.x - w / 2, s.y - h / 2, s.x + w / 2, s.y + h / 2];
  }

  private fly(): void {
    for (const s of this.shots) {
      s.age++;
      if (s.age <= 0) continue;
      const d = s.move.shot!;
      s.x += s.vx; s.y += s.vy; s.vy -= d.g ?? 0;
      if (s.gap > 0) s.gap--;
      if (s.age > d.life || Math.abs(s.x) > STAGE + 80 || s.y < 0) { s.dead = true; if (s.age > d.life && d.burst) this.say('burst', s.owner, s.x, s.y, 1, { move: s.move }); continue; }
      if (s.age < (d.arm ?? 0)) continue;
      const foe = this.figs[s.owner ? 0 : 1], by = this.figs[s.owner];
      if (s.gap <= 0 && !this.unhittable(foe) && this.meets(foe, this.shotBox(s))) {
        s.hits++; s.gap = 9;
        this.land(foe, by, s.move, foe.x + Math.sign(s.x - foe.x) * 12, Math.min(s.y, foe.y + foe.def.tall - 20));
        if (s.hits >= (d.hits ?? 1)) s.dead = true; else s.vx *= 0.8;
      }
    }
    // Two shots that meet eat each other up.
    for (const a of this.shots) for (const b of this.shots) {
      if (a.owner !== 0 || b.owner !== 1 || a.dead || b.dead || a.age <= 0 || b.age <= 0) continue;
      const p = this.shotBox(a), q = this.shotBox(b);
      if (p[0] < q[2] && p[2] > q[0] && p[1] < q[3] && p[3] > q[1]) {
        a.hits++; b.hits++;
        if (a.hits >= (a.move.shot!.hits ?? 1)) a.dead = true;
        if (b.hits >= (b.move.shot!.hits ?? 1)) b.dead = true;
        this.say('clash', 0, (a.x + b.x) / 2, (a.y + b.y) / 2);
      }
    }
    this.shots = this.shots.filter((s) => !s.dead);
  }

  // ───────── Rounds ─────────

  private referee(): void {
    const [a, b] = this.figs;
    if (this.practice) {
      for (const f of this.figs) if (FREE.includes(f.state) && f.t > 40) { f.hp = f.shown = FULL_HP; f.meter = FULL_METER; }
      for (const f of this.figs) if (f.hp <= 0) f.hp = 1;
      return;
    }
    if (a.hp > 0 && b.hp > 0) {
      if (--this.clock > 0) return;
      this.say('time', 0, 0, 0);
      this.finish(a.hp === b.hp ? 2 : a.hp > b.hp ? 0 : 1);
      return;
    }
    this.say('ko', a.hp <= 0 ? 1 : 0, a.hp <= 0 ? a.x : b.x, 80, 3);
    this.stop = 24;
    this.finish(a.hp <= 0 && b.hp <= 0 ? 2 : a.hp <= 0 ? 1 : 0);
  }

  private finish(winner: 0 | 1 | 2): void {
    this.winner = winner;
    if (winner === 2) { for (const f of this.figs) f.wins++; } else this.figs[winner].wins++;
    this.phase = 'ko'; this.t = 0;
    for (const f of this.figs) { f.want = 0; f.wantAge = 99; }
  }

  private nextRound(): void {
    const [a, b] = this.figs;
    if (a.wins >= this.rounds || b.wins >= this.rounds) {
      // Both there at once: one more round decides, unless that was drawn too.
      this.winner = a.wins === b.wins ? 2 : a.wins > b.wins ? 0 : 1;
      this.phase = 'over'; this.t = 0;
      this.figs.forEach((f, i) => { this.begin(f, this.winner === 2 || this.winner !== i ? 'lose' : 'win'); f.y = 0; f.vx = f.vy = 0; });
      this.say('over', this.winner === 1 ? 1 : 0, 0, 0);
      return;
    }
    this.figs = [a, b].map((f, i) => ({ ...fresh(f.def, i as 0 | 1), wins: f.wins, meter: f.meter })) as [Fig, Fig];
    this.shots = []; this.round++; this.clock = ROUND_FRAMES; this.phase = 'intro'; this.t = 0; this.winner = null;
  }

  // ───────── Keeping a moment and going back to it ─────────

  /** Everything the next steps depend on. */
  save(): Moment {
    return {
      figs: [{ ...this.figs[0] }, { ...this.figs[1] }], shots: this.shots.map((s) => ({ ...s })),
      phase: this.phase, t: this.t, clock: this.clock, round: this.round, stop: this.stop, winner: this.winner, frame: this.frame, nextShot: this.nextShot,
    };
  }

  /** Go on from a kept moment, which stays as it is and can be used again. */
  load(m: Moment): void {
    this.figs = [{ ...m.figs[0] }, { ...m.figs[1] }]; this.shots = m.shots.map((s) => ({ ...s }));
    this.phase = m.phase; this.t = m.t; this.clock = m.clock; this.round = m.round; this.stop = m.stop; this.winner = m.winner; this.frame = m.frame; this.nextShot = m.nextShot;
    this.events = [];
  }

  /** A short text of the whole state, to compare two runs of the same fight. */
  mark(): string {
    const f = (g: Fig): string => [g.x.toFixed(3), g.y.toFixed(3), g.state, g.t, g.id, g.hp, g.meter.toFixed(2), g.wins].join(',');
    return `${this.frame}|${this.phase}|${f(this.figs[0])}|${f(this.figs[1])}|${this.shots.length}`;
  }
}
