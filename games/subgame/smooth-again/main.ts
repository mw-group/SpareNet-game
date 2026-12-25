// Smooth Again: a polishing machine on an open rink. People drift to the smoothest ice near them, so polishing is leading.
//
// rink.ts is one evening without any picture, evenings.ts the twelve of them with prices and shapes, view.ts the hall on the
// screen, play.ts one evening, the night that stays open and the empty rink, sheets-ui.ts what lies over them, pages.ts title,
// poster wall, garage and notice board, store.ts what is remembered, words.ts all texts, art.ts and brush.ts all pictures,
// sound-make.py the sounds, ui.ts the buttons, driver.ts and check.mjs a program that drives every evening many times.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { FILES } from './art';
import { FONTS, STYLE } from './look';
import { Board, Garage, Title, Wall } from './pages';
import { Play, type Setup } from './play';
import { hear, SOUNDS } from './sounds';
import { dress } from './ui';

let now: { update(dt: number): void } | null = null;
const page = (make: (ctx: Ctx, data: never) => { update(dt: number): void }): object => ({ controls: 'none', enter(ctx: Ctx, data: unknown) { dress(ctx, STYLE, (c) => hear(c, 'tap', { volume: 0.7 })); now = make(ctx, data as never); }, update(_: Ctx, dt: number) { now?.update(dt); }, leave() { now = null; } });
export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: { images: Object.fromEntries(FILES.map((n) => [n, `img/${n}.png`])), fonts: FONTS, sounds: SOUNDS },
  // In the order of a gamepad's buttons: A, X, B, Y.
  actions: { move: { kind: 'stick', label: '+', keys: 'both' }, ok: { kind: 'button', label: 'A', keys: ['Space', 'Enter', 'NumpadEnter'] }, help: { kind: 'button', label: 'X', keys: ['KeyH'] }, back: { kind: 'button', label: 'B', keys: ['Backspace'] }, more: { kind: 'button', label: 'Y', keys: ['KeyQ'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] } } as never,
  start: 'title',
  scenes: { title: page((ctx) => new Title(ctx)) as never, wall: page((ctx) => new Wall(ctx)) as never, garage: page((ctx) => new Garage(ctx)) as never, board: page((ctx) => new Board(ctx)) as never, play: page((ctx, d: Setup | undefined) => new Play(ctx, d ?? { kind: 'evening', n: 0 })) as never },
});
