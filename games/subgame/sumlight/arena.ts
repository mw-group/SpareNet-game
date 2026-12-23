// One room at work, without drawing anything: the hero, foes, shots, stones, planks, lamps, weights, chests and doors.
// play.ts shows it and hands in what the player does; check-fights.mjs plays it with a program.
// While a formula is open the lantern holds the dark still: nothing moves as long as the hero stands.
import type { Ask } from './ask-kit';
import { dressed, ranked } from './asks';
import { FOES, PLANS, WEAPONS, type CharmId, type FoeId, type Prize, type Room, type Tutor, type Way, type WeaponId } from './dungeon';
import { dice, value, type Dice } from './maths';

/** The floor of a room. */
export const FLOOR = { left: -226, right: 226, top: 226, bottom: -418 };
export const DOORS: Record<Way, { x: number; y: number }> = { up: { x: 0, y: 236 }, down: { x: 0, y: -428 }, left: { x: -236, y: -96 }, right: { x: 236, y: -96 } };
export const GAP = { top: 116, bottom: -212, row: 82, first: -171, width: 136, xs: [-150, 0, 150] };
const HERO_R = 17, CRATE_R = 25, STONES: [number, number][][] = [[], [], [], [[-150, 40], [0, 80], [150, 40]], [[-122, 76], [122, 76], [-122, -58], [122, -58]]];
export const REACH = 74;

export type Mode = 'calm' | 'usual' | 'brave';
export const MODES: Record<Mode, { hearts: number; hurt: number; foe: number; grow: number; pace: number; rush: number }> = {
  // foe and pace on the first floor; grow and rush say how much stronger and faster they are on each floor after it.
  calm: { hearts: 5, hurt: 1, foe: 0.8, grow: 0.3, pace: 0.8, rush: 0 }, usual: { hearts: 4, hurt: 1, foe: 1, grow: 0.45, pace: 1, rush: 0.03 }, brave: { hearts: 4, hurt: 2, foe: 1.2, grow: 0.77, pace: 1.1, rush: 0.07 },
};
/** What the hero carries from room to room. `hp` counts half hearts. */
export interface Gear { hp: number; full: number; weapon: WeaponId; owned: WeaponId[]; charms: CharmId[]; score: number; mode: Mode; floor: number }
export function newGear(mode: Mode): Gear { const full = MODES[mode].hearts * 2; return { hp: full, full, weapon: 'pointer', owned: ['pointer'], charms: [], score: 0, mode, floor: 0 }; }

export interface Foe {
  id: number; kind: FoeId; x: number; y: number; vx: number; vy: number; r: number; hp: number; full: number; age: number;
  /** What it is doing, how long it has been and how long it will be. */
  act: 'walk' | 'rest' | 'wind' | 'dash' | 'leap' | 'write' | 'dizzy' | 'spin'; t: number; dur: number;
  tx: number; ty: number; hit: number; shield: Ask | null; turn: number; count: number; stage: number; small: boolean;
}
export interface Shot { id: number; x: number; y: number; vx: number; vy: number; r: number; life: number }
export interface Bolt { id: number; way: 'throw' | 'return' | 'beads'; x: number; y: number; vx: number; vy: number; age: number; hits: number[]; hurt: number; foe: number }
export interface Ring { x: number; y: number; r: number; max: number; done: boolean }
export interface Drop { id: number; x: number; y: number; kind: 'spark' | 'half'; age: number }
export interface Pot { id: number; x: number; y: number; whole: boolean }
/** Something heavy he can push; it stops shots and charges. */
export interface Crate { id: number; x: number; y: number }
/** A small light at the wall that wakes when he passes. */
export interface Glow { id: number; x: number; y: number; lit: boolean }
/** Something he can use: an answer stone, a lamp, a weight, a plank of the next row, a chest, the spring, a way in the wall. */
export interface Thing { id: number; kind: 'stone' | 'lamp' | 'weight' | 'plank' | 'chest' | 'spring' | 'start'; x: number; y: number; face: string; worth: number; lit: boolean; gone: boolean; index: number }

export type Happening =
  | { e: 'swing'; weapon: WeaponId; x: number; y: number; angle: number }
  | { e: 'hit'; foe: Foe; hurt: number; x: number; y: number } | { e: 'clink'; x: number; y: number } | { e: 'die'; foe: Foe } | { e: 'spawn'; foe: Foe } | { e: 'land'; x: number; y: number; r: number }
  | { e: 'ouch'; x: number; y: number } | { e: 'down' } | { e: 'dodge' } | { e: 'shoot'; x: number; y: number }
  | { e: 'pot'; x: number; y: number } | { e: 'take'; kind: 'spark' | 'half'; x: number; y: number }
  | { e: 'right'; thing: Thing | null; ask: Ask | null } | { e: 'wrong'; thing: Thing | null; ask: Ask | null; chosen: number; lines: string[]; tip: 'planks' | 'lamps' | 'weights' | null }
  | { e: 'board' } | { e: 'light'; thing: Thing } | { e: 'lamp'; thing: Thing } | { e: 'glow'; x: number; y: number } | { e: 'hop'; from: number; to: number; ok: boolean }
  | { e: 'ask'; ask: Ask; stars: 1 | 2 | 3; for: 'chest' | 'shield' } | { e: 'prize'; prize: Prize } | { e: 'asleep'; thing: Thing } | { e: 'unshield'; foe: Foe }
  | { e: 'clear' } | { e: 'wave' } | { e: 'heal'; full: boolean } | { e: 'write'; foe: Foe } | { e: 'beam'; x: number; y: number; foe: Foe } | { e: 'split'; foe: Foe } | { e: 'exit'; way: Way };

