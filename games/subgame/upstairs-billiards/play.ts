// Upstairs Billiards, the game scene: aiming, striking, watching, whose turn, and the way through a match. The same for
// one player, two at one device and two at a distance: every shot is a move, and a move counts when it arrives.

import type { Actor, Ctx, SceneDef } from '../../../engine/api/core';
import { net, type Room } from '../../../engine/api/net';
import * as B from './brain';
import * as E from './effects';
import { GAUGE, Hud, SPIN } from './hud';
import { clamp, L, Panel, prefsOf, Screen, setPrefs, type Kind } from './kit';
import { CREAM, GOLD, PALE } from './look';
import { Match, type Move, type Rest, type Setup } from './match';
import { puzzleOf, settings } from './menu';
import { aimOf, HEAD, LONG, POCKETS, R, speedOf, STEP, turned, WIDE, type Table } from './physics';
import { check, PUZZLES, type Puzzle, type Verdict, type Ways } from './puzzles';
import { dice, fits, fitted, groupOf, mustCall, other, targets, type Frame, type Report, type Seat, type Shot } from './rules';
import { Room3D } from './scene';
import { hear } from './sounds';
import { pick, WORDS, type Lang } from './words';

/** Seconds for a shot when the other one is waiting at a distance. */
const TIME = 45;
type Step = 'aim' | 'think' | 'address' | 'watch' | 'stroke' | 'run' | 'sync' | 'choice' | 'wait' | 'end';
/** What the one at the table shows the other while he aims. */
type Show = [n: number, aim: number, power: number, side: number, high: number, x: number, y: number];

export class Play {
  private s: Screen;
  private ctx: Ctx;
  private m: Match;
  private v: Room3D;
  private hud: Hud;
  private room: Room | null = null;
  private step: Step = 'wait';
  private t = 0;
  private wait = 0;
  private then: () => void = () => undefined;
  private inbox: Move[] = [];
  private rests = new Map<number, Rest>();

  // The shot as it is being prepared.
  private aim = 0;
  private power = 0;
  private side = 0;
  private high = 0;
  private call = -1;
  private named = false;
  private push = false;
  private putting = false;
  private charge = -1;
  private pitch = 22;
  private drag: '' | 'aim' | 'gauge' | 'spin' | 'ball' = '';
  private px = 0;
  private py = 0;
  private moved = 0;
  private from = 0;
  private held = 0;

  private thought: Generator<void, Shot, void> | null = null;
  private shot: Shot | null = null;
  private seen = 0;
  private late = 0;
  private broke = 0;
  private lent: Show | null = null;
  private past: { t: Table; f: Frame }[] = [];
  private panel: Panel | null = null;
  private extra: { tag: string; parts: Actor[]; x: number; y: number; w: number }[] = [];
  private strokes = 0;
  private lost = '';
  private puzzle: Puzzle | null = null;
  private tries = 1;
  /** The proven strokes are being shown. */
  private demo = false;

  constructor(ctx: Ctx, setup: Setup, room: Room | null) {
    this.ctx = ctx;
    this.s = new Screen(ctx);
    this.s.browse = false;
    this.m = new Match(setup);
    this.room = room;
    this.v = new Room3D(ctx);
    this.hud = new Hud(this.s, this.m);
    this.v.rack(this.m.t);
    ctx.audio.music('room', { volume: 0.6, fade: 2 });
    this.menuButtons();
    if (setup.puzzle !== undefined) { this.puzzle = PUZZLES[setup.puzzle]; if (this.puzzle.zone) this.v.zone(...this.puzzle.zone); }
    if (room) this.connect(room);
    hear(ctx, 'rack', { volume: 0.7 });
    ctx.platform.event('level_start', { mode: setup.mode, game: setup.game, race: setup.race, skill: setup.skill });
    this.begin();
    this.v.jump();
  }

  // ───────── The line to the other one ─────────

  private connect(room: Room): void {
    this.ctx.save.set('table', room.code);
    room.on('move', (d) => this.inbox.push(d as Move));
    room.on('rest', (d) => { const r = d as Rest; this.rests.set(r.n, r); });
    room.onShare((d, from) => { if (!from.me) this.lent = d as Show; });
    room.onGone((p) => { if (this.m.winner === null) { this.m.give(p.id === room.round?.players[0].id ? 0 : 1); this.step = 'end'; this.over(); } });
    room.onPeers(() => { this.missing(room.peers.length > 1 && !room.peers.every((p) => p.here) ? 'other' : ''); });
    room.onLine((l) => { this.missing(l === 'down' ? 'me' : ''); if (l === 'lost') { this.m.give(this.m.setup.me); this.step = 'end'; this.over(); } });
  }
  /** Someone's line broke, or everyone is back: then the hint from before returns. */
  private missing(who: '' | 'me' | 'other'): void {
    if (this.lost && !who) {
      const f = this.m.f;
      if (this.step === 'aim') this.help();
      else this.hud.help((this.step === 'watch' || this.step === 'choice') && !this.mine(f.turn) ? this.s.say('otherTurn', this.name(f.turn)) : '');
    }
    this.lost = who;
  }
  private act(move: Move): void { if (this.room) this.room.send('move', move); else this.inbox.push(move); }

  private mine(seat: Seat): boolean { const mode = this.m.setup.mode; return mode === 'solo' ? seat === 0 : mode === 'online' ? seat === this.m.setup.me : true; }
  private name(seat: Seat): string { return this.m.setup.names[seat]; }

