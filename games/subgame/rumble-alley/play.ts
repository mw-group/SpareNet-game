// A game on the screen: match.ts keeps the score, alley.ts shows the alley, this file takes the throw from the finger,
// the keys, the club or the network and tells the story of every throw.
import type { Actor, Ctx, Loop } from '../../../engine/api/core';
import type { Room } from '../../../engine/api/net';
import type { Fx } from '../../../engine/api/fx';
import { choose, STRENGTH, toward } from './ai';
import { AIR, DUST, SHINE, SPARE, SWIPE, knock, strike } from './effects';
import { Alley, Bowler } from './alley';
import { Lobby } from './lobby';
import { Match, result, type Outcome, type Seat, type Told } from './match';
import { Panel, dress, hand } from './panel';
import { BALL_R, HALF, HEAD, STEP, type Sim, type Throw } from './pins';
import { sheet } from './rules';
import { H, PAL, PRINT, W } from './skin';
import { hear, SOUNDS } from './sounds';
import { TEXT, langOf, type Words } from './text';

export interface Setup { mode: 'solo' | 'club' | 'local' | 'online'; seats: Seat[]; place: number }
export interface Saved { best: number; games: number; wins: number; place: number; animal: number }
export const loadSaved = (ctx: Ctx): Saved => ctx.save.get<Saved>('club', { best: 0, games: 0, wins: 0, place: 0, animal: 0 });

const EDGE = HALF - BALL_R + 0.02;
/** Seconds from the start of the steps until the ball leaves the hand, and how fast the steps are played. */
const PACE = 1.15, RELEASE = 0.95 / PACE, START = -2.75, LINE = -0.36, SIDE = 0.35;
const clamp = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v));

/** The score card: all frames of who bowls, and a chip for everybody. */
class Board {
  private p: Panel;
  /** Every little box twice: dark print, and red for strikes and spares. */
  private marks: { dark: Actor; red: Actor; is: string }[] = [];
  private sums: Actor[] = [];
  private lamps: Actor[] = [];
  private face: Actor;
  private box: Actor;
  private chips: { back: Actor; sum: Actor; face: Actor }[] = [];
  private readonly left = -186;
  constructor(ctx: Ctx, private match: Match, private fire: Fx) {
    const p = (this.p = new Panel(ctx, 40, 0)), y = H / 2 - 56;
    p.board(-36, y, 456, 88, 'sheet');
    this.box = p.plate(0, y, 34, 76, '#ffd25766', 6, 1);
    this.face = p.picture(-230, y, 'face0', 58);
    for (let f = 0; f < 10; f++) {
      const x = this.x(f);
      if (f) p.plate(x - 18, y, 1.5, 72, '#d8b98a', 0, 1);
      p.text(x + (f === 9 ? 9 : 0), y + 31, String(f + 1), 13, PAL.faint, 'center', undefined, PRINT);
      for (let k = 0; k < (f === 9 ? 3 : 2); k++) {
        const [dark, red] = [PAL.print, PAL.red].map((color) => p.text(x + (k - 0.5) * (f === 9 ? 18 : 17), y + 9, ' ', 21, color, 'center', undefined, { ...PRINT, font: 'number' }));
        this.marks.push({ dark, red, is: ' ' });
      }
      this.sums.push(p.text(x + (f === 9 ? 9 : 0), y - 23, ' ', f === 9 ? 22 : 17, PAL.print, 'center', undefined, { ...PRINT, font: 'number' }));
    }
    if (match.seats.length > 1) match.seats.forEach((s, i) => {
      const x = -W / 2 + 74 + i * 131, cy = H / 2 - 132, back = p.board(x, cy, 124, 52, 'plaque');
      this.chips.push({ back, face: p.picture(x - 34, cy, 'face' + s.animal, 42), sum: p.text(x + 20, cy, '0', 25, PAL.paper, 'center', undefined, { font: 'number' }) });
    });
    // Which pins stand, like the lamps above a real alley.
    const lx = W / 2 - 52, ly = H / 2 - (match.seats.length > 1 ? 218 : 156);
    p.board(lx, ly, 88, 84, 'plaque');
    for (const [dx, dy] of [[0, -1.5], [-0.5, -0.5], [0.5, -0.5], [-1, 0.5], [0, 0.5], [1, 0.5], [-1.5, 1.5], [-0.5, 1.5], [0.5, 1.5], [1.5, 1.5]]) this.lamps.push(p.dot(lx + dx * 17, ly + dy * 15, 5.5, '#ffe9b0', 5));
    this.lamp(match.up);
    this.fresh();
  }
  private x(f: number): number { return this.left + f * 36 + (f === 9 ? 2 : 0); }
  lamp(up: boolean[]): void { this.lamps.forEach((a, i) => { a.alpha = up[i] ? 1 : 0.18; }); }
  /** Shows the sheet of `seat`; `lit` lets its last total light up. */
  fresh(seat = this.match.turn, lit = false): void {
    const s = this.match.seats[seat], frames = sheet(this.match.rolls[seat]), at = Math.min(9, this.match.where(seat).frame), y = H / 2 - 56;
    this.face.setImage('face' + s.animal);
    let m = 0;
    frames.forEach((f, i) => {
      for (let k = 0; k < (i === 9 ? 3 : 2); k++) {
        // A strike stands in the second little box, as on a real sheet.
        const mark = i < 9 && f.marks[0] === 'X' ? (k ? 'X' : ' ') : f.marks[k] ?? ' ', a = this.marks[m++];
        if (a.is === mark) continue;
        const red = mark === 'X' || mark === '/';
        a.is = mark; a.dark.setText(red ? ' ' : mark); a.red.setText(red ? mark : ' ');
      }
      this.sums[i].setText(f.total === null ? ' ' : String(f.total));
    });
    this.box.x = this.x(at) + (at === 9 ? 9 : 0); this.box.scaleX = at === 9 ? 1.55 : 1;
    this.chips.forEach((c, i) => { c.sum.setText(String(this.match.points(i))); c.back.alpha = i === seat ? 1 : 0.55; c.face.alpha = c.sum.alpha = i === seat ? 1 : 0.75; });
    if (lit) { const done = frames.filter((f) => f.total !== null).length - 1; if (done >= 0) this.fire.burst(SHINE, this.x(done), y - 23, { layer: 48, scale: 0.6 }); }
  }
  show(on: boolean): void { for (const a of this.p.all) a.visible = on; }
}