export interface Hands { x: number; y: number; use: boolean }
const far = (ax: number, ay: number, bx: number, by: number): number => Math.hypot(ax - bx, ay - by);
const clamp = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v));

export class Arena {
  x = 0; y = 0; vx = 0; vy = 0; face = 90; dash = 0; ready = 0; safe = 0; swing = 0; hopping = 0; down = false;
  foes: Foe[] = []; shots: Shot[] = []; bolts: Bolt[] = []; rings: Ring[] = []; drops: Drop[] = []; pots: Pot[] = []; crates: Crate[] = []; glows: Glow[] = []; things: Thing[] = [];
  /** What the slate says: a question, the wanted number, or nothing. */
  board: { ask?: Ask; want?: number; sort?: true; sum?: string } | null = null;
  /** Rows of the bridge that carry him already. */
  rows = 0;
  happened: Happening[] = [];
  open: boolean; wave = 0; time = 0;
  readonly pillars: [number, number, number][];
  /** The thing the next press uses. */
  near: Thing | Foe | null = null;
  private ids = 1; private d: Dice; private pause = 0.7; private tries = 0; private asking: { chest?: Thing; shield?: Foe; ask: Ask; tries: number } | null = null;

  readonly room: Room; readonly gear: Gear; readonly tutor: Tutor;

  constructor(room: Room, gear: Gear, tutor: Tutor, from: Way | null, done: boolean) {
    this.room = room; this.gear = gear; this.tutor = tutor;
    this.d = dice(room.seed + 5);
    this.open = done || !['start', 'fight', 'lock', 'bridge', 'lamps', 'scales', 'boss'].includes(room.kind);
    const door = from ? DOORS[from] : { x: 0, y: -150 };
    this.x = clamp(door.x, FLOOR.left + 34, FLOOR.right - 34); this.y = clamp(door.y, FLOOR.bottom + 34, FLOOR.top - 58);
    if (from) this.face = { up: 270, down: 90, left: 0, right: 180 }[from];
    this.pillars = room.kind === 'fight' ? PLANS[room.plan] : [];
    this.furnish(done);
    if (room.kind === 'start') this.add('start', 0, -20, '').lit = done;
    if (room.kind === 'spring') this.add('spring', 0, 20, '').lit = done;
    if (done) { this.wave = room.waves.length; if (room.kind === 'bridge') this.rows = 4; return; }
    if (room.kind === 'lock' || room.kind === 'start') this.pose(this.tutor.next(this.level()));
    if (room.kind === 'bridge') this.layRow(this.d.int(4, 18));
    if (room.kind === 'lamps') this.setLamps();
    if (room.kind === 'scales') this.setWeights();
    if (room.kind === 'chest') room.prizes!.forEach((p, i) => this.add('chest', (i - 1) * 150, 40 - Math.abs(i - 1) * 40, '', p.stars, i));
    if (room.kind === 'boss') this.spawn('boss', 0, 90);
  }
  private get pace(): number { const m = MODES[this.gear.mode]; return m.pace + m.rush * this.gear.floor; }
  /** Questions get harder from floor to floor. */
  private level(): 1 | 2 | 3 { return this.gear.floor < 1 ? 1 : this.gear.floor < 4 ? 2 : 3; }
  private say(h: Happening): void { this.happened.push(h); }
  private add(kind: Thing['kind'], x: number, y: number, face: string, worth = 0, index = 0): Thing {
    const t: Thing = { id: this.ids++, kind, x, y, face, worth, lit: false, gone: false, index };
    this.things.push(t);
    return t;
  }
  /** What stands about: things that break, things to push, and lights along the walls. */
  private furnish(done: boolean): void {
    const { kind } = this.room, d = this.d, corners: [number, number][] = [[-198, 172], [198, 172], [-198, -388], [198, -388], [-154, 176], [154, 176], [-154, -390], [154, -390], [-200, -344], [200, -344], [-200, 126], [200, 126]];
    if (kind !== 'bridge' && kind !== 'boss') for (const [x, y] of d.shuffle(corners).slice(0, kind === 'fight' ? 6 : 4)) this.pots.push({ id: this.ids++, x, y, whole: true });
    if (kind === 'fight') {
      const spots: [number, number][] = [[-64, 116], [64, 116], [-140, -200], [140, 6], [-60, -330], [62, -330], [-140, 6], [140, -200]];
      for (const [x, y] of d.shuffle(spots)) if (this.crates.length < 3 && this.pillars.every(([px, py, r]) => far(x, y, px, py) > r + 62)) this.crates.push({ id: this.ids++, x, y });
    }
    const sides = kind === 'bridge' ? [[-210, 160], [210, 160], [-210, -300], [210, -300]] : [[-212, 60], [212, 60], [-212, -190], [212, -190], [-212, -290], [212, -290]];
    for (const [x, y] of sides) this.glows.push({ id: this.ids++, x, y, lit: done });
  }
  /** Moves a crate as far as walls, pillars and other crates let it. */
  private shove(c: Crate, dx: number, dy: number): void {
    const x = clamp(c.x + dx, FLOOR.left + CRATE_R, FLOOR.right - CRATE_R), y = clamp(c.y + dy, FLOOR.bottom + CRATE_R, FLOOR.top - CRATE_R - 12);
    if (this.pillars.some(([px, py, r]) => far(x, y, px, py) < r + CRATE_R) || this.crates.some((o) => o !== c && far(x, y, o.x, o.y) < CRATE_R * 2)) return;
    c.x = x; c.y = y;
    // Never left standing in a doorway.
    for (const way of Object.keys(this.room.exits) as Way[]) { const q = DOORS[way], n = far(c.x, c.y, q.x, q.y); if (n < 78) { if (q.x) c.y += c.y >= q.y ? 4 : -4; else c.x += c.x >= q.x ? 4 : -4; } }
  }