  /** The next move of the match that has arrived. */
  private take(): void {
    while (this.inbox.length) {
      const e = this.inbox[0];
      if (e.n !== this.m.n) { if (e.n < this.m.n) { this.inbox.shift(); continue; } return; }
      if (this.m.f.phase === 'over' && this.m.winner === null) this.m.next();
      this.inbox.shift();
      this.clean();
      if (e.k === 'pick') { const again = e.pick === 'back' && this.m.f.offer === 'soft'; this.m.pick(e.pick); if (again) { this.v.rack(this.m.t); hear(this.ctx, 'rack', { volume: 0.7 }); } this.begin(); }
      else if (e.k === 'pass') { this.m.pass(); this.hud.say(this.s.say('time'), true); hear(this.ctx, 'foul', { volume: 0.7 }); this.begin(); }
      else if (e.k === 'give') { if (this.m.winner === null) { this.m.give(e.seat); this.over(); } }
      else {
        this.shot = e.shot;
        this.aim = e.shot.stroke.aim; this.side = e.shot.stroke.side; this.high = e.shot.stroke.high;
        if (e.shot.place) this.put(e.shot.place[0] / 1e6, e.shot.place[1] / 1e6);
        if (this.inbox.some((o) => o.n > e.n)) { this.quick(); continue; }
        this.step = 'stroke'; this.t = 0;
      }
      return;
    }
  }
  /** A stroke from before the page was opened again: only its result. */
  private quick(): void {
    this.m.strike(this.shot!);
    this.m.t.finish();
    this.m.judged();
    const r = this.rests.get(this.m.n);
    if (r) this.m.adopt(r);
    this.m.close();
    if (this.m.f.phase === 'over' && this.m.winner === null) this.m.next();
    this.v.rack(this.m.t);
    this.begin();
  }

  // ───────── Turns ─────────

  /** Someone comes to the table. */
  private begin(): void {
    const m = this.m, f = m.f, mine = this.mine(f.turn);
    this.clean();
    this.t = 0; this.late = 0; this.power = 0; this.charge = -1; this.side = 0; this.high = 0; this.push = false; this.call = -1; this.named = false; this.lent = null; this.drag = ''; this.held = 0;
    this.v.called(-1);
    this.hud.show(m);
    if (f.phase === 'over') { this.over(); return; }
    if (f.phase === 'choice') { this.step = 'choice'; if (mine) this.ask(); else this.hud.help(this.s.say('otherTurn', this.name(f.turn))); return; }
    const cue = m.t.ball(0);
    if (f.hand) {
      const [x, y] = fitted(f, m.t, cue.on ? cue.x : f.hand === 'head' ? HEAD - 0.05 : HEAD, cue.on ? cue.y : 0);
      this.put(x, y);
    }
    this.toward();
    this.v.headLine(f.hand === 'head' && f.phase === 'break');
    this.putting = false;
    if (this.demo) { const w = this.ctx.data<Ways>('ways')[m.setup.puzzle!]!.way[f.strokes]; this.shot = { stroke: w }; this.step = 'address'; this.from = this.aim; this.hud.help(this.s.say('showing')); this.buttons(); return; }
    if (mine) {
      this.step = 'aim';
      if (m.setup.mode === 'duo') { if (f.phase === 'break' || f.turn !== this.last) this.hud.say(this.s.say('turnOf', this.name(f.turn))); }
      else if (m.setup.mode !== 'free' && !this.puzzle && f.turn !== this.last) { this.hud.say(this.s.say(f.phase === 'break' ? 'breakShot' : 'yourTurn')); hear(this.ctx, 'turn', { volume: 0.6 }); }
      if (f.hand && f.strokes) { this.putting = true; hear(this.ctx, 'place', { volume: 0.6 }); }
      this.buttons();
      this.help();
    } else {
      this.hud.help(this.s.say('otherTurn', this.name(f.turn)));
      if (m.setup.mode === 'solo') { this.step = 'think'; this.thought = B.think({ ...f, fouls: [...f.fouls] }, m.t.copy(), B.SKILLS[m.setup.skill], dice(this.ctx.random.int(1, 2e9))); }
      else this.step = 'watch';
    }
    this.last = f.turn;
  }
  private last: Seat | -1 = -1;

  /** What the player used last; the help names the same. */
  private device: 'keys' | 'touch' | 'pad' = 'touch';
  private help(): void {
    this.device = this.ctx.input.device;
    const f = this.m.f, s = this.s;
    if (this.puzzle) { this.hud.help(s.pick(this.puzzle.tell)); return; }
    if (this.putting) this.hud.help(s.say(f.hand === 'head' ? 'placeHead' : 'place'));
    else if (mustCall(f, this.m.t)) this.hud.help(s.say('callIt'));
    else this.hud.help(this.strokes < 2 ? s.say({ touch: 'helpAim', keys: 'helpAimKeys', pad: 'helpAimPad' }[this.device]) : this.strokes < 5 ? s.say('helpSpin') : '');
  }
  /** Look at the ball that has to be hit. */
  private toward(): void {
    const m = this.m, c = m.t.ball(0), ids = targets(m.f, m.t);
    let best = 9, aim = 0;
    for (const l of B.lines(m.t, ids, c.x, c.y)) if (2 - l.ease < best) { best = 2 - l.ease; aim = aimOf(l.gx - c.x, l.gy - c.y); }
    if (best === 9) for (const id of ids) { const b = m.t.ball(id), d = Math.hypot(b.x - c.x, b.y - c.y) + 3; if (d < 9 && (best === 9 || d < best)) { best = d; aim = aimOf(b.x - c.x, b.y - c.y); } }
    // Point at the ball, not already into the pocket: finding that is the game.
    if (m.f.phase !== 'break' && best < 3) { const w = ids.map((id) => m.t.ball(id)).sort((a, b) => Math.abs(this.off(aim, a.x - c.x, a.y - c.y)) - Math.abs(this.off(aim, b.x - c.x, b.y - c.y)))[0]; if (w) aim = aimOf(w.x - c.x, w.y - c.y); }
    this.aim = aim;
  }
  private off(aim: number, dx: number, dy: number): number { let d = aimOf(dx, dy) - aim; if (d > 1800000) d -= 3600000; if (d < -1800000) d += 3600000; return d; }

