// A match on the screen: rally.ts knows the rules, court.ts shows the table, this file takes the strokes from fingers,
// keys, gamepads, the house or the network and tells what happens.
import type { Actor, Ctx } from '../../../engine/api/core';
import type { Fx } from '../../../engine/api/fx';
import type { Room } from '../../../engine/api/net';
import { Hand } from './ai';
import { TABLE, spot, type Stroke } from './ball';
import { Court, spinOf, type Look } from './court';
import { AIR, FEAST, PUFF, SWIPE, bounce, hit, won } from './effects';
import { Lobby } from './lobby';
import { Panel, dress } from './panel';
import { Rally, SWING, type News, type Shot } from './rally';
import { Score } from './score';
import { H, PAL, PRINT, W } from './skin';
import { hear, MUSIC } from './sounds';
import { TEXT, langOf, type Words } from './text';

/** `who`: the two at the table, then the two who watch. `me`: the side of the player here. */
export interface Setup { mode: 'solo' | 'local' | 'online'; who: number[]; me: number; place: number; level: number; best: number; seats: 'face' | 'same'; names?: [string, string] }
export interface Saved { rally: number; wins: number; played: number; place: number; who: number; foe: number; level: number; best: number; seats: 'face' | 'same' }
export const loadSaved = (ctx: Ctx): Saved => ctx.save.get<Saved>('bathhouse', { rally: 0, wins: 0, played: 0, place: 0, who: 0, foe: 1, level: 0, best: 1, seats: 'face' });

const clamp = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v));

/** The part of the screen that belongs to one viewer. `turned`: he sits at the other end of the device. */
interface Half { side: number; x: number; y: number; h: number; turned: boolean }

/** What fingers and keys of one player want. A touch is one stroke; until the bat meets the ball it can still be bent. */
class Player {
  private id = -1;
  private path: { x: number; y: number; t: number }[] = [];
  private used = false;
  /** The stroke that is on its way. The rules hold the same object, so changes reach it. */
  private stroke: Stroke | null = null;
  private byKey = false;
  private n = -1;
  /** Seconds from the best moment; above 0 is late. */
  off = 0;
  strokes = 0;
  constructor(private ctx: Ctx, private rally: Rally, readonly side: number, private half: Half | null, private stick: string[], private button: string[], private trace: (x: number, y: number) => void, private missed: () => void) {}

  private hit(stroke: Stroke): void {
    const r = this.rally, n = r.n, due = r.due;
    if (!r.strike(this.side, stroke)) { this.missed(); return; }
    this.stroke = stroke; this.n = n; this.off = SWING - due; this.strokes++;
  }
  private set(s: Stroke): void { if (this.stroke) Object.assign(this.stroke, s); }

