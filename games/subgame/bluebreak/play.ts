// Bluebreak, the flight: hands, picture and sound of one stage. What happens is decided in sim.ts.

import type { Actor, Ctx, SceneDef } from '../../../engine/api/core';
import type { Emitter } from '../../../engine/api/fx';
import * as FX from './effects';
import { clamp, easeBack, easeOut, Stage } from './kit';
import { CREAM, GOLD, H, imagesOf, L, RED, SIZES, SKY, W } from './look';
import { overPanel, pausePanel, wonPanel } from './panels';
import { FH, HEART, LEVEL, MOST_BOTTLES, Sim, STEP, type Foe, type Hand, type Item, type Plane } from './sim';
import { hear, MUSIC } from './sounds';
import type { Stage as Plan } from './stages';
import { Swarm } from './swarm';

export interface Flight { stage: number; two: boolean; planes?: Partial<Plane>[]; total?: number; from?: number }
const MUSIC_OF = ['sky1', 'sky1', 'sky2', 'sky2', 'sky3', 'sky3', 'sky4', 'sky4'];
/** The machines are drawn a little larger than their pictures are listed. */
const LARGE = 1.18;
const TURNING = new Set(['brolly', 'pinwheel', 'flake', 'shell']);
const FALL_SPEED = 46;
/** Darkness of the ground in each place, so that bullets stand out. */
const VEIL = [0.3, 0.3, 0.3, 0.36, 0.38, 0.22, 0.22, 0.3];

export function playScene(): SceneDef {
  let turn = 0;
  return {
    async enter(ctx, data) {
      const mine = ++turn, f = data as Flight | undefined;
      if (!f) { ctx.goto('title'); return; }
      const wait = ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: W + 40, height: H + 40, color: '#223a52' }, layer: L.ground - 5 });
      const [plan] = await Promise.all([ctx.content.get<Plan>('stages', f.stage - 1), ctx.load(imagesOf(f.stage))]);
      if (mine !== turn) return;
      wait.kill();
      new Play(ctx, f, plan);
      // The next place is fetched while this one is flown.
      if (f.stage < 8) ctx.time.after(12, () => { void ctx.load(imagesOf(f.stage + 1)); });
    },
    leave() { turn++; },
  };
}

class Play {
  s: Stage;
  sim: Sim;
  private owed = 0;
  private grounds: Actor[] = [];
  private veil: Actor; private dawn: Actor;
  private puffs: Actor[] = [];
  private weather: Emitter;
  private swarm: Swarm; private own: Swarm;
  private planes: { body: Actor; heart: Actor; rim: Actor; bubble: Actor }[] = [];
  private foes = new Map<number, Actor>(); private items = new Map<number, Actor>();
  private idle = new Map<string, Actor[]>();
  private turning: Actor | null = null;
  private wave: Actor;
  private score: Actor; private scoreAt = 0; private scoreNow = -1;
  private huds: { lives: Actor[]; bottles: Actor[]; fill: Actor; button: Actor; x: number; y: number }[] = [];
  private bar: Actor; private barBack: Actor;
  /** One for each way of shooting the big machine still has after this one. */
  private pips: Actor[] = [];
  private fingers = new Map<number, { plane: number; x: number; y: number }>();
  private drag: { dx: number; dy: number; bomb: boolean }[] = [];
  private quiet: Record<string, number> = {};
  private stopped = false; private ended = false;
  private heard = '';