  private put(x: number, y: number): void { const c = this.m.t.ball(0); c.x = Math.round(x * 1e6) / 1e6; c.y = Math.round(y * 1e6) / 1e6; c.on = true; }

  /** Let go: the shot is sent. */
  private shoot(): void {
    const c = this.m.t.ball(0), f = this.m.f;
    const shot: Shot = { stroke: { aim: ((Math.round(this.aim) % 3600000) + 3600000) % 3600000, power: clamp(Math.round(this.power * 1000), 1, 1000), side: Math.round(this.side), high: Math.round(this.high) } };
    if (f.hand) shot.place = [Math.round(c.x * 1e6), Math.round(c.y * 1e6)];
    if (this.call >= 0) shot.call = this.call;
    if (this.push) shot.push = true;
    if (this.m.setup.mode === 'free') { this.past.push({ t: this.m.t.copy(), f: JSON.parse(JSON.stringify(f)) as Frame }); if (this.past.length > 30) this.past.shift(); }
    this.strokes++;
    this.clean();
    this.step = 'wait'; this.wait = 99;
    this.act({ k: 'shot', n: this.m.n, shot: shot });
  }

  // ───────── Every frame ─────────

  update(dt: number): void {
    const free = !this.panel, c = this.m.t.ball(0), [dx, dy] = turned(Math.round(this.aim));
    this.t += dt;
    if (this.device !== this.ctx.input.device && this.step === 'aim' && this.mine(this.m.f.turn)) this.help();
    if (this.step === 'aim' || this.step === 'think' || this.step === 'watch' || this.step === 'choice' || (this.step === 'wait' && this.wait > 9)) this.take();
    const step = this.step;
    if (this.ctx.input.pressed('pause') && !this.asking && step !== 'end') { if (this.panel) this.s.back(); else this.pause(); return; }
    // Enter, or X of a gamepad: the menu. While the white ball is being placed it puts the ball down.
    if (free && !this.putting && step !== 'end' && this.ctx.input.pressed('ok')) { this.pause(); return; }
    if (step === 'aim' && free) this.prepare(dt);
    else if (step === 'think') this.think();
    else if (step === 'address') this.address(dt);
    else if (step === 'watch') this.watch(dt);
    else if (step === 'stroke') this.stroke();
    else if (step === 'run') this.run(dt);
    else if (step === 'sync') { const r = this.rests.get(this.m.n); if (r) this.settled(this.report!); else if (this.t > 1.2) this.hud.help(this.s.say('syncing')); }
    else if (step === 'choice' && this.m.setup.mode === 'solo' && !this.mine(this.m.f.turn) && this.t > 1.3) this.act({ k: 'pick', n: this.m.n, pick: B.pick(this.m.f, this.m.t) });
    else if (step === 'wait' && this.wait < 9) { this.wait -= dt; if (this.wait <= 0) { this.wait = 99; this.then(); } }
    this.count();
    if (this.lost) this.hud.help(this.lost === 'me' ? this.s.say('lineDown') : this.s.say('otherDown', this.name(other(this.m.setup.me))));

    // The cue and the line.
    const now = this.step, preparing = now === 'aim' || now === 'think' || now === 'address' || now === 'watch';
    if (preparing && c.on && !this.putting) {
      const breath = now === 'think' ? 0.012 + 0.008 * Math.sin(this.t * 1.9) : 0;
      this.v.hold(c.x, c.y, dx, dy, this.side, this.high, 0.008 + breath + this.power * 0.26);
    } else if (now !== 'stroke') this.v.hold(0, 0, 1, 0, 0, 0, this.t < 0.45 && now === 'run' ? null : null);
    if (now === 'aim' && c.on && !this.putting) this.v.aim(this.m.t, c.x, c.y, dx, dy, prefsOf(this.ctx).guide, this.high); else this.v.noAim();
    if (now === 'aim' && !this.named && mustCall(this.m.f, this.m.t)) this.guess();
    const can = now === 'aim' && !this.putting;
    this.hud.power(this.power, can || now === 'stroke' || now === 'watch' || now === 'address');
    this.hud.tip(this.side, this.high, can || now === 'address' || now === 'watch' || now === 'stroke');

    if (this.putting || prefsOf(this.ctx).top) this.v.above();
    else if (preparing) this.v.behind(c.x, c.y, dx, dy, this.pitch, now === 'aim' ? 7 : 2.4);
    this.v.look(dt);
    this.v.show(this.m.t, now === 'run' ? this.ran : 0);
  }
  private ran = 0;

  private count(): void {
    if (!this.room || !['aim', 'watch', 'choice'].includes(this.step)) { this.hud.clock(0, null); return; }
    const left = TIME - this.t, seat = this.m.f.turn;
    this.hud.clock(seat, clamp(left / TIME, 0, 1));
    if (this.mine(seat) && left < 10 && Math.ceil(left) !== this.late && left > 0) { this.late = Math.ceil(left); hear(this.ctx, 'late', { volume: 0.5 }); }
    // The other machine ends it too, in case this one sleeps.
    if (left < (this.mine(seat) ? 0 : -14)) { this.t = 0; this.act(this.step === 'choice' ? { k: 'pick', n: this.m.n, pick: 'take' } : { k: 'pass', n: this.m.n }); }
  }

  // ───────── Aiming ─────────

