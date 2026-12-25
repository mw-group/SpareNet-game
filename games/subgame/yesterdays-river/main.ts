// Yesterday's River: a watchman on a hill, a few riders, and a flood. All that the map shows is hours old, all that is
// ordered arrives later.
//
// river.ts is one night without any picture (the true water, the news, the riders, a simple player), nights.ts the twelve
// nights, prices and other rivers, play.ts a night on the map, dawn.ts what only the morning may see, sheets-ui.ts what lies
// over the map, pages.ts title, nights, shop, sill and other rivers, store.ts what is remembered, words.ts all texts, art.ts
// and brush.ts all pictures, sound-make.py the sounds, ui.ts the buttons, check.mjs a program that plays every night many times.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { FILES } from './art';
import { FONTS, STYLE } from './look';
import { More, Nights, Shop, Sill, Title } from './pages';
import { Watch, type Setup } from './play';
import { hear, SOUNDS } from './sounds';
import { dress } from './ui';

let now: { update(dt: number): void } | null = null;
const page = (make: (ctx: Ctx, data: never) => { update(dt: number): void }): object => ({ controls: 'none', enter(ctx: Ctx, data: unknown) { dress(ctx, STYLE, (c) => hear(c, 'tap', { volume: 0.7 })); now = make(ctx, data as never); }, update(_: Ctx, dt: number) { now?.update(dt); }, leave() { now = null; } });
export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: { images: Object.fromEntries(FILES.map((n) => [n, `img/${n}.png`])), fonts: FONTS, sounds: SOUNDS },
  // In the order of a gamepad's buttons: A, X, B, Y, then the shoulders.
  actions: { move: { kind: 'stick', label: '+', keys: 'both' }, ok: { kind: 'button', label: 'A', keys: ['Enter', 'NumpadEnter'] }, hold: { kind: 'button', label: 'X', keys: ['Space'] }, back: { kind: 'button', label: 'B', keys: ['Backspace'] }, fast: { kind: 'button', label: 'Y', keys: ['KeyF'] }, ...Object.fromEntries([1, 2, 3, 4].map((i) => [`r${i}`, { kind: 'button', label: `${i}`, keys: [`Digit${i}`] }])), pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] } } as never,
  start: 'title',
  scenes: { title: page((ctx) => new Title(ctx)) as never, nights: page((ctx) => new Nights(ctx)) as never, shop: page((ctx, d: { other?: boolean } | undefined) => new Shop(ctx, d ?? {})) as never, sill: page((ctx) => new Sill(ctx)) as never, more: page((ctx) => new More(ctx)) as never, watch: page((ctx, d: Setup | undefined) => new Watch(ctx, d ?? { mode: 'story', n: 0 })) as never },
});
