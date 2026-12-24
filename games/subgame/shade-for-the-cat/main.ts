// Shade for the Cat: the sun walks, the cat sleeps, and whatever the neighbours lend throws a shadow for a while.
//
// yard.ts is the law of sun, shadows and stacked things and knows no pictures, days.ts the twelve days and the endless nap,
// five.ts twenty riddles (found by five-make.mjs), check.mjs plays them all with made-up players, view.ts paints the yard,
// play.ts is everything that happens in it, line.ts the washing line and the riddles, sheets-ui.ts help and album, store.ts
// what is remembered, words.ts all texts, art.ts and brush.ts all pictures, sound-make.py the sounds, ui.ts the buttons.
import { defineGame, type Actor, type Ctx } from '../../../engine/api/core';
import { FILES, PAL, prepare } from './art';
import { FivePage, Line } from './line';
import { FONTS, STYLE } from './look';
import { Play, type Setup } from './play';
import { helpSheet } from './sheets-ui';
import { SOUNDS, hear } from './sounds';
import { memory, nextDay, paws } from './store';
import { Panel, dress } from './ui';
import { TEXT, langOf } from './words';
import type { Kind } from './yard';

const open = (ctx: Ctx): void => { dress(ctx, STYLE, (c) => hear(c, 'tap', { volume: 0.7 })); };
let now: { update(dt: number): void } | null = null;

/** The first page: a large cat asleep; the shadow of the title lies on it. */
class Title {
  private panel: Panel;
  private over: Panel | null = null;
  private cat: Actor[];
  private t = 0;
  constructor(ctx: Ctx) {
    const lang = langOf(ctx), w = TEXT[lang], mem = memory(ctx), n = nextDay(mem), begun = paws(mem) > 0; prepare(ctx, ['sky-noon', 'yard0', 'sun', 'persimmon-3', 'persimmon-3-cool0', 'persimmon-3-cool1', 'persimmon-3-cool2']); ctx.audio.loop('cicada', { volume: 0.4 }); ctx.platform.mayLeave(true);
    ctx.world.spawn({ x: 0, y: 150, image: 'sky-noon', layer: -30 }); ctx.world.spawn({ x: 420, y: 220, image: 'sun', size: { width: 220, height: 220 }, layer: -28 }); ctx.world.spawn({ x: 0, y: 0, image: 'yard0', layer: -20 });
    const shade = ctx.world.spawn({ x: -262, y: -262, shape: { kind: 'rect', width: 620, height: 84, color: PAL.shade, radius: 42 }, layer: -10 }); shade.alpha = 0.86; this.cat = ['persimmon-3', 'persimmon-3-cool0', 'persimmon-3-cool1', 'persimmon-3-cool2'].map((image, i) => ctx.world.spawn({ x: -262, y: -120, image, size: { width: 500, height: 335 }, layer: -9 + i * 0.1 })); this.cat[3].alpha = 0;
    // Every letter on a cut piece of paper of its own.
    const chips = [PAL.red, PAL.shade, PAL.leaf, PAL.ink, PAL.red, '#8a5bc7'], rows = lang === 'en' ? ['Shade', 'for the Cat'] : [w.title], size = { zh: 128, ja: 92, en: 96 }[lang]; let k = 0;
    rows.forEach((row, r) => { const parts = lang === 'en' ? row.split(' ') : [...row], made = parts.map((s) => ctx.world.spawn({ x: 0, y: 0, text: { text: s, size, font: 'title', color: '#ffffff' }, layer: 5 })), pad = lang === 'en' ? 44 : 30, widths = made.map((a) => Math.max(a.width, lang === 'en' ? 0 : size * 0.94) + pad), all = widths.reduce((s, v) => s + v + 8, -8); let x = (lang === 'en' ? -300 : -60) - (lang === 'en' ? 0 : 0) - all / 2 + (lang === 'en' ? 40 : 0); made.forEach((a, i) => { const y = (lang === 'en' ? 268 - r * 142 : 226) + (i % 2 ? -9 : 8), turn = [-3, 2.5, -2, 3, -2.5, 2][k % 6]; a.x = x + widths[i] / 2; a.y = y; a.angle = turn; const c = ctx.world.spawn({ x: a.x, y, shape: { kind: 'rect', width: widths[i], height: size * 1.3, color: chips[k++ % 6], radius: 6 }, layer: 4 }); c.angle = turn; const s = ctx.world.spawn({ x: a.x + 5, y: y - 8, shape: { kind: 'rect', width: widths[i], height: size * 1.3, color: '#1d2b5a40', radius: 6 }, layer: 3 }); s.angle = turn; x += widths[i] + 8; }); });
    const p = (this.panel = new Panel(ctx, 40, 0.2)), t = p.text(-262, lang === 'en' ? 14 : 96, w.line, 28, { color: '#ffffff', width: 620 }); p.plate(-262, t.y, t.width + 44, t.height + 26, 'strip');
    p.button(360, -40, 420, 118, 'main', () => { if (!begun) ctx.goto('play', { day: 0 }); else if (n >= 0) ctx.goto('play', { day: n }); else ctx.goto('days'); }, begun ? w.go : w.start, 44); p.button(360, -164, 420, 88, 'side', () => ctx.goto('days'), w.days, 32); p.button(360, -270, 420, 88, 'side', () => { this.over = helpSheet(ctx, () => { this.over = null; }); }, w.help, 32);
  }
  update(dt: number): void { this.t += dt; const s = 1 + 0.02 * Math.sin(this.t * 1.7); for (const a of this.cat) { a.scaleY = a.scaleX * s; a.y = -120 + 168 * (s - 1); } (this.over ?? this.panel).update(dt); }
}
type Data = Setup | (Setup & { keep: { kind: Kind; x: number }[] }) | undefined;
export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape' },
  assets: { images: Object.fromEntries(FILES.map((n) => [n, `img/${n}.png`])), fonts: FONTS, sounds: SOUNDS },
  // In the order of a gamepad's buttons: A, X, B, Y.
  actions: { move: { kind: 'stick', label: '+', keys: 'both' }, ok: { kind: 'button', label: 'A', keys: ['Space', 'Enter', 'NumpadEnter'] }, swap: { kind: 'button', label: 'X', keys: ['Tab', 'KeyX'] }, back: { kind: 'button', label: 'B', keys: ['Backspace'] }, fast: { kind: 'button', label: 'Y', keys: ['KeyF'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] } },
  start: 'title',
  scenes: {
    title: { controls: 'none', enter(ctx) { open(ctx); now = new Title(ctx); }, update(_, dt) { now?.update(dt); }, leave() { now = null; } },
    days: { controls: 'none', enter(ctx) { open(ctx); now = new Line(ctx); }, update(_, dt) { now?.update(dt); }, leave() { now = null; } },
    five: { controls: 'none', enter(ctx) { open(ctx); now = new FivePage(ctx); }, update(_, dt) { now?.update(dt); }, leave() { now = null; } },
    play: { controls: 'none', enter(ctx, data: Data) { open(ctx); const p = new Play(ctx, data ?? { day: 0 }); if (data && 'keep' in data) p.restore(data.keep); now = p; }, update(_, dt) { now?.update(dt); }, leave() { now = null; } },
  },
});