  update(time: number): void {
    if (this.stroke && this.rally.n !== this.n) this.stroke = null;
    this.fingers(time); this.keys();
  }
  private fingers(time: number): void {
    const { half, ctx } = this;
    for (const f of ctx.input.pointers) {
      const mine = !half || (half.y > 0 ? f.y > 0 : f.y <= 0);
      if (f.pressed && mine && this.id < 0) { this.id = f.id; this.path = []; this.used = false; }
      if (f.id !== this.id) continue;
      const k = half?.turned ? -1 : 1, p = { x: f.x * k, y: f.y * k, t: time }, all = this.path;
      if (f.down) {
        all.push(p);
        // Until the stroke begins only the last moment counts: resting or feeling around is not a stroke.
        if (!this.used) while (all.length > 2 && time - all[0].t > 0.22) all.shift();
        const a = all[0], long = Math.hypot(p.x - a.x, p.y - a.y);
        if (!this.used && long > 24) { this.used = true; this.byKey = false; this.hit(this.read()); } else if (this.used && this.stroke && !this.byKey) this.set(this.read());
        if (this.used && long > 24 && time - a.t < 0.6) this.trace(f.x, f.y);
        continue;
      }
      // A tap is a safe stroke to the side where it falls.
      if (!this.used) { this.byKey = false; this.hit({ aim: clamp(p.x / (W * 0.36), -0.8, 0.8), deep: 0.72, pace: 0.34, top: 0.35, side: 0 }); }
      this.id = -1;
    }
    if (this.id >= 0 && !ctx.input.pointers.some((f) => f.id === this.id)) this.id = -1;
  }
  /** Direction, speed and bend of the swipe become a stroke. */
  private read(): Stroke {
    const f = this.path, a = f[0], b = f[f.length - 1], dx = b.x - a.x, dy = b.y - a.y, long = Math.max(1, Math.hypot(dx, dy)), k = clamp((long / Math.max(0.03, b.t - a.t) - 350) / 2300, 0, 1);
    let out = 0;
    for (const p of f) { const d = ((p.x - a.x) * dy - (p.y - a.y) * dx) / long; if (Math.abs(d) > Math.abs(out)) out = d; }
    const bow = long > 60 ? out / long : 0, side = Math.abs(bow) < 0.05 ? 0 : clamp(-(bow - Math.sign(bow) * 0.05) * 6, -1, 1), aim = clamp((dx / Math.max(long * 0.45, Math.abs(dy))) * 1.15, -0.95, 0.95);
    // Down: a chop, short when the swipe is short. Everything else drives the ball.
    if (dy < -Math.abs(dx) * 0.4) return { aim, deep: long < 90 ? 0.3 : 0.66, pace: 0.1 + 0.25 * k, top: -0.5 - 0.4 * k, side };
    return { aim, deep: 0.7 + 0.12 * k, pace: 0.26 + 0.7 * k, top: 0.25 + 0.6 * k, side };
  }
  private keys(): void {
    const { input } = this.ctx;
    let x = 0, y = 0;
    for (const s of this.stick) { const v = input.stick(s); x += v.x; y += v.y; }
    const s: Stroke = { aim: clamp(x, -1, 1) * 0.82, deep: 0.74, pace: 0.42, top: 0.4, side: clamp(x, -1, 1) * 0.25 };
    if (y > 0.45) { s.pace = 0.85; s.top = 0.75; s.deep = 0.8; } else if (y < -0.45) { s.pace = 0.2; s.top = -0.7; s.deep = 0.5; }
    if (this.button.some((b) => input.pressed(b))) { this.byKey = true; this.hit(s); } else if (this.byKey && this.stroke) this.set(s);
  }
}

/** The score as one player reads it: his own points on the left. */
class Tally {
  private p: Panel;
  private sums: Actor[] = [];
  private games: Actor[] = [];
  private lamps: Actor[] = [];
  private is = '';
  constructor(ctx: Ctx, private score: Score, who: number[], private side: number, private x: number, private y: number, private turned: boolean) {
    const p = (this.p = new Panel(ctx, 40, 0)), k = turned ? -1 : 1;
    p.board(x, y, 336, 66, 'plaque');
    for (const i of [0, 1]) {
      const s = i ? 1 : -1, face = p.picture(x + s * 134 * k, y, 'face' + who[i ? 1 - side : side], 54);
      const tag = p.keep(ctx.world.spawn({ x: x + s * 50 * k, y: y - k, image: 'tag', size: { width: 74, height: 74 }, layer: 43 }));
      this.sums.push(p.text(x + s * 50 * k, y - 3 * k, '0', 38, PAL.print, 'center', undefined, { ...PRINT, font: 'number' }));
      this.lamps.push(p.dot(x + s * 96 * k, y + 15 * k, 6, PAL.gold, 5));
      this.games.push(p.text(x + s * 96 * k, y - 12 * k, ' ', 20, PAL.dim, 'center', undefined, { font: 'number' }));
      if (turned) face.angle = tag.angle = 180;
    }
    if (turned) for (const a of [...this.sums, ...this.games]) a.angle = 180;
    this.fresh();
  }
  fresh(): void {
    const { score } = this, over = score.winner >= 0 ? score.sheet[score.sheet.length - 1] : score.points, is = [over, score.games, score.server].join();
    if (is === this.is) return;
    [0, 1].forEach((i) => {
      const s = i ? 1 - this.side : this.side, t = String(over[s]);
      if (this.sums[i].state.is !== t) { const a = this.sums[i]; a.setText(t); a.state.is = t; if (this.is) { a.scaleX = a.scaleY = 1.35; void a.tween({ scaleX: 1, scaleY: 1 }, 0.3, 'out'); } }
      this.games[i].setText(score.best > 1 ? String(score.games[s]) : ' ');
      this.lamps[i].visible = score.server === s && score.winner < 0;
    });
    this.is = is;
  }
  /** Where the points of `side` stand. */
  at(side: number): { x: number; y: number } { return { x: this.x + (side === this.side ? -50 : 50) * (this.turned ? -1 : 1), y: this.y }; }
  show(on: boolean): void { for (const a of this.p.all) a.visible = on; if (on) { this.is = ''; this.fresh(); } }
}

