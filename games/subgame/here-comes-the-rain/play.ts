// One level on the screen: shows what rules.ts does and turns fingers, mouse and keys into moves.
import type { Actor, Ctx } from '../../../engine/api/core';
import { LEVELS } from './levels';
import { Figure, GateView, H, LAYER, PAL, Rain, Sparks, UP, W, obstacle, plumbing, roof, themeOf, toolFigure, waterColor, waterFigure } from './look';
import { Panel, type Button } from './panel';
import { CELL, COLS, DRY, Game, ROWS, TOOLS, cellOf, cellX, cellY, starsFor, type Tool, type ToolKind, type Water } from './rules';
import { TEXT, langOf, type Words } from './text';

const BAR = -H / 2 + 38;
const STEP = 1 / 60; // longest step of the rules, seconds

export interface Stars { stars: number[]; dry: number[] }
export const loadStars = (ctx: Ctx): Stars => ctx.save.get<Stars>('roofs', { stars: [], dry: [] });

interface ToolView { fig: Figure; pips: Actor[]; bump: number; spin: number; turn: number }
interface WaterView { fig: Figure; wobble: number }
interface Card { kind: ToolKind; button: Button; price: Actor; rich: boolean | null; fig: Figure }

export class Play {
  readonly game: Game;
  private w: Words;
  private hud: Panel;
  private tip: Panel | null = null;
  private popup: Panel | null = null;
  private menu: Panel | null = null;
  private cards: Card[] = [];
  private picked: ToolKind | null = null;
  private chosen: Tool | null = null;
  private tools = new Map<Tool, ToolView>();
  private water = new Map<Water, WaterView>();
  private gates: GateView[];
  private wheels: Map<string, Figure>;
  private wheelTurn = new Map<string, { angle: number; speed: number }>();
  private clouds: Figure[];
  private house: Figure;
  private rain: Rain;
  private sparks: Sparks;
  private ring: Actor | null = null;
  private ghost: Figure | null = null;
  private mark: Actor;
  private spots: Actor[] = [];
  private holding = false;
  private wasDown = false;
  private time = 0;
  private speed = 1;
  private shake = 0;
  private quiet: Record<string, number> = {};
  private told = new Set<ToolKind>();
  private revived = false;
  private ending = 0;
  private coin!: Actor; private dryText!: Actor; private dryBar!: Actor; private showerText!: Actor; private callText!: Actor; private call!: Button; private callParts: (Actor | Figure)[] = []; private speedText!: Actor;
  private shown = { money: -1, dry: -1, shower: -1, call: '' };

