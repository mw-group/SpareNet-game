// Market Kickabout, the match on the screen: who presses what, what is seen and heard, the end.

import type { Ctx, Loop, SceneDef } from '../../../engine/api/core';
import { net } from '../../../engine/api/net';
import * as E from './effects';
import { Hud } from './hud';
import { clamp, Panel, Screen } from './kit';
import { Link, Local, type Driver, type Setup, type Sure } from './link';
import { DUST, INK, LATER, TINT, type Stall } from './look';
import { make } from './menu';
import { BALL, GOAL, GOALED, HOLD, KICKOFF, LASTS, LONG, OVER, PLAY, way, type News, type Pad } from './rules';
import { Yard } from './scene';
import { hear, SOUNDS } from './sounds';

class Play {
  private s: Screen; private setup: Setup; private link: Link | null; private drive: Driver; private yard: Yard; private hud: Hud;
  private was: Sure; private paused: Panel | null = null; private ended = false; private over = 0; private late = 99; private count = 9;
  private crowd: Loop | null = null; private steps = 0; private near: { x: number; z: number } | null = null; private trail = 0; private away: boolean[] = []; private quick = false; private full = false;
  /** What the first match still has to teach: 1 move, 2 pass, 4 shoot. */
  private learn = 0; private device = '';

  constructor(private ctx: Ctx, data: unknown) {
    const s = this.s = new Screen(ctx), room = net(ctx).room;
    this.link = room?.round ? new Link(ctx) : null;
    this.setup = this.link ? this.link.setup : data as Setup;
    this.drive = this.link ?? new Local(this.setup);
    this.was = this.drive.sure;
    this.yard = new Yard(ctx, this.setup.stalls);
    const names = this.link ? this.link.setup.people.map((_, p) => (p === this.link!.me ? s.say('you') : s.say('player', (this.link!.room.round!.players[p]?.seat ?? p) + 1))) : [];
    this.hud = new Hud(s, this.setup.stalls, this.setup.people.length, names);
    this.yard.look(1, 0, 0, null, [], true);
    s.browse = false; s.backs.push(() => this.menu());
    s.button(-590, 310, 66, 66, '', 'blue', 'menu', 30, () => this.menu(), 'btn-menu')[0].alpha = 0.01;
    s.pic('btn-menu', -590, 310, 31);
    ctx.audio.music('match', { volume: 0.3, fade: 0.8 });
    if (SOUNDS.market) ctx.audio.loop('market', { volume: 0.22 });
    if (SOUNDS.crowd) this.crowd = ctx.audio.loop('crowd', { volume: 0 });
    const played = ctx.save.get<number>('played', 0);
    if (this.setup.mode === 'duo' || this.setup.mode === 'pair') this.hud.tell(s.say('hintDuo'), 9);
    else if (played < 3) { this.learn = 7; this.teach(20); }
    if (this.setup.mode === 'cup') this.hud.shout(s.say('round', (this.setup.night ?? 0) + 1), 1.6);
    ctx.platform.event('level_start', { mode: this.setup.mode });
    if (this.link) {
      const { room: r } = this.link, who = (p: { seat: number }): string => s.say('player', p.seat + 1);
      r.onGone((p) => this.hud.tell(s.say('gone', who(p))));
      r.onStart(() => ctx.goto('play'));
      r.onLine((l) => { if (l === 'lost') { ctx.save.set('yard', ''); ctx.goto('lobby'); } else if (l === 'down') this.hud.tell(s.say('waiting'), 30); else this.hud.tell('', 0.1); });
      r.onPeers(() => { if (this.over) this.end(); });
    }
  }