export class Play {
  readonly rally: Rally;
  readonly score: Score;
  private court: Court;
  private fire: Fx;
  private words: Words;
  private tallies: Tally[] = [];
  private halves: Half[] = [];
  readonly players: (Player | null)[] = [null, null];
  readonly hands: (Hand | null)[] = [null, null];
  private corner: Panel;
  private menu: Panel | null = null;
  private time = 0;
  over = false;
  /** Perfect strokes in a row and in all, for each side. */
  private row = [0, 0];
  private perfects = [0, 0];
  private longest = 0;
  private big: (Actor | null)[] = [null, null];
  private low: ({ panel: Panel; left: number } | null)[] = [null, null];
  private hinted = 0;
  /** Who has just let a ball go by; a stroke right after it was too late. */
  private lately = -1;
  private stepped = 0;
  private serving = -1;
  private served = 0;
  /** Online: messages that came before the match was set up again after a reload. */
  private inbox: { shot: Shot; side: number }[] | null = null;
  private quietFor = 0;

  constructor(private ctx: Ctx, readonly setup: Setup, private room: Room | null = null) {
    const { mode, who, me } = setup, how: Look = mode === 'local' ? setup.seats : 'one';
    this.words = TEXT[langOf(ctx)];
    this.score = new Score(setup.best, room ? room.round!.seed % 2 : ctx.random.next() < 0.5 ? 0 : 1);
    const next = (): number => ctx.random.next();
    this.rally = new Rally(this.score, next);
    this.fire = dress(ctx, 30);
    this.court = new Court(ctx, setup.place, who, how, me);
    if (mode !== 'local') this.fire.emitter(AIR[setup.place], { x: 0, y: setup.place === 1 ? 260 : 0, rate: 1.6, layer: 5 });
    const missed = (side: number) => (): void => { if (this.rally.phase === 'dead' && this.rally.t < 0.7 && this.lately === side) { this.lately = -1; this.pop(side, this.words.late, PAL.top); } };
    const trace = (x: number, y: number): void => { this.fire.burst(SWIPE, x, y, { layer: 36 }); };
    if (mode === 'local') {
      this.halves = [{ side: 0, x: 0, y: -H / 4, h: H / 2, turned: false }, { side: 1, x: 0, y: H / 4, h: H / 2, turned: setup.seats === 'face' }];
      this.players[0] = new Player(ctx, this.rally, 0, this.halves[0], ['move'], ['hit'], trace, missed(0));
      this.players[1] = new Player(ctx, this.rally, 1, this.halves[1], ['move2'], ['hit2'], trace, missed(1));
      // One score for each, on both sides of the middle line.
      this.tallies = this.halves.map((h) => new Tally(ctx, this.score, who, h.side, 0, h.turned ? 36 : h.side ? H / 2 - 40 : -36, h.turned));
    } else {
      this.halves = [{ side: me, x: 0, y: 0, h: H, turned: false }];
      this.players[me] = new Player(ctx, this.rally, me, null, ['move', 'move2'], ['hit', 'hit2'], trace, missed(me));
      // The first strength forgives a beginner more.
      if (mode === 'solo') this.rally.ease[me] = [1.6, 1.2, 1][setup.level];
      if (mode === 'solo') this.hands[1 - me] = new Hand(this.rally, 1 - me, who[1 - me], setup.level, next);
      this.tallies = [new Tally(ctx, this.score, who, me, 0, H / 2 - 46, false)];
    }
    this.corner = new Panel(ctx, 42, 0);
    const [cx, cy] = mode === 'local' ? [W / 2 - 40, setup.seats === 'face' ? 0 : -36] : [W / 2 - 46, H / 2 - 46];
    this.corner.button(cx, cy, 62, 62, 'plaque', () => this.pause());
    for (const d of [-7, 7]) this.corner.plate(cx + d, cy, 7, 22, '#fff3dc', 3, 5);
    const tune = setup.place === 0 || setup.place === 3 ? 'warm' : 'deep';
    if (MUSIC[tune]) ctx.audio.music(tune, { volume: 0.32 });
    ctx.platform.event('level_start', { level: setup.place + 1, mode });
    if (room) this.online(room);
  }

