// One night on the tower, or the long night that has no morning.
import type { Actor, Ctx } from '../../../engine/api/core';
import { PAL, prepare } from './art';
import { NIGHTS, PRICES, lamp, oilFor, total, type Item, type SeaKind } from './nights';
import { Sea, turn, type News } from './sea';
import { helpSheet, switches } from './sheets-ui';
import { hear } from './sounds';
import { allWon, isOpen, keep, memory, type Memory } from './store';
import { Panel } from './ui';
import { LAMP, View, ready, spot } from './view';
import { TEXT, langOf, pick, type Words } from './words';

export type Setup = { night: number } | { sea: SeaKind };
export class Play {
  private ctx: Ctx;
  private setup: Setup;
  private w: Words;
  private mem: Memory;
  private sea: Sea;
  private view: View;
  private hud: Panel;
  private over: Panel | null = null;
  private strip: Panel | null = null;
  private count: Actor;
  private horns: Actor | null = null;
  private hornFace: Actor | null = null;
  private moon: Actor;
  private hand: Actor | null = null;
  private done = false;
  private steered = false;
  private mouse = { x: 0, y: 0 };
  private told = 0;
  private lost: Actor[] = [];
  constructor(ctx: Ctx, setup: Setup) {
    this.ctx = ctx; this.setup = setup; const w = (this.w = TEXT[langOf(ctx)]), mem = (this.mem = memory(ctx)), i = 'night' in setup ? setup.night : -1; ready(ctx);
    // Everybody has the same lamp in the long night, so that the numbers can be compared.
    this.sea = 'night' in setup ? new Sea(lamp(mem.own, i), { night: NIGHTS[i], seed: i }) : new Sea({ speed: 85, need: 0.8, horns: 1 }, { sea: setup.sea, seed: Math.floor(ctx.random.next() * 1e6) });
    this.view = new View(ctx, this.sea, 'sea' in setup && setup.sea === 'snow');
    this.moon = ctx.world.spawn({ x: -120, y: 570, image: 'moon', size: { width: 92, height: 92 }, layer: -18 });
    const h = (this.hud = new Panel(ctx, 40, 0.15));
    h.plate(-236, 582, 212, 78, 'strip'); h.picture(-304, 584, 'oar', 60, 62);
    this.count = h.text(-202, 582, '', 42, { color: PAL.cream, font: 'title' });
    h.button(306, 582, 78, 78, 'side', () => this.pause()); h.picture(306, 585, 'pause', 44);
    const hx = mem.left ? -278 : 278;
    if (this.sea.horns || 'sea' in setup) {
      const b = h.button(hx, -548, 130, 130, 'round', () => this.blow()); this.hornFace = h.picture(hx, -540, 'horn', 92, 86); b.parts.push(this.hornFace);
      h.plate(hx + 42, -598, 46, 46, 'tag', 6); this.horns = h.text(hx + 42, -597, String(this.sea.horns), 30, { color: '#5a3a1c', font: 'title' }, 8);
    }
    if ('sea' in setup) for (let k = 0; k < 5; k++) this.lost.push(h.picture(-64 + k * 50, 600, 'oar', 38, 40));
    ctx.platform.event('level_start', { level: i + 1, long: i < 0 });
    if (i >= 0) {
      mem.last = i; mem.tries[i] = (mem.tries[i] ?? 0) + 1; keep(ctx);
      this.card(`${w.night(i + 1)}  ${w.names[i]}`, w.quota(NIGHTS[i].quota, total(NIGHTS[i])));
      ctx.time.after(2.6, () => this.say(w.mai[i], 5, true));
      if (!mem.shells[0] && i === 0) this.teach();
      if (mem.tries[i] > 3 && !mem.shells[i]) this.gull();
    } else this.say(w.longLine, 5, true);
    this.numbers();
  }
  /** The name of the night, large, for two seconds. */
  private card(big: string, small: string): void {
    const p = new Panel(this.ctx, 45, 0), a = p.text(0, 372, big, 46, { color: PAL.amber, fit: 600 }), b = p.text(0, 312, small, 30, { color: PAL.cream, fit: 600 }); p.plate(0, 344, Math.max(a.width, b.width) + 70, 142, 'strip');
    for (const q of p.all) { q.alpha = 0; void q.tween({ alpha: 1 }, 0.3); }
    this.ctx.time.after(2.3, () => { for (const q of p.all) void q.tween({ alpha: 0 }, 0.4); this.ctx.time.after(0.45, () => p.close()); });
  }
  /** Granny Mai, or a bare hint, on the strip at the lower edge. */
  private say(text: string, seconds = 4, mai = false): void {
    if (this.done) return;
    this.strip?.close(); const room = this.horns ? 500 : 660, side = this.mem.left ? 1 : -1, x = this.horns ? side * 86 : 0, p = (this.strip = new Panel(this.ctx, 42, 0)), pw = mai ? 104 : 24;
    const t = p.text(x + pw / 2 - 6, -560, pick(this.ctx, text), 30, { color: PAL.cream, width: room - pw - 40, align: 'left' }), h = Math.max(96, t.height + 34); t.x = x + pw / 2 - 6; p.plate(x, -560, room, h, 'strip');
    if (mai) p.picture(x - room / 2 + 62, -560 - h / 2 + 62, 'mai-calm', 116);
    for (const q of p.all) { q.alpha = 0; void q.tween({ alpha: 1 }, 0.25); }
    this.ctx.time.after(seconds, () => { if (this.strip === p) { p.close(); this.strip = null; } });
  }
  /** The first night shows with a hand what words would need longer for. */
  private teach(): void {
    const { ctx } = this, b = this.sea.boats[0], go = (): void => {
      if (this.steered || this.done) return;
      const r = 150, at = (a: number): { x: number; y: number } => ({ x: LAMP.x + Math.cos((a * Math.PI) / 180) * r + 14, y: LAMP.y + Math.sin((a * Math.PI) / 180) * r - 40 }), h = (this.hand = ctx.world.spawn({ ...at(96), image: 'hand', size: { width: 78, height: 81 }, layer: 39 }));
      h.alpha = 0; void h.tween({ alpha: 1 }, 0.3).then(() => h.tween(at(b.a), 1.2, 'in-out')).then(() => h.tween({ alpha: 0 }, 0.5)).then(() => { h.kill(); this.hand = null; ctx.time.after(0.8, go); });
    };
    ctx.time.after(2.7, () => { this.say(this.w.tipHold, 12); go(); });
  }
  /** Who has lost a night three times gets a gull where one beam holds two boats. */
  private gull(): void {
    const { boats } = this.sea; let best: { a: number; at: number } | null = null;
    for (const p of boats) for (const q of boats) { const d = turn(p.a, q.a); if (p !== q && d > 0 && d < 24 && Math.abs(p.at - q.at) < 14 && p.kind !== 'dinghy' && (!best || Math.max(p.at, q.at) < best.at)) best = { a: p.a + d / 2, at: Math.max(p.at, q.at) }; }
    if (!best) { const d = boats.find((b) => b.kind === 'dinghy'); if (d) best = { a: d.a + 7.5, at: d.at }; }
    if (!best) return;
    const at = spot(best.a, 1.04), g = this.ctx.world.spawn({ ...at, image: 'gull', layer: 4 }); g.alpha = 0; void g.tween({ alpha: 1 }, 1); this.ctx.time.after(8, () => this.say(this.w.tipGull));
  }
  private numbers(): void {
    const { sea, setup } = this, i = 'night' in setup ? setup.night : -1; this.count.setText(i >= 0 ? `${sea.home} / ${NIGHTS[i].quota}` : String(sea.home));
    this.horns?.setText(String(sea.horns)); if (this.hornFace) this.hornFace.alpha = sea.horns ? 1 : 0.35;
    this.lost.forEach((a, k) => { a.alpha = k < sea.lost ? 0.2 : 1; });
  }
  private blow(): void {
    if (this.done) return;
    if (!this.sea.horn()) { this.say(this.sea.horns ? this.w.tipNone : this.w.items.horn[0] + ' 0', 2); return; }
    this.numbers();
  }
  private tidings(n: News): void {
    const { ctx, setup, w } = this; this.view.tell(n);
    if (n.what === 'home') {
      this.numbers(); void this.count.tween({ scaleX: 1.25, scaleY: 1.25 }, 0.1).then(() => this.count.tween({ scaleX: 1, scaleY: 1 }, 0.25));
      const p = spot(n.boat.a, 0.12), t = ctx.world.spawn({ x: p.x, y: p.y + 40, text: { text: (n.boat.worth > 1 ? `+${n.boat.worth}` : '+1') + (n.chain! > 1 ? `  ×${n.chain}` : ''), size: 38, font: 'title', color: PAL.amber, outline: { color: '#0b1a35', width: 4 } }, layer: 24 }); void t.tween({ y: p.y + 92, alpha: 0 }, 1.3, 'out').then(() => t.kill());
    }
    if (n.what === 'gone') this.numbers();
    if (n.what === 'wake' && this.told < 2 && 'night' in setup) { this.told++; this.say(this.sea.horns && !this.sea.boats.every((b) => b.state === 'home') ? w.tipHorn : w.tipEdge, 4); }
  }
  // ───────── Hands ─────────
  private steer(dt: number): void {
    const { input } = this.ctx, { sea } = this, p = input.pointer, s = input.stick('turn'), fine = input.down('fine') ? 0.4 : 1;
    const toward = (x: number, y: number): void => { if (Math.hypot(x - LAMP.x, y - LAMP.y) > 26) sea.aim = ((Math.atan2(y - LAMP.y, x - LAMP.x) * 180) / Math.PI + 360) % 360; };
    if (p.pressed && this.hud.hit(p.x, p.y)) { this.held = false; return; }
    if (p.pressed) this.held = true; if (!p.down) this.held = false;
    const moved = Math.hypot(p.x - this.mouse.x, p.y - this.mouse.y) > 2;
    if (input.device === 'pad') { if (Math.hypot(s.x, s.y) > 0.45) { const to = ((Math.atan2(s.y, s.x) * 180) / Math.PI + 360) % 360; sea.aim = fine < 1 ? sea.beam + Math.max(-25 * dt, Math.min(25 * dt, turn(sea.beam, to))) : to; this.steered = true; } else sea.aim = sea.beam; this.keys = false; }
    else if (Math.abs(s.x) > 0.3) { const step = 70 * dt * fine * 4; sea.aim = sea.beam - Math.sign(s.x) * (fine < 1 ? 28 * dt : step); this.keys = true; this.steered = true; }
    else if (this.keys) { sea.aim = sea.beam; if (moved) this.keys = false; }
    else if (input.device === 'touch') { if (this.held) { toward(p.x, p.y); this.steered = true; } else sea.aim = sea.beam; }
    else { if (moved) this.moving = true; if (this.moving) { toward(p.x, p.y); if (moved) this.steered = true; } if (p.pressed && this.held && sea.horns) this.blow(); }
    this.mouse = { x: p.x, y: p.y };
    if (this.steered && this.hand) { const h = this.hand; this.hand = null; h.visible = false; }
  }
  private held = false;
  private keys = false;
  private moving = false;
  update(dt: number): void {
    const { ctx, sea, view } = this;
    if (this.over) { this.over.update(dt); if (!this.done) return; view.update(dt); return; }
    this.hud.touch(dt);
    if (this.over) return;
    if (!this.done) {
      if (ctx.input.pressed('pause') || ctx.input.pressed('back')) { this.pause(); return; }
      if (ctx.input.pressed('ok') && (sea.horns || this.horns)) this.blow();
      this.steer(dt);
      // The very first boat waits until somebody has touched the light.
      const still = 'night' in this.setup && this.setup.night === 0 && !this.mem.shells[0] && !this.steered;
      for (let left = still ? 0 : Math.min(dt, 0.1); left > 1e-6; left -= 1 / 60) sea.step(Math.min(1 / 60, left));
      for (const n of sea.news.splice(0)) this.tidings(n);
      if (sea.endless) { this.moon.x = -130 + ((sea.time / 240) % 1) * 380; if (sea.time > 0) this.horns?.setText(String(sea.horns)); }
      else { const k = sea.time / sea.seconds; this.moon.x = -110 + k * 330; this.moon.y = 566 + Math.sin(k * Math.PI) * 22 - k * 20; view.day.alpha = Math.max(0, (sea.time - sea.seconds + 15) / 15) * 0.4; }
      if (sea.over) this.end();
    }
    view.update(dt);
  }
  // ───────── The end ─────────
  private end(): void {
    const { ctx, sea, mem, w, setup, view } = this; this.done = true; this.strip?.close(); this.strip = null;
    if ('sea' in setup) {
      const old = mem.long[setup.sea], record = !old || sea.home > old.boats; if (record && sea.home) mem.long[setup.sea] = { boats: sea.home, score: sea.score }; keep(ctx); ctx.platform.event('game_over', { sea: setup.sea, boats: sea.home }); hear(ctx, 'horn', { volume: 0.5, rate: 0.7 });
      ctx.time.after(1.2, () => {
        const p = (this.over = new Panel(ctx, 60, 0.4)); p.veil('#040c1e80'); p.plate(0, 0, 640, 560, 'sheet'); p.text(0, 200, w.longEnd, 36, { color: PAL.foam, font: 'title', fit: 560 }); p.text(0, 90, w.boats(sea.home), 84, { color: PAL.amber, font: 'title', fit: 560 });
        p.text(0, 6, sea.home && record ? w.record : w.bestIs(old?.boats ?? 0), 30, { color: PAL.cream, fit: 560 }); p.text(0, -44, w.score(sea.score), 28, { color: PAL.foam });
        p.button(0, -134, 400, 92, 'main', () => ctx.goto('play', setup), w.again, 36); p.button(0, -226, 300, 72, 'side', () => ctx.goto('wall', { long: true }), w.wall, 28); p.back = () => ctx.goto('wall', { long: true });
      });
      return;
    }
    const i = setup.night, n = NIGHTS[i], all = total(n), good = sea.home >= n.quota, now = good ? 1 | (sea.home >= all ? 2 : 0) | (sea.woken ? 0 : 4) : 0, before = mem.shells[i] ?? 0, oil = oilFor(i, good), score = Math.round(sea.score * (sea.woken || !sea.home ? 1 : 1.2)), first = !allWon(mem);
    mem.shells[i] = before | now; mem.oil += oil; const best = good && score > (mem.best[i] ?? 0); if (best) mem.best[i] = score; if (good) mem.tries[i] = 0; keep(ctx);
    ctx.platform.event('level_end', { level: i + 1, won: good, boats: sea.home });
    hear(ctx, 'dawn', { volume: 0.6 }); view.dawn = true; void view.day.tween({ alpha: 1 }, 3); void this.moon.tween({ y: 470, alpha: 0 }, 1.6, 'in'); prepare(ctx, ['sun', 'shell-on', 'shell-off', 'can']);
    const s = ctx.world.spawn({ x: 120, y: 480, image: 'sun', layer: -18.5 }); s.alpha = 0; void s.tween({ y: 560, alpha: 1 }, 3, 'out');
    ctx.time.after(2.1, () => this.result(good, now, oil, score, best, all, first && allWon(mem)));
  }
  private result(good: boolean, now: number, oil: number, score: number, best: boolean, all: number, whole: boolean): void {
    const { ctx, w, mem, sea } = this, i = (this.setup as { night: number }).night, p = (this.over = new Panel(ctx, 60, 0.35)), y = -372;
    for (const a of this.hud.all) a.visible = false;
    p.plate(0, y, 680, 508, 'sheet'); p.text(good ? 40 : 40, y + 196, good ? (now & 2 ? w.allIn : w.won) : w.lost, 48, { color: PAL.amber, font: 'title', fit: 480 });
    p.picture(-262, y + 214, good ? 'mai-glad' : 'mai-calm', 150, 150, 6); p.text(40, y + 136, w.came(sea.home, all), 30, { color: PAL.cream, fit: 500 });
    if (good) [1, 2, 4].forEach((bit, k) => { const x = -200 + k * 200, on = !!(now & bit); p.picture(x, y + 62, 'shell-off', 76, 70); if (on) { const a = p.picture(x, y + 62, 'shell-on', 76, 70, 6); a.alpha = 0; a.scaleX = a.scaleY = 0.5; ctx.time.after(0.35 + k * 0.32, () => { if (!a.alive) return; void a.tween({ alpha: 1, scaleX: 1, scaleY: 1 }, 0.28, 'back'); hear(ctx, 'shell', { volume: 0.5, rate: 1 + k * 0.18 }); }); } p.text(x, y + 6, w.shells[k], 25, { color: on ? PAL.cream : '#8fa9cc', fit: 190 }); });
    else p.text(0, y + 48, w.loseMai[(mem.tries[i] ?? 0) % 3], 30, { color: PAL.cream, width: 560 });
    p.picture(-146, y - 48, 'can', 50); p.text(-112, y - 48, w.oil(oil), 30, { color: PAL.amber, align: 'left' }); p.text(196, y - 48, best && now ? `${w.score(score)}  ${w.best}` : w.score(score), 26, { color: PAL.foam, fit: 250 });
    const can = (Object.keys(PRICES) as Item[]).some((k) => mem.own[k] < PRICES[k].length && PRICES[k][mem.own[k]] <= mem.oil && (k !== 'horn' || isOpen(mem, 4)));
    p.text(0, y - 96, can ? w.can : good ? w.rock[i % 3] : w.rock[0], 25, { color: can ? PAL.amber : PAL.foam, fit: 600 });
    const quay = (): void => ctx.goto('wall', { end: whole });
    p.button(-222, y - 178, 208, 82, 'side', () => ctx.goto('play', this.setup), w.again, 27); p.button(0, y - 178, 208, 82, can ? 'main' : 'side', quay, w.wall, 28);
    p.button(222, y - 178, 208, 82, good && !can ? 'main' : 'side', () => { if (good && i < 11 && !whole) ctx.goto('play', { night: i + 1 }); else quay(); }, good && i < 11 ? w.next : w.close, 28); if (!good || i === 11) { const b = p.buttons.pop()!; for (const a of b.parts) p.drop(a); }
    p.first = can ? 1 : good && i < 11 ? 2 : 0; p.back = quay; ctx.platform.mayLeave(true);
  }
  private pause(): void {
    const { ctx, w } = this, p = new Panel(ctx, 60), wall = 'sea' in this.setup ? { long: true } : {}, close = (): void => { p.close(); this.over = null; ctx.platform.mayLeave(false); };
    p.veil('#040c1ea0'); p.plate(0, 0, 580, 760, 'sheet'); p.text(0, 300, w.pause, 52, { color: PAL.amber, font: 'title', fit: 500 });
    p.button(0, 196, 480, 96, 'main', close, w.resume, 38); p.button(0, 92, 480, 78, 'side', () => { p.close(); this.over = helpSheet(ctx, () => this.pause()); }, w.help, 29); switches(ctx, p, 0);
    p.button(0, -92, 480, 78, 'side', () => ctx.goto('play', this.setup), w.restart, 29); p.button(0, -184, 480, 78, 'side', () => ctx.goto('wall', wall), w.wall, 29); p.button(0, -276, 480, 78, 'side', () => ctx.goto('title'), w.home, 29);
    p.back = close; this.over = p; ctx.platform.mayLeave(true);
  }
}
