// The bare board: up to twelve pegs, films to pop, bubbles to blow, an easel to keep things, and riddles for others.
import type { Actor, Ctx, UIInput } from '../../../engine/api/core';
import { LIGHTS, PAL, prepare, small } from './art';
import { filmOf, type Dot, type Spot } from './film';
import { SIDE, type Setup } from './play';
import { helpSheet, musicButton } from './sheets-ui';
import { hear } from './sounds';
import { decode, encode, gifts, keep, memory, type Kept, type Memory } from './store';
import { Table } from './table';
import { Panel, type Button } from './ui';
import { Glass } from './view';
import { TEXT, langOf, type Words } from './words';

let serial = 0;
export class Free {
  private glass: Glass;
  private table: Table;
  private hud: Panel;
  private over: Panel | null = null;
  private strip: Panel | null = null;
  private field: UIInput | null = null;
  private words: Words;
  private mem: Memory;
  private count: Actor;
  private shown = -1;
  private tools: Button[] = [];
  private lamp!: Button;
  private reel: { steps: Spot[][]; t: number } | null = null;
  private show: { kept: Kept; t: number; at: number } | null = null;
  /** Pegs chosen to be taken away for a riddle. */
  private picked: { dot: Dot; ring: Actor }[] | null = null;
  private idle = 0;
  private ctx: Ctx;
  constructor(ctx: Ctx, data: { answer?: { nailed: Spot[]; own: Spot[] } }) {
    this.ctx = ctx; this.words = TEXT[langOf(ctx)]; this.mem = memory(ctx);
    const { words: w, mem } = this, g = gifts(mem), kept: Kept = data.answer ? { pegs: [...data.answer.nailed, ...data.answer.own], air: [], light: 0 } : (mem.free ?? { pegs: [[4, 3], [12, 3], [8, 10]], air: [], light: 1 });
    prepare(ctx, ['desk', 'board', 'peg-own', 'peg-nailed', 'basin', 'tray', 'glow', 'cursor', 'straw']);
    ctx.world.spawn({ x: 0, y: 0, image: 'desk', size: { width: 1720, height: 968 }, layer: -9 }); ctx.world.spawn({ x: 0, y: -4, image: 'board', layer: 0 });
    this.glass = new Glass(ctx, 0, 0, 3); this.glass.light = kept.light;
    ctx.world.spawn({ x: -SIDE, y: 84, image: 'tray', layer: 1 }); ctx.world.spawn({ x: -SIDE, y: -152, image: 'basin', layer: 1 });
    this.table = new Table(ctx, this.glass, { own: g.pegs, tray: (i) => ({ x: -SIDE - 28 + (i % 6) * 5 - Math.floor(i / 6) * 3, y: 96 - Math.floor(i / 6) * 8 }), dropped: () => this.store(), popped: () => this.store() });
    this.load(kept);
    const h = (this.hud = new Panel(ctx, 20, 0.1)), y = (i: number): number => 232 - i * 52;
    h.button(-SIDE, 232, 148, 46, 'side', () => { this.store(); ctx.goto('window'); }, w.window, 21);
    this.count = h.text(-SIDE, 152, '', 19, { color: PAL.ink });
    h.spot(-SIDE, -150, 150, 112, () => this.dip()); h.text(-SIDE, -224, w.dip, 20, { color: PAL.ink, fit: 150 });
    [w.popper, w.straw].forEach((t, i) => this.tools.push(h.button(-SIDE + (i ? 38 : -38), 8, 74, 46, 'side', () => { if (i && !g.straw) { this.say(w.soon(w.straw)); return; } this.table.blowing = !!i; this.tool(); this.say(i ? w.blowHint : ''); }, t, 19)));
    this.tool();
    h.button(SIDE, y(0), 148, 46, 'side', () => this.pause(), w.pause, 20);
    h.button(SIDE, y(1), 148, 46, 'side', () => this.easel(), w.easel, 20);
    h.button(SIDE, y(2), 148, 46, 'side', () => { this.table.drop(); this.reel = { steps: [], t: 0 }; this.show = null; this.say(w.filming, 10); }, w.film, 20);
    h.button(SIDE, y(3), 148, 46, 'side', () => void ctx.platform.photo({ rect: { x: -320, y: -252, width: 640, height: 500 }, name: 'soap' }), w.photo, 20);
    this.lamp = h.button(SIDE, y(4), 148, 46, 'dark', () => { this.glass.light = (this.glass.light + 1) % LIGHTS.length; this.lit(); this.store(); }, w.lights[0], 20); this.lit();
    h.button(SIDE, y(5.4), 148, 46, 'side', () => { if (g.riddle) this.choose(); else this.say(w.soon(w.riddle)); }, w.riddle, 20);
    h.button(SIDE, y(6.4), 148, 46, 'side', () => this.enter(), w.codeAsk, 20);
    h.button(SIDE, y(7.8), 148, 46, 'side', () => { this.over = helpSheet(ctx, true, () => { this.over = null; }); }, w.help, 20);
    if (data.answer) this.say(w.replied, 5);
    ctx.platform.event('level_start', { level: 0 });
  }
  private lit(): void { this.lamp.parts[1].setText(this.words.lights[this.glass.light]); }
  private tool(): void { this.tools.forEach((b, i) => { for (const a of b.parts) a.alpha = (i === 1) === this.table.blowing ? 1 : 0.5; }); }
  private say(text: string, seconds = 4): void { this.strip?.close(); this.strip = null; if (!text) return; const p = (this.strip = new Panel(this.ctx, 22, 0)), t = p.text(0, -218, text, 21, { color: '#fff6dc', fit: 580 }); p.plate(0, -218, t.width + 40, 36, 'glass'); this.ctx.time.after(seconds, () => { if (this.strip === p) { p.close(); this.strip = null; } }); }
  private load(k: Kept): void {
    this.table.most = Math.max(gifts(this.mem).pegs, k.pegs.length); this.table.set([], k.pegs, true);
    for (const [x, y, r] of k.air) { const j = this.table.film.joins().find((q) => Math.hypot(q.x - x, q.y - y) < 0.6); if (j) j.air = r; }
    this.glass.light = k.light; if (this.lamp) this.lit();
  }
  private now(): Kept { const f = this.table.film; return { pegs: this.table.spots, light: this.glass.light, air: f.joints.filter((j) => j.air).map((j): [number, number, number] => [+j.x.toFixed(2), +j.y.toFixed(2), +(j.air ?? 0).toFixed(2)]) }; }
  private store(): void { this.mem.free = this.now(); keep(this.ctx); }
  private dip(): void { this.show = null; this.table.dip(); }
  // ───────── The easel ─────────
  private easel(): void {
    const { ctx, words: w, mem } = this, p = new Panel(ctx, 60), close = (): void => { p.close(); this.over = null; };
    this.store();
    p.veil('#1a242c80'); p.plate(0, 0, 640, 430, 'sheet'); p.text(0, 172, w.easel, 32, { color: PAL.ink, font: 'title' });
    if (!mem.easel.length) p.text(0, 40, w.easelEmpty, 20, { color: PAL.dim, width: 500 });
    mem.easel.forEach((k, i) => {
      const x = (i % 6 - 2.5) * 98, y = 52, name = `easel-${++serial}`; small(ctx, name, filmOf([], k.pegs), k.light);
      const parts = [p.keep(ctx.world.spawn({ x, y, shape: { kind: 'rect', width: 88, height: 116, color: '#26343f', radius: 8 }, layer: 63 })), p.picture(x, y, name, 80, 105, 4)];
      if (k.steps) parts.push(p.text(x, y - 74, '10 s', 17, { color: PAL.coral }));
      p.spot(x, y, 90, 118, () => { close(); this.load(k); this.show = k.steps ? { kept: k, t: 0, at: 0 } : null; this.store(); }, parts);
    });
    p.first = p.buttons.length; p.button(-120, -160, 220, 54, 'main', () => { this.hang(this.now()); close(); this.easel(); }, w.put, 20); p.button(120, -160, 200, 54, 'side', close, w.close, 20);
    p.back = close; this.over = p;
  }
  private hang(k: Kept): void { const { mem } = this; mem.easel.push(k); if (mem.easel.length > 6) { mem.easel.shift(); this.say(this.words.full); } keep(this.ctx); hear(this.ctx, 'near', { volume: 0.6 }); }
  // ───────── Riddles ─────────
  private choose(): void {
    const { ctx, words: w, table } = this;
    table.drop();
    if (table.own.length < 4 || !filmOf([], table.spots).joins().length) { this.say(w.needPegs); return; }
    this.picked = []; table.dip(); this.show = null;
    const p = new Panel(ctx, 40, 0.3), stop = (): void => { for (const q of this.picked ?? []) q.ring.kill(); this.picked = null; p.close(); this.over = null; };
    p.plate(0, -222, 600, 58, 'glass'); p.text(-285, -222, w.take, 20, { color: '#fff6dc', align: 'left', fit: 270 });
    p.button(75, -222, 170, 44, 'main', () => { const n = this.picked!; if (!n.length) { hear(ctx, 'tap'); p.text(0, -180, w.takeNone, 20, { color: '#ffd9a0' }); return; } const own = n.map((q): Spot => [q.dot.x, q.dot.y]), rest = table.own.filter((d) => !n.some((q) => q.dot === d)).map((d): Spot => [d.x, d.y]); stop(); this.code(encode(rest, own)); }, w.takeGo, 20);
    p.button(225, -222, 110, 44, 'side', stop, w.back, 19); p.back = stop; this.over = p;
  }
  private pickAt(x: number, y: number): void {
    const { table, glass, picked } = this, d = table.own.map((q) => ({ q, r: Math.hypot(glass.x(q.x) - x, glass.y(q.y) + 4 - y) })).sort((a, b) => a.r - b.r)[0];
    if (!d || d.r > 34 || !picked) return;
    const had = picked.findIndex((q) => q.dot === d.q);
    if (had >= 0) { picked[had].ring.kill(); picked.splice(had, 1); hear(this.ctx, 'lift'); return; }
    if (picked.length >= 3 || table.own.length - picked.length <= 2) { hear(this.ctx, 'lift', { volume: 0.4 }); return; }
    const ring = this.ctx.world.spawn({ x: glass.x(d.q.x), y: glass.y(d.q.y), image: 'cursor', size: { width: 54, height: 54 }, layer: 9 }); picked.push({ dot: d.q, ring }); hear(this.ctx, 'peg');
  }
  private code(text: string): void {
    const { ctx, words: w } = this, p = new Panel(ctx, 60), shut = (): void => { this.field?.remove(); this.field = null; p.close(); this.over = null; };
    p.veil('#1a242c80'); p.plate(0, 0, 580, 300, 'sheet'); p.text(0, 104, w.code, 30, { color: PAL.ink, font: 'title' }); p.text(0, 48, w.codeLine, 20, { color: PAL.dim, width: 500 });
    this.field = ctx.ui.input({ anchor: 'center', dy: -20, width: 420, height: 50, size: 26, value: text, max: 40, color: PAL.ink, background: '#ffffff' });
    p.button(-120, -100, 220, 54, 'side', () => { shut(); this.start(text); }, w.open, 20); p.button(120, -100, 220, 54, 'main', shut, w.close, 21); p.first = 1; p.back = shut; this.over = p;
  }
  private enter(): void {
    const { ctx, words: w } = this, p = new Panel(ctx, 60), shut = (): void => { this.field?.remove(); this.field = null; p.close(); this.over = null; };
    p.veil('#1a242c80'); p.plate(0, 60, 580, 270, 'sheet'); p.text(0, 148, w.codeAsk, 30, { color: PAL.ink, font: 'title' });
    const note = p.text(0, 44, '', 20, { color: PAL.coral }), go = (): void => { const t = this.field?.value ?? ''; if (!decode(t)) { note.setText(w.codeBad); return; } shut(); this.start(t); };
    this.field = ctx.ui.input({ anchor: 'center', dy: 92, width: 420, height: 50, size: 26, value: '', max: 40, color: PAL.ink, background: '#ffffff', onEnter: go });
    p.button(-120, -18, 220, 54, 'side', shut, w.close, 20); p.button(120, -18, 220, 54, 'main', go, w.open, 21); p.first = 1; p.back = shut; this.over = p;
  }
  private start(text: string): void { const r = decode(text); if (!r) return; this.store(); if (r.answer) this.ctx.goto('free', { answer: r }); else this.ctx.goto('play', { sheet: 0, riddle: { nailed: r.nailed, own: r.own } } satisfies Setup); }
  private pause(): void {
    const { ctx, words: w } = this, p = new Panel(ctx, 70), close = (): void => { p.close(); this.over = null; ctx.platform.mayLeave(false); };
    this.table.drop(); this.store();
    p.veil('#1a242c80'); p.plate(0, 0, 420, 360, 'sheet'); p.text(0, 132, w.pause, 34, { color: PAL.ink, font: 'title', fit: 370 }); p.text(0, 94, w.leave, 19, { color: PAL.dim, fit: 370 });
    p.button(0, 40, 310, 58, 'main', close, w.resume, 24); p.button(-80, -24, 150, 50, 'side', () => { this.table.clear(); this.store(); close(); }, w.clear, 20); musicButton(ctx, p, 80, -24, 150, 50);
    p.button(0, -84, 310, 50, 'side', () => ctx.goto('window'), w.window, 20); p.button(0, -140, 310, 46, 'side', () => ctx.goto('title'), w.home, 21); p.back = close; this.over = p; ctx.platform.mayLeave(true);
  }
  update(dt: number): void {
    const { ctx, table } = this, { input } = ctx, p = input.pointer;
    if (this.over) { if (this.picked && p.pressed && !this.over.hit(p.x, p.y)) this.pickAt(p.x, p.y); this.over.update(dt); }
    else {
      this.hud.touch(dt);
      if (p.pressed && !this.hud.hit(p.x, p.y)) { this.show = null; table.press(p.x, p.y); }
      if (!table.hand && input.pressed('pause')) { this.pause(); return; }
      if (!table.hand && input.pressed('back')) { this.store(); ctx.goto('window'); return; }
      if (!table.hand && input.pressed('dip')) this.dip();
      if (!table.hand && input.pressed('blow')) this.tools[table.blowing ? 0 : 1].fn();
      table.control(dt);
    }
    const r = this.reel; if (r) { r.t += dt; if (r.t >= r.steps.length * 0.1) r.steps.push(table.own.map((q): Spot => [+q.x.toFixed(1), +q.y.toFixed(1)])); if (r.t >= 10) { this.reel = null; this.hang({ ...this.now(), steps: r.steps }); this.easel(); } }
    const s = this.show; if (s?.kept.steps && !this.over) { s.t += dt; const i = Math.floor(s.t * 10) % s.kept.steps.length, to = s.kept.steps[i]; if (i !== s.at) { s.at = i; if (to.length !== table.own.length) table.set([], to); else to.forEach(([x, y], k) => { const q = table.own[k]; q.x = x; q.y = y; }); } }
    table.update(dt);
    const n = Math.max(0, table.left); if (n !== this.shown) { this.shown = n; this.count.setText(n ? this.words.pegs(n) : this.words.noSpare); }
    if ((this.idle += dt) > 5) { this.idle = 0; if (!this.show && !this.reel && !table.hand) this.store(); }
  }
  leave(): void { this.field = null; if (this.table.hand) this.table.drop(); }
}
