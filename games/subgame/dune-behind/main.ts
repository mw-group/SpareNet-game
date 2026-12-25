// The Dune Behind Us: a town of four columns walks before a dune. What stands on the last column earns most and is gone soon.
//
// town.ts is the town, the dune and a simple keeper without any picture, road.ts the ten places, the prices and the road back,
// play.ts one place day by day, sheets-ui.ts what lies over it, pages.ts title, map, packing, doors and the road back, store.ts
// what is remembered, words.ts all texts, art.ts and brush.ts all pictures, sound-make.py the sounds, ui.ts the buttons,
// check.mjs a program that walks to the sea many times.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { FILES } from './art';
import { FONTS, STYLE } from './look';
import { Chart, Doors, Packing, RoadBack, Title } from './pages';
import { Move, type Setup } from './play';
import { hear, SOUNDS } from './sounds';
import { dress } from './ui';

let now: { update(dt: number): void } | null = null;
const page = (make: (ctx: Ctx, data: never) => { update(dt: number): void }): object => ({ controls: 'none', enter(ctx: Ctx, data: unknown) { dress(ctx, STYLE, (c) => hear(c, 'tap', { volume: 0.7 })); now = make(ctx, data as never); }, update(_: Ctx, dt: number) { now?.update(dt); }, leave() { now = null; } });
export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: { images: Object.fromEntries(FILES.map((n) => [n, `img/${n}.png`])), fonts: FONTS, sounds: SOUNDS },
  // In the order of a gamepad's buttons: A, X, B, Y, then the shoulders. Pages use `ok` and `back`, the town the others.
  actions: { move: { kind: 'stick', label: '+', keys: 'both' }, build: { kind: 'button', label: 'A', keys: ['Space'] }, take: { kind: 'button', label: 'X', keys: ['Backspace', 'Delete'] }, undo: { kind: 'button', label: 'B', keys: ['KeyZ'] }, sun: { kind: 'button', label: 'Y', keys: ['Enter', 'NumpadEnter'] }, prevK: { kind: 'button', label: 'LB', keys: ['KeyQ'] }, nextK: { kind: 'button', label: 'RB', keys: ['KeyE', 'Tab'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] }, ...Object.fromEntries([1, 2, 3, 4, 5, 6].map((i) => [`k${i}`, { kind: 'button', label: `${i}`, keys: [`Digit${i}`] }])) } as never,
  start: 'title',
  scenes: { title: page((ctx) => new Title(ctx)) as never, map: page((ctx) => new Chart(ctx)) as never, packing: page((ctx) => new Packing(ctx)) as never, doors: page((ctx) => new Doors(ctx)) as never, back: page((ctx) => new RoadBack(ctx)) as never, move: page((ctx, d: Setup | undefined) => new Move(ctx, d ?? { n: 0 })) as never },
});
