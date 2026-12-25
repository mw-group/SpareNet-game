// The Hill Rolls Over: a village on somebody who sleeps. Every five days he turns, and what lay on top goes to the side.
//
// hill.ts the rules without a picture (check.mjs lets stand-ins live through all sixteen turns); play.ts the hill on the screen;
// main.ts title and end; art.ts all pictures, printed in pink and teal (brush.ts is the brush); desk.ts sheets and buttons;
// words.ts all texts; store.ts what is kept; sound/make.py the sounds.
import { defineGame, type Actor, type Ctx } from '../../../engine/api/core';
import { ALL, IMAGES, PAL, pic, prepare, sizeOf } from './art';
import { Desk } from './desk';
import { fresh as village } from './hill';
import { Play, fit, helpSheet, para, theme } from './play';
import { MUSIC, SOUNDS, hear, tune } from './sounds';
import { fresh, load, store } from './store';
import { ENDS, W, say, type T3 } from './words';

let desk: Desk | null = null, play: Play | null = null, tick: ((dt: number) => void) | null = null, visit = 0;
const page = (enter: (ctx: Ctx, data?: unknown) => void) => ({ controls: 'none' as const, enter(ctx: Ctx, data?: unknown) { visit++; desk = null; play = null; tick = null; enter(ctx, data); }, update(_: Ctx, dt: number) { tick?.(dt); desk?.update(dt); } });
const image = (ctx: Ctx, n: string, x: number, y: number, k = 1, layer = 0): Actor => { const { w, h } = sizeOf(n), f = ctx.screen.full; if (w > 1500 && k === 1 && !x && !y) k = Math.max(1, f.width / w, f.height / h); return ctx.world.spawn({ x, y, image: pic(ctx, n), size: { width: w * k, height: h * k }, layer }); };
const L = { color: PAL.paper };