/** A throw on its way over the network, with what it did on the machine that threw. */
interface Sent { n: number; t: Throw; end: Told }

type Phase = 'turn' | 'aim' | 'steps' | 'roll' | 'after' | 'tidy' | 'end';

export class Play {
  readonly match: Match;
  phase: Phase = 'turn';
  private fire: Fx;
  private alley: Alley;
  private board: Board;
  private words: Words;
  private corner: Panel;
  private menu: Panel | null = null;
  private wait = 0;
  private time = 0;
  /** Where the ball starts, how the keys have turned the aim and how much they curve. */
  private x = 0;
  private slope = 0;
  private bend = 0;
  private power = -1;
  private finger: { x: number; y: number; t: number }[] = [];
  private from: { x: number; at: number } | null = null;
  private next: Throw | null = null;
  private sim: Sim | null = null;
  private out: Outcome | null = null;
  private loose = { x: 0, y: 0, z: 0 };
  private rolling = 0;
  private hits = 0;
  private broke = false;
  private roll: Loop | null = null;
  private banner: Actor[] = [];
  private note: { panel: Panel; left: number } | null = null;
  private hinted = 0;
  /** Throws that have come over the network and wait for their turn, and how many have come in all. */
  private waiting: Sent[] = [];
  private taken = 0;
  private told: Told | null = null;
  private gone = new Set<number>();
  private idle = 0;

  constructor(private ctx: Ctx, private setup: Setup, private room: Room | null = null) {
    this.words = TEXT[langOf(ctx)];
    this.match = new Match(setup.seats);
    this.fire = dress(ctx, 30);
    this.alley = new Alley(ctx, setup.place, setup.seats.map((s) => s.animal), (what) => hear(ctx, what, { volume: 0.6 }));
    this.fire.emitter(AIR[setup.place], { x: 0, y: setup.place === 1 ? 260 : 0, rate: 1.6, layer: 5 });
    this.board = new Board(ctx, this.match, this.fire);
    this.corner = new Panel(ctx, 38, 0);
    this.corner.button(W / 2 - 46, H / 2 - 56, 66, 66, 'plaque', () => this.pause());
    for (const d of [-8, 8]) this.corner.plate(W / 2 - 46 + d, H / 2 - 56, 7, 24, '#fff3dc', 3, 5);
    ctx.audio.music(setup.place === 0 || setup.place === 3 ? 'warm' : 'night', { volume: 0.4 });
    ctx.platform.event('level_start', { level: setup.place + 1, mode: setup.mode, players: setup.seats.length });
    if (room) this.online(room);
    this.turn(true);
  }