  private prepare(dt: number): void {
    const { input } = this.ctx, p = input.pointer, s = this.s, m = this.m, c = m.t.ball(0), top = this.v.isTop, prefs = prefsOf(this.ctx);
    if (p.pressed) {
      this.px = p.x; this.py = p.y; this.moved = 0;
      if (Math.abs(p.x - GAUGE.x) < 52 && p.y < GAUGE.top + 40 && p.y > GAUGE.low - 60 && !this.putting) { this.drag = 'gauge'; this.from = p.y; }
      else if (Math.hypot(p.x - SPIN.x, p.y - SPIN.y) < SPIN.r + 14 && !this.putting) this.drag = 'spin';
      else if (this.hud.over(p.x, p.y) || this.extra.some((b) => Math.abs(p.x - b.x) < b.w / 2 && Math.abs(p.y - b.y) < 38)) this.drag = '';
      else this.drag = this.putting ? 'ball' : 'aim';
    }
    if (p.down && this.drag) {
      const mx = p.x - this.px, my = p.y - this.py;
      this.moved += Math.hypot(mx, my);
      if (this.drag === 'gauge') this.power = clamp((this.from - p.y) / GAUGE.pull - 0.03, 0, 1);
      else if (this.drag === 'spin') this.touch(((p.x - SPIN.x) / SPIN.r) * 200, ((p.y - SPIN.y) / SPIN.r) * 200);
      else if (this.drag === 'ball') { const at = this.v.under(p.x, p.y); if (at) { const [x, y] = fitted(m.f, m.t, at[0], at[1]); this.put(x, y); } }
      else if (top) {
        // Turn round the ball: the further out the finger, the finer.
        const o = this.v.stage.toScreen(c.x, R, c.y);
        if (o && this.moved > 6) { const a = Math.atan2(this.py - o.y, this.px - o.x), b = Math.atan2(p.y - o.y, p.x - o.x); let d = b - a; if (d > Math.PI) d -= 2 * Math.PI; if (d < -Math.PI) d += 2 * Math.PI; this.aim += ((d * 180) / Math.PI) * 10000 * Math.min(1, prefs.turn); }
      } else {
        const v = Math.abs(mx) / Math.max(dt, 0.004), k = 0.022 + 0.075 * clamp(v / 900, 0, 1);
        this.aim -= mx * k * prefs.turn * 10000;
        this.pitch = clamp(this.pitch - my * 0.07, 9, 55);
      }
      this.px = p.x; this.py = p.y;
    }
    if (!p.down && this.drag) {
      const was = this.drag;
      this.drag = '';
      if (was === 'gauge') { if (this.power > 0.015) { this.shoot(); return; } this.power = 0; }
      else if (was === 'ball') hear(this.ctx, 'place', { volume: 0.5 });
      else if (was === 'aim' && this.moved < 7) this.tap(p.x, p.y);
    }

    // Keys and gamepad.
    const fine = input.down('fine') ? 0.18 : 1, st = input.stick('turn'), tip = input.stick('tip');
    if (this.putting) {
      if (st.x || st.y) { const [x, y] = [c.x + st.x * dt * 0.5 * fine, c.y + st.y * dt * 0.5 * fine]; if (fits(m.f, m.t, clamp(x, R - LONG, LONG - R), clamp(y, R - WIDE, WIDE - R))) this.put(clamp(x, R - LONG, LONG - R), clamp(y, R - WIDE, WIDE - R)); }
      if (input.pressed('shoot') || input.pressed('ok')) this.down();
      return;
    }
    this.held = st.x ? this.held + dt : 0;
    if (st.x) this.aim -= st.x * fine * Math.min(46, 1.6 + 34 * this.held * this.held) * dt * 10000 * prefs.turn;
    if (st.y && !top) this.pitch = clamp(this.pitch + st.y * dt * 26, 9, 55);
    if (tip.x || tip.y) this.touch(this.side + tip.x * dt * 90 * fine, this.high + tip.y * dt * 90 * fine);
    if (input.pressed('centre')) this.touch(0, 0);
    if (input.pressed('higher')) this.pitch = clamp(this.pitch + 3, 9, 55);
    if (input.pressed('lower')) this.pitch = clamp(this.pitch - 3, 9, 55);
    if (input.pressed('view')) this.view();
    if (input.pressed('pocket') && mustCall(m.f, m.t)) this.name8((Math.max(0, this.call) + 1) % 6);
    if (input.pressed('shoot')) this.charge = 0;
    if (this.charge >= 0) {
      if (input.pressed('stop')) { this.charge = -1; this.power = 0; }
      else if (input.down('shoot')) { this.charge += dt; const k = (this.charge / 1.9) % 2; const up = k < 1 ? k : 2 - k; this.power = 0.12 + 0.88 * up * (0.45 + 0.55 * up); }
      else { this.charge = -1; this.shoot(); return; }
    }
    if (this.room && this.t - this.sent > 0.07) { this.sent = this.t; this.room.share([m.n, Math.round(this.aim), Math.round(this.power * 100) / 100, Math.round(this.side), Math.round(this.high), Math.round(c.x * 1e4) / 1e4, Math.round(c.y * 1e4) / 1e4] satisfies Show); }
    if (this.t < this.sent) this.sent = 0;
    void s;
  }
  private sent = 0;