  // ───────── What the rooms ask ─────────

  /** Writes a question on the slate and raises a stone for each answer. */
  private pose(q: Ask): void {
    this.things = this.things.filter((t) => t.kind !== 'stone');
    const lens = this.gear.charms.includes('lens') || this.tries > 1, out = lens && q.opts.length > 2 ? this.d.pick(q.opts.map((_, i) => i).filter((i) => i !== q.right)) : -1, shown = q.opts.map((_, i) => i).filter((i) => i !== out), places = shown.length > 3 ? STONES[4] : STONES[3];
    shown.forEach((i, k) => this.add('stone', places[k][0], places[k][1] - (this.room.kind === 'boss' ? 170 : 0), q.opts[i], 0, i));
    this.board = { ask: q };
    this.say({ e: 'board' });
  }
  private layRow(want: number): void {
    const w = this.board?.want ?? want, wrong = this.d.shuffle([w - 1, w + 1, w + 2, w - 2, w + 3].filter((v) => v > 1)).slice(0, 2), y = GAP.first + this.rows * GAP.row;
    this.things = this.things.filter((t) => t.kind !== 'plank');
    this.d.shuffle([w, ...wrong]).forEach((v, i) => this.add('plank', GAP.xs[i], y, dressed(this.d, this.gear.floor === 0 && this.tutor.notes.grade > 1 ? this.tutor.notes.grade - 1 : this.tutor.notes.grade, v), v, i));
    this.board = { want: w };
    this.say({ e: 'board' });
  }
  private setLamps(): void {
    this.things = this.things.filter((t) => t.kind !== 'lamp');
    const four = ranked(this.d, this.tutor.notes.grade), at = this.d.shuffle<[number, number]>([[-140, 50], [140, 50], [-140, -230], [140, -230]]);
    four.forEach((f, i) => this.add('lamp', at[i][0], at[i][1], f, value(f), i));
    this.board = { sort: true };
    this.say({ e: 'board' });
  }
  private setWeights(): void {
    this.things = this.things.filter((t) => t.kind !== 'weight');
    const g = this.tutor.notes.grade, worth = this.d.shuffle([2, 3, 4, 5, 6, 7, 8, 9, 10, 11]).slice(0, 5), want = this.tutor.notes.grade < 2 ? worth.slice(0, 2) : worth.slice(0, 3), at: [number, number][] = [[-160, 40], [160, 40], [-160, -200], [160, -200], [0, -260]];
    this.d.shuffle(worth).forEach((v, i) => this.add('weight', at[i][0], at[i][1], g < 3 && this.d.chance(0.5) ? String(v) : dressed(this.d, g, v), v, i));
    this.board = { want: want.reduce((a, b) => a + b, 0), sum: '' };
    this.say({ e: 'board' });
  }
  private solved(thing: Thing | null, q: Ask | null): void {
    this.say({ e: 'right', thing, ask: q });
    this.gear.score += this.tries ? 20 : 50;
  }
  private missed(thing: Thing | null, q: Ask | null, chosen: number, lines: string[], tip: 'planks' | 'lamps' | 'weights' | null): void {
    this.tries++;
    this.say({ e: 'wrong', thing, ask: q, chosen, lines, tip });
  }
  /** A slip wakes a few of the small ones, not next to him. */
  private wake(n: number): void { for (let i = 0; i < (this.gear.mode === 'calm' ? Math.max(1, n - 1) : n); i++) this.spawn('blot', ...this.free()); }