  // ───── the course of the game ─────

  private get seat(): Seat { return this.match.seats[this.match.turn]; }
  private get bowler(): Bowler { return this.alley.club[this.match.turn]; }
  private name(i: number): string { const s = this.match.seats[i]; return s.name || this.words.names[s.animal]; }

  /** Somebody steps up. `first`: with a ball in the hand from the start, for the opening of the game. */
  private turn(first = false): void {
    const { match, alley } = this, who = this.seat, w = this.words, fresh = match.where().fresh || first;
    this.phase = 'turn'; this.wait = first ? 0.8 : fresh && match.seats.length > 1 ? 0.75 : 0.3; this.idle = 0;
    alley.clear(); alley.follow(-1);
    alley.club.forEach((b, i) => {
      const mine = i === match.turn;
      b.hold(mine); b.face(mine ? 0 : i % 2 ? 214 : 150, first);
      if (mine) { b.play('ready'); b.at(this.x - SIDE, START); }
      else { const k = [0, 1, 2, 3].filter((q) => q !== match.turn).indexOf(i); b.at([1.18, -1.18, 1.22][k], [4.6, 6.2, 8.4][k]); b.play('idle'); }
    });
    this.board.fresh(); this.board.lamp(match.up);
    if (match.seats.length > 1 && match.where().ball === 0) {
      const mine = who.kind === 'me' && match.seats.filter((s) => s.kind === 'me').length === 1;
      this.shout(mine ? w.yours : w.turn.replace('n', this.name(match.turn)), 46, 1.1);
      hear(this.ctx, 'turn', { volume: 0.5 });
    }
    this.x = who.kind === 'me' ? clamp(this.x, -EDGE, EDGE) : 0;
    this.slope = this.bend = 0; this.power = -1; this.finger = []; this.from = null; this.next = null;
  }
  private get mine(): boolean { return this.seat.kind === 'me'; }
  private get driven(): boolean { return this.seat.kind === 'cpu' || (this.gone.has(this.match.turn) && !!this.room?.me.host); }
  /** Seconds after which this machine throws for somebody who does not: first the one himself, then the others one by one. */
  private get patience(): number { return this.mine ? 45 : 60 + this.room!.me.seat * 8; }

  private aimed(dt: number): void {
    const who = this.seat;
    this.idle += dt;
    if (this.waiting.length) { const s = this.waiting.shift()!; this.told = s.end; this.steps(s.t); return; }
    // Online nobody waits for ever.
    if (this.room && this.idle > this.patience) this.throw(choose(who.animal, 0, this.match.left, () => this.ctx.random.next()));
    if (this.mine) {
      this.finger1(); this.keys(dt);
      this.hint(dt);
      if (this.phase !== 'aim') return;
      this.alley.aim(true, this.x, this.slope);
    } else if (this.driven) {
      const next = (this.next ??= choose(who.animal, STRENGTH, this.match.left, () => this.ctx.random.next()));
      // They walk to their place and take a moment before they throw.
      this.x += clamp(next.x - this.x, -dt * 0.5, dt * 0.5);
      if (this.idle > 1.15 && Math.abs(this.x - next.x) < 0.004) this.throw(next);
    }
    this.bowler.at(this.x - SIDE, START);
    this.alley.follow(-1, this.x);
  }

