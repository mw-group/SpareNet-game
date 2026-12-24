// The small things that happen after some nights: three sentences, one after the other, with the echo in the middle.
import type { Actor, Ctx } from '../../../engine/api/core';
import { LOOKS, PAL, pic } from './art';
import { Echo } from './night';
import { VISITS, kept } from './stories';
import { load } from './state';
import { Page, write } from './ui';
import { GUESTS, langOf, say } from './words';

/** Where each thing stands from then on. */
const PLACE: Record<string, [x: number, y: number, size: number]> = { umbrella: [-284, -118, 0.9], letter: [-268, -214, 0.62], honey: [-330, -214, 0.66], door: [306, -108, 0.95], feather: [262, -196, 0.7], persimmon: [-216, -226, 0.55], bell: [322, 62, 0.7] };
/** The things that were left, around the rock. `but` stays away, because it is only just arriving. */
export function things(ctx: Ctx, at: number, but = ''): void {
  for (const n of kept(at)) { const p = PLACE[n]; if (!p || n === but) continue; const a = ctx.world.spawn({ x: p[0], y: p[1], image: pic(ctx, 'keep.' + n), layer: -6 }); a.scaleX = a.scaleY = p[2]; }
}

export class Visit {
  private echo: Echo; private page: Page; private at = -1; private age = 0; private since = 0; private words: { kill(): void }[] = [];
  private thing: Actor | null = null; private who: Actor[] = []; private rain: Actor[] = []; private next: Actor; private dawn: Actor | null = null;
  private rest = 0; private count = 0; private left = false;
  constructor(private ctx: Ctx, private no: number, private done: () => void) {
    const k = load(ctx), v = VISITS[no]; ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, 'valley'), layer: -60 }); things(ctx, k.at, v.keep); this.echo = new Echo(ctx, 0, 0, v.keep);
    this.page = new Page(ctx, 30).awake(); this.page.panel(0, -440, 680, 230, 'card'); this.next = ctx.world.spawn({ x: 296, y: -520, image: pic(ctx, 'more'), layer: 40 }); this.next.visible = false;
    if (no === 2) for (let i = 0; i < 46; i++) { const a = ctx.world.spawn({ x: ctx.random.range(-360, 360), y: ctx.random.range(-300, 640), layer: i % 3 ? -7 : 12, shape: { kind: 'rect', width: 3, height: 26, color: '#a9c4f0', radius: 1.5 } }); a.alpha = i % 3 ? 0.4 : 0.6; a.angle = -8; this.rain.push(a); }
    if (no === 28) { this.dawn = ctx.world.spawn({ x: 0, y: 0, layer: -50, shape: { kind: 'rect', width: 720, height: 1280, color: '#ff9f7a' } }); this.dawn.alpha = 0; }
    if (no === 23) this.echo.face(3);
    this.turn();
  }
  private guest(night: number, i: number, x: number, from: number, size = 0.8): Actor {
    const id = `${night}.${i}`; LOOKS[id] = GUESTS[night].who[i][1]; const a = this.ctx.world.spawn({ x: from, y: -110, image: pic(this.ctx, 'p.' + id), layer: 6 }); a.scaleY = size; a.scaleX = from < 0 ? size : -size; void a.tween({ x }, 1.1, 'out'); this.who.push(a); return a;
  }
  /** The thing comes in and stands where it will stay. */
  private bring(name: string, from: [number, number], seconds = 1): Actor { const p = PLACE[name], a = this.ctx.world.spawn({ x: from[0], y: from[1], image: pic(this.ctx, 'keep.' + name), layer: 7 }); a.scaleX = a.scaleY = p[2] * 1.25; void a.tween({ x: p[0], y: p[1] }, seconds, 'out'); this.thing = a; return a; }
  /** Writes a sentence. Chinese and Japanese that need two lines are broken after a mark, not wherever the line is full. */
  private sentence(text: string): Actor {
    const { ctx } = this, one = (t: string): Actor => write(ctx, 0, -432, t, 33, PAL.ink, 40, { wrap: 620 }); if (langOf(ctx) === 'en' || text.length < 19) return one(text);
    const cuts = [...text].map((c, i) => ('。，、：」”'.includes(c) && !'。，」”'.includes(text[i + 1] ?? '。') ? i + 1 : 0)).filter((i) => i > 3 && i < text.length - 3).sort((a, b) => Math.abs(a - text.length / 2) - Math.abs(b - text.length / 2)), at = cuts[0] ?? 0;
    return one(at ? text.slice(0, at) + '\n' + text.slice(at) : text);
  }
  /** The next sentence, and what begins with it. */
  private turn(): void {
    const { ctx, no, echo } = this, v = VISITS[no]; this.at++; this.since = 0; this.count = 0; this.rest = 0.5;
    if (this.at >= v.lines.length) { if (!this.left) { this.left = true; this.done(); } return; }
    for (const a of this.words) a.kill(); this.words = [this.sentence(say(v.lines[this.at], langOf(ctx)))]; this.next.visible = false; if (this.at) ctx.audio.play('page', { volume: 0.5 }); const n = this.at;
    if (no === 2) { if (n === 0) this.bring('umbrella', [-430, 60], 1.4); if (n === 1) echo.face(2, 1.6); if (n === 2) echo.face(4); }
    if (no === 5) {
      if (n === 0) { this.guest(4, 0, -262, -460); this.guest(5, 0, 262, 460); ctx.time.after(1, () => { ctx.audio.play('v1', { volume: 0.5 }); ctx.audio.play('v2', { volume: 0.4 }); }); }
      if (n === 1) { echo.face(2); echo.move('shake'); }
      if (n === 2) { echo.face(4); echo.move('dance'); [0, 0.16, 0.32, 0.6, 0.76].forEach((t, i) => ctx.time.after(t, () => ctx.audio.play(i % 2 ? 'e1' : 'e5', { volume: 0.5 }))); }
    }
    if (no === 7) { if (n === 0) { const a = this.bring('letter', [430, 330], 1.5); a.angle = -200; void a.tween({ angle: 0 }, 1.5, 'out'); } if (n === 1) { void this.thing!.tween({ x: 0, y: 330, scaleX: 1.7, scaleY: 1.7 }, 0.6, 'in-out'); echo.move('nod'); } if (n === 2) echo.face(4); }
    if (no === 10) {
      if (n === 0) this.bring('honey', [-440, -214]);
      if (n === 1) { const b = ctx.world.spawn({ x: -330, y: -170, image: pic(ctx, 'bee'), layer: 8 }), [ex, ey] = echo.ear(-1); void b.tween({ x: -200, y: 330 }, 0.8, 'in-out').then(() => { if (b.alive) void b.tween({ x: ex, y: ey }, 0.8, 'in-out'); }); echo.face(2, 1.6); }
      if (n === 2) echo.face(4);
    }
    if (no === 13) { if (n === 0) this.bring('door', [450, -108], 1.3); if (n === 1) { echo.move('lean'); for (const t of [0.3, 0.6]) ctx.time.after(t, () => ctx.audio.play('dull', { volume: 0.9 })); } if (n === 2) { echo.face(4); echo.move('hop'); ctx.audio.play('e0', { volume: 0.6 }); } }
    if (no === 16) { if (n === 0) this.guest(16, 0, 250, 460, 0.95); if (n === 1) echo.face(1); if (n === 2) { const g = this.who[0]; g.scaleX = Math.abs(g.scaleX); void g.tween({ x: 480 }, 1.6, 'in'); this.bring('feather', [250, 40], 2); echo.face(0); echo.move('bow'); } }
    if (no === 19) { if (n === 0) this.bring('persimmon', [-430, -226], 0.9); if (n === 1) echo.face(4, 1.8); if (n === 2) echo.face(0); }
    if (no === 21) {
      if (n === 0) { echo.face(2, 1.8); [2, 4, 5, 4, 2, 1].forEach((t, i) => ctx.time.after(0.3 + i * 0.3, () => ctx.audio.play('e' + t, { volume: 0.14 }))); }
      if (n === 1) { const [ex, ey] = echo.ear(1), f = ctx.world.spawn({ x: -430, y: 560, image: pic(ctx, 'keep.flower'), layer: 8 }); f.scaleX = f.scaleY = 0.8; this.thing = f; void f.tween({ x: ex, angle: 360 }, 2, 'out'); void f.tween({ y: ey }, 2, 'in-out'); }
      if (n === 2) { echo.face(4); ctx.audio.play('right', { volume: 0.5 }); }
    }
    if (no === 25) { if (n === 0) this.bring('bell', [430, 200], 1.2); if (n === 1) echo.face(1); if (n === 2) { echo.face(4); echo.move('hop'); } }
    if (no === 28) { if (n === 1) echo.face(1); if (n === 2) echo.face(2); }
  }
  /** What goes on while a sentence is read. */
  private go(dt: number): void {
    const { ctx, no, at: n, echo } = this; this.rest -= dt; for (const a of this.rain) { a.y -= dt * 900; a.x -= dt * 120; if (a.y < -330) { a.y = 660; a.x = ctx.random.range(-340, 420); } }
    if (this.dawn) this.dawn.alpha = Math.min(0.2, this.age * 0.02);
    if (no === 19 && n === 2 && this.thing) { const x = -216 * Math.cos(this.since * 1.3); this.thing.x = x; this.thing.y = -226; this.thing.angle = -(x + 216) * 1.6; }
    if (this.rest > 0) return; const c = this.count++, sing = (i: number, volume: number): void => ctx.audio.play('e' + i, { volume }); this.rest = 99;
    if (no === 2 && n === 2 && c < 12) { sing(Math.floor(ctx.random.next() * 6), 0.3); this.rest = ctx.random.range(0.18, 0.5); }
    if (no === 10 && n === 2 && c < 5) { sing([1, 0, 2, 0, 1][c], 0.16); this.rest = 0.45; }
    if (no === 23 && n < 2 && c < 7) { sing([5, 1, 5, 2, 3, 1, 0][c], 0.35); this.rest = 0.5; }
    if (no === 16 && n === 1 && c < 6) {
      if (c % 2) { echo.move('nod'); sing(4, 0.6); } else { const g = this.who[0], y = g.y; ctx.audio.play('v4', { volume: 0.6 }); void g.tween({ y: y + 14 }, 0.1).then(() => { if (g.alive) void g.tween({ y }, 0.15); }); }
      this.rest = 0.62;
    }
    if (no === 25 && n === 1 && c < 4) { if (c % 2) { ctx.audio.play('star1', { volume: 0.5 }); const b = this.thing!; void b.tween({ angle: 14 }, 0.1).then(() => { if (b.alive) void b.tween({ angle: 0 }, 0.5, 'bounce'); }); } else sing(c ? 2 : 0, 0.6); this.rest = 0.7; }
  }
  update(dt: number): void {
    this.age += dt; this.since += dt; this.echo.update(dt); this.go(dt); if (this.since < 0.7 || this.left) return;
    this.next.visible = true; this.next.y = -520 + Math.sin(this.age * 5) * 4; const { input } = this.ctx;
    if (input.pointer.pressed || input.pressed('ok') || input.pressed('shout') || input.pressed('hear') || input.pressed('lamp')) this.turn();
  }
  kill(): void { this.page.kill(); }
}
