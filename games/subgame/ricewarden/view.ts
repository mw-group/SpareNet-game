// The hill on the screen: draws whatever the rules say and changes nothing. Water is a piece of picture for every cell of
// a ditch, clearer or fainter with what the cell holds, and light streaks that run on it as fast as the water does.
import type { Actor, Ctx } from '../../../engine/api/core';
import type { Fx } from '../../../engine/api/fx';
import { BUG_LOOK, HILL, PIECE, across, onScreen } from './look';
import { reach, type Built, type Game, type News, type Node, type Run, type Walker } from './rules';
import { PAL } from './skin';

const LAYER = { hill: 0, pool: 1, water: 2, streak: 3, rice: 4, shade: 5, bug: 6, stand: 8, air: 22 };
const GATE = 146;
/** Things lower on the hill stand in front. */
const front = (y: number): number => LAYER.stand + (12 - y);
interface Streak { a: Actor; run: Run | null; at: number; side: number; life: number; bright: number }
interface Shown { a: Actor; shade: Actor; angle: number; bar: Actor | null; back: Actor | null }
interface Flying { a: Actor; x: number; y: number; tx: number; ty: number; t: number; time: number; high: number; done: () => void }

export class View {
  private cells: { a: Actor; run: Run; i: number }[] = [];
  private basins: { a: Actor; node: Node }[] = [];
  private pools: { a: Actor; rice: Actor | null; node: Node; look: string }[] = [];
  private gates: { a: Actor; run: Run; x: number; y: number }[] = [];
  private stands: (Actor | null)[]; private pips: Actor[][];
  private ducks: Actor[][];
  private streaks: Streak[] = [];
  private bugs = new Map<number, Shown>();
  private flying: Flying[] = [];
  private time = 0; private due = 0;
  /** Where every point of a ditch lies on the screen, every tenth of a unit. */
  private ways: { x: number; y: number; angle: number }[][];