  /** A throw is decided here. Online it goes to everybody and is played when it comes back. */
  private throw(t: Throw): void {
    const clean: Throw = { x: clamp(t.x, -EDGE, EDGE), aim: clamp(t.aim, -0.09, 0.09), speed: clamp(t.speed, 5, 10.5), spin: clamp(t.spin, -1, 1) };
    if (this.room) {
      if (this.idle > 1e5) return;
      const sim = this.match.begin(clean);
      while (!sim.done) sim.run(400);
      this.room.send('throw', { n: this.match.count, t: clean, end: result(sim) } satisfies Sent);
      this.idle = 1e6;
      return;
    }
    this.steps(clean);
  }
  private steps(t: Throw): void {
    this.next = t; this.x = t.x; this.phase = 'steps'; this.time = 0;
    this.alley.aim(false);
    this.quiet();
    const b = this.bowler;
    b.face(0, true); b.play('throw', true, PACE);
  }
  private stepping(): void {
    const k = Math.min(1, this.time / RELEASE), b = this.bowler;
    // Quicker and quicker, with a slide at the end.
    b.at(this.x - SIDE, START + (LINE - START) * (k * k * (2.2 - 1.2 * k)));
    if (k < 1) return;
    this.loose = { x: this.x, y: 0.2, z: LINE + 0.1 };
    b.hold(false);
    this.sim = this.match.begin(this.next!);
    this.phase = 'roll'; this.time = 0; this.hits = 0; this.broke = false; this.rolling = 0;
    hear(this.ctx, 'drop', { volume: 0.7 });
    if (SOUNDS.roll) this.roll = this.ctx.audio.loop('roll', { volume: 0.3, rate: 0.9 });
    this.alley.club.forEach((c, i) => { if (i !== this.match.turn) c.face(i % 2 ? 330 : 30); });
    const t = this.next!, note = `${(t.speed * 3.6).toFixed(0)} km/h` + (Math.abs(t.spin) > 0.08 ? (t.spin > 0 ? '   ← ' : '   → ') + Math.round(Math.abs(t.spin) * 100) + '%' : '');
    this.say(note, 2.6);
  }
  private rolls(dt: number): void {
    const sim = this.sim!, { alley } = this;
    // As many steps as the frame needs and none left over: a rest carried to the next frame shows as a jerk.
    sim.run(Math.max(1, Math.round(dt / STEP)));
    const b = sim.ball;
    alley.show(sim, this.seat.animal, this.time / 0.16, this.loose);
    alley.follow(Math.max(0, b.z), this.x);
    if (this.roll) { const on = !b.pit && !b.gutter; this.roll.volume = on ? 0.28 + 0.5 * Math.min(1, b.z / HEAD) : 0; this.roll.rate = clamp(0.55 + b.vz * 0.055, 0.5, 1.3); if (b.pit) { this.roll.stop(0.15); this.roll = null; } }
    this.heard(sim, dt);
    if (this.time > 0.9 && this.bowler.thing.clip === 'throw' && !this.bowler.thing.playing) this.bowler.play('idle');
    if (sim.done) this.landed();
  }
  /** Turns knocks into sound and sparks; there are hundreds of them, so only the loud ones count. */
  private heard(sim: Sim, dt: number): void {
    this.rolling = Math.max(0, this.rolling - dt * 14);
    for (const h of sim.hits) {
      const near = Math.min(1, h.power);
      if (h.kind === 'ball' && !this.broke) {
        this.broke = true;
        const many = this.match.up.filter(Boolean).length;
        if (many > 3) hear(this.ctx, 'crash', { volume: 0.55 + 0.45 * (many / 10) }); else hear(this.ctx, 'pin', { volume: 0.9 });
        this.spark(knock(many > 3 ? 1 : 0.6), h.x, h.y + 0.1, h.z);
      } else if ((h.kind === 'pin' || h.kind === 'ball') && near > 0.12 && this.rolling < 3) {
        this.rolling++;
        hear(this.ctx, 'pin', { volume: 0.2 + 0.5 * near, rate: 0.94 + this.ctx.random.next() * 0.12 });
        if (near > 0.35 && this.hits++ < 9) this.spark(knock(0.32), h.x, h.y, h.z);
      } else if (h.kind === 'gutter') { hear(this.ctx, 'gutter', { volume: 0.8 }); this.spark(DUST, h.x, 0, h.z); this.shout(this.words.gutter, 44, 1.2, PAL.dim); }
      else if (h.kind === 'pit') hear(this.ctx, 'thud', { volume: 0.7 });
      else if (h.kind === 'land') this.spark(DUST, h.x, 0, h.z);
    }
    sim.hits = [];
  }
  private spark(what: Parameters<Fx['burst']>[0], x: number, y: number, z: number): void { const p = this.alley.on(x, y, z); if (p) this.fire.burst(what, p.x, p.y, { layer: 20 }); }

