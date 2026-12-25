// One level on the screen: shows what rules.ts does and turns fingers, mouse and keys into moves.
import type { Actor, Ctx } from '../../../engine/api/core';
import type { Fx } from '../../../engine/api/fx';
import type { Bar } from '../../../engine/api/skin';
import { CANNOT, COIN, FLOOD, GAIN, PAID, PLACE, POUR, SOLD, STAR, STEAM, SUNNY, TOUCH, WIN, burst, gust, heat, strike, suck } from './effects';
import { HelperView } from './helpers';
import { Figure, GateView, H, LAYER, PAL, Rain, SIZES, UP, W, Walker, plumbing, roof, themeOf, toolFigure, waterColor, waterFigure } from './look';
import { Panel, dress, type Button } from './panel';
import { CELL, COLS, DRY, Game, HELP, ROWS, TOOLS, cellX, cellY, learn, starsFor, type LevelDef, type Tables, type Tool, type ToolKind, type Water } from './rules';
import { TEXT, langOf, type Words } from './text';
import { hear } from './sounds';

const BAR = -H / 2 + 38;
const STEP = 1 / 60; // longest step of the rules, seconds

/** What roof `n` (from 0) is worth with a town that is still this dry. */
const worth = (n: number, dry: number): number => dry * 10 * (n + 1);
/** The stars of a roof, from the best result the platform holds. */
export const starsOf = (ctx: Ctx, n: number): number => starsFor(ctx.content.best('levels', n) / worth(n, 1));

let opening = false;
/** Fetches roof `n` (from 0) and begins it. */
export async function openRoof(ctx: Ctx, n: number): Promise<void> {
  if (opening) return;
  opening = true;
  try {
    learn(await ctx.content.get<Tables>('tables'));
    ctx.goto('play', { n, level: await ctx.content.get<LevelDef>('levels', n) });
  } finally { opening = false; }
}