  private useThing(t: Thing): void {
    const { room, tutor } = this;
    if (t.kind === 'stone' && this.board?.ask) {
      const q = this.board.ask, right = t.index === q.right, boss = this.foes.find((f) => f.kind === 'boss');
      tutor.note(q, right, this.tries === 0);
      if (right) {
        this.solved(t, q);
        this.things = this.things.filter((o) => o.kind !== 'stone'); this.board = null; this.tries = 0;
        if (boss) { this.say({ e: 'beam', x: t.x, y: t.y, foe: boss }); this.act(boss, 'dizzy', 4.2); this.shots = []; } else { const lamp = this.things.find((o) => o.kind === 'start'); if (lamp) { lamp.lit = true; this.say({ e: 'lamp', thing: lamp }); } this.clear(); }
      } else {
        this.missed(t, q, t.index, q.why, null);
        if (boss) this.burst(boss, 10, 120); else if (this.tries > 1 && this.foes.length < 5 && this.room.kind !== 'start') this.wake(1);
        this.pose(tutor.again(q, this.level()));
      }
    } else if (t.kind === 'lamp') {
      const lamps = this.things.filter((o) => o.kind === 'lamp'), lit = lamps.filter((o) => o.lit).length;
      if (t.lit) return;
      if (t.index === lit) {
        t.lit = true; this.say({ e: 'light', thing: t });
        if (lit === 3) { this.solved(t, null); this.board = null; this.clear(); }
      } else {
        const order = lamps.sort((a, b) => a.index - b.index).map((o) => o.face);
        this.missed(t, null, 0, [order.join('<')], 'lamps');
        if (this.tries > 1) this.wake(1);
        this.setLamps();
      }
    } else if (t.kind === 'weight') {
      t.lit = !t.lit; this.say({ e: 'light', thing: t });
      const on = this.things.filter((o) => o.kind === 'weight' && o.lit), sum = on.reduce((a, o) => a + o.worth, 0), want = this.board!.want!;
      this.board!.sum = on.map((o) => o.face).join('|'); this.say({ e: 'board' });
      if (sum === want) { this.solved(t, null); this.board = null; this.clear(); } else if (sum > want) {
        this.missed(t, null, 0, [...on.map((o) => (o.face === String(o.worth) ? '' : `${o.face}=${o.worth}`)).filter(Boolean), `${on.map((o) => o.worth).join('+')}=${sum}`], 'weights');
        for (const o of on) o.lit = false;
        this.board!.sum = ''; this.say({ e: 'board' });
        if (this.tries > 1 && this.foes.length < 3) this.wake(1);
      }
    } else if (t.kind === 'plank') {
      const ok = t.worth === this.board!.want, from = this.y;
      this.x = t.x;
      this.hopping = 0.34; this.safe = Math.max(this.safe, 0.8);
      this.say({ e: 'hop', from, to: t.y, ok });
      if (ok) {
        this.y = t.y; this.rows++;
        if (this.rows === 4) { this.things = this.things.filter((o) => o.kind !== 'plank'); this.solved(t, null); this.board = null; this.clear(); } else { this.say({ e: 'light', thing: t }); this.layRow(0); }
      } else {
        // The plank breaks and the lantern brings him back to where he stood.
        this.missed(t, null, 0, this.things.filter((o) => o.kind === 'plank').sort((p, q) => Number(p.worth === this.board!.want) - Number(q.worth === this.board!.want)).map((o) => `${o.face}=${o.worth}`), 'planks');
        this.layRow(0);
      }
    } else if (t.kind === 'chest') {
      this.asking = { chest: t, ask: tutor.next(t.worth as 1 | 2 | 3, false, false, true), tries: 0 };
      this.say({ e: 'ask', ask: this.asking.ask, stars: t.worth as 1 | 2 | 3, for: 'chest' });
    } else if (t.kind === 'spring' || t.kind === 'start') {
      if (t.kind === 'spring' && !t.lit && !room.waves.length) { t.lit = true; this.gear.full += 2; this.gear.score += 30; }
      const full = this.gear.hp >= this.gear.full; this.gear.hp = this.gear.full; this.say({ e: 'heal', full });
    }
  }

  /** The player's answer in the open book (chest or shield). Returns the next question, or null when the book closes. */
  answer(i: number): Ask | null {
    const a = this.asking!, q = a.ask, right = i === q.right, stars = (a.chest?.worth ?? this.level()) as 1 | 2 | 3;
    this.tutor.note(q, right, a.tries === 0);
    if (right) {
      this.asking = null;
      this.gear.score += (a.tries ? 20 : 50) * stars;
      this.say({ e: 'right', thing: a.chest ?? null, ask: q });
      if (a.shield) { a.shield.shield = null; this.act(a.shield, 'dizzy', 3); this.say({ e: 'unshield', foe: a.shield }); }
      if (a.chest) {
        const { prize } = this.room.prizes![a.chest.index];
        a.chest.lit = true;
        for (const c of this.things) if (c.kind === 'chest' && c !== a.chest) c.gone = true;
        this.give(prize); this.say({ e: 'prize', prize });
      }
      return null;
    }
    a.tries++;
    this.say({ e: 'wrong', thing: a.chest ?? null, ask: q, chosen: i, lines: q.why, tip: null });
    if (a.chest && a.tries >= 3) { a.chest.gone = true; this.asking = null; this.say({ e: 'asleep', thing: a.chest }); return null; }
    a.ask = this.tutor.again(q, stars);
    return a.ask;
  }
  /** He closes the book without an answer. */
  leaveBook(): void { this.asking = null; }
  private give(p: Prize): void {
    const { gear } = this;
    if ('weapon' in p) { gear.weapon = p.weapon; gear.owned.push(p.weapon); } else { gear.charms.push(p.charm); if (p.charm === 'heart') { gear.full += 2; gear.hp += 2; } }
  }
  private clear(): void {
    if (this.open) return;
    this.open = true;
    for (const f of this.foes) { f.hp = 0; this.say({ e: 'die', foe: f }); }
    this.foes = []; this.shots = [];
    if (this.gear.charms.includes('oil')) this.gear.hp = Math.min(this.gear.full, this.gear.hp + 1);
    this.say({ e: 'clear' });
  }

  // ───────── Foes ─────────

  private free(): [number, number] {
    for (let i = 0; i < 40; i++) {
      const x = this.d.int(-180, 180), y = this.d.int(-370, 180);
      if (far(x, y, this.x, this.y) > 190 && this.pillars.every(([px, py, r]) => far(x, y, px, py) > r + 34) && this.foes.every((f) => far(x, y, f.x, f.y) > 60)) return [x, y];
    }
    return [0, this.y > -90 ? -340 : 150];
  }
  private spawn(kind: FoeId, x: number, y: number, small = false): Foe {
    const def = FOES[kind], m = MODES[this.gear.mode], hp = Math.round(def.hp * m.foe * (1 + m.grow * this.gear.floor) * (small ? 0.45 : 1));
    const f: Foe = { id: this.ids++, kind, x, y, vx: 0, vy: 0, r: def.r * (small ? 0.7 : 1), hp, full: hp, age: 0, act: 'rest', t: 0, dur: kind === 'boss' ? 1.6 : 0.8 + this.d.next() * 0.5, tx: 0, ty: 0, hit: 0, shield: kind === 'seal' ? this.tutor.next(this.level(), false, true) : null, turn: this.d.int(0, 360), count: 0, stage: 0, small };
    this.foes.push(f);
    this.say({ e: 'spawn', foe: f });
    return f;
  }
  private act(f: Foe, act: Foe['act'], dur: number): void { f.act = act; f.t = 0; f.dur = dur; f.vx = f.vy = 0; }
  private aim(f: Foe, speed: number, x = this.x, y = this.y): void { const n = far(x, y, f.x, f.y) || 1; f.vx = ((x - f.x) / n) * speed; f.vy = ((y - f.y) / n) * speed; }
  private shoot(x: number, y: number, angle: number, speed: number): void {
    const a = (angle * Math.PI) / 180, v = speed * this.pace;
    this.shots.push({ id: this.ids++, x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, r: 10, life: 5 });
  }
  private burst(f: Foe, n: number, speed: number): void { for (let i = 0; i < n; i++) this.shoot(f.x, f.y, f.turn + (i * 360) / n, speed); f.turn += 17; this.say({ e: 'shoot', x: f.x, y: f.y }); }