  /** Everything lies still: what was it? */
  private landed(): void {
    const { match, words: w, ctx } = this, who = this.bowler, sim = this.sim!;
    this.roll?.stop(0.1); this.roll = null;
    const seat = match.turn, second = !match.where().fresh, o = (this.out = match.finish(sim, this.told));
    this.told = null;
    this.phase = 'after'; this.time = 0;
    this.board.fresh(seat, true); this.board.lamp(o.up);
    const middle = this.alley.on(0, 0.3, HEAD) ?? { x: 0, y: 0 }, others = this.alley.club.filter((_, i) => i !== seat);
    if (o.strike) {
      this.wait = 2.3;
      const word = o.row === 1 ? w.strike : o.row === 2 ? w.double : o.row === 3 ? w.turkey : w.many.replace('n', String(o.row));
      this.shout(word, 86, 1.7, PAL.gold); this.fire.burst(strike(o.row), middle.x, middle.y + 40, { layer: 46 });
      hear(ctx, o.row > 1 ? 'more' + Math.min(3, o.row - 1) : 'strike', { volume: 0.9 });
      who.play('cheer'); others.forEach((b) => b.play('clap'));
    } else if (o.spare) {
      this.wait = 1.9;
      this.shout(w.spare, 74, 1.4, '#a9f0e2'); this.fire.burst(SPARE, middle.x, middle.y + 40, { layer: 46 });
      hear(ctx, 'spare', { volume: 0.85 });
      who.play('glad', true); others.forEach((b) => b.play('clap'));
    } else {
      this.wait = 1.05;
      if (!o.gutter) this.shout(o.split ? w.split : o.down ? w.down.replace('n', String(o.down)) : w.none, 44, 0.95, o.split ? '#ffb08a' : PAL.paper);
      if (o.split) hear(ctx, 'split', { volume: 0.7 }); else if (second && !o.gutter) hear(ctx, 'open', { volume: 0.55 });
      if (o.down < 3 || (second && o.up.some(Boolean))) who.play('sad', true);
    }
  }
  private after(): void {
    const o = this.out!, big = o.strike || o.spare;
    // After a great throw the camera goes back at once: the bowler turns round and shows his joy.
    if (big && this.time > 0.95) { this.alley.follow(-1, this.x); this.alley.club[o.seat].face(180); }
    if (this.time < this.wait) return;
    this.phase = 'tidy';
    const sim = this.sim!;
    this.alley.follow(-1, this.x);
    this.alley.tidy(sim, o.fresh ? Array(10).fill(false) : o.up, o.fresh, () => { if (o.over) void this.end(); else this.turn(); });
  }

  // ───── the throw by finger and by keys ─────