  constructor(private ctx: Ctx, private game: Game, level: number, private fire: Fx) {
    const { world } = ctx, { map } = game;
    world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 3000, height: 1400, color: '#7fa04a' }, layer: -1 });
    world.spawn({ x: 0, y: 0, image: 'hill' + (level + 1), size: HILL, layer: LAYER.hill });
    this.ways = game.runs.map((r) => {
      const n = Math.ceil(r.length * 10), way = Array.from({ length: n + 1 }, (_, i) => { const p = game.spot(r, (i / n) * r.length), q = onScreen(map, p.x, p.y); return { ...q, angle: 0 }; });
      way.forEach((p, i) => { const a = way[Math.max(0, i - 2)], b = way[Math.min(n, i + 2)]; p.angle = (Math.atan2(b.y - a.y, b.x - a.x) * 180) / Math.PI; });
      return way;
    });
    let k = 0;
    const piece = (x: number, y: number): Actor => { const p = onScreen(map, x, y), a = world.spawn({ x: p.x, y: p.y, sheet: { name: 'water' + (level + 1), anim: 'c' + k++ }, size: { width: PIECE, height: PIECE }, layer: LAYER.water }); a.alpha = 0; return a; };
    for (const run of game.runs) for (let i = 0; i < run.cells.length; i++) { const p = game.spot(run, ((i + 0.5) / run.cells.length) * run.length); this.cells.push({ a: piece(p.x, p.y), run, i }); }
    for (const node of game.nodes) if (node.def.kind === 'fork' || node.def.kind === 'spring') this.basins.push({ a: piece(node.def.x, node.def.y), node });
    for (const node of game.nodes) if (node.def.kind === 'field' || node.def.kind === 'pond') {
      const p = onScreen(map, node.def.x, node.def.y), field = node.def.kind === 'field', at = { x: p.x, y: p.y + 10, size: { width: 232, height: 132 } };
      const a = world.spawn({ ...at, y: at.y - (field ? 6 : 8), sheet: { name: 'fields', anim: field ? 'water' : 'pond' }, layer: LAYER.pool });
      this.pools.push({ a, node, look: '', rice: field ? world.spawn({ ...at, sheet: { name: 'fields', anim: 'full' }, layer: LAYER.rice }) : null });
    }
    for (const run of game.runs) if (run.gate) {
      const p = this.board(run);
      this.gates.push({ a: world.spawn({ x: p.x, y: p.y + GATE * 0.232, sheet: { name: 'devices', anim: 'shut' }, size: { width: GATE, height: GATE }, layer: front(p.at) }), run, x: p.x, y: p.y });
    }
    this.stands = map.pads.map(() => null); this.pips = map.pads.map(() => []); this.ducks = map.pads.map(() => []);
    for (let i = 0; i < 90; i++) { const a = world.spawn({ x: 0, y: 0, image: 'streak', size: { width: 26, height: 7 }, layer: LAYER.streak }); a.visible = false; this.streaks.push({ a, run: null, at: 0, side: 0, life: 0, bright: 1 }); }
  }

  /** Where the board of a ditch stands. */
  board(run: Run): { x: number; y: number; at: number } { const p = this.game.spot(run, run.board); return { ...onScreen(this.game.map, p.x, p.y), at: p.y }; }
  pad(i: number): { x: number; y: number } { const [x, y] = this.game.map.pads[i], p = onScreen(this.game.map, x, y); return p; }

  /** `part` is how far the picture is between the last two steps of the rules. */
  update(dt: number, part: number): void {
    this.time += dt;
    this.water(dt); this.foam(dt);
    this.fields(dt);
    this.devices(dt);
    this.insects(dt, part);
    this.fly(dt);
  }

  private water(dt: number): void {
    for (const { a, run, i } of this.cells) {
      const deep = (run.cells[i] * run.cells.length) / run.length, want = deep < 0.015 ? 0 : Math.min(1, 0.35 + deep * 2.4);
      a.alpha += (want - a.alpha) * Math.min(1, dt * 9);
    }
    for (const { a, node } of this.basins) a.alpha += (Math.min(1, node.water * 6) - a.alpha) * Math.min(1, dt * 9);
    // New streaks appear where water runs, more where more runs.
    this.due += dt;
    const free = this.streaks.filter((s) => !s.run);
    while (this.due > 0.02) {
      this.due -= 0.02;
      const c = this.cells[this.ctx.random.int(0, this.cells.length - 1)], flow = c.run.flow[c.i];
      if (flow < 0.06 || this.ctx.random.next() > 0.25 + flow * 0.3 || !free.length) continue;
      const s = free.pop()!;
      s.run = c.run; s.at = ((c.i + this.ctx.random.next()) / c.run.cells.length) * c.run.length; s.side = this.ctx.random.range(-1, 1); s.life = 0; s.bright = this.ctx.random.range(0.45, 0.9);
    }
    for (const s of this.streaks) {
      if (!s.run) continue;
      const { run } = s, flow = this.game.strength(run, s.at), deep = (run.cells[Math.min(run.cells.length - 1, Math.floor((s.at / run.length) * run.cells.length))] * run.cells.length) / run.length;
      s.life += dt; s.at += dt * (deep > 0.01 ? Math.min(4, Math.max(0.7, flow / deep)) : 0);
      if (s.at >= run.length || s.life > 1.5 || flow < 0.03) { s.run = null; s.a.visible = false; continue; }
      const p = this.at(run, s.at), turn = (p.angle * Math.PI) / 180;
      s.a.visible = true; s.a.angle = p.angle;
      s.a.x = p.x - Math.sin(turn) * s.side * 9; s.a.y = p.y + Math.cos(turn) * s.side * 9 + 2;
      s.a.scaleX = 0.7 + Math.min(1.6, flow * 0.4); s.a.scaleY = 0.9 + Math.min(1, flow * 0.18);
      s.a.alpha = s.bright * Math.min(1, s.life * 5, (1.5 - s.life) * 3);
    }
  }
  /** Shows a board or takes it away, for the first hill, where they come one after the other. */
  offer(run: Run, on: boolean): void { const g = this.gates.find((o) => o.run === run); if (g) void g.a.tween({ alpha: on ? 1 : 0 }, on && this.time > 1 ? 0.8 : 0.01); if (on) this.hidden.delete(run); else this.hidden.add(run); }
  private hidden = new Set<Run>();
  /** The head of the water that a freshly opened board lets go: it foams down the dry ditch. */
  private fronts: { run: Run; t: number; due: number; at: number }[] = [];
  private foam(dt: number): void {
    for (const f of this.fronts) {
      f.t += dt; f.due -= dt;
      const { cells, length } = f.run, size = length / cells.length;
      while (f.at < cells.length && cells[f.at] / size > 0.06) f.at++;
      if (f.due > 0) continue;
      f.due = 0.08;
      const p = this.at(f.run, Math.min(length, (f.at + 0.4) * size));
      this.fire.burst('splash', p.x, p.y, { scale: 0.75, amount: 0.5 });
      if (f.at >= cells.length || !f.run.open) f.t = 9;
    }
    this.fronts = this.fronts.filter((f) => f.t < 3);
  }
  /** A point of a ditch on the screen. */
  at(run: Run, at: number): { x: number; y: number; angle: number } {
    const way = this.ways[run.i], f = Math.max(0, Math.min(1, at / run.length)) * (way.length - 1), i = Math.min(way.length - 2, Math.floor(f)), t = f - i, a = way[i], b = way[i + 1];
    return { x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t, angle: a.angle };
  }

  private fields(dt: number): void {
    for (const p of this.pools) {
      const { node } = p, much = node.water / node.cap, want = much < 0.01 ? 0 : p.rice ? Math.min(1, 0.25 + much * 1.1) : Math.min(1, 0.3 + much * 2), size = p.rice ? 1 : 0.72 + 0.28 * Math.min(1, much);
      p.a.alpha += (want - p.a.alpha) * Math.min(1, dt * 5);
      p.a.scaleX = p.a.scaleY = p.a.scaleX + (size - p.a.scaleX) * Math.min(1, dt * 4);
      if (!p.rice) continue;
      const dry = much < 0.03, look = node.rice <= 0 ? 'gone' : dry ? (node.rice > 50 ? 'dry' : 'drypoor') : node.rice > 70 ? 'full' : node.rice > 38 ? 'thin' : 'poor';
      if (look !== p.look) { p.look = look; p.rice.play(look); p.rice.alpha = 0.35; }
      p.rice.alpha = Math.min(1, p.rice.alpha + dt * 1.5);
      // The ears lean slowly in the wind.
      p.rice.angle = Math.sin(this.time * 0.7 + node.i) * 0.5;
    }
    for (const g of this.gates) { const look = g.run.open ? 'open' : 'shut'; if (g.a.state.look !== look) { g.a.state.look = look; g.a.play(look); g.a.scaleY = look === 'open' ? 0.92 : 1.06; void g.a.tween({ scaleY: 1 }, 0.25, 'out'); } if (!this.hidden.has(g.run) && g.a.state.stuck !== g.run.stuck > 0) { g.a.state.stuck = g.run.stuck > 0; g.a.alpha = g.run.stuck > 0 ? 0.6 : 1; } }
  }

  private devices(dt: number): void {
    const { game, ctx: { world } } = this;
    game.built.forEach((b, i) => {
      let a = this.stands[i];
      if (!b) {
        if (a) { a.kill(); this.stands[i] = null; for (const d of this.ducks[i]) d.kill(); this.ducks[i] = []; for (const d of this.pips[i]) d.kill(); this.pips[i] = []; }
        return;
      }
      const p = this.pad(i);
      if (!a) {
        a = this.stands[i] = world.spawn({ x: p.x, y: p.y + 24, sheet: { name: 'devices', anim: this.pose(b) }, size: { width: 112, height: 112 }, layer: front(b.y) });
        a.scaleX = a.scaleY = 0.6; void a.tween({ scaleX: 1, scaleY: 1 }, 0.3, 'back');
        this.ducks[i] = b.ducks.map(() => world.spawn({ x: p.x, y: p.y, sheet: { name: 'devices', anim: 'duck' }, size: { width: 86, height: 86 }, layer: LAYER.bug + 1 }));
      }
      while (this.pips[i].length <= b.level) { const n = this.pips[i].length; this.pips[i].push(world.spawn({ x: p.x - 13 + n * 13, y: p.y - 27, image: 'drop', size: { width: 13, height: 13 }, layer: front(b.y) + 0.5 })); }
      const pose = this.pose(b);
      if (a.state.pose !== pose) { a.state.pose = pose; a.play(pose); }
      b.ducks.forEach((d, k) => {
        const q = onScreen(game.map, d.x, d.y), e = this.ducks[i][k], n = Math.min(1, dt * 10);
        e.x += (q.x - e.x) * n; e.y += (q.y + 16 - e.y) * n; e.scaleX = d.left ? -1 : 1;
        // At home they sit in the house.
        e.alpha += ((d.out ? 1 : 0) - e.alpha) * Math.min(1, dt * 6);
      });
    });
  }
  private pose(b: Built): string {
    if (b.device === 'wheel') return 'wheel' + (7 - (Math.floor(b.spin * 8) % 8));
    if (b.device === 'knocker') return 'knocker' + (b.busy > 0 ? Math.min(5, Math.floor((0.5 - b.busy) * 40)) : Math.min(2, Math.floor(b.tank * 1.5)));
    if (b.device === 'lamp') return b.tank > 0.05 ? 'lamp' : 'dark';
    if (b.device === 'pump') return b.busy > 0 ? 'fired' : 'pump';
    return 'ducks';
  }

  private insects(dt: number, part: number): void {
    const { game, ctx: { world } } = this, alive = new Set<number>();
    for (const w of game.bugs) {
      alive.add(w.id);
      const [, size] = BUG_LOOK[w.bug];
      let s = this.bugs.get(w.id);
      if (!s) {
        s = { a: world.spawn({ x: 0, y: 0, sheet: { name: 'bugs', anim: w.bug }, size: { width: size, height: size }, layer: w.def.flies ? LAYER.air + 1 : LAYER.bug }), shade: world.spawn({ x: 0, y: 0, image: 'shade', size: { width: size * 0.9, height: size * 0.7 }, layer: LAYER.shade }), angle: 0, bar: null, back: null };
        s.a.alpha = 0; this.bugs.set(w.id, s);
      }
      const x = w.px + (w.x - w.px) * part, y = w.py + (w.y - w.py) * part, on = w.run ? this.at(w.run, w.at) : null, p = onScreen(game.map, x, y);
      // On a ditch the way of the ditch says where it looks, elsewhere its own steps.
      const dx = w.x - w.px, dy = w.y - w.py;
      let look = s.angle;
      if (on) look = on.angle + (w.up ? 90 : -90); else if (dx * dx + dy * dy > 1e-6) look = (Math.atan2(dy * 0.8, dx) * 180) / Math.PI - 90;
      if (w.gone) look = s.angle + dt * 110;
      const turn = ((look - s.angle + 540) % 360) - 180;
      s.angle += w.gone ? turn : turn * Math.min(1, dt * 7);
      const flies = w.def.flies && !w.node && !w.gone, hop = (w.bug === 'locust' || w.bug === 'biglocust') && w.run && w.hop < 0.45 && w.hop > 0 && w.stun <= 0 && !w.gone ? Math.sin((w.hop / 0.45) * Math.PI) * 26 : 0;
      s.a.x = p.x; s.a.y = p.y + (flies ? 34 + Math.sin(this.time * 2.2 + w.id) * 4 : 0) + hop + (w.gone && w.why === 'device' ? w.gone * 14 : 0);
      // Each has its own way of walking: hoppers skip, beetles waddle, snails stretch.
      const walks = w.run !== null && !w.gone && w.stun <= 0, pace = this.time * 5 + w.id * 1.7;
      if (walks && w.bug === 'hopper') { const up = Math.sin(pace) ** 2; s.a.y += up * 7; }
      s.a.angle = s.angle + (walks && (w.bug === 'beetle' || w.bug === 'mole') ? Math.sin(pace * 0.8) * 5 : 0);
      const fade = w.gone ? Math.max(0, 1 - w.gone / (w.why === 'water' ? 1.5 : 0.6)) : 1;
      s.a.alpha = w.gone ? fade : Math.min(1, s.a.alpha + dt * 4);
      const under = (w.bug === 'mole' || w.bug === 'bigmole') && w.run && w.stun <= 0 && w.slow <= 0 && !w.gone;
      if (under) s.a.alpha = Math.min(s.a.alpha, 0.55);
      s.a.scaleX = s.a.scaleY = w.gone && w.why === 'device' ? 0.6 + 0.4 * fade : 1;
      s.shade.x = p.x + (flies ? 14 : 5); s.shade.y = p.y - 5; s.shade.alpha = s.a.alpha * (flies ? 0.5 : 0.9);
      // Only what takes long to drive off shows how much is left of it.
      if (w.def.grip >= 12 && w.grip < w.full && !w.gone) {
        const wide = w.def.big ? 70 : 36;
        s.back ??= world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: wide + 4, height: 9, color: '#14262ecc', radius: 4 }, layer: LAYER.air + 2 });
        s.bar ??= world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: wide, height: 5, color: PAL.gold, radius: 2 }, layer: LAYER.air + 3 });
        const f = Math.max(0, w.grip / w.full), by = s.a.y + size * 0.55;
        s.back.x = p.x; s.back.y = by; s.bar.scaleX = f; s.bar.x = p.x - (wide * (1 - f)) / 2; s.bar.y = by;
      } else if (s.bar && w.gone) { s.bar.kill(); s.back!.kill(); s.bar = s.back = null; }
    }
    for (const [id, s] of this.bugs) if (!alive.has(id)) { s.a.kill(); s.shade.kill(); s.bar?.kill(); s.back?.kill(); this.bugs.delete(id); }
  }

  // ───────── What happened ─────────

  private toss(x: number, y: number, tx: number, ty: number, size: number, time: number, high: number, done: () => void): void {
    const a = this.ctx.world.spawn({ x, y, image: 'drop', size: { width: size, height: size }, layer: LAYER.air });
    a.alpha = 0.9;
    this.flying.push({ a, x, y, tx, ty, t: 0, time, high, done });
  }
  private fly(dt: number): void {
    for (const f of this.flying) {
      f.t += dt / f.time;
      const t = Math.min(1, f.t);
      f.a.x = f.x + (f.tx - f.x) * t; f.a.y = f.y + (f.ty - f.y) * t + 4 * f.high * t * (1 - t);
      if (t >= 1) { f.a.kill(); f.done(); }
    }
    this.flying = this.flying.filter((f) => f.t < 1);
  }
  show(n: News): void {
    const { fire, game: { map } } = this, p = onScreen(map, n.x, n.y), to = n.tx === undefined ? p : onScreen(map, n.tx, n.ty!);
    if (n.what === 'gate') {
      const run = this.game.runs[n.n!], g = this.gates.find((o) => o.run === run);
      if (g && run.open && run.from.water > 0.15) { fire.burst('splash', g.x, g.y, { scale: 0.7 + Math.min(1, run.from.water * 0.12), amount: 1 }); this.fronts.push({ run, t: 0, due: 0, at: 0 }); }
    } else if (n.what === 'splash') for (let i = 0; i < 3; i++) this.toss(p.x + (i - 1) * 12, p.y + 62, to.x + (i - 1) * 8, to.y, 13 - i * 2, 0.26 + i * 0.04, 34, () => { if (!i) fire.burst('splash', to.x, to.y, { scale: 0.42, amount: 0.6 }); });
    else if (n.what === 'shot') this.toss(p.x, p.y + 44, to.x, to.y, 26, 0.2, 14, () => fire.burst('splash', to.x, to.y, { scale: 0.8 }));
    else if (n.what === 'knock') this.ring(p.x, p.y + 8, across(n.n ?? 2));
    else if (n.what === 'washed') fire.burst('splash', p.x, p.y, { scale: 0.95, amount: 0.8 });
    else if (n.what === 'beaten' || n.what === 'catch') fire.burst('dust', p.x, p.y, { scale: 0.7, color: '#fff4d8' });
    else if (n.what === 'bite') fire.burst('splash', p.x, p.y, { scale: 0.25, amount: 0.5 });
    else if (n.what === 'eat') fire.burst('leaves', p.x, p.y + 10, { scale: 0.55, amount: 0.3, color: ['#a9cf57', '#e8c04a'] });
    else if (n.what === 'build' || n.what === 'better') { fire.burst('dust', p.x, p.y, { scale: 1 }); fire.burst('pickup', p.x, p.y + 20, { scale: 0.7, glow: false }); }
    else if (n.what === 'sell') fire.burst('dust', p.x, p.y, { scale: 1 });
    else if (n.what === 'jam') fire.burst('dust', p.x, p.y, { scale: 0.9, color: '#b98a5a' });
    else if (n.what === 'clear') this.word(p.x, p.y + 30, '+' + n.n);
  }
  /** A round wave that runs out over the ground. */
  private ring(x: number, y: number, r: number): void {
    const a = this.ctx.world.spawn({ x, y, image: 'halo', size: { width: r * 2, height: r * 1.6 }, layer: LAYER.air });
    a.scaleX = a.scaleY = 0.15; a.alpha = 0.8;
    void a.tween({ scaleX: 1, scaleY: 1, alpha: 0 }, 0.55, 'out').then(() => a.kill());
  }
  private word(x: number, y: number, text: string): void {
    const a = this.ctx.world.spawn({ x, y, text: { text, size: 30, font: 'number', color: PAL.gold, outline: { color: PAL.ink, width: 5 } }, layer: LAYER.air + 5 });
    void a.tween({ y: y + 34, alpha: 0 }, 1.6, 'in').then(() => a.kill());
  }
  /** How far a device on this pad would reach. Kill it when it is no longer wanted. */
  reach(pad: number, device: Parameters<typeof reach>[0], level: number): Actor {
    const p = this.pad(pad), r = across(reach(device, level));
    return this.ctx.world.spawn({ x: p.x, y: p.y, image: 'disc', size: { width: r * 2, height: r * 1.6 }, layer: LAYER.shade });
  }
}