  private name(side: number): string { const { setup, words: w } = this; return setup.names?.[side] || (setup.mode === 'local' ? (side ? w.second : w.first) : side === setup.me ? w.you : w.names[setup.who[side]]); }
  private get me(): number { return this.setup.me; }

  // ───── what happens ─────

  private tell(e: News): void {
    const { court, ctx, words: w, rally } = this;
    if (e.kind === 'mark') {
      const m = e.mark, loud = clamp(1.05 - Math.abs(m.z + (this.me ? -2 : 2)) * 0.1, 0.5, 1);
      if (m.kind === 'table' || m.kind === 'edge') {
        hear(ctx, m.kind === 'edge' ? 'edge' : 'bounce', { volume: 0.85 * loud });
        if (rally.phase === 'fly') { court.land(m.x, m.z); this.spark(bounce(['#ffffff', PAL.top, PAL.back][spinOf(rally.path!.top)]), m.x, TABLE, m.z); }
      } else if (m.kind === 'floor') { hear(ctx, 'floor', { volume: 0.55 * loud }); this.spark(PUFF, m.x, 0.03, m.z); }
      else { hear(ctx, 'net', { volume: 0.7 }); this.spark(PUFF, m.x, m.y, 0); }
    } else if (e.kind === 'ready') {
      this.serving = e.side; this.served = 0;
    } else if (e.kind === 'toss') {
      court.serve(e.side); hear(ctx, 'toss', { volume: 0.5 }); this.quiet();
    } else if (e.kind === 'swing') {
      if (rally.phase === 'toss') return;
      const p = rally.path, high = p ? spot(p, p.best).y - TABLE : 0, s = e.stroke;
      court.swing(e.side, s.top < -0.25 ? 'chop' : high > 0.42 && s.pace > 0.55 ? 'smash' : rally.men[e.side].fore ? 'fore' : 'back', e.in);
      if (e.miss) hear(ctx, 'whoosh', { volume: 0.5 });
    } else if (e.kind === 'hit') this.struck(e);
    else this.point(e);
  }
  private struck(e: Extract<News, { kind: 'hit' }>): void {
    const { court, ctx, words: w } = this, near = this.halves.some((h) => h.side === e.side), loud = near ? 1 : 0.8, { ball, pace } = e;
    court.struck(ball.top);
    hear(ctx, pace > 0.74 ? 'smash' : 'hit', { volume: (0.55 + 0.45 * pace) * loud, rate: 0.98 + 0.04 * ctx.random.next() });
    if (Math.abs(ball.top) > 0.5 && pace <= 0.74) hear(ctx, 'brush', { volume: 0.4 * loud });
    this.spark(hit(e.grade, pace, ['#ffffff', PAL.top, PAL.back][spinOf(ball.top)]), e.at.x, e.at.y, e.at.z);
    const human = this.players[e.side];
    if (human && !e.serve) {
      if (e.grade === 0) {
        this.row[e.side]++; this.perfects[e.side]++;
        hear(ctx, 'perfect' + Math.min(3, this.row[e.side]), { volume: 0.5 });
        this.pop(e.side, w.perfect, PAL.gold);
      } else { this.row[e.side] = 0; if (e.grade === 2) this.pop(e.side, human.off < 0 ? w.early : w.late, PAL.dim); }
    }
    if (e.count > 1 && e.count % 10 === 0) { hear(ctx, 'rally', { volume: 0.6 }); for (const h of this.halves) this.shout(h, w.rally.replace('n', String(e.count)), 46, 0.9, PAL.gold); }
  }
  private point(e: Extract<News, { kind: 'point' }>): void {
    const { ctx, words: w, score } = this, mine = this.players[e.side], big = Math.min(1, e.count / 14);
    this.lately = e.why === 'miss' ? 1 - e.side : -1;
    this.longest = Math.max(this.longest, e.count); this.row = [0, 0];
    this.court.cheer(e.side, e.end !== 'point');
    hear(ctx, e.end !== 'point' ? 'match' : mine ? 'point' : 'lost', { volume: 0.7 });
    for (const t of this.tallies) { t.fresh(); const p = t.at(e.side); this.fire.burst(won(big), p.x, p.y, { layer: 41, scale: 0.55 }); }
    for (const h of this.halves) {
      const won_ = h.side === e.side, why = e.why === 'out' ? w.out : e.why === 'net' ? w.net : w.missed;
      if (e.end === 'game') this.shout(h, w.gameTo.replace('n', this.name(e.side)), 40, 1.5, won_ ? PAL.gold : PAL.paper);
      else if (e.end === 'point') {
        const chance = score.chance(0) !== 'none' ? score.chance(0) : score.chance(1);
        this.shout(h, why + (e.count >= 6 ? `  ${w.rally.replace('n', String(e.count))}` : ''), 40, 0.8, won_ ? PAL.gold : PAL.dim);
        if (chance !== 'none') ctx.time.after(0.95, () => { if (!this.over) this.shout(h, chance === 'match' ? w.matchPoint : w.gamePoint, 42, 0.9, PAL.top); });
      }
    }
  }
  private spark(what: Parameters<Fx['burst']>[0], x: number, y: number, z: number): void {
    for (const h of this.halves) { const p = this.court.on(x, y, z, h.side); if (p && Math.abs(p.y - h.y) < h.h / 2 - 8) this.fire.burst(what, p.x, p.y, { layer: 20, scale: h.h < H ? 0.7 : 1 }); }
  }

