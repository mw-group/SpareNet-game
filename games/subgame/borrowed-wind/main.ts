// Borrowed Wind: a balloon race in which one can only go up or down. Every layer of the sky has a wind of its own, and with
// every new stretch of ground all winds change.
//
// wind.ts is the law of the sky and the ways of flying in it, races.ts draws the skies, gen.mjs chooses three for each race and
// works out the times (skies.ts), view.ts shows everything, play.ts is one flight, sheets-ui.ts what lies over it, pages.ts
// title, map and shed, store.ts what is remembered, words.ts all texts, art.ts and brush.ts all pictures, sound-make.py the
// sounds, ui.ts the buttons.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { FILES } from './art';
import { FONTS, STYLE } from './look';
import { Map, Shed, Title } from './pages';
import { Play, type Setup } from './play';
import { SOUNDS, hear } from './sounds';
import { dress } from './ui';

let now: { update(dt: number): void } | null = null;
const page = (make: (ctx: Ctx, data: never) => { update(dt: number): void }): object => ({ controls: 'none', enter(ctx: Ctx, data: unknown) { dress(ctx, STYLE, (c) => hear(c, 'tap', { volume: 0.7 })); now = make(ctx, data as never); }, update(_: Ctx, dt: number) { now?.update(dt); }, leave() { now = null; } });
export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape' },
  assets: { images: Object.fromEntries(FILES.map((n) => [n, `img/${n}.png`])), fonts: FONTS, sounds: SOUNDS },
  // In the order of a gamepad's buttons: A, X, B, Y.
  actions: { move: { kind: 'stick', label: '+', keys: 'both' }, ok: { kind: 'button', label: 'A', keys: ['Space', 'Enter', 'NumpadEnter'] }, t1: { kind: 'button', label: 'X', keys: ['Digit1', 'Numpad1'] }, back: { kind: 'button', label: 'B', keys: ['Backspace'] }, t2: { kind: 'button', label: 'Y', keys: ['Digit2', 'Numpad2'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] } } as never,
  start: 'title',
  scenes: { title: page((ctx) => new Title(ctx)) as never, map: page((ctx) => new Map(ctx)) as never, shed: page((ctx) => new Shed(ctx)) as never, play: page((ctx, d: Setup) => new Play(ctx, d ?? { race: 0 })) as never },
});
