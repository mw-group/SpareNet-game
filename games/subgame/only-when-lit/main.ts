// Only When Lit: one beam is oar and alarm clock at once. Boats row only while they are lit, and so do the sleeping rocks wake.
//
// sea.ts is the law of the sea and knows no pictures, nights.ts the twelve nights and all numbers (check.mjs plays them),
// view.ts shows the sea, play.ts one night, wall.ts the quay with the nights and the workbench, store.ts what is
// remembered, words.ts all texts, art.ts and brush.ts all pictures, ui.ts the buttons.
import { defineGame, type Actor, type Ctx } from '../../../engine/api/core';
import { FILES, PAL } from './art';
import { FONTS, STYLE } from './look';
import { Play, type Setup } from './play';
import { Sea, off } from './sea';
import { helpSheet, music } from './sheets-ui';
import { MUSIC, SOUNDS, hear } from './sounds';
import { memory, nextNight } from './store';
import { Panel, dress } from './ui';
import { LAMP, View, ready } from './view';
import { Wall } from './wall';
import { TEXT, langOf } from './words';

const open = (ctx: Ctx): void => { dress(ctx, STYLE, (c) => hear(c, 'tap', { volume: 0.6 })); music(ctx); ctx.audio.loop('sea', { volume: 0.12 }); };
let now: { update(dt: number): void } | null = null;