  // ───── words ─────

  /** Big words over one half of the screen. */
  private shout(h: Half, text: string, size: number, seconds: number, color = PAL.paper): void {
    const i = this.halves.indexOf(h), k = h.turned ? -1 : 1, y = h.y + (h.h < H ? 96 : 236) * k;
    this.big[i]?.kill();
    const a = this.ctx.world.spawn({ x: 0, y, text: { text, size, font: 'title', color, gradient: color === PAL.gold ? ['#fffdf2', '#ffc93c'] : [color, color], outline: { color: PAL.ink, width: 6 }, shadow: { color: '#120c18b0', dy: -3, blur: 5 } }, layer: 47 });
    const fit = Math.min(1, 490 / a.width);
    a.angle = h.turned ? 180 : 0;
    a.scaleX = a.scaleY = fit * 0.5; a.alpha = 0;
    void a.tween({ scaleX: fit, scaleY: fit, alpha: 1 }, 0.2, 'out');
    this.ctx.time.after(seconds, () => { if (a.alive) void a.tween({ alpha: 0, y: y + 20 * k }, 0.25).then(() => a.kill()); });
    this.big[i] = a;
  }
  /** A small word beside the own player: how the timing was. */
  private pop(side: number, text: string, color: string): void {
    const h = this.halves.find((q) => q.side === side)!, m = this.rally.men[side], p = this.court.on(m.x, 1.75, m.z, side), k = h.turned ? -1 : 1;
    if (!p) return;
    const a = this.ctx.world.spawn({ x: p.x, y: p.y, text: { text, size: 27, font: 'title', color, outline: { color: PAL.ink, width: 4 } }, layer: 46 });
    a.angle = h.turned ? 180 : 0;
    void a.tween({ y: p.y + 34 * k }, 0.5, 'out').then(() => { if (a.alive) return a.tween({ alpha: 0 }, 0.2).then(() => a.kill()); return undefined; });
  }
  private quiet(): void { this.low.forEach((l) => l?.panel.close()); this.low = [null, null]; }
  /** A line at the lower edge of one half. */
  private say(h: Half, text: string, seconds: number): void {
    const i = this.halves.indexOf(h), k = h.turned ? -1 : 1, y = h.y - (h.h / 2 - (h.h < H ? (h.side && !h.turned ? 34 : 34) : 58)) * k;
    this.low[i]?.panel.close();
    const p = new Panel(this.ctx, 41, 0), a = p.text(0, y + k, text, 24, PAL.paper), fit = Math.min(1, 470 / a.width);
    p.board(0, y, Math.min(520, a.width * fit + 64), 54, 'plaque');
    a.scaleX = a.scaleY = fit; a.angle = h.turned ? 180 : 0;
    this.low[i] = { panel: p, left: seconds };
  }
  /** Whose serve it is; in the first points also how to play. */
  private guide(): void {
    const { rally, words: w, setup } = this;
    if (rally.phase !== 'ready' || rally.t < 0.35 || this.served === rally.n + 1) return;
    this.served = rally.n + 1;
    const all = this.score.points[0] + this.score.points[1] + this.score.sheet.length * 20;
    for (const h of this.halves) {
      const { device } = this.ctx.input, how = device === 'pad' ? [w.padHint] : device === 'touch' ? w.hints : [w.hints[0], w.keyHint, ...w.hints.slice(1)];
      const hints = setup.mode === 'local' ? (setup.seats === 'face' ? [w.faceHint, ...w.hints] : [w.twoHint, ...w.hints]) : how;
      if (this.serving === h.side) this.say(h, w.serveYou.split('|')[device === 'touch' ? 0 : device === 'keys' ? 1 : 2], 30);
      else if (all < 9) this.say(h, hints[this.hinted++ % hints.length], 3.4);
      else this.say(h, w.serveFoe.replace('n', this.name(this.serving)), 1.4);
    }
  }