  private touch(side: number, high: number): void { const l = Math.hypot(side, high), k = l > 100 ? 100 / l : l < 9 && this.drag === 'spin' ? 0 : 1; this.side = side * k; this.high = high * k; }
  private tap(x: number, y: number): void {
    const m = this.m, c = m.t.ball(0);
    if (mustCall(m.f, m.t)) for (let i = 0; i < 6; i++) { const at = this.v.stage.toScreen(POCKETS[i].x, 0.04, POCKETS[i].y); if (at && Math.hypot(at.x - x, at.y - y) < 52) { this.name8(i); return; } }
    // A ball under the finger: aim at it. From above, any place will do.
    let near = 34, hit: { x: number; y: number } | null = null;
    for (const b of m.t.balls) { if (!b.on || !b.id) continue; const at = this.v.stage.toScreen(b.x, R, b.y); if (at) { const d = Math.hypot(at.x - x, at.y - y); if (d < near) { near = d; hit = b; } } }
    if (!hit && this.v.isTop) { const at = this.v.under(x, y); if (at) hit = { x: at[0], y: at[1] }; }
    if (hit && Math.hypot(hit.x - c.x, hit.y - c.y) > R) this.aim = aimOf(hit.x - c.x, hit.y - c.y);
  }
  private name8(i: number): void { this.call = i; this.named = true; this.v.called(i); hear(this.ctx, 'call', { volume: 0.6 }); }
  /** The pocket the eight is going for as the cue points now. */
  private guess(): void {
    const c = this.m.t.ball(0), e = this.m.t.ball(8), [dx, dy] = turned(Math.round(this.aim)), k = (e.x - c.x) * dx + (e.y - c.y) * dy, d2 = (e.x - c.x) ** 2 + (e.y - c.y) ** 2 - k * k;
    let nx = e.x - c.x, ny = e.y - c.y;
    if (k > 0 && d2 < 4 * R * R) { const at = k - Math.sqrt(4 * R * R - d2); nx = e.x - c.x - dx * at; ny = e.y - c.y - dy * at; }
    let best = -9, who = 0;
    const l = Math.hypot(nx, ny) || 1;
    POCKETS.forEach((p, i) => { const qx = p.mx - e.x, qy = p.my - e.y, v = (qx * nx + qy * ny) / (Math.hypot(qx, qy) * l); if (v > best) { best = v; who = i; } });
    if (who !== this.call) { this.call = who; this.v.called(who); }
  }
  private down(): void { this.putting = false; this.toward(); this.t = Math.min(this.t, TIME); this.buttons(); this.help(); hear(this.ctx, 'place', { volume: 0.6 }); }
  private view(): void { const to = !prefsOf(this.ctx).top; setPrefs(this.ctx, { top: to }); }

  // ───────── The others ─────────

  private think(): void {
    if (!this.thought) return;
    const r = this.thought.next();
    if (!r.done || this.t < 0.9) { if (r.done) { this.thought = (function* (v: Shot): Generator<void, Shot, void> { return v; })(r.value); } return; }
    this.thought = null;
    this.shot = r.value;
    if (r.value.place) this.put(r.value.place[0] / 1e6, r.value.place[1] / 1e6);
    if (r.value.call !== undefined) { this.call = r.value.call; this.v.called(this.call); }
    this.step = 'address'; this.t = 0; this.from = this.aim;
    hear(this.ctx, 'chalk', { volume: 0.35 });
  }
  /** The computer turns its cue to the shot it has chosen and draws it back. */
  private address(dt: number): void {
    const to = this.shot!.stroke, left = this.off(this.aim, turned(to.aim)[0], turned(to.aim)[1]);
    this.aim += left * Math.min(1, dt * 3.2);
    this.side += (to.side - this.side) * Math.min(1, dt * 4); this.high += (to.high - this.high) * Math.min(1, dt * 4);
    if (this.t > 1.35) this.power = Math.min(to.power / 1000, this.power + dt * 0.9 * Math.max(0.3, to.power / 1000));
    if (this.t > 2.1 && this.power >= to.power / 1000 - 0.005) { this.step = 'wait'; this.wait = 99; this.act({ k: 'shot', n: this.m.n, shot: this.shot! }); }
  }
  private watch(dt: number): void {
    const l = this.lent;
    if (!l || l[0] !== this.m.n) return;
    const [dx, dy] = turned(l[1]), k = Math.min(1, dt * 12);
    this.aim += this.off(this.aim, dx, dy) * k;
    this.power += (l[2] - this.power) * k; this.side = l[3]; this.high = l[4];
    if (this.m.f.hand) this.put(l[5], l[6]);
  }

  // ───────── The stroke ─────────

  private stroke(): void {
    const c = this.m.t.ball(0), to = this.shot!.stroke, p = to.power / 1000, [dx, dy] = turned(to.aim), draw = this.power < p * 0.5 ? 0.42 : 0.04, go = 0.075;
    this.aim = to.aim;
    const k = this.t < draw ? Math.max(this.power, p * (this.t / draw)) : p * (1 - (this.t - draw) / go);
    if (this.t < draw + go) { this.v.hold(c.x, c.y, dx, dy, to.side, to.high, 0.008 + Math.max(0, k) * 0.26 - (this.t > draw ? 0.012 : 0)); return; }
    const speed = speedOf(to.power);
    hear(this.ctx, speed > 6 ? 'cue-hard' : speed > 1.7 ? 'cue-mid' : 'cue-soft', { volume: clamp(0.42 + speed * 0.07, 0, 0.95) });
    const at = this.v.stage.toScreen(c.x - dx * R, R, c.y - dy * R);
    if (at) this.s.fx.burst(E.chalk, at.x, at.y, { scale: this.v.isTop ? 0.7 : 1.1, amount: 0.6 + p });
    this.m.strike(this.shot!);
    this.step = 'run'; this.t = 0; this.seen = 0; this.ran = 0; this.power = 0;
    this.broke = this.m.f.phase === 'break' ? 1 : 0;
    this.v.headLine(false);
    this.hud.help('');
    if (!prefsOf(this.ctx).top) this.v.watch(c.x, c.y, dx, dy, this.pitch);
  }