  private foe(f: Foe, dt: number): void {
    const pace = this.pace * (this.gear.floor === 0 && this.room.id === 1 ? 0.7 : 1), speed = FOES[f.kind].speed * pace, dist = far(f.x, f.y, this.x, this.y), end = (f.t += dt) >= f.dur;
    f.age += dt; f.hit = Math.max(0, f.hit - dt);
    if (f.kind === 'boss') this.boss(f, dt, end, speed, pace);
    else if (f.act === 'dizzy') { if (end) this.act(f, 'rest', 0.3); }
    else if (f.kind === 'blot' || f.kind === 'twin') {
      // Hops towards him and rests in between.
      if (f.act === 'rest') { if (end) { this.act(f, 'walk', 0.42); this.aim(f, speed); } } else if (end) this.act(f, 'rest', 0.55 / pace);
    } else if (f.kind === 'quill') {
      if (f.act === 'wind') { if (end) { this.shoot(f.x, f.y, (Math.atan2(this.y - f.y, this.x - f.x) * 180) / Math.PI, 175); this.say({ e: 'shoot', x: f.x, y: f.y }); this.act(f, 'rest', 0.4); } }
      else {
        if (end) { if (f.count++ % 2) this.act(f, 'wind', 0.55); else this.act(f, 'walk', 1.1 / pace); }
        if (f.act === 'walk') { this.aim(f, dist < 190 ? -speed : dist > 270 ? speed : 0); const a = f.turn > 180 ? 1 : -1; f.vx += (-(this.y - f.y) / (dist || 1)) * speed * 0.6 * a; f.vy += ((this.x - f.x) / (dist || 1)) * speed * 0.6 * a; }
      }
    } else if (f.kind === 'smear') {
      if (f.act === 'wind') { if (end) { this.act(f, 'dash', 0.62); this.aim(f, 430 * pace, f.tx, f.ty); } }
      else if (f.act === 'dash') { if (end) this.act(f, 'dizzy', 0.9); }
      else if (dist < 260 && end) { this.act(f, 'wind', 0.75 / pace); f.tx = this.x; f.ty = this.y; } else { if (end) this.act(f, 'walk', 0.8); if (f.act === 'walk') this.aim(f, speed); }
    } else if (f.kind === 'seal') { if (end) this.act(f, f.act === 'walk' ? 'rest' : 'walk', f.act === 'walk' ? 0.5 : 1.4); if (f.act === 'walk') this.aim(f, speed); }
    f.x += f.vx * dt; f.y += f.vy * dt;
    // Not into each other, not through pillars and walls.
    for (const o of this.foes) if (o !== f) { const n = far(o.x, o.y, f.x, f.y) || 1, gap = o.r + f.r - n; if (gap > 0) { f.x += ((f.x - o.x) / n) * gap * 0.5; f.y += ((f.y - o.y) / n) * gap * 0.5; } }
    const blocked = this.keepIn(f, f.r);
    if (blocked && f.act === 'dash') { this.act(f, 'dizzy', f.kind === 'boss' ? 1.5 : 1.1); this.say({ e: 'land', x: f.x, y: f.y, r: 0 }); }
    if (f.act !== 'dizzy' && f.act !== 'leap' && far(f.x, f.y, this.x, this.y) < f.r + HERO_R - 6) this.hurt();
  }

