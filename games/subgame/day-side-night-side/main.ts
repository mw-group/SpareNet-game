// Day Side, Night Side: two who never meet build one small planet, a leg by day, a leg by night.
//
// planet.ts the rules without a picture (check.mjs lets stand-ins live there); field.ts the strip of ground one sees, the hands, the
// chalk, the end of a turn; first.ts the short first day; main.ts title, settings, riddles, the end; talk.ts what people say and the old
// letters, words.ts all other texts; art.ts all pictures, day and night (brush.ts is the brush); desk.ts sheets and buttons; store.ts
// what is kept; sound/make.py the sounds.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { IMAGES, PAL, pic, prepare, strips } from './art';
import { Desk, type Sheet } from './desk';
import { Field, letters, type Where } from './field';
import { First } from './first';
import { RIDDLES, type Kind } from './planet';
import { MUSIC, SOUNDS, hear, tune } from './sounds';
import { fresh, load, store } from './store';
import { L, ask, fit, helpSheet, icon, image, para, switchMusic, theme } from './ui';
import { TIPS, W, say } from './words';

let desk: Desk | null = null, play: { update(dt: number): void } | null = null, tick: ((dt: number) => void) | null = null, visit = 0;
const page = (enter: (ctx: Ctx, data?: unknown) => void) => ({ controls: 'none' as const, enter(ctx: Ctx, data?: unknown) { visit++; desk = null; play = null; tick = null; ctx.platform.mayLeave?.(false); enter(ctx, data); }, update(_: Ctx, dt: number) { if (play) play.update(dt); else { tick?.(dt); desk?.update(dt); } } });