  private run(dt: number): void {
    const t = this.m.t, { input } = this.ctx;
    // Whoever does not want to wait for the last ball keeps a finger down.
    const fast = this.t > 1.2 && !this.panel && (input.down('shoot') || (input.pointer.down && !this.hud.over(input.pointer.x, input.pointer.y))) ? 3 : 1;
    const n = Math.round((Math.min(dt, 0.05) * fast) / STEP);
    this.ran = n * STEP;
    for (let i = 0; i < n && t.moving; i++) {
      const before = t.notes.length;
      t.step();
      for (let k = before; k < t.notes.length; k++) { const e = t.notes[k]; if (e.t === 'pot') { const b = t.ball(e.a); this.v.fall(b, e.pocket, e.v, POCKETS[e.pocket].x - b.x, POCKETS[e.pocket].y - b.y); } }
    }
    this.sounds(t);
    if (!t.moving) { this.step = 'wait'; this.wait = 0.35; this.ran = 0; this.then = () => this.stopped(); }
  }
  /** What is heard and seen of the hits since the last picture. */
  private sounds(t: Table): void {
    let many = 0;
    for (; this.seen < t.notes.length; this.seen++) {
      const e = t.notes[this.seen];
      if (e.t === 'pot') {
        const p = POCKETS[e.pocket], at = this.v.stage.toScreen(p.x, 0.04, p.y);
        if (e.a) { hear(this.ctx, e.v > 1.1 ? 'pocket-hard' : 'pocket-soft', { volume: clamp(0.55 + e.v * 0.12, 0, 0.95) }); if (at) this.s.fx.burst(E.potted, at.x, at.y); }
        else { hear(this.ctx, 'scratch', { volume: 0.8 }); if (at) this.s.fx.burst(E.fallen, at.x, at.y); }
        continue;
      }
      if (e.v < 0.03 || many > 5) continue;
      many++;
      if (e.t === 'rail') { hear(this.ctx, e.v > 1.3 ? 'cushion-hard' : 'cushion-soft', { volume: clamp(0.12 + e.v * 0.2, 0, 0.8), rate: this.ctx.random.range(0.96, 1.04) }); continue; }
      if (this.broke === 1 && e.v > 2.5) {
        this.broke = 2;
        hear(this.ctx, 'break', { volume: clamp(0.5 + e.v * 0.06, 0, 1) });
        const b = t.ball(e.b), at = this.v.stage.toScreen(b.x, R, b.y);
        if (at) this.s.fx.burst(E.breaking, at.x, at.y);
        continue;
      }
      if (this.broke === 2 && t.steps * STEP < e.at + 0.12 && this.t < 1) continue;
      hear(this.ctx, e.v > 3 ? 'ball-hard' : e.v > 0.55 ? 'ball-mid' : 'ball-soft', { volume: clamp(0.14 + e.v * 0.24, 0, 0.95), rate: this.ctx.random.range(0.97, 1.03) });
    }
  }

  private report: Report | null = null;
  private who: Seat = 0;
  private stopped(): void {
    this.who = this.m.f.turn;
    const mine = this.mine(this.who), r = this.m.judged();
    this.report = r;
    if (this.room && mine && !this.rests.has(this.m.n)) this.room.send('rest', this.m.rest());
    if (this.room && !mine) { this.step = 'sync'; this.t = 0; } else this.settled(r);
  }
  /** Both know how it lies: say what it means. */
  private settled(r: Report): void {
    if (this.puzzle) { this.proved(); return; }
    const m = this.m, s = this.s, rest = this.rests.get(m.n);
    if (rest && m.adopt(rest)) this.ctx.platform.event('table_differs', { n: m.n });
    const f = m.f;
    m.close();
    for (const id of r.back) this.v.rack(m.t, id < 0);
    let stay = 0.35;
    if (f.phase !== 'over') {
      if (r.foul) { hear(this.ctx, 'foul', { volume: 0.75 }); this.hud.say(s.say(r.foul), true); stay = 1.7; }
      else if (r.soft) { this.hud.say(s.say('soft')); stay = 1.2; }
      else if (r.grouped) { this.hud.say(this.gets()); stay = 1.6; }
      else if (r.down.length > 1 || (r.down.length && this.long())) { this.hud.say(s.say('nice')); hear(this.ctx, 'good', { volume: 0.6 }); stay = 0.6; }
    }
    this.hud.show(m);
    this.step = 'wait'; this.wait = stay; this.then = () => this.begin();
  }
  /** A trick shot: did it work? */
  private proved(): void {
    const m = this.m, s = this.s, p = this.puzzle!, v: Verdict = check(p, m.before, m.t, m.t.notes, m.f.strokes);
    m.close();
    this.hud.show(m);
    this.step = 'wait'; this.wait = 0.4;
    if (v === 'on') { this.then = () => { m.f.phase = 'play'; m.f.hand = ''; this.begin(); }; return; }
    const afresh = (): void => { this.demo = false; m.next(); this.v.rack(m.t, false); this.begin(); };
    if (this.demo) { this.wait = 1.6; this.then = afresh; return; }
    if (v !== 'done') { this.tries++; this.hud.say(s.say(v), true); hear(this.ctx, 'nope', { volume: 0.7 }); this.wait = 1.9; this.then = afresh; return; }
    const i = m.setup.puzzle!, stars = this.tries <= 2 ? 3 : this.tries <= 6 ? 2 : 1, all = this.ctx.save.get<number[]>('puzzles', []).slice();
    while (all.length < PUZZLES.length) all.push(0);
    all[i] = Math.max(all[i], stars);
    this.ctx.save.set('puzzles', all);
    this.ctx.platform.event('level_end', { won: true, level: i + 1, stars: stars, score: stars * 100, tries: this.tries });
    this.party(); hear(this.ctx, 'solved', { volume: 0.85 });
    this.wait = 1.1; this.then = () => this.praise(i, stars);
  }
  private praise(i: number, stars: number): void {
    const s = this.s, p = (this.panel = new Panel(s, 640, 430, s.say('solved')));
    this.step = 'end'; this.hud.help('');
    for (let k = 0; k < 3; k++) {
      const a = p.pic(k < stars ? 'star' : 'star-off', (k - 1) * 110, 46, 2.2);
      a.alpha = 0;
      void s.run(0.4, (q) => { if (!a.alive) return; a.alpha = q; a.scaleX = a.scaleY = 0.7 + 0.3 * q; }, 0.25 + k * 0.32);
      if (k < stars) this.ctx.time.after(0.3 + k * 0.32, () => { hear(this.ctx, 'star', { volume: 0.7 }); s.fx.burst(E.potted, (k - 1) * 110, 46, { layer: L.panel + 2 }); });
    }
    p.text(0, -40, s.say('solvedIn', this.tries), 24, PALE);
    p.button(-150, -134, 250, 76, s.say('list'), 'green', 'list', () => this.ctx.goto('title', 'puzzles'));
    p.button(150, -134, 250, 76, i + 1 < PUZZLES.length ? s.say('nextOne') : s.say('retry'), 'red', 'next', () => this.ctx.goto('play', puzzleOf(s, i + 1 < PUZZLES.length ? i + 1 : i)));
  }
  private gets(): string { const g = this.m.f.groups![this.who]; return this.s.say('gets', this.name(this.who)).replace('#2', this.s.say(g === 'solid' ? 'solids' : 'stripes')); }
  /** Over a cushion, or far. */
  private long(): boolean {
    const notes = this.m.t.notes, pot = notes.find((n) => n.t === 'pot' && n.a);
    if (!pot || pot.t !== 'pot') return false;
    const b = this.m.before.ball(pot.a), p = POCKETS[pot.pocket], c = this.m.before.ball(0);
    return notes.some((n) => n.t === 'rail' && !n.jaw && n.a === pot.a && n.at < pot.at) || Math.hypot(b.x - p.x, b.y - p.y) + Math.hypot(b.x - c.x, b.y - c.y) > 2.1;
  }