  /** Metres on the lane for one unit of the screen, at the bowler. */
  private readonly reach = 0.0042;
  private finger1(): void {
    const p = this.ctx.input.pointer;
    if (p.pressed) { this.from = { x: p.x, at: this.x }; this.finger = []; this.power = -1; }
    if (!this.from) return;
    if (p.down) {
      const f = this.finger, last = f[f.length - 1];
      f.push({ x: p.x, y: p.y, t: this.time });
      // Down again or resting: the swipe begins anew from here.
      if (last && p.y < last.y - 3) f.splice(0, f.length - 1);
      while (f.length > 2 && f[f.length - 1].t - f[0].t > 0.9) f.shift();
      const up = p.y - f[0].y, across = Math.abs(p.x - f[0].x);
      if (up < 36 || across > up * 1.6) {
        if (across > 6 && across > up) { this.x = clamp(this.from.at + (p.x - this.from.x) * this.reach, -EDGE, EDGE); }
      } else this.fire.burst(SWIPE, p.x, p.y, { layer: 36 });
      return;
    }
    const f = this.finger;
    this.from = null;
    if (f.length < 3) return;
    const t = this.read(f);
    if (t) this.throw(this.human(t, 0.02));
  }
  /** Direction, speed and bend of a swipe become a throw. */
  private read(all: { x: number; y: number; t: number }[]): Throw | null {
    // What counts is the last stretch in which the finger really moved up.
    let k = all.length - 1;
    while (k > 0 && all[k].y > all[k - 1].y - 0.5 && all[all.length - 1].t - all[k - 1].t < 0.5) k--;
    const f = all.slice(k), a = f[0], b = f[f.length - 1], dx = b.x - a.x, dy = b.y - a.y, long = Math.hypot(dx, dy);
    if (dy < 90 || Math.abs(dx) > dy) return null;
    // How far the path swings out beside the straight line between its ends.
    let out = 0;
    for (const p of f) { const d = ((p.x - a.x) * dy - (p.y - a.y) * dx) / long; if (Math.abs(d) > Math.abs(out)) out = d; }
    const fast = long / Math.max(0.05, b.t - a.t), bow = out / long;
    // A broad middle: anything between a calm and a brisk swipe is a good speed.
    const k1 = clamp((fast - 350) / 2300, 0, 1), speed = 6.1 + 3.6 * (k1 < 0.5 ? 0.5 - 0.5 * (1 - k1 * 2) ** 1.6 : 0.5 + 0.5 * (k1 * 2 - 1) ** 1.6);
    const spin = Math.abs(bow) < 0.022 ? 0 : clamp((bow - Math.sign(bow) * 0.022) * 7, -0.8, 0.8);
    return toward(this.x, this.x + (dx / dy) * 2.4, speed, spin);
  }
  /** No hand does the same thing twice: `wide` is how far off, in metres at the pins. */
  private human(t: Throw, wide: number): Throw {
    const next = (): number => this.ctx.random.next() + this.ctx.random.next() + this.ctx.random.next() - 1.5;
    return { ...t, aim: t.aim + (next() * 2 * wide) / HEAD, speed: t.speed + next() * 0.2 };
  }
  private keys(dt: number): void {
    const { input } = this.ctx, side = input.stick('move').x, tilt = input.stick('aim').x;
    if (side || tilt || input.pressed('ok')) hand.keys = true;
    if (input.pointer.pressed) hand.keys = false;
    if (this.power < 0) {
      if (side) this.x = clamp(this.x + side * dt * 0.42, -EDGE, EDGE);
      if (tilt) this.slope = clamp(this.slope + tilt * dt * 0.028, -0.05, 0.05);
      if (input.pressed('ok')) { this.power = 0; this.bend = 0; }
      return;
    }
    // Held: the force swells and ebbs, left and right turn the ball in the hand.
    this.power += dt;
    this.bend = clamp(this.bend - side * dt * 1.1, -0.8, 0.8);
    const wave = 1 - Math.abs(1 - ((this.power * 0.9) % 2));
    this.gauge(wave);
    if (!input.down('ok')) { this.gauge(-1); this.power = -1; this.throw(this.human(toward(this.x, this.x + this.slope * HEAD, 5.8 + wave * 3.9, this.bend), 0.035)); }
  }
  private meter: { panel: Panel; bar: { value: number }; dot: Actor } | null = null;
  private gauge(v: number): void {
    if (v < 0) { this.meter?.panel.close(); this.meter = null; return; }
    if (!this.meter) {
      const p = new Panel(this.ctx, 42, 0);
      p.board(0, -H / 2 + 70, 330, 74, 'plaque');
      this.meter = { panel: p, bar: p.fill(0, -H / 2 + 82, 290, PAL.gold), dot: p.dot(0, -H / 2 + 54, 9, '#ff8a5c') };
      p.plate(0, -H / 2 + 54, 200, 3, '#fff3dc80', 1, 2);
    }
    this.meter.bar.value = v; this.meter.dot.x = -this.bend * 120;
  }

  // ───── words ─────