  // ───────── Hands ─────────
  /** One person may use every key; two share the keyboard, or have a gamepad each. */
  private pads(): Pad[] {
    const i = this.ctx.input, two = this.drive.mine.length > 1;
    const read = (sides: string[]): Pad => {
      let x = 0, z = 0; for (const n of sides) { const v = i.stick('move' + n); x += v.x; z += v.y; }
      const down = (n: string): boolean => sides.some((q) => i.down(n + q));
      return { x: clamp(x, -1, 1), z: clamp(z, -1, 1), run: down('run'), pass: down('pass'), shoot: down('shoot') };
    };
    const out: Pad[] = [];
    if (two) this.drive.mine.forEach((p, k) => { out[p] = read([k ? 'B' : 'A']); }); else for (const p of this.drive.mine) out[p] = read(['A', 'B']);
    if (this.paused || this.over) return out.map(() => ({ x: 0, z: 0, run: false, pass: false, shoot: false }));
    return out;
  }

  /** How to play with what the player has in the hands just now. */
  private teach(seconds: number): void { const { s } = this; this.device = this.ctx.input.device; this.hud.tell(s.say('hintMove') + '\n' + s.say(this.keys('hintShort')), seconds); }
  private keys(name: string): string { const d = this.ctx.input.device; return d === 'touch' ? 'hintTouch' : d === 'pad' ? 'hintPad' : name; }
  update(dt: number): void {
    const { drive: d, yard, hud, ctx } = this, s = this.s;
    if (!s.browse && ctx.input.pressed('menu')) this.menu();
    if (this.paused && !this.link) { yard.freeze(true); return; }
    yard.freeze(false);
    const until = d.until;
    if (until > 0) { const n = Math.ceil(until); if (n < this.count && n <= 3) { hud.shout(String(n), 0.9); hear(ctx, 'count', { volume: 0.5, rate: n === 1 ? 1.2 : 1 }); } this.count = n; }
    for (const n of d.update(dt, this.pads())) this.news(n);
    if (this.learn) {
      const q = this.pads()[d.mine[0]];
      if (Math.hypot(q.x, q.z) > 0.4) this.learn &= ~1; if (q.pass) this.learn &= ~2; if (q.shoot) this.learn &= ~4;
      if (!this.learn) hud.hush(); else if (ctx.input.device !== this.device) this.teach(20);
    }
    const m = d.match, at = (i: number): [number, number, number] => d.at(i), [bx, by, bz] = at(8), sure = d.sure;
    this.changes(sure);
    yard.show(m, dt, at);
    // Marks and hints for those who sit here; the others only get their ring and name.
    yard.marks(m.setup.people.map((_, p) => ({ p: p, i: m.at[p] })), at, ctx.time.now, m);
    let pass: [number, number] | null = null, shot: { x: number; y: number; z: number } | null = null;
    const pads = this.pads();
    m.setup.people.forEach((_, p) => {
      const i = m.at[p], a = m.men[i], here = d.mine.includes(p);
      const spot = a && m.phase !== OVER ? this.point(at(i), 2.55) : null;
      hud.edge(p, here && a && m.phase === PLAY ? this.point(at(i), 1) : null);
      hud.name(p, this.link ? spot : null);
      hud.bar(p, here ? spot : null, a?.charge ?? 0, a?.breath ?? 1);
      if (!here || !a || m.owner !== i || m.phase !== PLAY) return;
      const pad = pads[p], dir = Math.hypot(pad.x, pad.z) > 0.25 ? Math.atan2(pad.z, pad.x) : a.face;
      if (a.charge >= 0.62 && !this.full) hear(this.ctx, 'ready', { volume: 0.35 });
      this.full = a.charge >= 0.62;
      if (a.charge > 0) { const w = way(a.team), k = a.charge / 0.62; shot = { x: w * LONG, y: clamp(0.12 + k * 0.95 + Math.max(0, k - 1.02) * 3, 0.1, 3), z: m.corner(a, pad.z) * (GOAL - 0.34) }; } else { const to = m.mate(a, dir); if (to) { const q = at(to.i); pass = [q[0], q[2]]; } }
    });
    hud.edge(-1, m.phase === PLAY ? this.point([bx, by, bz], 0) : null);
    const b = m.ball; let land: [number, number] | null = null;
    if (m.owner < 0 && by > 0.7 && m.phase === PLAY) { const t = (b.vy + Math.sqrt(b.vy * b.vy + 19.6 * Math.max(0, by - BALL))) / 9.8, lx = bx + b.vx * t, lz = bz + b.vz * t; if (Math.abs(lx) < LONG && Math.abs(lz) < 6.3) land = [lx, lz]; }
    yard.hints(pass, land, shot);
    // A hard ball leaves a glow behind.
    const v = Math.hypot(b.vx, b.vz);
    this.trail -= dt;
    if (m.owner < 0 && v > 9 && this.trail <= 0 && m.phase !== OVER) { this.trail = 0.022; this.burst(E.trail, bx, by, bz); }
    this.near = sure.phase === GOALED || this.over ? this.near : null;
    yard.look(dt, bx + b.vx * 0.12, bz, this.near, d.mine.filter((p) => m.at[p] >= 0).map((p) => at(m.at[p])[0]));
    hud.update(dt, sure);
    this.ears(dt, m.owner, bx);
    if (this.over) { this.over += dt; if (this.over > 2.6 && !this.ended) { this.link?.close(); this.end(); } }
  }
  private point(p: [number, number, number], up: number): { x: number; y: number } | null { return this.yard.stage.toScreen(p[0], p[1] + up, p[2]); }
  private burst(e: Parameters<Screen['fx']['burst']>[0], x: number, y: number, z: number, scale = 1): void { const p = this.yard.stage.toScreen(x, y, z); if (p) this.s.fx.burst(e, p.x, p.y, { scale: scale }); }