interface ToolView {
  fig: Figure; pips: Actor[]; bump: number; spin: number; turn: number;
  /** Seconds since it was set down: it comes down from a little above. */
  age: number;
  /** An umbrella folds up when no water is near; 1 is open. */
  shut: Actor | null; open: number; near: boolean; look: number;
  /** Stove: how much its embers glow. */
  ember: Actor | null;
}
interface Card { kind: ToolKind; button: Button; price: Actor; rich: boolean | null; lit: boolean; fig: Figure }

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
  private water = new Map<Water, Walker>();
  private helpers: HelperView[];
  private gates: GateView[];
  private wheels: Map<string, Figure>;
  private wheelTurn = new Map<string, { angle: number; speed: number }>();
  private clouds: Figure[];
  private pouring: number[];
  private sun: Actor | null = null;
  private house: Figure;
  private rain: Rain;
  private fire: Fx;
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
  private told = new Set<string>();
  private revived = false;
  private ending = 0;
  private coin!: Actor; private dryText!: Actor; private dryBar!: Bar; private dryColor = ''; private showerText!: Actor; private callText!: Actor; private call!: Button; private callParts: (Actor | Figure)[] = []; private speedText!: Actor;
  private shown = { money: -1, dry: -1, shower: -1, call: '' };

  constructor(private ctx: Ctx, private n: number, level: LevelDef) {
    this.w = TEXT[langOf(ctx)];
    const g = (this.game = new Game(level));
    this.fire = dress(ctx);
    roof(ctx, themeOf(n));
    this.helpers = g.helpers.map((h) => new HelperView(ctx, this.fire, h));
    const p = plumbing(ctx, g);
    this.wheels = p.wheels; this.clouds = p.clouds; this.house = p.house;
    this.pouring = p.clouds.map(() => 0);
    for (const k of p.wheels.keys()) this.wheelTurn.set(k, { angle: 0, speed: 0 });
    this.gates = g.gates.map((q) => new GateView(ctx, g, q));
    this.rain = new Rain(ctx);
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
    hud.board(0, BAR - 2, W + 90, 88, 'strip');
    // How dry the town is.
    hud.board(-362, top - 1, 222, 42, 'plaque'); hud.picture(-452, top, 'ic-house', 36); hud.board(-366, top - 1, 132, 24, 'frame', 1);
    this.dryText = hud.text(-280, top, '20', 22, PAL.paper, 'center', undefined, { font: 'number' });
    hud.board(-172, top - 1, 140, 42, 'plaque'); hud.picture(-216, top, 'ic-coin', 32);
    this.coin = hud.text(-156, top, '0', 24, PAL.gold, 'center', undefined, { font: 'number' });
    hud.board(22, top - 1, 230, 42, 'plaque');
    this.showerText = hud.text(22, top, '', 21);
    // Tools.
    this.game.level.tools.forEach((kind, i) => {
      const x = -W / 2 + 66 + i * 122, button = hud.button(x, BAR, 118, 66, 'side', () => this.pick(kind));
      const fig = toolFigure(this.ctx, kind, x - 28, BAR, LAYER.hud + 4);
      hud.picture(x + 11, BAR, 'ic-coin', 20);
      this.cards.push({ kind, button, price: hud.text(x + 22, BAR, String(TOOLS[kind][0].cost), 21, PAL.paper, 'left', undefined, { font: 'number' }), rich: null, lit: false, fig });
    });
    this.call = hud.button(136, BAR, 236, 68, 'main', () => this.callRain());
    this.callText = hud.text(136, BAR + 15, '', 20);
    hud.button(312, BAR, 98, 66, 'side', () => this.faster());
    this.speedText = hud.text(312, BAR, '×1', 27, PAL.paper, 'center', undefined, { font: 'number' });
    hud.button(420, BAR, 98, 66, 'side', () => this.pause());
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
      const k = dry / DRY, color = k > 0.6 ? PAL.ok : k > 0.3 ? PAL.gold : PAL.no;
      if (color !== this.dryColor) { this.dryColor = color; this.dryBar?.remove(); this.dryBar = this.hud.fill(-366, H / 2 - 22, 132, color, k); } else this.dryBar.value = k;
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
      this.call.parts[0].alpha = ready ? 1 : 0.45;
    }
  }

  private say(text: string, seconds: number): void {
    this.tip?.close();
    const t = (this.tip = new Panel(this.ctx, LAYER.hud + 8, 0)), rows = text.split('\n').length, a = t.text(0, 0, text, 22);
    const y = -H / 2 + 76 + 14 + rows * 15;
    a.y = y;
    t.board(0, y, a.width + 60, Math.max(44, a.height + 26), 'plaque');
    this.ctx.time.after(seconds, () => { if (this.tip === t) { t.close(); this.tip = null; } });
  }

  // ───── moves ─────

  private sound(name: string, volume = 1, gap = 0.07): void {
    if ((this.quiet[name] ?? -1) > this.time) return;
    this.quiet[name] = this.time + gap;
    hear(this.ctx, name, { volume });
  }

  private pick(kind: ToolKind | null): void {
    this.closeTool();
    const off = kind === this.picked || kind === null;
    this.picked = off ? null : kind;
    this.sound('tap', 0.6);
    for (const c of this.cards) {
      const on = c.kind === this.picked, { parts } = c.button;
      if (on === c.lit) continue;
      c.lit = on;
      this.hud.all.splice(this.hud.all.indexOf(parts[0]), 1);
      parts[0].kill();
      parts[0] = this.hud.board(c.button.x, c.button.y, 118, 66, on ? 'main' : 'side', 2);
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
    if (!t) { this.cannot(cellX(cell[0]), cellY(cell[1]) + UP, this.game.free(...cell)); return; }
    this.tools.set(t, { fig: toolFigure(this.ctx, kind, t.x, t.y + UP), pips: [], bump: 0, spin: 0, turn: 0, age: 0, open: 1, near: true, look: 1.5,
      shut: kind === 'umbrella' ? this.ctx.world.spawn({ x: t.x, y: t.y + UP, image: 'umbrella-shut', size: { width: SIZES['umbrella-shut'][0], height: SIZES['umbrella-shut'][1] }, layer: LAYER.tool }) : null,
      ember: kind === 'stove' ? this.ctx.world.spawn({ x: t.x, y: t.y + UP, shape: { kind: 'circle', radius: 13, color: '#ffb04a' }, layer: LAYER.tool + 1 }) : null });
    this.sound('build');
    // Stay with the same tool only while there is money for another one.
    this.pick(this.game.money >= TOOLS[kind][0].cost ? null : kind);
  }

  /** Says without words why nothing was set down: the place is taken, or the coins are not enough. */
  private cannot(x: number, y: number, poor: boolean): void {
    this.sound('no', 0.6, 0.2);
    this.fire.burst(CANNOT, x, y);
    if (poor && this.coin.scaleX < 1.02) void this.coin.tween({ scaleX: 1.3, scaleY: 1.3 }, 0.14, 'out').then(() => this.coin.tween({ scaleX: 1, scaleY: 1 }, 0.25));
  }

  private openTool(t: Tool): void {
    this.closeTool();
    this.chosen = t;
    const g = this.game, cost = g.upgradeCost(t), p = (this.popup = new Panel(this.ctx, LAYER.over + 6, 0));
    this.ring = this.circle(t.x, t.y + UP, TOOLS[t.kind][t.level].range);
    if (cost !== null) p.keep(this.circle(t.x, t.y + UP, TOOLS[t.kind][t.level + 1].range)).alpha = 0.08;
    const x = Math.max(-W / 2 + 142, Math.min(W / 2 - 142, t.x)), y = t.y > 40 ? t.y + UP - 72 : t.y + UP + 72, can = cost !== null && g.money >= cost;
    p.board(x, y, 288, 84, 'plaque');
    const up = p.button(x - 67, y, 130, 62, 'main', () => { if (g.upgrade(t)) { this.sound('upgrade'); this.tools.get(t)!.bump = 0.35; this.pips(t); this.fire.burst(GAIN, t.x, t.y + UP); this.openTool(t); } else this.cannot(t.x, t.y + UP, cost !== null); });
    if (!can) up.parts[0].alpha = 0.5;
    p.text(up.x, cost === null ? y : y + 13, cost === null ? this.w.full : this.w.upgrade, 19);
    if (cost !== null) { p.picture(up.x - 22, y - 12, 'ic-coin', 20); p.text(up.x + 8, y - 12, String(cost), 20, can ? PAL.gold : PAL.no, 'center', undefined, { font: 'number' }); }
    const sell = p.button(x + 67, y, 130, 62, 'side', () => { const pay = g.worth(t); g.sell(t); this.sound('sell'); this.word(t.x, t.y + UP, `+${pay}`, PAL.gold); this.fire.burst(SOLD, t.x, t.y + UP); const v = this.tools.get(t)!; v.fig.kill(); v.shut?.kill(); v.ember?.kill(); for (const a of v.pips) a.kill(); this.tools.delete(t); this.closeTool(); });
    p.text(sell.x, y + 13, this.w.sell, 19); p.picture(sell.x - 22, y - 12, 'ic-coin', 20); p.text(sell.x + 8, y - 12, String(g.worth(t)), 20, PAL.gold, 'center', undefined, { font: 'number' });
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
    this.tip?.close(); this.tip = null; // what is said must not hide the first drops
    if (bonus > 0) { this.word(136, BAR + 56, `+${bonus}`, PAL.gold); this.sound('coin'); }
    this.onEvents();
  }
  private faster(): void { this.speed = this.speed === 1 ? 2 : this.speed === 2 ? 3 : 1; this.speedText.setText('×' + this.speed); this.sound('tap', 0.6); }
  private turn(v: GateView): void { if (this.game.turn(v.gate)) { this.sound('gate'); this.fire.burst(PLACE, v.gate.x, v.gate.y + UP); } }

  /** Something that stands on the roof is asked for help. */
  private help(v: HelperView, quiet = false): void {
    const { helper: h } = v;
    if (this.game.help(h)) { this.sound(h.kind === 'chimney' ? 'heat' : h.kind === 'cat' ? 'meow' : h.kind === 'plant' ? 'dry' : 'upgrade', 0.6); this.onEvents(); return; }
    if (quiet) return;
    // Not now: it nods and shows how far it reaches.
    v.no(); this.sound('tap', 0.5);
    const a = this.circle(h.x, h.y + UP, HELP.range);
    void a.tween({ alpha: 0 }, 0.9).then(() => a.kill());
    if (this.told.has(h.kind)) return;
    this.told.add(h.kind);
    const [name, what] = this.w.helpers[h.kind];
    this.say(`${name}: ${what}`, 4);
  }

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
      const helper = near(this.game.helpers, 32);
      if (helper) { if (this.picked) this.pick(null); this.closeTool(); this.help(this.helpers.find((v) => v.helper === helper)!); return; }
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
    if (input.pressed('help')) for (const v of this.helpers) this.help(v, true);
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
    if (this.game.over && (this.ending += dt) > (this.game.over === 'win' ? 2.4 : 1.1)) this.finish();
  }

  private onEvents(): void {
    const { fire } = this;
    for (const e of this.game.events) {
      if (e.what === 'hit') { const dx = e.water.x - e.tool.x, dy = e.water.y - e.tool.y; fire.burst(strike((Math.atan2(dy, dx) * 180) / Math.PI, Math.hypot(dx, dy)), e.tool.x, e.tool.y + UP); fire.burst(TOUCH, e.water.x, e.water.y + UP); this.bump(e.tool, 0.2); this.water.get(e.water)?.hit(e.tool.x, e.tool.y); this.sound('hit', 0.35, 0.09); }
      else if (e.what === 'heat') { fire.burst(heat(TOOLS.stove[e.tool.level].range), e.tool.x, e.tool.y + UP); this.bump(e.tool, 0.2); this.sound('heat', 0.4, 0.16); for (const w of this.game.near(e.tool)) { fire.burst(STEAM, w.x, w.y + UP); this.water.get(w)?.hit(e.tool.x, e.tool.y); } }
      else if (e.what === 'soak') {
        this.bump(e.tool, 0.2);
        // Drops fly from the nearest water into the sponge.
        for (const w of this.game.near(e.tool).slice(0, 3)) { const dx = e.tool.x - w.x, dy = e.tool.y - w.y; fire.burst(suck((Math.atan2(dy, dx) * 180) / Math.PI, Math.hypot(dx, dy), waterColor[w.kind]), w.x, w.y + UP); }
      } else if (e.what === 'help') { this.helpers.find((v) => v.helper === e.helper)!.use(e.met); if (e.helper.kind === 'chimney') for (const w of e.met) fire.burst(STEAM, w.x, w.y + UP); }
      else if (e.what === 'blow') { fire.burst(gust((e.tool.aim * 180) / Math.PI), e.tool.x, e.tool.y + UP); const v = this.tools.get(e.tool); if (v) { v.spin = 1100; v.bump = 0.3; } this.sound('blow', 0.5, 0.15); }
      else if (e.what === 'dry') { fire.burst(burst(waterColor[e.water.kind], e.water.kind === 'storm' ? 2.4 : e.water.kind === 'big' ? 1.4 : 1), e.water.x, e.water.y + UP); fire.burst(PAID, e.water.x, e.water.y + UP + 14); this.sound(e.water.kind === 'storm' ? 'thunder' : 'dry', 0.5, 0.06); }
      else if (e.what === 'wheel') { const k = [...this.wheels].find(([, f]) => f.x === e.x)?.[0]; if (k) this.wheelTurn.get(k)!.speed = Math.min(620, this.wheelTurn.get(k)!.speed + 260); fire.burst(COIN, e.x, e.y + UP); this.word(e.x, e.y + UP + 26, `+${e.pay}`, PAL.gold); this.sound('coin', 0.5, 0.1); }
      else if (e.what === 'wet') { fire.burst(FLOOD, this.house.x, this.house.y); this.word(this.house.x - 10, this.house.y + 40, `-${e.water.def.wet}`, PAL.no, 26); this.shake = 0.35; this.sound('wet', 0.8, 0.12); }
      else if (e.what === 'shower') { this.sound('shower', 0.8); this.pouring.fill(0.7); if (e.storm) this.ctx.time.after(1.2, () => this.sound('thunder', 0.9)); }
      else if (e.what === 'win') { this.sound('win'); this.sunrise(); fire.burst(WIN, this.house.x, this.house.y + 10); }
      else if (e.what === 'lose') this.sound('lose');
    }
    this.game.events = [];
  }
  /** The clouds drift away and the sun comes up behind the house. */
  private sunrise(): void {
    const x = this.house.x - 30, y = this.house.y + 34, a = (this.sun = this.ctx.world.spawn({ x, y: y - 30, image: 'sun', size: { width: SIZES.sun[0], height: SIZES.sun[1] }, layer: LAYER.over - 1 }));
    a.alpha = 0; a.scaleX = a.scaleY = 0.6;
    void a.tween({ y: y + 14, alpha: 1, scaleX: 1.15, scaleY: 1.15 }, 1.3, 'out');
    this.fire.burst(SUNNY, x, y);
  }

  /** A number that rises and fades. */
  private word(x: number, y: number, text: string, color: string, size = 24): void {
    const a = this.ctx.world.spawn({ x, y, text: { text, size, color, font: 'number', outline: { color: PAL.ink, width: 4 } }, layer: LAYER.fx + 1 });
    void a.tween({ y: y + 42, alpha: 0 }, 0.95).then(() => a.kill());
  }
  private bump(t: Tool, by: number): void { const v = this.tools.get(t); if (v) v.bump = Math.max(v.bump, by); }

  private draw(dt: number): void {
    const g = this.game;
    for (const [t, v] of this.tools) this.drawTool(t, v, dt);
    for (const w of g.water) {
      let v = this.water.get(w);
      if (!v) {
        this.water.set(w, (v = new Walker(this.ctx, w.kind, w.x, w.y + UP)));
        const i = this.clouds.findIndex((c) => Math.hypot(c.x - w.x, c.y - w.y - UP) < 70);
        if (i >= 0) { this.pouring[i] = 0.5; this.fire.burst(POUR, w.x, w.y + UP); }
      }
      v.update(dt * this.speed, w.x, w.y + UP, 0.62 + 0.38 * Math.max(0, w.left / w.full));
    }
    for (const [w, v] of this.water) if (w.gone || g.water.indexOf(w) < 0) { v.kill(); this.water.delete(w); }
    for (const v of this.helpers) v.update(dt * this.speed);
    if (this.sun) this.sun.angle += dt * 8;
    for (const [k, f] of this.wheels) { const s = this.wheelTurn.get(k)!; s.speed = Math.max(0, s.speed - dt * 260); s.angle -= s.speed * dt; f.set(f.x, f.y, 1, s.angle); }
    for (const v of this.gates) v.update(dt, this.time);
    this.clouds.forEach((c, i) => {
      // A cloud draws itself together to let a drop go; when the rain is over it drifts off.
      const p = (this.pouring[i] = Math.max(0, this.pouring[i] - dt)), squeeze = Math.sin(Math.min(1, p / 0.5) * Math.PI), away = g.over === 'win' ? this.ending * this.ending * 26 : 0;
      c.set(c.x, c.y + 2 * Math.sin(this.time * 1.3 + i), 1 + 0.03 * Math.sin(this.time * 2 + i) - 0.1 * squeeze, 0, 1 + 0.16 * squeeze);
      c.y -= 2 * Math.sin(this.time * 1.3 + i);
      if (away) { c.set(c.x + (c.x < 0 ? -1 : 1) * away * dt * 4, c.y + away * dt * 2); c.fade(Math.max(0, 1 - this.ending / 2)); }
    });
    this.shake = Math.max(0, this.shake - dt);
    this.house.set(this.house.x, this.house.y, 1 - Math.sin((this.shake / 0.35) * Math.PI) * 0.08);
    this.rain.update(dt, g.water.length ? Math.min(1, 0.4 + g.water.length / 24) : 0.15);
    this.refresh();
  }

  private drawTool(t: Tool, v: ToolView, dt: number): void {
    v.bump = Math.max(0, v.bump - dt); v.spin = Math.max(t.kind === 'fan' ? 90 : 0, v.spin - dt * 900);
    const landed = v.age >= 0.22; v.age += dt;
    if (!landed && v.age >= 0.22) { this.fire.burst(PLACE, t.x, t.y + UP); v.bump = 0.2; }
    if ((v.look -= dt) <= 0) { v.look = 0.15; const near = this.game.near(t).length > 0; if (v.near && !near && t.kind === 'umbrella') v.look = 1.2; v.near = near; }
    const act = Math.sin(Math.min(1, v.bump / 0.2) * Math.PI), high = 1 - Math.min(1, v.age / 0.22), lit = this.game.lit(t);
    // Umbrellas reach out for the drop, the fan leans back from its own wind.
    const lean = t.kind === 'umbrella' ? 11 * act : t.kind === 'fan' ? -6 * act : 0, x = t.x + Math.cos(t.aim) * lean, y = t.y + UP + Math.sin(t.aim) * lean + high * high * 46;
    if (t.kind === 'fan') v.turn += v.spin * dt * (lit ? 2 : 1); else if (t.kind === 'umbrella') v.turn += (v.near ? 26 + act * 260 : 0) * dt;
    let scale = 1 + act * 0.12 + high * 0.25;
    if (v.shut) {
      v.open += ((v.near ? 1 : 0) - v.open) * Math.min(1, dt * (v.near ? 16 : 7));
      const o = v.open;
      v.shut.visible = o < 0.6; v.shut.alpha = Math.min(1, (0.6 - o) * 4); v.shut.x = x; v.shut.y = y; v.shut.scaleX = 1 + o * 0.8; v.shut.scaleY = 1 - o * 0.3; v.shut.angle = -14 + 2 * Math.sin(this.time * 1.2 + t.x);
      v.fig.show(o > 0.35); scale *= 0.3 + 0.7 * o;
    }
    const breath = t.kind === 'sponge' ? (v.near ? 0.05 : 0.02) * Math.sin(this.time * (v.near ? 6 : 1.6) + t.x) : 0;
    v.fig.set(x, y, scale * (1 + breath), v.turn, t.kind === 'sponge' ? 1 - act * 0.14 - 2 * breath : 1);
    if (v.ember) { v.ember.x = x; v.ember.y = y; v.ember.alpha = (v.near ? 0.32 : 0.14) + 0.08 * Math.sin(this.time * 2.2 + t.y) + 0.3 * act; v.ember.scaleX = v.ember.scaleY = 1 + 0.25 * act; }
  }

  // ───── menus ─────

  private cover(): Panel {
    this.closeTool(); if (this.picked) this.pick(null);
    this.tip?.close(); this.tip = null;
    const m = (this.menu = new Panel(this.ctx, LAYER.menu));
    m.plate(0, 0, W * 1.5, H * 1.5, '#0a1020b8', 0);
    return m;
  }
  private pause(): void {
    const m = this.cover(), w = this.w;
    m.board(0, 14, 500, 420);
    this.ctx.platform.mayLeave(true);
    m.title(0, 162, w.pause, 46); m.text(0, 114, `${this.n + 1}. ${w.roofs[this.n]}`, 24, PAL.gold);
    m.button(0, 56, 350, 74, 'main', () => { m.close(); this.menu = null; this.ctx.platform.mayLeave(false); }, w.resume);
    m.button(0, -30, 350, 74, 'side', () => void openRoof(this.ctx, this.n), w.retry);
    m.button(0, -116, 350, 74, 'side', () => this.ctx.goto('map'), w.map);
  }

  private finish(): void {
    const { ctx, game: g, w } = this;
    if (g.over === 'lose' && !this.revived && ctx.platform.ads.rewardReady) {
      const m = this.cover();
      this.revived = true;
      m.board(0, 20, 520, 350);
      m.title(0, 124, w.reviveTitle, 42);
      m.button(0, 24, 390, 76, 'main', async () => { const seen = await ctx.platform.ads.reward(); m.close(); this.menu = null; if (seen) { g.again(DRY / 2); this.ending = 0; } }, w.revive);
      m.button(0, -68, 390, 74, 'side', () => { m.close(); this.menu = null; }, w.giveUp);
      return;
    }
    void this.result();
  }

  private async result(): Promise<void> {
    const { ctx, game: g, w, n } = this, won = g.over === 'win', stars = won ? starsFor(g.dry) : 0, m = this.cover(), last = n === ctx.content.count('levels') - 1;
    ctx.platform.event('level_end', { level: n + 1, won, dry: g.dry, stars });
    m.open = false;
    await ctx.content.result('levels', n, { won, score: won ? worth(n, g.dry) : 0 });
    const next = won && !last && ctx.content.reached('levels') > n;
    await ctx.platform.ads.break();
    m.open = true;
    m.board(0, 14, 600, 450, 'panel', 1);
    m.title(0, 176, won ? (last ? w.allDone : w.win) : w.lose, 42, won ? {} : { gradient: ['#eaf6ff', '#8fc4ea'] });
    m.text(0, 124, `${n + 1}. ${w.roofs[n]}`, 22, PAL.dim);
    for (let i = 0; i < 3; i++) {
      const x = (i - 1) * 92, a = m.star(x, 62, i === 1 ? 31 : 25, false);
      if (i < stars) ctx.time.after(0.3 + i * 0.28, () => { if (!a.alive) return; a.alpha = 1; a.scaleX = a.scaleY = 1.7; void a.tween({ scaleX: 1, scaleY: 1 }, 0.25, 'out'); this.fire.burst(STAR, x, 62, { layer: LAYER.menu + 8 }); });
    }
    const again = (): void => void openRoof(ctx, n), map = (): void => ctx.goto('map');
    if (next) m.button(0, -34, 360, 76, 'main', () => void openRoof(ctx, n + 1), w.next);
    else m.button(0, -34, 360, 76, 'main', won ? map : again, won ? w.map : w.retry);
    m.button(-94, -124, 180, 72, 'side', won ? again : map, won ? w.retry : w.map, 20);
    m.button(94, -124, 180, 72, 'side', () => ctx.platform.rank.show(), w.rank, 20);
  }
}