  private shout(text: string, size: number, seconds: number, color = PAL.paper): void {
    for (const a of this.banner) a.kill();
    const a = this.ctx.world.spawn({ x: 0, y: 150, text: { text, size, font: 'title', color, gradient: color === PAL.gold ? ['#fffdf2', '#ffc93c'] : [color, color], outline: { color: '#5d1210', width: size > 60 ? 8 : 5 }, shadow: { color: '#1d0f0ab0', dy: -3, blur: 5 } }, layer: 47 });
    const fit = Math.min(1, 500 / a.width);
    a.scaleX = a.scaleY = fit * 0.4; a.alpha = 0;
    void a.tween({ scaleX: fit, scaleY: fit, alpha: 1 }, 0.24, 'out');
    this.ctx.time.after(seconds, () => { if (a.alive) void a.tween({ alpha: 0, y: 176 }, 0.3).then(() => a.kill()); });
    this.banner = [a];
  }
  private quiet(): void { this.note?.panel.close(); this.note = null; }
  private say(text: string, seconds: number): void {
    this.quiet();
    const p = new Panel(this.ctx, 41, 0), a = p.text(0, -H / 2 + 62, text, 25, PAL.gold);
    p.board(0, -H / 2 + 61, Math.min(516, a.width + 70), 58, 'plaque');
    if (a.width > 460) a.scaleX = a.scaleY = 460 / a.width;
    this.note = { panel: p, left: seconds };
  }
  /** The three things one has to know, one after the other during the first throws. */
  private hint(dt: number): void {
    if (this.match.rolls[this.match.turn].length > 2 || this.note || this.power >= 0) return;
    void dt;
    const w = this.words, { device } = this.ctx.input, list = device === 'pad' ? [w.padHint] : device === 'touch' ? w.hints : hand.keys ? [w.keyHint] : [w.keyHint, ...w.hints];
    this.say(list[this.hinted++ % list.length], 3.6);
  }

  // ───── every frame ─────

  update(dt: number): void {
    const { input } = this.ctx, p = input.pointer;
    this.corner.update(dt);
    if (this.menu) { this.menu.update(dt); if (p.pressed) this.menu.press(p.x, p.y); else this.menu.keys(); if (!this.room || this.phase === 'end') { this.alley.update(dt); return; } }
    else if (this.phase !== 'end' && (input.pressed('pause') || (p.pressed && this.corner.press(p.x, p.y)))) { this.pause(); return; }
    const step = Math.min(dt, 0.1);
    this.time += step;
    if (this.note && (this.note.left -= dt) < 0) this.quiet();
    if (this.waiting.length > 1 && (this.phase === 'turn' || this.phase === 'aim')) { this.catchUp(); this.alley.update(step); return; }
    if (this.phase === 'turn') { if (this.time > this.wait || this.waiting.length) { this.phase = 'aim'; this.time = 0; } }
    else if (this.phase === 'aim') this.aimed(step);
    else if (this.phase === 'steps') this.stepping();
    else if (this.phase === 'roll') this.rolls(step);
    else if (this.phase === 'after') this.after();
    this.alley.update(step);
  }

  // ───── together over the network ─────

  private online(room: Room): void {
    const players = room.round!.players, w = this.words;
    // One throw for each number: when two have thrown for the same turn, everybody keeps the one that came first.
    room.on('throw', (d) => { const s = d as Sent; if (s.n === this.taken) { this.taken++; this.waiting.push(s); } });
    const out = (id: string, quiet = false): void => {
      const i = players.findIndex((q) => q.id === id);
      if (i < 0 || this.gone.has(i)) return;
      this.gone.add(i);
      if (!quiet && this.phase !== 'end') this.say(w.left.replace('n', this.name(i)), 3);
    };
    for (const p of players) if (!room.peers.some((q) => q.id === p.id)) out(p.id, true);
    room.onGone((peer) => out(peer.id));
    room.onLine((s) => {
      if (this.phase === 'end') return;
      if (s === 'down') this.say(w.broken, 30); else if (s === 'back') this.say(w.again2, 1.5);
      else { this.say(w.lost, 9); this.ctx.time.after(2.5, () => this.ctx.goto('title', 'home')); }
    });
  }
  /** After a reload, or when the page slept: the throws that were missed are played without showing them. */
  private catchUp(): void {
    for (let k = 0; k < 3 && this.waiting.length > 1; k++) {
      const s = this.waiting.shift()!, sim = this.match.begin(s.t);
      if (this.match.finish(sim, s.end).over) { void this.end(); return; }
    }
    if (this.waiting.length < 2) this.turn(true);
  }

  // ───── panels ─────

  private tap(): void { hear(this.ctx, 'tap', { volume: 0.7 }); }
  pause(): void {
    if (this.menu || this.phase === 'end') return;
    const w = this.words, m = (this.menu = new Panel(this.ctx));
    this.tap();
    m.plate(0, 0, W * 3, H * 2, '#1d0f0ab8', 0);
    m.board(0, 40, 470, 440);
    this.ctx.platform.mayLeave(true);
    m.title(0, 186, w.pause, 48);
    m.button(0, 92, 350, 80, 'main', () => { this.tap(); m.close(); this.menu = null; this.from = null; this.ctx.platform.mayLeave(false); }, w.resume, 30);
    if (!this.room) m.button(0, 2, 350, 74, 'side', () => { this.tap(); this.ctx.goto('play', this.setup); }, w.again);
    m.button(0, this.room ? 0 : -84, 350, 74, 'side', () => { this.tap(); this.room?.leave(); this.ctx.goto('title', 'home'); }, w.home);
  }