  // ───────── Buttons and plates ─────────

  private menuButtons(): void {
    const b = (pic: string, x: number, tag: string, fn: () => void): void => { const a = this.s.pic(pic, x, 318, L.hud + 1); a.tags; a.onTap(() => { if (!this.panel) { hear(this.ctx, 'tap', { volume: 0.6 }); fn(); } }); a.state.tag = tag; };
    b('btn-menu', -596, 'menu', () => this.pause());
    b('btn-view', 596, 'view', () => this.view());
  }
  private add(tag: string, x: number, y: number, w: number, label: string, kind: Kind, fn: () => void): void { this.extra.push({ tag: tag, x: x, y: y, w: w, parts: this.s.button(x, y, w, 62, label, kind, tag, L.hud + 1, fn) }); }
  private clean(): void { for (const b of this.extra) for (const a of b.parts) if (a.alive) a.kill(); this.extra = []; if (this.panel && this.asking) { this.panel.close(); this.panel = null; } this.asking = false; }
  private asking = false;
  private buttons(): void {
    this.clean();
    const f = this.m.f, s = this.s;
    if (this.puzzle) {
      if (this.demo) return;
      this.add('retry', -548, -150, 176, s.say('retry'), 'green', () => { if (f.strokes) this.tries++; this.m.next(); this.v.rack(this.m.t, false); this.begin(); });
      if (this.tries > 3) this.add('show', -548, -78, 176, s.say('show'), 'gold', () => { this.demo = true; this.m.next(); this.v.rack(this.m.t, false); this.begin(); });
      return;
    }
    if (this.putting) { this.add('put', 0, -280, 220, s.say('putDown'), 'red', () => this.down()); return; }
    if (f.hand) this.add('move', -548, -150, 176, s.say('move'), 'green', () => { this.putting = true; this.buttons(); this.help(); });
    if (f.push) this.add('push', -548, -78, 176, s.say('push'), 'green', () => { this.push = !this.push; this.hud.say(s.say(this.push ? 'pushOn' : 'pushOff'), false, 1); });
    if (this.m.setup.mode === 'free') {
      if (this.past.length) this.add('undo', -548, -78, 176, s.say('undo'), 'green', () => { const p = this.past.pop()!; this.m.t = p.t; this.m.f = p.f; this.v.rack(p.t, false); this.begin(); });
      this.add('rack', -548, f.hand ? -6 : -150, 176, s.say('rackAgain'), 'green', () => { this.m.next(); this.past = []; this.v.rack(this.m.t); hear(this.ctx, 'rack', { volume: 0.7 }); this.begin(); });
    }
  }

  /** After a soft break or a push: the player says how to go on. */
  private ask(): void {
    const soft = this.m.f.offer === 'soft', s = this.s, p = (this.panel = new Panel(s, 720, 330, ''));
    this.asking = true;
    p.text(0, 70, s.say(soft ? 'softAsk' : 'pushAsk'), 26, CREAM, 600);
    const pick = (v: 'take' | 'back') => (): void => { p.close(); this.panel = null; this.act({ k: 'pick', n: this.m.n, pick: v }); };
    p.button(-165, -70, 300, 78, s.say(soft ? 'takeSoft' : 'takePush'), 'red', 'take', pick('take'));
    p.button(165, -70, 300, 78, s.say(soft ? 'backSoft' : 'backPush'), 'gold', 'back', pick('back'));
  }
  private pause(): void {
    if (this.asking) return;
    const s = this.s, p = (this.panel = new Panel(s, 520, 470, s.say('paused'))), leave = (on: boolean): void => this.ctx.platform.mayLeave(on), shut = (): void => { p.close(); this.panel = null; leave(false); };
    leave(true);
    p.button(0, 70, 320, 78, s.say('go'), 'red', 'go', shut);
    p.button(0, -26, 320, 78, s.say('settings'), 'green', 'settings', () => { shut(); leave(true); this.panel = settings(s, () => { const f = prefsOf(this.ctx); this.v.dress(f.cloth, f.cue); }, () => { this.panel = null; leave(false); }); });
    p.button(0, -122, 320, 78, s.say('leave'), 'gold', 'leave', () => { shut(); this.leave(); });
  }
  private leave(): void { this.ctx.save.set('table', ''); this.room?.leave(); this.ctx.goto('title', this.puzzle ? 'puzzles' : 'home'); }