  /** How often a master writes: twice, the last one three times. */
  private get verses(): number { return this.gear.floor < 4 ? 2 : 3; }
  /** Five masters of the floors. All write a formula when a part of their strength is gone; its answer is the light that stuns them. */
  private boss(f: Foe, dt: number, end: boolean, speed: number, pace: number): void {
    const kind = this.gear.floor, move = kind < 4 ? kind : f.count % 4;
    if (f.act === 'write') { f.turn += dt * 10; if (end) { f.t = 0; f.dur = 3.4 / pace; this.burst(f, kind > 2 ? 9 : 7, 105); } return; }
    if (f.stage < this.verses && f.hp <= f.full * (1 - (f.stage + 1) / (this.verses + 1)) + 0.5 && f.act !== 'leap' && f.act !== 'dash') {
      f.stage++; this.act(f, 'write', 3.4 / pace); f.x = 0; f.y = 130; this.tries = 0;
      this.pose(this.tutor.next(this.level(), kind === 4)); this.say({ e: 'write', foe: f });
      return;
    }
    if (f.act === 'dizzy') { if (end) this.act(f, 'rest', 0.6); return; }
    if (f.act === 'rest') { if (end) { f.count++; if (move === 0) { this.act(f, 'leap', 0.85 / pace); f.tx = this.x; f.ty = this.y; } else if (move === 1) { this.act(f, 'wind', 0.85 / pace); f.tx = this.x; f.ty = this.y; } else if (move === 2) this.act(f, 'spin', 2.2); else this.act(f, 'walk', 1.6); } }
    else if (f.act === 'leap') {
      f.vx = (f.tx - f.x) / Math.max(0.05, f.dur - f.t); f.vy = (f.ty - f.y) / Math.max(0.05, f.dur - f.t);
      if (end) { f.x = f.tx; f.y = f.ty; this.rings.push({ x: f.x, y: f.y, r: f.r, max: 165, done: false }); this.say({ e: 'land', x: f.x, y: f.y, r: 165 }); this.act(f, 'rest', 1.5 / pace); }
    } else if (f.act === 'wind') { if (end) { this.act(f, 'dash', 1.3); this.aim(f, 440 * pace, f.tx, f.ty); } }
    else if (f.act === 'dash') { if (end) this.act(f, 'dizzy', 1.2); }
    else if (f.act === 'spin') { const before = Math.floor((f.t - dt) / 0.16), now = Math.floor(f.t / 0.16); if (now > before) { this.shoot(f.x, f.y, f.turn, 125); this.shoot(f.x, f.y, f.turn + 180, 125); f.turn += 23; if (now % 3 === 0) this.say({ e: 'shoot', x: f.x, y: f.y }); } this.aim(f, speed * 0.5); if (end) this.act(f, 'rest', 1.6 / pace); }
    else if (f.act === 'walk') { this.aim(f, speed); if (end) { const a = (Math.atan2(this.y - f.y, this.x - f.x) * 180) / Math.PI; for (const s of [-36, -18, 0, 18, 36]) this.shoot(f.x, f.y, a + s, 160); this.say({ e: 'shoot', x: f.x, y: f.y }); if (this.foes.length < 3 && f.count % 2) this.spawn('blot', f.x + 70, f.y - 30, true); this.act(f, 'rest', 1.5 / pace); } }
  }

  /** Keeps something inside the walls and out of the pillars; true when it ran into one. */
  private keepIn(o: { x: number; y: number }, r: number): boolean {
    let hit = false;
    const hero = (o as unknown) === this;
    // The slate hangs over the upper wall: his head stays below it.
    const x = clamp(o.x, FLOOR.left + r, FLOOR.right - r), y = clamp(o.y, FLOOR.bottom + r, FLOOR.top - (hero ? 56 : Math.max(r, 40)));
    if (x !== o.x || y !== o.y) { hit = true; o.x = x; o.y = y; }
    // Whoever walks straight into something round slips past it on the side.
    const round = (px: number, py: number, pr: number): void => {
      const n = far(o.x, o.y, px, py), gap = pr + r - n; if (gap <= 0) return;
      hit = true; const u = n || 1, ux = (o.x - px) / u, uy = (o.y - py) / u;
      o.x += ux * gap; o.y += uy * gap;
      if (hero && Math.hypot(this.vx, this.vy) > 60) { const into = -(this.vx * ux + this.vy * uy), side = -this.vx * uy + this.vy * ux; if (into > 0 && Math.abs(side) < into * 0.6) { const s = side < 0 ? -1.6 : 1.6; o.x -= uy * s; o.y += ux * s; } }
    };
    for (const c of this.crates) {
      if (hero) { const n = far(o.x, o.y, c.x, c.y), gap = CRATE_R + r - n; if (gap > 0) { const u = n || 1; this.shove(c, ((c.x - o.x) / u) * gap * 0.7, ((c.y - o.y) / u) * gap * 0.7); } }
      round(c.x, c.y, CRATE_R);
    }
    for (const [px, py, pr] of this.pillars) round(px, py, pr);
    for (const t of this.things) if (t.kind === 'chest' || t.kind === 'spring' || t.kind === 'start' || t.kind === 'lamp' || t.kind === 'stone') round(t.x, t.y, t.kind === 'stone' ? 48 : 28);
    return hit;
  }
  private hurt(): void {
    if (this.safe > 0 || this.dash > 0 || this.down) return;
    this.gear.hp -= MODES[this.gear.mode].hurt; this.safe = 1.1;
    this.say({ e: 'ouch', x: this.x, y: this.y });
    if (this.gear.hp <= 0) { this.gear.hp = 0; this.down = true; this.say({ e: 'down' }); }
  }
  private strike(f: Foe, hurt: number, angle: number, push: number): void {
    if (f.shield || f.act === 'write') { this.say({ e: 'clink', x: f.x, y: f.y }); return; }
    const n = Math.round(hurt * (f.kind === 'boss' && f.act === 'dizzy' ? 1.6 : 1));
    // No tool is strong enough to skip a formula of a master.
    f.hp = Math.max(f.kind === 'boss' && f.stage < this.verses ? f.full * (1 - (f.stage + 1) / (this.verses + 1)) : -99, f.hp - n); f.hit = 0.16;
    if (f.kind !== 'boss' && f.act !== 'dash') { f.x += Math.cos(angle) * push * 0.09; f.y += Math.sin(angle) * push * 0.09; this.keepIn(f, f.r); }
    this.say({ e: 'hit', foe: f, hurt: n, x: f.x, y: f.y });
    if (f.hp > 0) return;
    this.foes = this.foes.filter((o) => o !== f);
    this.gear.score += FOES[f.kind].score * (f.small ? 0.5 : 1);
    this.say({ e: 'die', foe: f });
    if (f.kind === 'twin') { this.say({ e: 'split', foe: f }); this.spawn('blot', f.x - 26, f.y, true); this.spawn('blot', f.x + 26, f.y, true); }
    this.drop(f.x, f.y, f.kind === 'blot' ? 0.07 : 0.16);
    if (f.kind === 'boss') { this.board = null; this.things = this.things.filter((t) => t.kind !== 'stone'); this.clear(); }
  }
  private drop(x: number, y: number, heart: number): void {
    // The weaker he is, the more likely a heart.
    const need = 1 - this.gear.hp / this.gear.full;
    this.drops.push({ id: this.ids++, x, y, kind: this.d.chance(heart + need * 0.18) ? 'half' : 'spark', age: 0 });
  }