/** The first page: the light sweeps over the name, and only what is lit can be read well. Finger and mouse steer it. */
class Title {
  private panel: Panel;
  private over: Panel | null = null;
  private view: View;
  private sea: Sea;
  private letters: { a: number; lit: Actor; glow: number }[] = [];
  private idle = 9;
  private last = { x: 0, y: 0 };
  private ctx: Ctx;
  constructor(ctx: Ctx) {
    this.ctx = ctx; const lang = langOf(ctx), w = TEXT[lang], mem = memory(ctx), begun = Object.keys(mem.shells).length > 0; ready(ctx);
    this.sea = new Sea({ speed: 80, need: 3, horns: 0 }, { night: { boats: { row: 3, dinghy: 3 }, rocks: { stone: 1, twin: 1 }, seconds: 99999, quota: 1 }, seed: 5 });
    this.sea.boats.forEach((b, i) => { b.at = 0; b.a = [205, 345, 178, 300, 307, 314][i]; b.got = [6, 9, 3, 2, 2, 2][i]; }); this.sea.rocks.forEach((r, i) => { r.a = i ? 326 : 224; r.f = 0.8; });
    this.view = new View(ctx, this.sea);
    const units = lang === 'en' ? w.title.split(' ') : [...w.title], size = lang === 'zh' ? 150 : lang === 'ja' ? 104 : 112, gap = lang === 'en' ? 26 : 8;
    const mk = (text: string, s: number, color: string, layer: number): Actor => ctx.world.spawn({ x: 0, y: 0, text: { text, size: s, font: 'title', color, ...(layer > 30 ? { shadow: { color: '#ffb84a', blur: 14 } } : { outline: { color: '#0b1a35', width: 6 } }) }, layer });
    const wide = units.map((u) => { const a = mk(u, size, '#fff', 30), q = a.width; a.kill(); return q; }), sum = wide.reduce((p, q) => p + q, 0) + gap * (units.length - 1), k = Math.min(1, 640 / sum); let x = (-sum * k) / 2;
    units.forEach((u, i) => { const X = x + (wide[i] * k) / 2, y = 392 + Math.sin((i / Math.max(1, units.length - 1)) * Math.PI) * 26, d = mk(u, size * k, '#3f659c', 30), l = mk(u, size * k, '#fff0c0', 31); for (const a of [d, l]) { a.x = X; a.y = y; } l.alpha = 0; this.letters.push({ a: ((Math.atan2(y - LAMP.y, X - LAMP.x) * 180) / Math.PI + 360) % 360, lit: l, glow: 0 }); x += (wide[i] + gap) * k; });
    const p = (this.panel = new Panel(ctx, 40, 0.2)); const line = p.text(0, 276, w.line, 30, { color: PAL.cream, fit: 600 }); p.plate(0, 276, line.width + 50, 60, 'strip');
    p.button(0, -396, 420, 112, 'main', () => { hear(ctx, 'lamp', { volume: 0.6 }); if (!begun) ctx.goto('play', { night: 0 }); else { const n = nextNight(mem); if (n >= 0) ctx.goto('play', { night: n }); else ctx.goto('wall', {}); } }, begun ? w.go : w.start, 46);
    p.button(-112, -514, 212, 80, 'side', () => ctx.goto('wall', {}), w.wall, 30); p.button(112, -514, 212, 80, 'side', () => { this.over = helpSheet(ctx, () => { this.over = null; }); }, w.help, 30);
  }
  update(dt: number): void {
    const { ctx, sea } = this, p = ctx.input.pointer;
    if (this.over) this.over.update(dt); else this.panel.update(dt);
    if (now !== this) return;
    this.idle += dt; if (!this.over && (p.down || (ctx.input.device === 'keys' && Math.hypot(p.x - this.last.x, p.y - this.last.y) > 2)) && !this.panel.hit(p.x, p.y)) { this.idle = 0; sea.aim = (Math.atan2(p.y - LAMP.y, p.x - LAMP.x) * 180) / Math.PI; } this.last = { x: p.x, y: p.y };
    if (this.idle > 2.5) sea.aim = 90 + Math.sin(ctx.time.now * 0.55) * 62;
    sea.step(Math.min(dt, 0.05)); sea.news.length = 0; for (const b of sea.boats) if (b.state !== 'coming' || b.got > b.need * 0.8) { b.state = 'coming'; b.got = 1; } for (const r of sea.rocks) if (r.mood !== 'sleep' || r.count > 1.5) { r.count = 0; r.mood = 'sleep'; }
    this.view.update(dt);
    for (const l of this.letters) { const on = off(l.a, sea.beam) < 14; l.glow = on ? Math.min(1, l.glow + dt * 5) : Math.max(0.12, l.glow - dt * 0.28); l.lit.alpha = l.glow; }
  }
}
type Data = Setup | object | undefined;
export default defineGame({
  screen: { width: 720, height: 1280, orientation: 'portrait' },
  assets: { images: Object.fromEntries(FILES.map((n) => [n, `img/${n}.png`])), fonts: FONTS, sounds: SOUNDS, music: MUSIC },
  // In the order of a gamepad's buttons: A, X, B, Y, RB.
  actions: {
    turn: { kind: 'stick', label: '+', keys: 'both' }, move: { kind: 'stick', label: '+', keys: 'both' }, ok: { kind: 'button', label: 'A', keys: ['Space', 'Enter', 'NumpadEnter'] }, x: { kind: 'button', label: 'X', keys: ['KeyX'] }, back: { kind: 'button', label: 'B', keys: ['Backspace'] },
    y: { kind: 'button', label: 'Y', keys: ['KeyY'] }, fine: { kind: 'button', label: 'RB', keys: ['ShiftLeft', 'ShiftRight'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
  },
  start: 'title',
  scenes: {
    title: { controls: 'none', enter(ctx) { open(ctx); now = new Title(ctx); }, update(_, dt) { now?.update(dt); }, leave() { now = null; } },
    wall: { controls: 'none', enter(ctx, data: Data) { open(ctx); now = new Wall(ctx, (data as object | undefined) ?? {}); }, update(_, dt) { now?.update(dt); }, leave() { now = null; } },
    play: { controls: 'none', enter(ctx, data: Data) { open(ctx); now = new Play(ctx, (data as Setup | undefined) ?? { night: 0 }); }, update(_, dt) { now?.update(dt); }, leave() { now = null; } },
  },
});