  constructor(private ctx: Ctx, private f: Flight, private plan: Plan) {
    const s = (this.s = new Stage(ctx)), i = f.stage - 1;
    s.menu = false;
    this.sim = new Sim(f.stage, plan, LEVEL, f.planes ?? (f.two ? [{}, {}] : [{}]), ctx.random.int(1, 1e9), f.from ?? 0);
    for (const k of [0, 1]) this.grounds.push(s.pic('ground' + f.stage, 0, k * 1440, L.ground));
    this.veil = s.box(0, 0, W + 40, H + 40, '#0d1b2e', L.veil); this.veil.alpha = VEIL[i];
    this.dawn = s.box(0, 0, W + 40, H + 40, '#8fd6ff', L.veil + 1); this.dawn.alpha = 0;
    for (let k = 0; k < 3; k++) { const p = s.pic('puff', ctx.random.range(-300, 300), -500 + k * 560, L.puff, 1.25); p.alpha = f.stage === 2 || f.stage === 8 ? 0.3 : 0.16; this.puffs.push(p); }
    this.weather = s.fx.emitter(FX.WEATHER[i].drops, { x: f.stage === 7 ? 200 : 0, y: 260, rate: FX.WEATHER[i].rate, layer: L.puff + 1 });
    this.swarm = new Swarm(ctx, this.sim.bullets, L.bullet); this.own = new Swarm(ctx, this.sim.shots, L.shot, 0.72);
    this.wave = ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'circle', radius: 100, color: '#a8e2ff' }, layer: L.shot - 1 }); this.wave.visible = false;
    this.sim.planes.forEach((p, k) => {
      const bubble = ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'circle', radius: 62, color: '#c4ecff' }, layer: L.plane - 1 }); bubble.alpha = 0.3;
      this.planes.push({ body: s.pic(k ? 'plane2' : 'plane1', p.x, p.y, L.plane, 1.04), rim: s.dot(0, 0, HEART + 5, k ? '#1d6b3a' : '#14456e', L.heart), heart: s.dot(0, 0, HEART + 1.5, '#ffffff', L.heart + 1), bubble: bubble });
      this.drag.push({ dx: 0, dy: 0, bomb: false });
      this.hud(k, f.two);
    });
    this.score = s.sign(0, 646, '0', 34, CREAM, L.hud);
    this.barBack = s.box(0, 604, 470, 20, '#14233acc', L.hud, 10); this.bar = s.box(0, 604, 460, 12, '#ff9d4a', L.hud + 1, 6);
    this.barBack.visible = this.bar.visible = false;
    for (let k = 0; k < 5; k++) { const a = s.dot(-222 + k * 24, 578, 7, '#ff9d4a', L.hud + 1); a.visible = false; this.pips.push(a); }
    const pause = s.pic('b-pause', 318, 640, L.hud, 0.9);
    s.ctx.world.spawn({ x: 318, y: 640, tags: ['button', 'pause'] });
    pause.onTap(() => this.pause());
    this.card();
    this.music(MUSIC_OF[i], 0.42);
    s.each((dt) => this.frame(dt));
  }

  private music(name: string, volume: number): void { if (this.heard !== name && MUSIC[name]) { this.heard = name; this.ctx.audio.music(name, { volume: volume, fade: 0.8 }); } }

  /** Lives, bottles and the meter of one plane. */
  private hud(k: number, two: boolean): void {
    const s = this.s, right = k === 1, side = right ? 1 : -1, lives: Actor[] = [], bottles: Actor[] = [];
    for (let i = 0; i < 6; i++) { const a = s.pic(right ? 'plane2' : 'plane1', side * 330 - side * i * 34, two && right ? 588 : 644, L.hud, 0.4); lives.push(a); }
    const x = two ? side * 288 : 288, y = -596;
    const button = s.pic('b-bomb', x, y, L.hud, 1);
    button.alpha = 0.88;
    s.ctx.world.spawn({ x: x, y: y, tags: ['button', 'bottle' + k] });
    for (let i = 0; i < MOST_BOTTLES; i++) { const a = s.pic('it-bomb', x - (i - 2) * 24 * (right || !two ? 1 : -1), y + 84, L.hud, 0.42); bottles.push(a); }
    s.box(x, y - 74, 124, 12, '#14233acc', L.hud, 6);
    const fill = s.box(x, y - 74, 118, 7, GOLD, L.hud + 1, 3);
    this.huds.push({ lives: lives, bottles: bottles, fill: fill, button: button, x: x, y: y });
  }

  /** The name of the place, while one flies in. */
  private card(): void {
    const s = this.s, n = this.f.stage, k = this.f.from ? 0.7 : 1;
    const parts = [s.sign(0, 236, s.say('ready', n), 34, GOLD, L.word), s.sign(0, 176, s.say('name' + n), s.lang === 'en' ? 50 : 60, CREAM, L.word), s.text(0, 92, s.pick(this.plan.news), 28, CREAM, L.word)];
    const back = s.box(0, 156, W + 40, 260, '#0f1f35', L.word - 1);
    void s.run(0.5, (t) => { back.alpha = 0.55 * t; for (const a of parts) a.alpha = t; }).then(() => s.run(0.6, (t) => { back.alpha = 0.55 * (1 - t); for (const a of parts) a.alpha = 1 - t; }, 2.6 * k)).then(() => { back.kill(); for (const a of parts) a.kill(); });
  }
  private shout(text: string, size: number, color: string, y: number, hold: number): void {
    const s = this.s, a = s.sign(0, y, text, size, color, L.word);
    void s.run(0.35, (k) => { a.scaleX = a.scaleY = Math.max(0.01, easeBack(k)); }).then(() => s.run(0.5, (k) => { a.alpha = 1 - k; }, hold)).then(() => a.kill());
  }

  private pause(): void {
    if (this.stopped || this.ended) return;
    this.stopped = true; this.s.ctx.platform.mayLeave(true);
    pausePanel(this.s, () => { this.stopped = false; this.s.ctx.platform.mayLeave(false); }, this.f);
  }

  // ───────── Hands ─────────
  private touch(): void {
    const { input } = this.ctx, planes = this.sim.planes, scale = 1.12;
    for (const p of input.pointers) {
      if (p.pressed) {
        const on = this.huds.findIndex((h) => Math.hypot(p.x - h.x, p.y - h.y) < 82);
        if (on >= 0) { this.drag[on].bomb = true; continue; }
        if (p.x > 262 && p.y > 590) continue;
        const free = planes.filter((q) => ![...this.fingers.values()].some((f) => f.plane === q.id));
        // Alone, a tap with a second finger opens a bottle too.
        if (!free.length) { if (planes.length === 1) this.drag[0].bomb = true; continue; }
        const best = free.reduce((a, b) => (Math.hypot(a.x - p.x, a.y - p.y) <= Math.hypot(b.x - p.x, b.y - p.y) ? a : b));
        this.fingers.set(p.id, { plane: best.id, x: p.x, y: p.y });
      }
      const f = this.fingers.get(p.id);
      if (!f) continue;
      const d = this.drag[f.plane];
      d.dx = clamp(d.dx + (p.x - f.x) * scale, -220, 220); d.dy = clamp(d.dy + (p.y - f.y) * scale, -220, 220);
      f.x = p.x; f.y = p.y;
      if (!p.down) this.fingers.delete(p.id);
    }
    if (!input.pointers.length) this.fingers.clear();
  }
  private hands(): Hand[] {
    const { input } = this.ctx, a = input.stick('walk'), b = input.stick('walk2'), one = this.sim.planes.length === 1;
    return this.sim.planes.map((_p, i) => {
      const st = one ? { x: a.x + b.x, y: a.y + b.y } : i ? b : a, d = this.drag[i];
      const far = Math.hypot(d.dx, d.dy), k = far > 40 ? 40 / far : 1, dx = d.dx * k, dy = d.dy * k;
      d.dx -= dx; d.dy -= dy;
      const bomb = d.bomb; d.bomb = false;
      return { x: st.x, y: st.y, dx: dx, dy: dy, slow: input.down(i ? 'slow2' : 'slow') || (one && input.down('slow2')), bomb: bomb };
    });
  }

  // ───────── One frame ─────────
  private frame(dt: number): void {
    const { input } = this.ctx, { sim } = this;
    if (this.stopped) { this.fingers.clear(); return; }
    if (input.pressed('menu')) { this.pause(); return; }
    this.touch();
    if (!this.ended) { if (input.pressed('bomb')) this.drag[0].bomb = true; if (input.pressed('bomb2')) this.drag[this.f.two ? 1 : 0].bomb = true; }
    for (this.owed += dt; this.owed >= STEP - 1e-6; this.owed -= STEP) sim.step(this.hands());
    this.owed = Math.max(0, this.owed);
    this.happen();
    this.swarm.show(this.owed); this.own.show(this.owed);
    this.sky(dt); this.showFoes(dt); this.showItems(dt); this.showPlanes(dt); this.showHud(dt);
    if (!this.ended && sim.state === 'clear' && sim.since > 3.4) { this.ended = true; void wonPanel(this.s, this.f, sim); }
    if (!this.ended && sim.state === 'lost' && sim.since > 1.6) { this.ended = true; void overPanel(this.s, this.f, sim, this.plan.mark); }
  }

  private sky(dt: number): void {
    const { sim } = this, slow = sim.state === 'boss' || sim.state === 'warn' ? 0.55 : 1;
    for (const g of this.grounds) { g.y -= FALL_SPEED * slow * dt; if (g.y < -1440) g.y += 2880; }
    for (const p of this.puffs) { p.y -= 105 * slow * dt; if (p.y < -FH - 200) { p.y = FH + 200 + this.ctx.random.range(0, 260); p.x = this.ctx.random.range(-330, 330); } }
    if (sim.state === 'clear') {
      // The clouds open.
      this.weather.on = false;
      const k = easeOut(Math.min(1, sim.since / 2.4));
      this.veil.alpha = VEIL[this.f.stage - 1] * (1 - k); this.dawn.alpha = 0.16 * k;
      for (const p of this.puffs) p.x += Math.sign(p.x || 1) * 160 * dt;
    }
    const w = sim.wave;
    this.wave.visible = !!w;
    if (w) { this.wave.x = w.x; this.wave.y = w.y; this.wave.scaleX = this.wave.scaleY = w.r / 100; this.wave.alpha = 0.3 * Math.max(0, 1 - w.r / 1500); }
  }

  /** An actor for a picture, one that was used before if there is any. */
  private take(name: string, layer: number, scale: number): Actor {
    const a = this.idle.get(name)?.pop() ?? this.s.pic(name, 0, 0, layer, scale);
    a.visible = true; a.angle = 0; a.alpha = 1; a.scaleX = a.scaleY = 1;
    return a;
  }
  private give(name: string, a: Actor): void { a.visible = false; const l = this.idle.get(name); if (l) l.push(a); else this.idle.set(name, [a]); }

  private kinds = new Map<number, string>();
  private showFoes(dt: number): void {
    const seen = new Set<number>();
    for (const f of this.sim.foes) {
      seen.add(f.id);
      let a = this.foes.get(f.id);
      if (!a) {
        a = this.take(f.kind, L.foe, f === this.sim.boss ? 1 : LARGE); this.foes.set(f.id, a); this.kinds.set(f.id, f.kind);
        if (f === this.sim.boss && SIZES[f.kind + '-turn']) this.turning = this.s.pic(f.kind + '-turn', f.x, f.y, this.f.stage === 3 ? L.foe + 1 : L.foe - 1);
      }
      this.lean(f, a, dt);
    }
    for (const [id, a] of this.foes) if (!seen.has(id)) { this.give(this.kinds.get(id)!, a); this.foes.delete(id); this.kinds.delete(id); }
  }
  private lean(f: Foe, a: Actor, dt: number): void {
    const boss = f === this.sim.boss, falling = boss && (this.sim.state === 'fall' || this.sim.state === 'clear');
    const vx = (f.x - a.x) / Math.max(dt, 0.001);
    a.x = f.x; a.y = f.y;
    if (boss) {
      a.angle = falling ? Math.min(14, this.sim.since * 7) : Math.sin(f.age * 1.1) * 1.6;
      if (this.turning) { const t = this.turning; t.x = f.x; t.y = f.y; if (this.f.stage === 3) t.angle = (f.spin * 180) / Math.PI + (this.sim.phase === 1 ? f.age * 40 : 0); else if (!falling) t.angle += (this.f.stage === 7 ? 46 : -14) * dt; if (falling) { t.y -= this.sim.since * 30; t.angle += 20 * dt; t.alpha = Math.max(0, 1 - this.sim.since / 2.2); } }
      if (falling) a.alpha = clamp(2.2 - this.sim.since, 0, 1);
    } else if (TURNING.has(f.kind)) a.angle += (f.kind === 'pinwheel' ? 170 : 70) * f.side * dt;
    else if (Math.abs(vx) < 900) a.angle += (clamp(vx * 0.05, -14, 14) - a.angle) * Math.min(1, dt * 6);
    // A machine that is hit gives way a little; it does not flash.
    const k = f.sore < 0.09 ? (boss ? 0.992 : 0.95) : 1;
    a.scaleX = a.scaleY = k;
  }

  private showItems(dt: number): void {
    const seen = new Set<number>();
    for (const it of this.sim.items) {
      seen.add(it.id);
      let a = this.items.get(it.id);
      if (!a) { a = this.take(it.what, L.item, it.what === 'sun' ? 1 : 1.15); this.items.set(it.id, a); this.kinds.set(it.id, it.what); }
      a.x = it.x; a.y = it.y;
      if (it.what === 'sun') a.angle += 60 * dt; else a.scaleX = a.scaleY = 1 + 0.05 * Math.sin(it.age * 3);
    }
    for (const [id, a] of this.items) if (!seen.has(id)) { this.give(this.kinds.get(id)!, a); this.items.delete(id); this.kinds.delete(id); }
  }

  private showPlanes(_dt: number): void {
    this.sim.planes.forEach((p, i) => {
      const v = this.planes[i];
      // After the stage the plane flies on into the blue.
      const up = this.sim.state === 'clear' && this.sim.since > 2 ? (this.sim.since - 2) ** 2 * 420 : 0;
      v.body.visible = v.heart.visible = v.rim.visible = p.up;
      v.bubble.visible = p.up && p.safe > 0.15 && this.sim.state !== 'clear';
      v.body.x = v.heart.x = v.rim.x = v.bubble.x = p.x; v.body.y = p.y + up; v.heart.y = v.rim.y = v.bubble.y = p.y + up;
      v.body.scaleX = 1 - Math.abs(p.lean) * 0.2; v.body.angle = -p.lean * 7;
      v.bubble.alpha = 0.3 * Math.min(1, p.safe);
    });
  }

  private showHud(dt: number): void {
    const { sim } = this;
    sim.planes.forEach((p, i) => {
      const h = this.huds[i];
      h.lives.forEach((a, k) => { a.visible = k < p.lives; });
      h.bottles.forEach((a, k) => { a.visible = k < p.bottles; });
      h.button.alpha = p.bottles ? 0.88 : 0.35;
      h.fill.scaleX = clamp(p.meter / 100, 0.001, 1); h.fill.x = h.x - 59 * (1 - h.fill.scaleX);
    });
    this.scoreAt -= dt;
    const total = (this.f.total ?? 0) + sim.score;
    if (this.scoreAt <= 0 && total !== this.scoreNow) { this.scoreAt = 0.25; this.scoreNow = total; this.score.setText(String(total)); }
    const b = sim.boss, on = !!b && sim.state === 'boss';
    this.bar.visible = this.barBack.visible = on;
    this.pips.forEach((a, k) => { a.visible = on && k < this.plan.boss.phases.length - 1 - sim.phase; });
    if (on) { const k = clamp(b!.hp / b!.full, 0.001, 1); this.bar.scaleX = k; this.bar.x = -230 * (1 - k); }
  }

  // ───────── What happened ─────────
  /** Often heard things keep a distance from each other. */
  private often(name: string, gap: number, volume: number): void { const now = this.ctx.time.now; if (now >= (this.quiet[name] ?? 0)) { this.quiet[name] = now + gap; hear(this.ctx, name, { volume: volume }); } }
  private happen(): void {
    const { s, sim, ctx } = this, on = (e: Parameters<typeof s.fx.burst>[0], x: number, y: number, layer = L.spark): void => s.fx.burst(e, x, y, { layer: layer });
    let hits = 0, melts = 0;
    for (const e of sim.events) {
      if (e.k === 'shot') this.often('shot', 0.13, 0.16);
      else if (e.k === 'hit') { if (hits++ < 2) on(FX.hit, e.x, e.y); this.often('hit', 0.1, 0.16); }
      else if (e.k === 'pop') { on(FX.pop, e.x, e.y, L.item - 1); this.often('pop', 0.06, 0.5); }
      else if (e.k === 'crash') { on(FX.crash, e.x, e.y, L.item - 1); hear(ctx, 'crash', { volume: 0.6 }); }
      else if (e.k === 'melt') { if (melts++ < 60) on(FX.melt, e.x, e.y); }
      else if (e.k === 'spray') this.often('spray', 0.28, 0.2);
      else if (e.k === 'graze') { on(FX.graze, e.x, e.y); this.often('graze', 0.08, 0.3); }
      else if (e.k === 'sun') { on(FX.sun, e.x, e.y); this.often('sun', 0.06, 0.34); }
      else if (e.k === 'power') { on(FX.power, e.x, e.y); hear(ctx, 'power', { volume: 0.6 }); }
      else if (e.k === 'gift') { on(FX.power, e.x, e.y); hear(ctx, 'gift', { volume: 0.6 }); }
      else if (e.k === 'bomb') hear(ctx, 'bomb', { volume: 0.7 });
      else if (e.k === 'ouch') { on(FX.lost, e.x, e.y); hear(ctx, 'ouch', { volume: 0.7 }); }
      else if (e.k === 'warn') { hear(ctx, 'warn', { volume: 0.65 }); this.shout(s.say('comes'), 36, RED, 150, 1.3); this.shout(s.say('boss' + this.f.stage), s.lang === 'en' ? 54 : 64, CREAM, 84, 1.5); this.music(this.f.stage === 8 ? 'last' : 'boss', 0.45); }
      else if (e.k === 'shift') { on(FX.crash, e.x, e.y); hear(ctx, 'shift', { volume: 0.65 }); }
      else if (e.k === 'fall') { this.bursts(e.x, e.y); hear(ctx, 'fall', { volume: 0.7 }); this.heard = ''; ctx.audio.music(null, { fade: 1.2 }); }
      else if (e.k === 'clear') { hear(ctx, 'clear', { volume: 0.7 }); this.shout(s.say('sky'), 92, SKY, 160, 1.6); }
      else if (e.k === 'over') { hear(ctx, 'over', { volume: 0.7 }); ctx.audio.music(null, { fade: 1 }); }
    }
    sim.events.length = 0;
  }
  private bursts(x: number, y: number): void { for (let i = 0; i < 6; i++) this.ctx.time.after(i * 0.36, () => this.s.fx.burst(i % 2 ? FX.pop : FX.crash, x + this.ctx.random.range(-130, 130), y - i * 9 + this.ctx.random.range(-90, 90), { layer: L.item - 1 })); }
}