  // ───────── What happens ─────────
  private news(n: News): void {
    const { ctx, yard } = this, k = (v: number, a: number, b: number): number => clamp((v - a) / (b - a), 0, 1);
    switch (n.k) {
      case 'pass': case 'lob': yard.kicks[n.who] = 'pass'; hear(ctx, n.k, { volume: 0.55 }); this.burst(E.touch, n.x, 0.1, n.z, 0.8); break;
      case 'kick': yard.kicks[n.who] = 'kick'; hear(ctx, n.v > 14.5 ? 'shot-hard' : 'shot-soft', { volume: 0.55 + 0.4 * k(n.v, 9, 19) }); this.burst(E.kick, n.x, n.y, n.z, 0.7 + k(n.v, 9, 19) * 0.6); break;
      case 'wall': if (n.v > 1.2) hear(ctx, n.v > 7 ? 'board-hard' : 'board-soft', { volume: 0.2 + 0.6 * k(n.v, 1, 14) }); if (n.v > 6) this.burst(E.board, n.x, n.y, n.z, 0.7 + k(n.v, 6, 18) * 0.6); break;
      case 'post': hear(ctx, 'post', { volume: 0.4 + 0.6 * k(n.v, 2, 14) }); this.burst(E.post, n.x, n.y, n.z); break;
      case 'bounce': hear(ctx, 'bounce', { volume: 0.1 + 0.45 * k(n.v, 1, 7) }); if (n.v > 2.5) this.burst(E.spray, n.x, 0.05, n.z, 0.7); break;
      case 'net': yard.hitNet(n.x); hear(ctx, 'net', { volume: 0.5 }); break;
      case 'take': hear(ctx, 'take', { volume: 0.16 + 0.3 * k(n.v, 2, 14) }); break;
      case 'win': hear(ctx, 'win', { volume: 0.5 }); this.burst(E.touch, n.x, 0.2, n.z, 1.2); break;
      case 'slide': hear(ctx, 'slide', { volume: 0.4 }); this.burst(E.spray, n.x, 0.05, n.z, 1.2); break;
      case 'fall': hear(ctx, 'fall', { volume: 0.5 }); this.burst(E.touch, n.x, 0.2, n.z, 1.6); break;
      case 'catch': hear(ctx, 'catch', { volume: 0.35 + 0.4 * k(n.v, 2, 16) }); this.burst(E.touch, n.x, 0.9, n.z, 1.1); break;
      case 'parry': hear(ctx, 'parry', { volume: 0.7 }); this.burst(E.kick, n.x, n.y, n.z, 0.9); break;
      default: break;
    }
  }
  /** Goals, whistles and the end are seen by what is certain, so they come once and are never taken back. */
  private changes(now: Sure): void {
    const was = this.was, { ctx, s, hud } = this, m = this.drive.match, mine = this.setup.people[this.drive.mine[0]], both = this.drive.mine.length > 1 && this.setup.mode === 'duo';
    this.was = now;
    if (was.phase === KICKOFF && now.phase === PLAY && now.clock < LASTS + 60) hear(ctx, 'whistle', { volume: 0.5 });
    for (const t of [0, 1]) if (now.score[t] > was.score[t]) {
      const good = both || t === mine, x = way(t as 0 | 1) * LONG, who = m.men[Math.max(0, m.last)];
      this.near = who && who.team === t && who.post ? who : m.men[t * 4 + 2];
      hud.shout(s.say('goal'), 2.4);
      hear(ctx, good ? 'goal' : 'conceded', { volume: good ? 0.85 : 0.6 });
      this.burst(E.goal(TINT[this.setup.stalls[t]]), x, 1.2, 0);
      ctx.time.after(0.35, () => this.s.fx.burst(E.goal(TINT[this.setup.stalls[t]]), 0, 120));
    }
    if (now.golden && !was.golden && now.phase !== OVER) { hud.shout(s.say('golden'), 2.6); hear(ctx, 'golden', { volume: 0.7 }); }
    const left = Math.ceil(LASTS - now.clock);
    if (!this.quick && now.clock > LASTS - 30 && now.phase !== OVER) { this.quick = true; ctx.audio.music('last', { volume: 0.34, fade: 0.6 }); }
    if (left <= 10 && left > 0 && left < this.late && now.phase === PLAY) hear(ctx, 'late', { volume: 0.4 });
    this.late = left;
    if (now.phase === OVER && !this.over) {
      this.over = 0.01; ctx.audio.music(null, { fade: 0.8 }); hear(ctx, 'end', { volume: 0.6 });
      const w = now.winner; hud.shout(w < 0 ? s.say('level2') : s.say('won', s.say(this.setup.stalls[w])), 2.6);
      if (w >= 0) { this.near = m.men[w * 4 + 2]; const e = E.goal(TINT[this.setup.stalls[w]]); ctx.time.after(0.4, () => this.s.fx.burst(e, -220, 160)); ctx.time.after(1, () => this.s.fx.burst(e, 240, 180)); }
      ctx.time.after(1.3, () => hear(ctx, w < 0 ? 'draw' : both || w === mine ? 'victory' : 'defeat', { volume: 0.7 }));
    }
    if (this.link) this.setup.people.forEach((_, p) => { const a = this.link!.isAway(p); if (this.away[p] && !a && now.phase !== OVER) hud.tell(s.say('came', s.say('player', p + 1)), 2.5); this.away[p] = a; });
  }
  private ears(dt: number, owner: number, x: number): void {
    const m = this.drive.match, near = m.phase === PLAY ? clamp((Math.abs(x) - 4) / 5, 0, 1) : m.phase === GOALED ? 0.8 : 0;
    if (this.crowd) this.crowd.volume += (0.05 + near * 0.32 - this.crowd.volume) * Math.min(1, dt * 1.6);
    // Steps and small touches of the one who has the ball.
    const a = owner >= 0 ? m.men[owner] : null, v = a && a.act !== HOLD ? Math.hypot(a.vx, a.vz) : 0;
    this.steps += v * dt;
    if (this.steps > 1.15) { this.steps = 0; hear(this.ctx, 'step', { volume: 0.12 }); hear(this.ctx, 'dribble', { volume: 0.16 }); }
  }