  // ───────── One step ─────────

  step(dt: number, hands: Hands): void {
    this.happened = [];
    if (this.down || this.asking) return;
    this.time += dt;
    const push = Math.min(1, Math.hypot(hands.x, hands.y)), walking = push > 0.12;
    this.ready = Math.max(0, this.ready - dt); this.safe = Math.max(0, this.safe - dt); this.swing = Math.max(0, this.swing - dt); this.hopping = Math.max(0, this.hopping - dt);
    this.near = this.nearest();
    if (hands.use) {
      if (this.near) { const t = this.near; if ('shield' in t) { this.asking = { shield: t, ask: t.shield!, tries: 0 }; this.say({ e: 'ask', ask: t.shield!, stars: this.level(), for: 'shield' }); return; } this.useThing(t); this.near = null; if (this.asking) return; }
      else if (this.ready <= 0) {
        this.dash = 0.18; this.ready = this.gear.charms.includes('cloak') ? 0.42 : 0.75; this.safe = Math.max(this.safe, 0.3); this.say({ e: 'dodge' });
        if (walking) this.face = (Math.atan2(hands.y, hands.x) * 180) / Math.PI;
      }
    }
    // Walking.
    const top = this.gear.charms.includes('boots') ? 245 : 212, a = (this.face * Math.PI) / 180;
    if (this.dash > 0) { this.dash -= dt; this.vx = Math.cos(a) * 560; this.vy = Math.sin(a) * 560; }
    else {
      const wx = hands.x * top, wy = hands.y * top, k = Math.min(1, dt * 14);
      this.vx += ((walking ? wx : 0) - this.vx) * k; this.vy += ((walking ? wy : 0) - this.vy) * k;
      if (walking) this.face = (Math.atan2(hands.y, hands.x) * 180) / Math.PI;
    }
    const oldY = this.y;
    this.x += this.vx * dt; this.y += this.vy * dt;
    this.keepIn(this, HERO_R);
    if (this.room.kind === 'bridge') this.onBridge(oldY);
    this.doors();
    // The dark holds still while a formula is open and he stands.
    const still = this.board && !walking && this.dash <= 0 ? 0.06 : 1, t = dt * still;
    for (const f of [...this.foes]) this.foe(f, t);
    for (const s of this.shots) {
      s.x += s.vx * t; s.y += s.vy * t; s.life -= t;
      if (s.x < FLOOR.left || s.x > FLOOR.right || s.y < FLOOR.bottom || s.y > FLOOR.top || this.pillars.some(([x, y, r]) => far(x, y, s.x, s.y) < r) || this.crates.some((c) => far(c.x, c.y, s.x, s.y) < CRATE_R)) s.life = 0;
      else if (this.dash <= 0 && far(s.x, s.y, this.x, this.y) < s.r + HERO_R - 5) { if (this.safe <= 0) s.life = 0; this.hurt(); }
    }
    this.shots = this.shots.filter((s) => s.life > 0);
    for (const r of this.rings) { r.r += t * 250; const n = far(r.x, r.y, this.x, this.y); if (!r.done && Math.abs(n - r.r) < 15 && r.r < r.max) this.hurt(); }
    this.rings = this.rings.filter((r) => r.r < r.max);
    this.fight(dt);
    for (const p of this.drops) {
      p.age += dt;
      const n = far(p.x, p.y, this.x, this.y);
      if (p.age > 0.35 && n < 120) { p.x += ((this.x - p.x) / (n || 1)) * 330 * dt; p.y += ((this.y - p.y) / (n || 1)) * 330 * dt; }
      if (n < 26 && p.age > 0.2) { p.age = 99; if (p.kind === 'half') this.gear.hp = Math.min(this.gear.full, this.gear.hp + 1); else this.gear.score += 5; this.say({ e: 'take', kind: p.kind, x: p.x, y: p.y }); }
    }
    this.drops = this.drops.filter((p) => p.age < 40);
    for (const g of this.glows) if (!g.lit && far(g.x, g.y, this.x, this.y) < 74) { g.lit = true; this.gear.score += 2; this.say({ e: 'glow', x: g.x, y: g.y }); }
    // The next group of a fight.
    if (this.room.kind === 'fight' && !this.open && !this.foes.length) {
      this.pause -= dt;
      if (this.pause <= 0) {
        if (this.wave >= this.room.waves.length) this.clear();
        else { for (const k of this.room.waves[this.wave]) this.spawn(k, ...this.free()); this.wave++; this.pause = 0.6; this.say({ e: 'wave' }); }
      }
    }
  }

