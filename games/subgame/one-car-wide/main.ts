// One Car Wide: a mountain road at night, one car wide. Deliver something up there, and let the others by in time.
//
// lane.ts is the law of the road and knows no pictures, trips.ts the twelve trips, nights.ts the evenings that nights-make.mjs
// chose for them, check.mjs drives them all with made-up drivers, path.ts bends the road around the mountain, view.ts paints it,
// play.ts is a trip and the digging of bays, sheets-ui.ts help and arrival, pages.ts title and shop, store.ts what is remembered,
// words.ts all texts, art.ts and brush.ts all pictures, sound-make.py the sounds, ui.ts the buttons.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { FILES } from './art';
import { FONTS, STYLE } from './look';
import { Shop, Title } from './pages';
import { Play, type Setup } from './play';
import { SOUNDS, hear } from './sounds';
import { dress } from './ui';

let now: { update(dt: number): void } | null = null;
const page = (make: (ctx: Ctx, data: never) => { update(dt: number): void }): object => ({ controls: 'none', enter(ctx: Ctx, data: unknown) { dress(ctx, STYLE, (c) => hear(c, 'tap', { volume: 0.7 })); now = make(ctx, data as never); }, update(_: Ctx, dt: number) { now?.update(dt); }, leave() { now = null; } });
export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape' },
  assets: { images: Object.fromEntries(FILES.map((n) => [n, `img/${n}.png`])), fonts: FONTS, sounds: SOUNDS },
  // In the order of a gamepad's buttons: A, X, B, Y, both bumpers, right and left trigger.
  actions: { move: { kind: 'stick', label: '+', keys: 'both' }, ok: { kind: 'button', label: 'A', keys: ['Space', 'Enter', 'NumpadEnter'] }, fast: { kind: 'button', label: 'X', keys: ['KeyF'] }, back: { kind: 'button', label: 'B', keys: ['Backspace'] }, horn: { kind: 'button', label: 'Y', keys: ['KeyH'] }, r1: { kind: 'button', label: 'R', keys: ['KeyR'] }, l1: { kind: 'button', label: 'L', keys: ['KeyL'] }, gas: { kind: 'button', label: 'RT', keys: ['KeyG'] }, rear: { kind: 'button', label: 'LT', keys: ['KeyB'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] } },
  start: 'title',
  scenes: { title: page((ctx) => new Title(ctx)) as never, shop: page((ctx, d: { end?: boolean }) => new Shop(ctx, d)) as never, play: page((ctx, d: Setup) => new Play(ctx, d ?? { trip: 0 })) as never },
});