  // ───────── Boards ─────────
  private menu(): void {
    if (this.paused || this.over) return;
    const { s, ctx } = this;
    s.browse = true;
    const close = (): void => { this.paused?.close(); this.paused = null; s.browse = false; ctx.platform.mayLeave(false); };
    const p = this.paused = new Panel(s, 560, 470, s.say(this.link ? 'menu' : 'paused'), close);
    p.button(0, 56, 340, 82, s.say('goOn'), 'red', 'go-on', close);
    p.button(0, -42, 340, 76, s.say('title2'), 'wood', 'leave', () => this.leave());
    p.text(0, -140, this.setup.people.length > 1 && !this.link ? s.say('hintDuo') : s.say(this.keys('hintKeys')).replace(/^(.+?(?: {4}|\u3000).+?)(?: {4}|\u3000)/, '$1\n'), 16, DUST, 440);
    ctx.platform.mayLeave(true);
  }
  private leave(): void { const { ctx } = this; if (this.link) { ctx.save.set('yard', ''); this.link.room.leave(); } ctx.goto('title', 'home'); }
  private board: Panel | null = null;
  private end(): void {
    const first = !this.ended; this.ended = true;
    if (this.over < 2.5) return;
    this.paused?.close(); this.paused = null; this.ctx.platform.mayLeave(false); this.board?.close();
    const { s, ctx, setup } = this, sure = this.drive.sure, w = sure.winner, mine = setup.people[this.drive.mine[0]], won = w >= 0 && (setup.mode === 'duo' || w === mine), cup = setup.mode === 'cup', night = setup.night ?? 0;
    s.browse = true;
    const last = cup && won && night === 2;
    if (first) {
      ctx.save.set('played', ctx.save.get<number>('played', 0) + 1);
      if (last) ctx.save.set('cups', [...new Set([...ctx.save.get<Stall[]>('cups', []), setup.stalls[0]])]);
      ctx.platform.event('level_end', { mode: setup.mode, won: won });
    }
    const p = this.board = new Panel(s, 760, 600, last ? s.say('cupWon') : w < 0 ? s.say('level2') : s.say('won', s.say(setup.stalls[w])), () => undefined);
    p.pic(won ? 'cup' : 'cup-off', 0, 66, won ? 0.94 : 0.86);
    p.pic('badge-' + setup.stalls[0], -240, 84); p.pic('badge-' + setup.stalls[1], 240, 84);
    p.sign(-240, -26, String(sure.score[0]), 62, INK); p.sign(240, -26, String(sure.score[1]), 62, INK);
    p.text(0, -104, `${this.drive.match.shots[0]}    ${s.say('shots')}    ${this.drive.match.shots[1]}`, 22, DUST);
    const seed = ctx.random.int(1, 2e9);
    s.settle();
    // The button made first is the one the frame begins on, so the way out comes last.
    if (this.link) {
      const { room } = this.link;
      if (room.me.host) p.button(160, -204, 270, 82, s.say('again'), 'red', 'again', () => { this.link!.close(); room.start({ ...setup, seed: seed }); });
      else p.text(160, -204, s.say('hostPicks', s.say('player', room.host.seat + 1)), 18, DUST, 270);
    } else if (cup && won && night < 2) p.button(160, -204, 270, 82, s.say('next'), 'red', 'next', () => ctx.goto('play', make('cup', setup.stalls[0], setup.foes![night + 1], night + 1, seed, { night: night + 1, foes: setup.foes })));
    else p.button(160, -204, 270, 82, s.say('again'), 'red', 'again', () => ctx.goto('play', last ? make('cup', setup.stalls[0], setup.foes![0], 0, seed, { night: 0, foes: setup.foes }) : { ...setup, seed: seed }));
    p.button(-160, -204, 270, 78, s.say('title2'), 'wood', 'leave', () => this.leave());
    if (first && ctx.platform.ads && !this.link) void ctx.platform.ads.break();
  }
}

export function playScene(): SceneDef {
  let play: Play | null = null, entered = 0;
  return {
    async enter(ctx: Ctx, data?: unknown): Promise<void> {
      play = null;
      if (!data && !net(ctx).room?.round) { ctx.goto('title', 'home'); return; }
      // Mostly they are here already: the title and the way into a yard have fetched them.
      const turn = ++entered;
      await ctx.load(LATER);
      if (turn === entered) play = new Play(ctx, data);
    },
    leave(): void { entered++; play = null; },
    update(_ctx: Ctx, dt: number): void { play?.update(dt); },
  };
}