  private nearest(): Thing | Foe | null {
    let best: Thing | Foe | null = null, least = REACH;
    if (this.hopping > 0 || this.dash > 0) return null;
    for (const t of this.things) {
      if (t.gone || (t.kind === 'chest' && t.lit) || (t.kind === 'lamp' && t.lit)) continue;
      if (t.kind === 'start' && (!t.lit || this.gear.hp >= this.gear.full)) continue;
      if (t.kind === 'chest' && this.things.some((o) => o.kind === 'chest' && o.lit)) continue;
      if (t.kind === 'plank') { const n = Math.abs(t.x - this.x); if (t.y - this.y < 92 && n < 76 && n < least) { best = t; least = n; } continue; }
      const n = far(t.x, t.y, this.x, this.y);
      if (n < least) { best = t; least = n; }
    }
    if (best) return best;
    least = 96;
    for (const f of this.foes) if (f.shield) { const n = far(f.x, f.y, this.x, this.y); if (n < least) { best = f; least = n; } }
    return best;
  }
  /** Over the gap only the rows that hold carry him. */
  private onBridge(oldY: number): void {
    if (this.rows >= 4) return;
    const top = this.rows ? GAP.first + (this.rows - 1) * GAP.row + 18 : GAP.bottom - 8;
    if (this.y > top) { this.y = oldY > top ? top : Math.min(oldY, top); this.vy = 0; }
  }
  private doors(): void {
    if (!this.open) return;
    for (const way of ['up', 'down', 'left', 'right'] as Way[]) {
      const d = DOORS[way];
      if (this.room.exits[way] === undefined || (d.x ? Math.abs(this.x - d.x) > 40 || Math.abs(this.y - d.y) > 40 : Math.abs(this.x) > 54 || Math.abs(this.y - d.y) > 74)) continue;
      if ((way === 'up' && this.vy > 30) || (way === 'down' && this.vy < -30) || (way === 'left' && this.vx < -30) || (way === 'right' && this.vx > 30)) { this.say({ e: 'exit', way }); return; }
    }
  }

  /** The weapon strikes by itself when something is in reach. */
  private fight(dt: number): void {
    const { gear } = this, w = WEAPONS[gear.weapon];
    for (const b of this.bolts) {
      b.age += dt;
      if (b.way === 'return') {
        // Out, a short stop, and back to his hand.
        if (b.age > 0.42) { const n = far(b.x, b.y, this.x, this.y) || 1; b.vx = ((this.x - b.x) / n) * 560; b.vy = ((this.y - b.y) / n) * 560; if (b.age - dt <= 0.42) b.hits = []; if (n < 26) b.age = 9; }
      } else if (b.way === 'beads') {
        const f = this.foes.find((o) => o.id === b.foe) ?? this.foes[0];
        if (f) { const n = far(f.x, f.y, b.x, b.y) || 1, k = Math.min(1, dt * 7); b.vx += (((f.x - b.x) / n) * 430 - b.vx) * k; b.vy += (((f.y - b.y) / n) * 430 - b.vy) * k; }
      }
      b.x += b.vx * dt; b.y += b.vy * dt;
      for (const f of [...this.foes]) if (!b.hits.includes(f.id) && f.act !== 'leap' && far(f.x, f.y, b.x, b.y) < f.r + 14) { b.hits.push(f.id); this.strike(f, b.hurt, Math.atan2(b.vy, b.vx), w.push); if (b.way !== 'return') b.age = 9; }
      for (const p of this.pots) if (p.whole && far(p.x, p.y, b.x, b.y) < 26) this.smash(p);
    }
    this.bolts = this.bolts.filter((b) => b.age < (b.way === 'return' ? 2.5 : 0.95) && Math.abs(b.x) < 260 && b.y < 260 && b.y > -450);
    if (this.swing > 0 || this.hopping > 0 || (w.way === 'return' && this.bolts.length)) return;
    let foe: Foe | null = null, least = w.reach;
    for (const f of this.foes) if (f.act !== 'leap' && !f.shield && f.act !== 'write') { const n = far(f.x, f.y, this.x, this.y) - f.r; if (n < least) { foe = f; least = n; } }
    const pot = foe ? null : this.pots.find((p) => p.whole && far(p.x, p.y, this.x, this.y) < 62);
    if (!foe && !pot) return;
    const goal = (foe ?? pot)!, angle = Math.atan2(goal.y - this.y, goal.x - this.x);
    this.swing = w.every;
    this.say({ e: 'swing', weapon: gear.weapon, x: this.x, y: this.y, angle: (angle * 180) / Math.PI });
    if (pot) { this.smash(pot); return; }
    const inArc = (x: number, y: number): boolean => { const t = Math.atan2(y - this.y, x - this.x) - angle; return Math.abs(Math.atan2(Math.sin(t), Math.cos(t))) <= (w.arc * Math.PI) / 360 + 0.1; };
    if (w.way === 'swing') { for (const f of [...this.foes]) if (f.act !== 'leap' && far(f.x, f.y, this.x, this.y) - f.r < w.reach && inArc(f.x, f.y)) this.strike(f, w.hurt, Math.atan2(f.y - this.y, f.x - this.x), w.push); for (const p of this.pots) if (p.whole && far(p.x, p.y, this.x, this.y) < w.reach && inArc(p.x, p.y)) this.smash(p); }
    else if (w.way === 'line') { for (const f of [...this.foes]) { const dx = f.x - this.x, dy = f.y - this.y, along = dx * Math.cos(angle) + dy * Math.sin(angle), off = Math.abs(-dx * Math.sin(angle) + dy * Math.cos(angle)); if (f.act !== 'leap' && along > 0 && along < w.reach + f.r && off < f.r + 12) this.strike(f, w.hurt, angle, w.push); } }
    else for (const s of w.way === 'beads' ? [-0.5, 0, 0.5] : [0]) this.bolts.push({ id: this.ids++, way: w.way, x: this.x, y: this.y + 8, vx: Math.cos(angle + s) * (w.way === 'return' ? 500 : 460), vy: Math.sin(angle + s) * (w.way === 'return' ? 500 : 460), age: 0, hits: [], hurt: w.hurt, foe: foe!.id });
  }
  private smash(p: Pot): void { p.whole = false; this.say({ e: 'pot', x: p.x, y: p.y }); this.drop(p.x, p.y, 0.12); }
}