  constructor(private ctx: Ctx, private n: number) {
    this.w = TEXT[langOf(ctx)];
    const g = (this.game = new Game(LEVELS[n]));
    roof(ctx, themeOf(n));
    (LEVELS[n].blocked ?? []).forEach((b, i) => obstacle(ctx, ...cellOf(b), n === 1 && i === 0 ? 'cat' : n === 3 ? 'chimney' : undefined));
    const p = plumbing(ctx, g);
    this.wheels = p.wheels; this.clouds = p.clouds; this.house = p.house;
    for (const k of p.wheels.keys()) this.wheelTurn.set(k, { angle: 0, speed: 0 });
    this.gates = g.gates.map((q) => new GateView(ctx, g, q));
    this.rain = new Rain(ctx);
    this.sparks = new Sparks(ctx);
    this.mark = ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: CELL - 4, height: CELL - 4, color: '#ffffff', radius: 9 }, layer: LAYER.floor });
    this.mark.visible = false;
    this.hud = new Panel(ctx, LAYER.hud, 0);
    this.buildHud();
    ctx.audio.music('roof', { volume: 0.45 });
    ctx.platform.event('level_start', { level: n + 1 });
    const tips = this.w.tips[n + 1] ?? [];
    this.say([`${n + 1}. ${this.w.roofs[n]}`, ...tips].join('\n'), 6 + tips.length * 2);
  }

  // ───── the lines above and below the roof ─────

  private buildHud(): void {
    const { hud, w } = this, top = H / 2 - 21;
    hud.plate(0, top, W, 42, PAL.bar, 0); hud.plate(0, BAR, W, 76, PAL.bar, 0);
    // How dry the town is.
    hud.plate(-452, top - 3, 18, 15, '#f6dcae', 2, 3); hud.plate(-452, top + 6, 15, 15, PAL.main, 2, 2).angle = 45;
    hud.plate(-352, top, 156, 16, '#0f1626', 8, 1);
    this.dryBar = hud.plate(-352, top, 152, 12, PAL.ok, 6, 2);
    this.dryText = hud.text(-250, top, '20', 22);
    hud.dot(-190, top, 11, '#c98f1f'); hud.dot(-190, top, 8.5, PAL.gold, 4);
    this.coin = hud.text(-140, top, '0', 24, PAL.gold);
    this.showerText = hud.text(20, top, '', 21);
    // Tools.
    this.game.level.tools.forEach((kind, i) => {
      const x = -W / 2 + 66 + i * 122, button = hud.button(x, BAR, 114, 64, PAL.side, () => this.pick(kind));
      const fig = toolFigure(this.ctx, kind, x - 28, BAR, LAYER.hud + 4);
      hud.dot(x + 8, BAR, 6, PAL.gold, 4);
      this.cards.push({ kind, button, price: hud.text(x + 17, BAR, String(TOOLS[kind][0].cost), 21, PAL.paper, 'left'), rich: null, fig });
    });
    this.call = hud.button(136, BAR, 232, 64, PAL.main, () => this.callRain());
    this.callText = hud.text(136, BAR + 15, '', 20);
    hud.button(312, BAR, 96, 64, PAL.side, () => this.faster());
    this.speedText = hud.text(312, BAR, '×1', 26);
    hud.button(420, BAR, 96, 64, PAL.side, () => this.pause());
    for (const d of [-8, 8]) hud.plate(420 + d, BAR, 7, 26, PAL.paper, 3, 4);
  }

  private refresh(): void {
    const g = this.game, s = this.shown;
    if (g.money !== s.money) {
      s.money = g.money; this.coin.setText(String(g.money));
      for (const c of this.cards) {
        const rich = g.money >= TOOLS[c.kind][0].cost;
        if (rich !== c.rich) { c.rich = rich; c.fig.fade(rich ? 1 : 0.4); c.price.alpha = rich ? 1 : 0.5; }
      }
      if (this.chosen) this.openTool(this.chosen);
    }
    const dry = Math.max(0, g.dry);
    if (dry !== s.dry) {
      s.dry = dry; this.dryText.setText(String(dry));
      const k = Math.max(0.02, dry / DRY), top = H / 2 - 21;
      this.dryBar.kill();
      this.dryBar = this.hud.plate(-428 + 76 * k, top, 152 * k, 12, k > 0.6 ? PAL.ok : k > 0.3 ? PAL.gold : PAL.no, 6, 2);
    }
    if (g.shower !== s.shower) {
      s.shower = g.shower;
      const all = g.level.rain.length;
      this.showerText.setText(g.shower >= all ? this.w.last : `${this.w.shower} ${g.shower} / ${all}`);
    }
    const ready = g.shower < g.level.rain.length && (g.shower === 0 || g.countdown !== null), key = `${g.shower} ${ready}`, wait = ready ? this.w.call + (g.countdown !== null ? `  ${Math.ceil(g.countdown)}` : '') : g.shower < g.level.rain.length ? this.w.coming : this.w.last;
    if (this.callText.state.text !== wait) { this.callText.state.text = wait; this.callText.setText(wait); }
    if (key !== s.call) {
      s.call = key;
      for (const p of this.callParts) p.kill();
      this.callParts = [];
      const list = g.forecast(), wide = Math.min(56, 210 / Math.max(1, list.length));
      list.forEach((f, i) => {
        const x = 136 + (i - (list.length - 1) / 2) * wide, fig = waterFigure(this.ctx, f.kind, x - 11, BAR - 14, LAYER.hud + 4);
        fig.set(x - 11, BAR - 14, f.kind === 'storm' ? 0.42 : f.kind === 'big' ? 0.6 : 0.8);
        this.callParts.push(fig, this.hud.text(x + 13, BAR - 14, String(f.n), 17));
      });
      this.call.on = ready;
      this.call.box.alpha = ready ? 1 : 0.35;
    }
  }

  private say(text: string, seconds: number): void {
    this.tip?.close();
    const t = (this.tip = new Panel(this.ctx, LAYER.hud + 8, 0)), rows = text.split('\n').length, a = t.text(0, 0, text, 22);
    const y = -H / 2 + 76 + 14 + rows * 15;
    a.y = y;
    t.plate(0, y, a.width + 44, a.height + 18, '#1b2540e6', 14);
    this.ctx.time.after(seconds, () => { if (this.tip === t) { t.close(); this.tip = null; } });
  }

  // ───── moves ─────

  private sound(name: string, volume = 1, gap = 0.07): void {
    if ((this.quiet[name] ?? -1) > this.time) return;
    this.quiet[name] = this.time + gap;
    this.ctx.audio.play(name, { volume });
  }

  private pick(kind: ToolKind | null): void {
    this.closeTool();
    const off = kind === this.picked || kind === null;
    this.picked = off ? null : kind;
    this.sound('tap', 0.6);
    for (const c of this.cards) {
      const box = c.button.box, on = c.kind === this.picked;
      box.kill();
      c.button.box = this.hud.plate(c.button.x, c.button.y, 114, 64, on ? '#c58a1e' : PAL.side, 16, 2);
    }
    for (const s of this.spots) s.kill();
    this.spots = [];
    this.dropGhost();
    if (!this.picked) return;
    for (let c = 0; c < COLS; c++) for (let r = 0; r < ROWS; r++) if (this.game.free(c, r)) { const s = this.ctx.world.spawn({ x: cellX(c), y: cellY(r) + UP, shape: { kind: 'circle', radius: 5, color: PAL.paper }, layer: LAYER.floor }); s.alpha = 0.55; this.spots.push(s); }
    if (this.told.has(this.picked)) return;
    this.told.add(this.picked);
    const [name, what] = this.w.tools[this.picked];
    this.say(`${name}: ${what}`, 4);
  }

  private cellAt(x: number, y: number): [number, number] | null {
    const c = Math.round(x / CELL + (COLS - 1) / 2), r = Math.round((ROWS - 1) / 2 - (y - UP) / CELL);
    return c >= 0 && r >= 0 && c < COLS && r < ROWS && y > BAR + 38 && y < H / 2 - 42 ? [c, r] : null;
  }

  private dropGhost(): void { this.ghost?.kill(); this.ghost = null; this.ring?.kill(); this.ring = null; this.mark.visible = false; }

  private aim(x: number, y: number): void {
    const cell = this.cellAt(x, y), kind = this.picked;
    if (!cell || !kind) { this.dropGhost(); return; }
    const gx = cellX(cell[0]), gy = cellY(cell[1]) + UP, ok = this.game.free(...cell) && this.game.money >= TOOLS[kind][0].cost;
    if (!this.ghost) { this.ghost = toolFigure(this.ctx, kind, gx, gy, LAYER.over + 3); this.ring = this.circle(gx, gy, TOOLS[kind][0].range); }
    this.ghost.set(gx, gy, 1); this.ghost.fade(ok ? 0.85 : 0.3);
    this.ring!.x = gx; this.ring!.y = gy; this.ring!.alpha = ok ? 0.22 : 0.08;
    this.mark.visible = true; this.mark.x = gx; this.mark.y = gy; this.mark.alpha = ok ? 0.35 : 0.12;
  }
  private circle(x: number, y: number, radius: number): Actor { const a = this.ctx.world.spawn({ x, y, shape: { kind: 'circle', radius, color: '#ffffff' }, layer: LAYER.floor + 1 }); a.alpha = 0.22; return a; }

  private place(x: number, y: number): void {
    const cell = this.cellAt(x, y), kind = this.picked;
    if (!cell || !kind) return;
    const t = this.game.build(kind, ...cell);
    if (!t) { this.sound('no', 0.6, 0.2); return; }
    this.tools.set(t, { fig: toolFigure(this.ctx, kind, t.x, t.y + UP), pips: [], bump: 0.3, spin: 0, turn: 0 });
    this.sound('build');
    this.sparks.splash(t.x, t.y + UP, PAL.paper, 6, 70);
    // Stay with the same tool only while there is money for another one.
    this.pick(this.game.money >= TOOLS[kind][0].cost ? null : kind);
  }

  private openTool(t: Tool): void {
    this.closeTool();
    this.chosen = t;
    const g = this.game, cost = g.upgradeCost(t), p = (this.popup = new Panel(this.ctx, LAYER.over + 6, 0));
    this.ring = this.circle(t.x, t.y + UP, TOOLS[t.kind][t.level].range);
    if (cost !== null) p.keep(this.circle(t.x, t.y + UP, TOOLS[t.kind][t.level + 1].range)).alpha = 0.08;
    const x = Math.max(-W / 2 + 142, Math.min(W / 2 - 142, t.x)), y = t.y > 40 ? t.y + UP - 72 : t.y + UP + 72, can = cost !== null && g.money >= cost;
    p.plate(x, y, 272, 72, '#1b2540f0', 16);
    const up = p.button(x - 67, y, 126, 58, can ? '#3f8f5a' : '#46536e', () => { if (g.upgrade(t)) { this.sound('upgrade'); this.tools.get(t)!.bump = 0.35; this.pips(t); this.sparks.splash(t.x, t.y + UP, PAL.gold, 9); this.openTool(t); } else this.sound('no', 0.6, 0.2); });
    p.text(up.x, cost === null ? y : y + 13, cost === null ? this.w.full : this.w.upgrade, 19);
    if (cost !== null) { p.dot(up.x - 22, y - 12, 7, PAL.gold); p.text(up.x + 8, y - 12, String(cost), 20, can ? PAL.gold : PAL.no); }
    const sell = p.button(x + 67, y, 126, 58, '#8a4a45', () => { const pay = g.worth(t); g.sell(t); this.sound('sell'); this.sparks.word(t.x, t.y + UP, `+${pay}`, PAL.gold); const v = this.tools.get(t)!; v.fig.kill(); for (const a of v.pips) a.kill(); this.tools.delete(t); this.closeTool(); });
    p.text(sell.x, y + 13, this.w.sell, 19); p.dot(sell.x - 22, y - 12, 7, PAL.gold); p.text(sell.x + 8, y - 12, String(g.worth(t)), 20, PAL.gold);
  }
  private closeTool(): void { if (!this.chosen) return; this.popup?.close(); this.popup = null; this.chosen = null; this.ring?.kill(); this.ring = null; }
  private pips(t: Tool): void {
    const v = this.tools.get(t)!;
    for (const a of v.pips) a.kill();
    v.pips = Array.from({ length: t.level }, (_, i) => this.ctx.world.spawn({ x: t.x + (i - (t.level - 1) / 2) * 15, y: t.y + UP - 25, shape: { kind: 'rect', width: 11, height: 11, color: PAL.gold, radius: 2 }, layer: LAYER.tool + 1 }));
    for (const a of v.pips) a.angle = 45;
  }

  private callRain(): void {
    const g = this.game, before = g.shower, bonus = g.call();
    if (g.shower === before) return;
    if (bonus > 0) { this.sparks.word(136, BAR + 56, `+${bonus}`, PAL.gold); this.sound('coin'); }
    this.onEvents();
  }
  private faster(): void { this.speed = this.speed === 1 ? 2 : this.speed === 2 ? 3 : 1; this.speedText.setText('×' + this.speed); this.sound('tap', 0.6); }
  private turn(v: GateView): void { if (this.game.turn(v.gate)) { this.sound('gate'); this.sparks.splash(v.gate.x, v.gate.y + UP, PAL.gold, 5, 60); } }

  private touch(): void {
    const p = this.ctx.input.pointer, { x, y } = p, released = !p.down && (this.wasDown || p.pressed); // a very quick tap goes down and up within one frame
    this.wasDown = p.down;
    if (p.pressed) {
      if (this.popup?.press(x, y) || this.hud.press(x, y)) {
        // A tool can also be dragged straight from the bar onto the roof.
        this.holding = this.picked !== null && p.down && y < BAR + 38;
        return;
      }
      if (y < BAR + 38 || y > H / 2 - 42) return;
      const near = <T extends { x: number; y: number }>(list: T[], far: number): T | undefined => list.map((q) => ({ q, d: Math.hypot(q.x - x, q.y + UP - y) })).filter((e) => e.d < far).sort((a, b) => a.d - b.d)[0]?.q;
      const gate = near(this.game.gates, 42);
      if (gate) { this.turn(this.gates.find((v) => v.gate === gate)!); return; }
      const tool = near([...this.tools.keys()], 32);
      if (tool) { if (this.picked) this.pick(null); if (this.chosen === tool) this.closeTool(); else { this.closeTool(); this.openTool(tool); this.sound('tap', 0.6); } return; }
      this.closeTool();
      if (this.picked) this.holding = true;
    }
    if (this.picked && (p.down ? this.holding : !released)) this.aim(x, y);
    if (released && this.holding) { this.holding = false; if (this.picked && this.cellAt(x, y)) this.place(x, y); if (this.picked) this.dropGhost(); }
  }

  private keys(): void {
    const { input } = this.ctx;
    if (input.pressed('pause')) { this.pause(); return; }
    this.cards.forEach((c, i) => { if (input.pressed('tool' + (i + 1))) this.pick(c.kind); });
    if (input.pressed('call')) this.callRain();
    if (input.pressed('fast')) this.faster();
    if (input.pressed('gate')) this.gates.forEach((v) => this.turn(v));
    if (input.pressed('gate2') && this.gates[1]) this.turn(this.gates[1]);
  }

  // ───── every frame ─────

  update(dt: number): void {
    this.time += dt;
    if (this.menu) { this.menu.update(dt); const p = this.ctx.input.pointer; if (p.pressed) this.menu.press(p.x, p.y); else this.menu.keys(); this.wasDown = p.down; return; }
    this.hud.update(dt); this.popup?.update(dt);
    if (!this.game.over) { this.keys(); if (this.menu) return; this.touch(); }
    // As many steps as the frame needs, all alike and none left over: a rest carried to the next frame shows as a jerk.
    const time = Math.min(0.2, dt * this.speed), steps = Math.max(1, Math.ceil(time / STEP - 0.1));
    for (let k = 0; k < steps && !this.game.over; k++) { this.game.step(time / steps); this.onEvents(); }
    this.draw(dt);
    if (this.game.over && (this.ending += dt) > 1.1) this.finish();
  }

  private onEvents(): void {
    const { sparks } = this;
    for (const e of this.game.events) {
      if (e.what === 'hit') { sparks.streak(e.tool.x, e.tool.y + UP, e.water.x, e.water.y + UP, '#fff1e4'); this.bump(e.tool, 0.16); this.sound('hit', 0.35, 0.09); }
      else if (e.what === 'heat') { sparks.ring(e.tool.x, e.tool.y + UP, TOOLS.stove[e.tool.level].range, '#ff9a4a'); this.bump(e.tool, 0.2); this.sound('heat', 0.4, 0.16); for (const w of this.game.near(e.tool)) sparks.puff(w.x, w.y + UP); }
      else if (e.what === 'soak') this.bump(e.tool, 0.12);
      else if (e.what === 'blow') { sparks.gust(e.tool.x, e.tool.y + UP, e.tool.aim); const v = this.tools.get(e.tool); if (v) v.spin = 1100; this.sound('blow', 0.5, 0.15); }
      else if (e.what === 'dry') { sparks.splash(e.water.x, e.water.y + UP, waterColor[e.water.kind], e.water.kind === 'storm' ? 22 : 6); this.sound(e.water.kind === 'storm' ? 'thunder' : 'dry', 0.5, 0.06); }
      else if (e.what === 'wheel') { const k = [...this.wheels].find(([, f]) => f.x === e.x)?.[0]; if (k) this.wheelTurn.get(k)!.speed = Math.min(620, this.wheelTurn.get(k)!.speed + 260); sparks.word(e.x, e.y + UP + 26, `+${e.pay}`, PAL.gold); this.sound('coin', 0.5, 0.1); }
      else if (e.what === 'wet') { sparks.splash(this.house.x, this.house.y, waterColor[e.water.kind], 12, 130); sparks.word(this.house.x - 10, this.house.y + 40, `-${e.water.def.wet}`, PAL.no, 26); this.shake = 0.35; this.sound('wet', 0.8, 0.12); }
      else if (e.what === 'shower') { this.sound('shower', 0.8); }
      else if (e.what === 'win') { this.sound('win'); for (let i = 0; i < 5; i++) sparks.splash(this.house.x + (i - 2) * 26, this.house.y + 30, [PAL.gold, PAL.ok, PAL.main][i % 3], 10, 160); }
      else if (e.what === 'lose') this.sound('lose');
    }
    this.game.events = [];
  }
  private bump(t: Tool, by: number): void { const v = this.tools.get(t); if (v) v.bump = Math.max(v.bump, by); }

  private draw(dt: number): void {
    const g = this.game;
    for (const [t, v] of this.tools) {
      v.bump = Math.max(0, v.bump - dt); v.spin = Math.max(t.kind === 'fan' ? 90 : 0, v.spin - dt * 900);
      if (t.kind === 'fan') v.turn += v.spin * dt; else if (t.kind === 'umbrella') v.turn += v.bump * 600 * dt;
      v.fig.set(t.x, t.y + UP, 1 + Math.sin(Math.min(1, v.bump / 0.2) * Math.PI) * 0.12, v.turn, t.kind === 'sponge' ? 1 - v.bump * 0.8 : 1);
    }
    for (const w of g.water) {
      let v = this.water.get(w);
      if (!v) this.water.set(w, (v = { fig: waterFigure(this.ctx, w.kind, w.x, w.y + UP), wobble: this.ctx.random.next() * 6 }));
      const small = 0.62 + 0.38 * Math.max(0, w.left / w.full);
      v.wobble += dt * 7;
      v.fig.set(w.x, w.y + UP, small, w.kind === 'hail' ? Math.sin(v.wobble) * 8 : 0, 1 + Math.sin(v.wobble) * 0.05);
    }
    for (const [w, v] of this.water) if (w.gone || g.water.indexOf(w) < 0) { v.fig.kill(); this.water.delete(w); }
    for (const [k, f] of this.wheels) { const s = this.wheelTurn.get(k)!; s.speed = Math.max(0, s.speed - dt * 260); s.angle -= s.speed * dt; f.set(f.x, f.y, 1, s.angle); }
    for (const v of this.gates) v.update(dt, this.time);
    this.clouds.forEach((c, i) => c.set(c.x, c.y, 1 + 0.03 * Math.sin(this.time * 2 + i)));
    this.shake = Math.max(0, this.shake - dt);
    this.house.set(this.house.x, this.house.y, 1, Math.sin(this.time * 22) * this.shake * 8);
    this.rain.update(dt, g.water.length ? Math.min(1, 0.4 + g.water.length / 24) : 0.15);
    this.sparks.update(dt);
    this.refresh();
  }

  // ───── menus ─────

  private cover(): Panel {
    this.closeTool(); if (this.picked) this.pick(null);
    this.tip?.close(); this.tip = null;
    const m = (this.menu = new Panel(this.ctx, LAYER.menu));
    m.plate(0, 0, W, H, '#0d1424c8', 0);
    return m;
  }
  private pause(): void {
    const m = this.cover(), w = this.w;
    m.text(0, 150, w.pause, 46); m.text(0, 100, `${this.n + 1}. ${w.roofs[this.n]}`, 24, PAL.gold);
    m.button(0, 30, 320, 66, PAL.main, () => { m.close(); this.menu = null; }, w.resume);
    m.button(0, -52, 320, 66, PAL.side, () => this.ctx.goto('play', this.n), w.retry);
    m.button(0, -134, 320, 66, PAL.side, () => this.ctx.goto('map'), w.map);
  }

  private finish(): void {
    const { ctx, game: g, w } = this;
    if (g.over === 'lose' && !this.revived && ctx.platform.ads.rewardReady) {
      const m = this.cover();
      this.revived = true;
      m.text(0, 110, w.reviveTitle, 44);
      m.button(0, 10, 380, 70, PAL.main, async () => { const seen = await ctx.platform.ads.reward(); m.close(); this.menu = null; if (seen) { g.again(DRY / 2); this.ending = 0; } }, w.revive);
      m.button(0, -80, 380, 70, PAL.side, () => { m.close(); this.menu = null; }, w.giveUp);
      return;
    }
    void this.result();
  }

  private async result(): Promise<void> {
    const { ctx, game: g, w, n } = this, won = g.over === 'win', stars = won ? starsFor(g.dry) : 0, m = this.cover(), last = n === LEVELS.length - 1;
    if (won) {
      const s = loadStars(ctx);
      s.stars[n] = Math.max(s.stars[n] ?? 0, stars); s.dry[n] = Math.max(s.dry[n] ?? 0, g.dry);
      for (let i = 0; i < n; i++) { s.stars[i] ??= 0; s.dry[i] ??= 0; }
      ctx.save.set('roofs', s);
      ctx.platform.rank.submit(s.dry.reduce((a, b, i) => a + b * 10 * (i + 1), 0));
    }
    ctx.platform.event('level_end', { level: n + 1, won, dry: g.dry, stars });
    m.open = false;
    await ctx.platform.ads.break();
    m.open = true;
    m.plate(0, 20, 560, 400, PAL.bar, 26, 1);
    m.text(0, 165, won ? (last ? w.allDone : w.win) : w.lose, 38, won ? PAL.gold : '#8fc4ea');
    m.text(0, 118, `${n + 1}. ${w.roofs[n]}`, 22, PAL.dim);
    for (let i = 0; i < 3; i++) m.star((i - 1) * 92, 52, i === 1 ? 32 : 26, i < stars);
    if (won && !last) m.button(0, -40, 340, 68, PAL.main, () => ctx.goto('play', n + 1), w.next);
    else m.button(0, -40, 340, 68, PAL.main, () => ctx.goto(won ? 'map' : 'play', n), won ? w.map : w.retry);
    m.button(-90, -124, 160, 62, PAL.side, () => ctx.goto(won ? 'play' : 'map', n), won ? w.retry : w.map, 20);
    m.button(90, -124, 160, 62, PAL.side, () => ctx.platform.rank.show(), w.rank, 20);
  }
}
