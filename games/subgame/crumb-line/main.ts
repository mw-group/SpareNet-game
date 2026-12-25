// Crumb Line: ants make their own road with smell, and trust it. Wipe it, or draw them a better one.
//
// colony.ts is the law of smells and ants without any picture, meadow.ts the fifteen picnics, the prices and the new blankets,
// view.ts the blanket on the screen, play.ts one picnic with the hand on it, sheets-ui.ts what lies over it, pages.ts title,
// picnic book, basket, notes and new blankets, store.ts what is remembered, words.ts all texts, art.ts and brush.ts all
// pictures, sound-make.py the sounds, ui.ts the buttons, check.mjs a program that looks after the cake many times.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { FILES } from './art';
import { FONTS, STYLE } from './look';
import { Basket, Fresh, List, Notes, Title } from './pages';
import { Picnic, type Setup } from './play';
import { hear, SOUNDS } from './sounds';
import { dress } from './ui';

let now: { update(dt: number): void } | null = null;
const page = (make: (ctx: Ctx, data: never) => { update(dt: number): void }): object => ({ controls: 'none', enter(ctx: Ctx, data: unknown) { dress(ctx, STYLE, (c) => hear(c, 'tap', { volume: 0.7 })); now = make(ctx, data as never); }, update(_: Ctx, dt: number) { now?.update(dt); }, leave() { now = null; } });
export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: { images: Object.fromEntries(FILES.map((n) => [n, `img/${n}.png`])), fonts: FONTS, sounds: SOUNDS },
  // In the order of a gamepad's buttons: A, X, B, Y, then the shoulders.
  actions: { move: { kind: 'stick', label: '+', keys: 'both' }, ok: { kind: 'button', label: 'A', keys: ['Enter', 'NumpadEnter', 'KeyE'] }, swap: { kind: 'button', label: 'X', keys: ['Tab', 'KeyQ'] }, slow: { kind: 'button', label: 'B', keys: ['Space'] }, dip: { kind: 'button', label: 'Y', keys: ['KeyR', 'Digit4'] }, back: { kind: 'button', label: 'LB', keys: ['Backspace'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] }, one: { kind: 'button', label: '1', keys: ['Digit1'] }, two: { kind: 'button', label: '2', keys: ['Digit2'] }, three: { kind: 'button', label: '3', keys: ['Digit3'] } } as never,
  start: 'title',
  scenes: { title: page((ctx) => new Title(ctx)) as never, list: page((ctx) => new List(ctx)) as never, basket: page((ctx) => new Basket(ctx)) as never, notes: page((ctx) => new Notes(ctx)) as never, fresh: page((ctx) => new Fresh(ctx)) as never, picnic: page((ctx, d: Setup | undefined) => new Picnic(ctx, d ?? { n: 0 })) as never },
});
