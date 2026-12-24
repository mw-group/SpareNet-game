// Six Treadles: a small loom with four shafts and six treadles. A few rows of little squares decide the whole cloth.
//
// cloth.ts is the law of the loom and all that can be said about a cloth, samples.ts the twenty samples and twelve old charts,
// yarn.ts turns a draft into pixels, play.ts is the loom, sheets-ui.ts what lies over it, pages.ts title, samples, charts and
// shop, store.ts what is remembered, words.ts all texts, art.ts and brush.ts all pictures, sound-make.py the sounds, ui.ts the
// buttons, check.mjs compares every cloth with the written one and tries how many changes people need.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { FILES } from './art';
import { FONTS, STYLE } from './look';
import { Charts, Samples, Shop, Title } from './pages';
import { Loom, type Setup } from './play';
import { SOUNDS, hear } from './sounds';
import { dress } from './ui';

let now: { update(dt: number): void } | null = null;
const page = (make: (ctx: Ctx, data: never) => { update(dt: number): void }): object => ({ controls: 'none', enter(ctx: Ctx, data: unknown) { dress(ctx, STYLE, (c) => hear(c, 'tap', { volume: 0.7 })); now = make(ctx, data as never); }, update(_: Ctx, dt: number) { now?.update(dt); }, leave() { now = null; } });
export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape' },
  assets: { images: Object.fromEntries(FILES.map((n) => [n, `img/${n}.png`])), fonts: FONTS, sounds: SOUNDS },
  // In the order of a gamepad's buttons: A, X, B, Y, bumpers, triggers. The digits set a square at once.
  actions: { move: { kind: 'stick', label: '+', keys: 'both' }, ok: { kind: 'button', label: 'A', keys: ['Space', 'Enter', 'NumpadEnter'] }, prev: { kind: 'button', label: 'X', keys: ['KeyX'] }, back: { kind: 'button', label: 'B', keys: ['Backspace'] }, compare: { kind: 'button', label: 'Y', keys: ['KeyC'] }, undo: { kind: 'button', label: 'LB', keys: ['KeyZ'] }, r1: { kind: 'button', label: 'RB', keys: ['KeyR'] }, r2: { kind: 'button', label: 'RT', keys: ['KeyG'] }, l2: { kind: 'button', label: 'LT', keys: ['KeyB'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] }, ...Object.fromEntries([1, 2, 3, 4, 5, 6].map((n) => [`n${n}`, { kind: 'button', label: String(n), keys: [`Digit${n}`, `Numpad${n}`] }])) } as never,
  start: 'title',
  scenes: { title: page((ctx) => new Title(ctx)) as never, samples: page((ctx) => new Samples(ctx)) as never, charts: page((ctx) => new Charts(ctx)) as never, shop: page((ctx) => new Shop(ctx)) as never, loom: page((ctx, d: Setup) => new Loom(ctx, d ?? { sample: 0 })) as never },
});