function title(ctx: Ctx): void {
  const keep = load(ctx); image(ctx, 'opening', 0, 0, 1, 0); const name = ctx.world.spawn({ x: 0, y: 272, text: { text: say(ctx, W.title), size: 104, font: 'title', color: PAL.cream, outline: { color: PAL.ink, width: 10 } }, layer: 30 }); if (name.width > 1180) name.scaleX = name.scaleY = 1180 / name.width; desk = new Desk(ctx, theme()); const s = desk.sheet(40); s.eager = true; s.plate('hint', 0, 166, 1180, 66, 0); fit(s.text(0, 166, say(ctx, W.blurb), 29), 1120);
  const row: [string, () => void][] = []; row.push([say(ctx, W.sets), () => settings(ctx)]); if (keep.w) { row.push([say(ctx, keep.mode === 'turns' ? W.alone : W.turns), () => ask(desk!, ctx, say(ctx, keep.mode === 'turns' ? W.alone : W.turns), keep.mode === 'turns' ? W.aloneT : W.turnsT, () => { keep.mode = keep.mode === 'turns' ? 'solo' : 'turns'; keep.wait = keep.mode === 'turns'; store(ctx, keep); ctx.goto('field', { mode: 'play' } satisfies Where); })]); row.push([say(ctx, W.riddles), () => ctx.goto('riddles')]); if (keep.letters.some(Boolean)) row.push([say(ctx, W.letters), () => letters(desk!, ctx, keep)]); }
  s.button(0, -206, 400, 108, 'main', say(ctx, keep.w ? W.goOn : W.start), () => (keep.w ? ctx.goto('field', { mode: 'play' } satisfies Where) : ctx.goto('first')), { size: 46, ...L }); row.forEach(([t, fn], i) => s.button((i - (row.length - 1) / 2) * 310, -310, 298, 80, 'side', t, fn, { size: 27, ...L })); if (Desk.keyed) desk.stand(s.hots[0]); tune(ctx, keep.sound, 'home');
  const mine = visit; void (async () => { await ctx.time.wait(0.3); if (visit !== mine) return; strips(ctx); for (const q of ['sky', 'rose', 'disc', 'crescent', 'globe', 'p-day-stand', 'p-day-a', 'p-day-b', 't-lame', 'tree-0', 'tree-1', 'tree-2', 'hut', 'tuft-0', 'tuft-1', 'tuft-2', 'mine', 'his']) { if (visit !== mine) return; await prepare(ctx, [q]); await ctx.time.wait(0.001); } })();
}
function settings(ctx: Ctx): void { const s = desk!.over(PAL.ink, 0.5); s.back = () => s.close(); s.plate('paper', 0, 0, 720, 580); s.text(0, 206, say(ctx, W.sets), 48, { font: 'head' }); switchMusic(ctx, s, 0, 112, 'home'); s.button(0, 14, 460, 84, 'side', say(ctx, W.help), () => helpSheet(desk!, ctx), { size: 30, ...L }); s.button(0, -84, 460, 84, 'side', say(ctx, W.reset), () => ask(desk!, ctx, say(ctx, W.reset), W.sure, () => { store(ctx, { ...fresh(), sound: load(ctx).sound }); ctx.goto('title'); }), { size: 30, ...L }); s.button(0, -196, 280, 90, 'main', say(ctx, W.ok), () => s.close(), { size: 36, ...L }); s.first = 3; if (Desk.keyed) desk!.stand(s.hots[3]); }
/** Twenty small questions, each one turn long. */
function riddles(ctx: Ctx): void {
  const keep = load(ctx); image(ctx, 'sky', 0, 0, 1, 0); tune(ctx, keep.sound, 'home'); desk = new Desk(ctx, theme()); const s = desk.sheet(40), done = keep.riddles.filter(Boolean).length, open = Math.min(20, done + 5); s.plate('bar', -150, 300, 960, 92, 0); fit(s.text(-590, 300, say(ctx, W.riddles), 42, { at: 'left', font: 'head' }), 520, -590); s.text(300, 300, `${done} / 20`, 32, { at: 'right' }); s.button(560, 300, 110, 84, 'side', '', () => ctx.goto('title'), { icon: pic(ctx, 'i-back') }); s.back = () => ctx.goto('title');
  RIDDLES.forEach((q, i) => { const x = -500 + (i % 5) * 250, y = 180 - Math.floor(i / 5) * 142, on = i < open || keep.riddles[i] > 0, p = [s.plate(keep.riddles[i] ? 'lit' : on ? 'slot' : 'dim', x, y, 236, 130, 1)]; s.text(x - 94, y + 34, String(i + 1), 28); if (on) { const g = (Object.entries(q.goal) as [Kind, number][]).flatMap(([k, n]) => Array<Kind>(n).fill(k)); g.forEach((k, j) => p.push(icon(ctx, s, 'm-' + k, x + 14 + (j - (g.length - 1) / 2) * 58, y + 8, 64))); if (keep.riddles[i]) { p.push(icon(ctx, s, 'i-star', x - 92, y - 36, 34)); s.text(x + 14, y - 44, say(ctx, W.solvedT, keep.riddles[i]), 25); } } else p.push(icon(ctx, s, 'i-lock', x, y, 54)); const h = s.hot(x, y, 236, 130, p, () => detail(ctx, i)); h.off = !on; }); s.first = 1 + Math.max(0, keep.riddles.findIndex((q) => !q)); if (Desk.keyed) desk.stand(s.hots[Math.min(20, s.first)]);
}
function row(ctx: Ctx, s: Sheet, k: Kind[], x: number, y: number): void { k.forEach((q, i) => icon(ctx, s, 'm-' + q, x + i * 84, y, 80)); }
function detail(ctx: Ctx, i: number): void { const q = RIDDLES[i], s = desk!.over(PAL.ink, 0.5); s.back = () => s.close(); s.plate('paper', 0, 0, 940, 560); s.text(-400, 214, `${i + 1}`, 44, { at: 'left', font: 'head' }); para(s, -330, 214, say(ctx, W.riddlesT), 28, 740, 70); s.text(-400, 110, say(ctx, W.want), 30, { at: 'left' }); row(ctx, s, (Object.entries(q.goal) as [Kind, number][]).flatMap(([k, n]) => Array<Kind>(n).fill(k)), -130, 110); if (q.give.length) { row(ctx, s, q.give.map(([k]) => k), -130, 14); icon(ctx, s, 'i-sun', -376, 14, 66); } if (q.his.length) { row(ctx, s, q.his, -130, -82); icon(ctx, s, 'i-night', -376, -82, 66); } s.button(-150, -194, 260, 88, 'side', say(ctx, W.back), () => s.close(), { size: 32, ...L }); s.button(170, -194, 320, 96, 'main', say(ctx, W.turnGo), () => { hear(ctx, 'page'); ctx.goto('field', { mode: 'riddle', n: i } satisfies Where); }, { size: 36, ...L }); s.first = 1; if (Desk.keyed) desk!.stand(s.hots[1]); void TIPS; }
/** Both of them on the line, and what they chose. */
function end(ctx: Ctx): void {
  const keep = load(ctx); image(ctx, 'opening', 0, 0, 1, 0); tune(ctx, keep.sound, 'line'); desk = new Desk(ctx, theme()); const s = desk.sheet(40); s.eager = true; s.plate('hint', 0, 254, 1120, 130, 0); fit(s.text(0, 282, say(ctx, W.made), 46, { font: 'head' }), 1050); fit(s.text(0, 226, say(ctx, keep.stop ? W.choice : W.saved), 29), 1050); const found = keep.letters.filter(Boolean).length; s.plate('hint', 0, -200, 700, 66, 0); fit(s.text(0, -200, `${say(ctx, W.letters)}   ${say(ctx, W.lettersN, found)}`, 28), 650); s.button(-200, -300, 360, 92, 'side', say(ctx, W.riddles), () => ctx.goto('riddles'), { size: 31, ...L }); s.button(200, -300, 360, 92, 'main', say(ctx, W.free), () => ctx.goto('field', { mode: 'play' } satisfies Where), { size: 36, ...L }); s.first = 1; if (Desk.keyed) desk.stand(s.hots[1]); hear(ctx, 'made'); const h = icon(ctx, s, 'i-heart', 0, 60, 70); let c = 0; tick = (dt) => { c += dt; h.y = 60 + Math.sin(c * 2) * 6; };
}

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: { images: IMAGES, fonts: { title: { ja: 'fonts/title-ja.ttf', zh: 'fonts/title-zh.ttf', en: 'fonts/title-en.ttf' }, head: { ja: 'fonts/title-ja.ttf', zh: 'fonts/title-zh.ttf', en: 'fonts/title-en.ttf' }, text: { ja: 'fonts/text-ja.ttf', zh: 'fonts/text.ttf', en: 'fonts/text-en.ttf' } }, sounds: SOUNDS, music: MUSIC },
  // In the order of a gamepad's buttons: A, X, B, Y.
  actions: { move: { kind: 'stick', label: '+', keys: 'both' }, ok: { kind: 'button', label: 'A', keys: ['KeyJ', 'Space', 'Enter'] }, work: { kind: 'button', label: 'X', keys: ['KeyK'] }, back: { kind: 'button', label: 'B', keys: ['Backspace'] }, chalk: { kind: 'button', label: 'Y', keys: ['KeyL'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] } },
  start: 'title',
  scenes: { title: page(title), riddles: page(riddles), end: page(end), first: page((ctx) => { play = new First(ctx); }), field: page((ctx, data) => { if (!load(ctx).w && (data as Where | undefined)?.mode !== 'riddle') { play = new First(ctx); return; } play = new Field(ctx, (data as Where | undefined) ?? { mode: 'play' }); }) },
});