  // ───── every frame ─────

  update(dt: number): void {
    const { input } = this.ctx, p = input.pointer, { court, rally } = this;
    this.corner.update(dt);
    if (this.menu) { this.menu.update(dt); if (p.pressed) this.menu.press(p.x, p.y); else this.menu.keys(); if (!this.room || this.over) { court.update(dt); return; } }
    else if (!this.over && (input.pressed('pause') || (p.pressed && this.corner.press(p.x, p.y)))) { this.pause(); return; }
    const step = Math.min(dt, 0.1);
    this.time += step;
    this.low.forEach((l, i) => { if (l && (l.left -= dt) < 0) { l.panel.close(); this.low[i] = null; } });
    if (this.inbox) { if (this.time < 0.8) { court.update(step); return; } this.opened(); }
    if (!this.menu) for (const q of this.players) q?.update(this.time);
    for (const h of this.hands) h?.update();
    if (this.room) this.watch(dt);
    rally.update(step);
    for (const e of rally.news.splice(0)) this.tell(e);
    this.guide();
    const flying = rally.phase === 'fly', dead = rally.phase === 'dead' || rally.phase === 'over';
    court.show(dead ? rally.after() : rally.ball(), rally.path && !dead ? rally.path : null, rally.t);
    for (const s of [0, 1]) court.stand(s, rally.men[s], !dead || rally.t < 0.2);
    // The ring helps the people here, not the house.
    const turn = rally.turn;
    if (flying && turn >= 0 && this.players[turn] && rally.path!.land && rally.t > rally.path!.land.t - 0.12) court.cue(spot(rally.path!, rally.path!.best), rally.due); else court.cue(null);
    // Whoever has to answer takes the arm back in time.
    const next = rally.turn, high = flying && rally.path!.land ? spot(rally.path!, rally.path!.best).y - TABLE : 0;
    if (flying && next >= 0 && rally.due < 0.3 && rally.due > -0.2) court.wind(next, high > 0.5 ? 'smash' : rally.men[next].fore ? 'fore' : 'back');
    this.steps(step);
    court.update(step);
    if (rally.phase === 'over' && !this.over) void this.end();
  }
  private steps(dt: number): void {
    this.stepped -= dt;
    const fast = Math.max(...this.rally.men.map((m) => Math.abs(m.vx)));
    if (fast > 1.1 && this.stepped < 0) { this.stepped = 0.2; hear(this.ctx, 'step', { volume: 0.22 }); }
  }