function title(ctx: Ctx): void {
  const keep = load(ctx), known = !!keep.hill; image(ctx, 'opening', 0, 0, 1, 0); const name = ctx.world.spawn({ x: 0, y: 262, text: { text: say(ctx, W.title), size: 112, font: 'title', color: PAL.pink, bold: true, outline: { color: PAL.paper, width: 18 } }, layer: 30 }); fit(name, 1100); const z = [0, 1, 2].map(() => image(ctx, 'zzz', -470, 60, 0.6, 5));
  desk = new Desk(ctx, theme()); const s = desk.sheet(40); s.eager = true; s.plate('hint', 0, -318, 1180, 62, 0); fit(s.text(0, -317, say(ctx, W.blurb), 28), 1130); s.button(0, -148, 330, 108, 'main', say(ctx, known ? W.goOn : W.start), () => ctx.goto('play'), { size: 46, ...L }); const wide = keep.finals > 0; s.button(wide ? -170 : 0, -244, 300, 72, 'side', say(ctx, W.sets), () => settings(ctx), { size: 30 }); if (wide) s.button(170, -244, 300, 72, 'side', say(ctx, W.sea), () => (keep.shore ? ctx.goto('play', { sea: true }) : ask(ctx, say(ctx, W.sea), W.toSea, () => { const v = village(); v.free = true; v.food = 30; v.fuel = 30; v.stuff = 120; v.days = 1; keep.shore = v; store(ctx, keep); ctx.goto('play', { sea: true }); })), { size: 30 }); if (Desk.keyed) desk.stand(s.hots[0]); tune(ctx, keep.sound);
  let t = 0; tick = (dt) => { t += dt; z.forEach((a, i) => { const u = (t * 0.16 + i / 3) % 1; a.x = -458 + u * 70 + Math.sin(u * 9) * 8; a.y = 70 + u * 130; a.alpha = Math.sin(u * Math.PI); }); }; const mine = visit; void (async () => { await ctx.time.wait(0.3); for (const n of ALL) { if (visit !== mine) return; await prepare(ctx, [n]); await ctx.time.wait(0.001); } })();
}
function settings(ctx: Ctx): void {
  const keep = load(ctx), s = desk!.over(PAL.ink, 0.5), label = (): string => `${say(ctx, W.music)}  ${say(ctx, keep.sound ? W.on : W.off)}`; s.back = () => s.close(); s.plate('paper', 0, 0, 720, 580); s.text(0, 206, say(ctx, W.sets), 46, { font: 'title' }); const b = s.button(0, 116, 460, 84, 'side', label(), () => { keep.sound = !keep.sound; store(ctx, keep); tune(ctx, keep.sound); b.parts[1].setText(label()); }, { size: 30 }); s.button(0, 18, 460, 84, 'side', say(ctx, W.help), () => helpSheet(desk!, ctx), { size: 30 });
  s.button(0, -80, 460, 84, 'side', say(ctx, W.reset), () => ask(ctx, say(ctx, W.reset) + '?', W.sure, () => { store(ctx, { ...fresh(), sound: keep.sound }); ctx.goto('title'); }), { size: 30 }); s.button(0, -188, 280, 86, 'main', say(ctx, W.ok), () => s.close(), { size: 34, ...L }); s.first = 3;
}
function ask(ctx: Ctx, head: string, t: T3, yes: () => void): void { const q = desk!.over(PAL.ink, 0.5); q.back = () => q.close(); q.plate('paper', 0, 0, 860, 420); fit(q.text(0, 130, head, 38, { font: 'title' }), 760); para(q, 0, 36, say(ctx, t), 28, 740, 120); q.button(-150, -112, 260, 88, 'side', say(ctx, W.no), () => q.close(), { size: 31 }); q.button(150, -112, 260, 88, 'main', say(ctx, W.yes), yes, { size: 31, ...L }); q.first = 1; }
/** He sits up, and there is the sea. */
function end(ctx: Ctx): void {
  const keep = load(ctx); if (keep.hill?.over) { keep.hill.over = false; keep.hill.free = true; keep.finals++; store(ctx, keep); } image(ctx, 'sky', 0, 0, 1, 0); const him = image(ctx, 'giant-sits', -190, -420, 0.92, 4), palm = image(ctx, 'hand', 300, -520, 2.4, 6), bed = image(ctx, 'giant', -60, -170, 1.1, 3), near = ['house', 'house', 'house', 'fire', 'p0', 'p2', 'p1'].map((n, i) => image(ctx, n, 0, 0, i < 3 ? 0.62 : 0.55, 7)); tune(ctx, keep.sound, 'sea'); hear(ctx, 'final'); desk = new Desk(ctx, theme()); const s = desk.sheet(40); s.plate('paper', 0, 262, 1180, 160, 0); let text = para(s, 0, 264, say(ctx, ENDS[0]), 33, 1080, 120), i = 0, t = 0, up = 0, down = 0; bed.alpha = 0;
  s.button(480, -296, 260, 90, 'main', say(ctx, W.next), () => { if (++i < ENDS.length) { text.kill(); text = para(s, 0, 264, say(ctx, ENDS[i]), 33, 1080, 120); hear(ctx, 'page'); } else ctx.goto('play'); }, { size: 36, ...L }); s.eager = true; if (Desk.keyed) desk.stand(s.hots[0]);
  tick = (dt) => { t += dt; up = Math.min(1, up + dt * (i ? 0.5 : 0.12)); const e = up * up * (3 - 2 * up), low = 0; him.y += (-420 + e * 330 - low * 2 - him.y) * Math.min(1, dt * 3); palm.y = -520 + e * 380 + Math.sin(t) * 4 - low; palm.x = 300; const x = [-96, -8, 78, 30, -50, 118, -130], y = [-46, -30, -50, -70, -88, -86, -84]; near.forEach((a, k) => { const low2 = down * down * (3 - 2 * down); a.x = palm.x + x[k] + (-20 - palm.x) * low2; a.y = palm.y + y[k] + 20 + (20 - palm.y) * low2; }); if (i >= 3) down = Math.min(1, down + dt * 0.5); him.alpha = 1 - down; palm.alpha = 1 - down; bed.alpha = down; };
}

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: { images: IMAGES, fonts: { title: { ja: 'fonts/title-ja.ttf', zh: 'fonts/title-zh.ttf', en: 'fonts/title-en.ttf' }, text: { ja: 'fonts/text-ja.ttf', zh: 'fonts/text.ttf', en: 'fonts/text-en.ttf' } }, sounds: SOUNDS, music: MUSIC },
  // In the order of a gamepad's buttons: A sends one there, X calls one back, B goes back, Y changes the speed.
  actions: { move: { kind: 'stick', label: '+', keys: 'both' }, ok: { kind: 'button', label: 'A', keys: ['Enter', 'Space'] }, less: { kind: 'button', label: 'X', keys: ['KeyX', 'Dash'] }, back: { kind: 'button', label: 'B', keys: ['Backspace', 'KeyB'] }, speed: { kind: 'button', label: 'Y', keys: ['KeyY', 'Tab'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] } },
  start: 'title',
  scenes: { title: page(title), end: page(end), play: { controls: 'none', enter(ctx, data) { visit++; desk = null; tick = null; play = new Play(ctx, !!(data as { sea?: boolean } | undefined)?.sea); }, update(_, dt) { play?.update(dt); } } },
});