  /** A frame has ended, perhaps the match. */
  private over(): void {
    const m = this.m, s = this.s, w = m.winner, f = m.f, mode = m.setup.mode;
    this.clean();
    this.hud.show(m); this.hud.help(''); this.v.called(-1);
    if (mode === 'free') { this.hud.say(s.say('cleared')); hear(this.ctx, 'solved', { volume: 0.8 }); this.party(); this.step = 'wait'; this.wait = 3; this.then = () => { m.next(); this.past = []; this.v.rack(m.t); this.begin(); }; return; }
    const who = f.winner ?? 0, good = mode === 'duo' || this.mine(who);
    if (w === null) {
      this.hud.say(s.say('frameTo', this.name(who)), false, 3);
      this.hud.help(s.say(f.why + 'Why'));
      hear(this.ctx, good ? 'frame' : 'lose', { volume: 0.8 });
      if (good) this.party();
      this.step = 'wait'; this.wait = 4; this.then = () => { m.next(); this.v.rack(m.t); hear(this.ctx, 'rack', { volume: 0.7 }); this.last = -1; this.begin(); };
      // The other one may have broken already.
      return;
    }
    this.step = 'end';
    if (this.room) this.ctx.save.set('table', '');
    this.ctx.audio.music(null, { fade: 1 });
    this.ctx.platform.event('level_end', { won: good, score: m.wins[0] * 100, mode: mode, skill: m.setup.skill });
    if (mode === 'solo' && good) { const b = this.ctx.save.get<number[]>('beaten', [0, 0, 0]).slice(); b[m.setup.skill]++; this.ctx.save.set('beaten', b); }
    this.hud.help(f.why ? s.say(f.why + 'Why') : '');
    this.ctx.time.after(1.1, () => this.result(w, good));
  }
  private party(): void { this.s.fx.burst(E.confetti, -260, 120); this.s.fx.burst(E.confetti, 260, 120); }

  private result(w: Seat, good: boolean): void {
    const m = this.m, s = this.s, mode = m.setup.mode;
    this.panel?.close();
    if (this.room?.me.host && this.room.phase === 'playing') this.room.finish({ winner: w });
    hear(this.ctx, good ? 'win' : 'lose', { volume: 0.9 });
    this.hud.help('');
    const p = (this.panel = new Panel(s, 860, 580, mode === 'duo' ? s.say('winsMatch', this.name(w)) : s.say(good ? 'won' : 'lost')));
    if (good) { this.party(); p.pic('trophy', 0, 112, 0.72); } else p.pic(m.setup.faces[w], 0, 112, 1.05);
    for (const seat of [0, 1] as Seat[]) {
      const x = seat ? 250 : -250;
      p.pic(m.setup.faces[seat], x, 142, 0.8);
      p.sign(x, 66, m.setup.names[seat], 26, CREAM);
      p.sign(x, 14, String(m.wins[seat]), 48, GOLD);
    }
    if (m.f.why) p.text(0, 18, s.say(m.f.why + 'Why'), 20, PALE);
    (['pots', 'best', 'fouls', 'strokes'] as const).forEach((k, i) => {
      const y = -34 - i * 34;
      p.text(0, y, s.say(k), 20, PALE);
      for (const seat of [0, 1] as Seat[]) p.text(seat ? 250 : -250, y, String(m.tally[seat][k]), 22, CREAM);
    });
    p.button(150, -214, 260, 78, s.say('again'), 'red', 'again', () => { if (this.room) this.ctx.goto('lobby'); else this.ctx.goto('play', { ...m.setup, seed: this.ctx.random.int(1, 2e9) } satisfies Setup); });
    p.button(-150, -214, 260, 78, s.say('leave'), 'green', 'leave', () => this.leave());
  }
}

const pickWord = (ctx: Ctx, key: string): string => { const l = ctx.platform.lang.slice(0, 2); return pick(WORDS[key], (l === 'ja' || l === 'zh' ? l : 'en') as Lang); };
/** The players of a round that runs over the net. */
export function setupOf(ctx: Ctx, room: Room): Setup {
  const r = room.round!, d = r.data as { game: Setup['game']; race: number }, me = r.players.findIndex((p) => p.me);
  const you = pickWord(ctx, 'you'), friend = pickWord(ctx, 'guest');
  return { mode: 'online', game: d.game, race: d.race, skill: 0, seed: r.seed, names: me === 1 ? [friend, you] : [you, friend], faces: ['face-you', 'face-guest'], me: (me === 1 ? 1 : 0) as Seat };
}

export function playScene(): SceneDef {
  let play: Play | null = null;
  return {
    enter(ctx, data) { const room = data ? null : net(ctx).room; play = new Play(ctx, (data as Setup | undefined) ?? setupOf(ctx, room!), room); },
    update(_ctx, dt) { play?.update(dt); },
    leave() { play = null; },
  };
}