  // ───── together over the network ─────

  private online(room: Room): void {
    const players = room.round!.players, w = this.words, h = this.halves[0], far = 1 - this.me;
    this.inbox = [];
    this.rally.far = far;
    this.rally.send = (s) => room.send('shot', s);
    // After a reload everything comes once more, the own strokes too.
    room.on('shot', (d, from) => { const side = players.findIndex((q) => q.id === from.id), shot = d as Shot; if (this.inbox) this.inbox.push({ shot, side }); else if (side === far) { this.quietFor = 0; this.rally.heard(shot); } });
    const gone = (id: string): void => {
      if (players[far]?.id !== id || this.rally.far < 0) return;
      this.rally.far = -1;
      this.hands[far] = new Hand(this.rally, far, this.setup.who[far], 1, () => this.ctx.random.next());
      if (!this.over) this.say(h, w.left.replace('n', this.name(far)), 4);
    };
    if (!room.peers.some((q) => q.id === players[far].id)) gone(players[far].id);
    room.onGone((peer) => gone(peer.id));
    room.onLine((s) => {
      if (this.over) return;
      if (s === 'down') this.say(h, w.broken, 30); else if (s === 'back') this.say(h, w.again2, 1.5);
      else { this.say(h, w.lost, 9); this.ctx.time.after(2.5, () => this.ctx.goto('title', 'home')); }
    });
  }
  /** All messages of the round so far are here: go on from where the match stands. */
  private opened(): void {
    const all = this.inbox!;
    this.inbox = null;
    if (!all.length) return;
    all.sort((a, b) => a.shot.n - b.shot.n);
    this.rally.replay(all);
    for (const t of this.tallies) t.fresh();
  }
  private watch(dt: number): void {
    const { rally, room, words: w } = this, h = this.halves[0];
    // Until the first answer has told how slow the line really is.
    if (!rally.lag) rally.lag = clamp((room!.ping / 1000) * 2, 0.02, 0.9);
    // Nobody waits for ever: who does not serve for a long time, serves by himself.
    if (rally.phase === 'ready' && rally.turn === this.me && rally.t > 14) rally.strike(this.me, { aim: 0, deep: 0.6, pace: 0.3, top: 0.2, side: 0 });
    const waits = rally.far >= 0 && ((rally.phase === 'fly' && rally.turn === rally.far && rally.due < 0) || (rally.phase === 'ready' && rally.turn === rally.far && rally.t > 6));
    this.quietFor = waits ? this.quietFor + dt : 0;
    if (this.quietFor > 2.5) { this.quietFor = -6; this.say(h, w.far, 5); }
  }

  // ───── panels ─────