  private async end(): Promise<void> {
    const { ctx, match, words: w, setup } = this, saved = loadSaved(ctx), order = match.order(), me = match.seats.findIndex((s) => s.kind === 'me');
    this.phase = 'end';
    this.quiet();
    this.menu?.close(); this.menu = null; this.ctx.platform.mayLeave(false);
    if (this.room?.round) { Lobby.over = this.room.round.seed; if (this.room.me.host) this.room.finish({ points: match.seats.map((_, i) => match.points(i)) }); }
    const mine = setup.mode === 'local' ? 0 : match.points(me), record = mine > saved.best, lead = match.points(order[0]), tie = order.length > 1 && match.points(order[1]) === lead, won = order.length > 1 && !tie && order[0] === me;
    saved.games++; if (won && setup.mode !== 'local') saved.wins++;
    if (record) saved.best = mine;
    ctx.save.set('club', saved);
    if (record) ctx.platform.rank.submit(mine);
    ctx.platform.event('level_complete', { level: setup.place + 1, score: match.points(me), mode: setup.mode });
    this.alley.clear();
    this.alley.club.forEach((b, i) => { b.hold(false); b.face(180); b.show(i === order[0]); });
    const star = this.alley.club[order[0]];
    star.at(0, -2.2); star.play('cheer');
    this.board.show(false); for (const a of this.corner.all) a.visible = false; this.corner.open = false;
    await ctx.platform.ads.break();
    const good = record || won || (setup.mode === 'local');
    hear(ctx, good ? 'win' : 'end', { volume: 0.85 });
    if (good) this.fire.burst(strike(4), 0, 60, { layer: 46 });
    const m = (this.menu = new Panel(ctx, 50, 0.5)), many = order.length, tall = many === 1 ? 330 : 226 + many * 78, top = H / 2 - 40, cy = top - tall / 2;
    m.board(0, cy, 508, tall);
    m.title(0, top - 58, many === 1 ? (lead === 300 ? w.perfect : w.done) : tie ? w.draw : w.wins.replace('n', this.name(order[0])), 44);
    const count = (i: number, mark: string): number => sheet(match.rolls[i]).reduce((n, f) => n + f.marks.filter((k) => k === mark).length, 0);
    if (many === 1) {
      m.title(0, top - 146, String(lead), 92, { font: 'number' });
      m.text(0, top - 214, record ? w.newBest : `${w.best} ${saved.best}`, 24, record ? PAL.gold : PAL.dim);
      m.text(0, top - 262, `${w.strikes} ${count(0, 'X')}     ${w.spares} ${count(0, '/')}`, 24, PAL.paper);
    } else {
      order.forEach((i, k) => {
        const y = top - 128 - k * 78;
        m.board(0, y, 440, 70, 'sheet', 1);
        m.picture(-186, y, 'face' + match.seats[i].animal, 58);
        const n = m.text(-146, y + 11, this.name(i), 24, PAL.print, 'left', undefined, PRINT);
        if (n.width > 210) { n.scaleX = n.scaleY = 210 / n.width; }
        m.text(-146, y - 17, `X ${count(i, 'X')}   / ${count(i, '/')}`, 19, PAL.faint, 'left', undefined, PRINT);
        m.text(168, y, String(match.points(i)), 38, k === 0 && !tie ? PAL.red : PAL.print, 'center', undefined, { ...PRINT, font: 'number' });
      });
      if (record && setup.mode !== 'local') m.text(0, top - tall + 58, `${w.newBest} ${mine}`, 22, PAL.gold);
    }
    const y = -H / 2 + 64;
    m.button(-126, y, 240, 80, 'main', () => { this.tap(); if (this.room) ctx.goto('online'); else ctx.goto('play', setup); }, w.again, 28);
    m.button(126, y, 240, 80, 'side', () => { this.tap(); this.room?.leave(); ctx.goto('title', 'home'); }, w.home, 28);
  }
}
