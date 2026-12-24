// One Rope, Five Bells: one button pulls five pendulums at once; the moment decides which of them climbs until it rings.
//
// bells.ts is the law of the tower and knows no pictures, days.ts the twelve days and the long one (check.mjs plays them),
// view.ts shows the tower, play.ts everything that happens in it, street.ts the houses with their windows, store.ts what
// is remembered, words.ts all texts, art.ts and brush.ts all pictures, sound-make.py all sounds, ui.ts the buttons.
import { defineGame, type Actor, type Ctx } from '../../../engine/api/core';
import { FILES, PAL, prepare } from './art';
import { Ringer, Tower } from './bells';
import { FONTS, STYLE } from './look';
import { Play, type Setup } from './play';
import { helpSheet } from './sheets-ui';
import { SOUNDS, hear } from './sounds';
import { lights, memory, nextDay } from './store';
import { Street } from './street';
import { Panel, dress } from './ui';
import { BellLook } from './view';
import { TEXT, langOf } from './words';

const open = (ctx: Ctx): void => { dress(ctx, STYLE, (c) => hear(c, 'tap', { volume: 0.6 })); };
let now: { update(dt: number): void } | null = null;

/** The first page: five bells that ring softly by themselves, and anybody may pull the rope. */
class Title {
  private panel: Panel;
  private over: Panel | null = null;
  private tower = new Tower(0.75);
  private bells: BellLook[];
  private ringer = new Ringer();
  private rope: Actor;
  private tao: Actor;
  private tug = 0;
  private hand = 0;
  private ctx: Ctx;
  constructor(ctx: Ctx) {
    this.ctx = ctx; const lang = langOf(ctx), w = TEXT[lang], mem = memory(ctx), n = nextDay(mem), begun = lights(mem) > 0; prepare(ctx, ['sky-evening', 'street', 'rope', 'tao-stand', 'tao-pull']); ctx.audio.loop('wind', { volume: 0.2 }); ctx.platform.mayLeave(true);
    ctx.world.spawn({ x: 0, y: 0, image: 'sky-evening', size: { width: 720, height: 1280 }, layer: -20 }); ctx.world.spawn({ x: 0, y: -525, image: 'street', layer: -10 });
    ctx.world.spawn({ x: 0, y: 622, shape: { kind: 'rect', width: 760, height: 46, color: PAL.ink }, layer: -7 }); ctx.world.spawn({ x: 0, y: 624, shape: { kind: 'rect', width: 760, height: 30, color: '#b06a3a' }, layer: -6.9 });
    this.bells = [4, 3, 2, 1, 0].map((i, k) => new BellLook(ctx, i, { x: [-236, -62, 84, 202, 300][k], y: 604 }, 1, -6)).reverse();
    this.rope = ctx.world.spawn({ x: -268, y: 60, image: 'rope', size: { width: 18, height: 1090 }, layer: -8 }); this.tao = ctx.world.spawn({ x: -270, y: -400, image: 'tao-stand', layer: 2 });
    const size = { zh: 158, ja: 108, en: 112 }[lang]; w.title.forEach((t, k) => { const mk = (dx: number, dy: number, color: string, layer: number): Actor => { let a = ctx.world.spawn({ x: 20 + dx, y: 224 - k * size * 1.16 + dy, text: { text: t, size, font: 'title', color, ...(layer > 30 ? { outline: { color: PAL.ink, width: 12 } } : { outline: { color: PAL.ink, width: 16 } }) }, layer }); if (a.width > 650) { const s = 650 / a.width; a.scaleX = a.scaleY = s; } return a; }; mk(0, -9, PAL.ink, 30); mk(0, 0, k ? PAL.gold : PAL.cream, 31); });
    const p = (this.panel = new Panel(ctx, 40, 0.2)), t = p.text(0, 224 - size * 1.16 - size * 0.62 - 56, w.line, 30, { color: PAL.cream, width: 600 }); p.plate(0, t.y, t.width + 50, t.height + 32, 'strip');
    p.button(80, -290, 440, 122, 'main', () => { if (!begun) ctx.goto('play', { day: 0 }); else if (n >= 0) ctx.goto('play', { day: n }); else ctx.goto('street'); }, begun ? w.go : w.start, 50); p.button(-36, -424, 208, 88, 'side', () => ctx.goto('street'), w.street, 31); p.button(196, -424, 208, 88, 'side', () => { this.over = helpSheet(ctx, () => { this.over = null; }); }, w.help, 31);
  }
  update(dt: number): void {
    const { ctx, tower: t } = this, p = ctx.input.pointer; if (!this.over && p.pressed && !this.panel.hit(p.x, p.y)) { t.pull(); this.tug = 0.32; this.hand = 6; hear(ctx, 'pull', { volume: 0.3 }); }
    if (this.over) this.over.update(dt); else this.panel.update(dt); if (now !== this) return;
    this.hand -= dt; if (this.hand < 0 && this.ringer.now(t, [1, 3], 0.5) && Math.max(t.bells[1].high, t.bells[3].high) < 1.12) { t.pull(); this.tug = 0.32; }
    t.step(Math.min(dt, 0.1)); for (const n of t.news.splice(0)) if (n.what === 'ring') hear(ctx, `ring${n.bell + 1}`, { volume: 0.22 });
    this.tug = Math.max(0, this.tug - dt); const k = Math.sin((this.tug / 0.32) * Math.PI); this.rope.y = 60 - k * 18; this.tao.y = -400 + k * -12 + (this.tug > 0 ? 8 : 0); this.tao.setImage(this.tug > 0 ? 'tao-pull' : 'tao-stand'); t.bells.forEach((b, i) => this.bells[i].show(b.x, t.time - b.rang < 0.45, dt));
  }
}
type Data = Setup | object | undefined;
export default defineGame({
  screen: { width: 720, height: 1280, orientation: 'portrait' },
  assets: { images: Object.fromEntries(FILES.map((n) => [n, `img/${n}.png`])), fonts: FONTS, sounds: SOUNDS },
  // In the order of a gamepad's buttons: A, X, B.
  actions: { move: { kind: 'stick', label: '+', keys: 'both' }, ok: { kind: 'button', label: 'A', keys: ['Space', 'Enter', 'NumpadEnter'] }, x: { kind: 'button', label: 'X', keys: ['KeyX'] }, back: { kind: 'button', label: 'B', keys: ['Backspace'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] } },
  start: 'title',
  scenes: {
    title: { controls: 'none', enter(ctx) { open(ctx); now = new Title(ctx); }, update(_, dt) { now?.update(dt); }, leave() { now = null; } },
    street: { controls: 'none', enter(ctx) { open(ctx); now = new Street(ctx); }, update(_, dt) { now?.update(dt); }, leave() { now = null; } },
    play: { controls: 'none', enter(ctx, data: Data) { open(ctx); now = new Play(ctx, (data as Setup | undefined) ?? { day: 0 }); }, update(_, dt) { now?.update(dt); }, leave() { now = null; } },
  },
});