  private tap(): void { hear(this.ctx, 'tap', { volume: 0.7 }); }
  pause(): void {
    if (this.menu || this.over) return;
    const w = this.words, m = (this.menu = new Panel(this.ctx));
    this.tap();
    m.plate(0, 0, W * 3, H * 2, '#120c18a8', 0);
    m.board(0, 40, 470, 440);
    this.ctx.platform.mayLeave(true);
    m.title(0, 186, w.pause, 48);
    m.button(0, 92, 350, 80, 'main', () => { this.tap(); m.close(); this.menu = null; this.ctx.platform.mayLeave(false); }, w.resume, 30);
    if (!this.room) m.button(0, 2, 350, 74, 'side', () => { this.tap(); this.ctx.goto('play', this.setup); }, w.again);
    m.button(0, this.room ? 0 : -84, 350, 74, 'side', () => { this.tap(); this.room?.leave(); this.ctx.goto('title', 'home'); }, w.home);
  }

  private async end(): Promise<void> {
    const { ctx, score, words: w, setup } = this, saved = loadSaved(ctx), side = score.winner, local = setup.mode === 'local', good = local || side === this.me, record = !local && this.longest > saved.rally;
    this.over = true;
    this.quiet(); this.menu?.close(); this.menu = null; ctx.platform.mayLeave(false);
    if (this.room?.round) { Lobby.over = this.room.round.seed; if (this.room.me.host) this.room.finish({ sheet: score.sheet }); }
    saved.played++; if (good && !local) saved.wins++;
    if (record) { saved.rally = this.longest; ctx.platform.rank.submit(this.longest); }
    ctx.save.set('bathhouse', saved);
    ctx.platform.event('level_complete', { level: setup.place + 1, score: score.games[this.me], mode: setup.mode });
    this.court.cue(null); this.court.show(null, null, 0);
    this.court.cheer(side, true);
    if (!local) this.court.bow(side);
    for (const t of this.tallies) t.show(false);
    for (const a of this.corner.all) a.visible = false; this.corner.open = false;
    await ctx.platform.ads.break();
    hear(ctx, good ? 'win' : 'end', { volume: 0.85 });
    if (good) this.fire.burst(FEAST, 0, 40, { layer: 46 });
    const m = (this.menu = new Panel(ctx, 50, 0.5)), rows = score.sheet.length, tall = 296 + rows * 62, top = H / 2 - 30;
    m.board(0, top - tall / 2, 508, tall);
    m.title(0, top - 78, w.wins.replace('n', this.name(side)), 46);
    const left = local ? 0 : this.me;
    for (const i of [0, 1]) { const s = i ? 1 - left : left, x = i ? 170 : -170; m.picture(x, top - 150, 'face' + setup.who[s], 84); m.text(x, top - 204, this.name(s), 21, s === side ? PAL.gold : PAL.paper); }
    m.title(0, top - 146, `${score.games[left]} : ${score.games[1 - left]}`, 44, { font: 'number' });
    score.sheet.forEach((g, k) => { const y = top - 200 - k * 62; m.board(0, y, 210, 54, 'sheet', 1); m.text(0, y, `${g[left]} : ${g[1 - left]}`, 30, PAL.print, 'center', undefined, { ...PRINT, font: 'number' }); });
    const line = m.text(0, top - tall + 66, `${w.rallyBest} ${w.rally.replace('n', String(this.longest))}${record ? '  ' + w.newBest : ''}     ${w.perfects} ${local ? this.perfects.join(' : ') : this.perfects[this.me]}`, 21, record ? PAL.gold : PAL.dim); line.scaleX = line.scaleY = Math.min(1, 410 / line.width);
    const y = -H / 2 + 64;
    m.button(-126, y, 240, 80, 'main', () => { this.tap(); if (this.room) ctx.goto('online'); else ctx.goto('play', setup); }, w.again, 28);
    m.button(126, y, 240, 80, 'side', () => { this.tap(); this.room?.leave(); ctx.goto('title', 'home'); }, w.home, 28);
  }
}
