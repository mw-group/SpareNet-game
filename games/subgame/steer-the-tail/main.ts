// Steer the Tail: a sixteen metre fire engine with a wheel in front and a wheel at the back, and a town with narrow corners.
//
// drive.ts is the engine as a machine (inputs in, places out), city.ts streets, calls and ways, pilot.ts somebody who can
// drive it, run.ts one ride and what counts in it, view.ts the street from above, map.ts the map, play.ts a ride with
// hands, sheets-ui.ts what lies over it, pages.ts title, calls, map table, training, wall, neighbours and snow, store.ts
// what is remembered, words.ts all texts, art.ts and brush.ts all pictures, sound-make.py the sounds, ui.ts the buttons,
// check.mjs a program that drives every call many times.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { FILES } from './art';
import type { Node } from './city';
import { FONTS, STYLE } from './look';
import { Calls, Route, Snow, Title, Train, Wall, Wishes } from './pages';
import { Ride, type Mode, type Setup } from './play';
import { hear, SOUNDS } from './sounds';
import { dress } from './ui';

let now: { update(dt: number): void } | null = null;
const page = (make: (ctx: Ctx, data: never) => { update(dt: number): void }): object => ({ controls: 'none', enter(ctx: Ctx, data: unknown) { dress(ctx, STYLE, (c) => hear(c, 'tap', { volume: 0.7 })); now = make(ctx, data as never); }, update(_: Ctx, dt: number) { now?.update(dt); }, leave() { now = null; } }), B = (label: string, ...keys: string[]): object => ({ kind: 'button', label, keys });
export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: { images: Object.fromEntries(FILES.map((n) => [n, `img/${n}.png`])), fonts: FONTS, sounds: SOUNDS },
  // Buttons in the order of a gamepad: A, X, B, Y, right and left shoulder, right and left trigger. The first stick is the
  // left one, the second the right one; `mate` is the left stick of a second gamepad.
  actions: { move: { kind: 'stick', label: '+', keys: 'both' }, tail: { kind: 'stick', label: '<>', keys: 'arrows', axes: 'horizontal' }, head: { kind: 'stick', label: 'WASD', keys: 'wasd' }, mate: { kind: 'stick', label: '<>', keys: 'none', player: 2 }, ok: B('A', 'Enter', 'NumpadEnter'), x: B('X'), back: B('B', 'Backspace'), bell: B('Y', 'Space'), rb: B('RB'), lb: B('LB'), gas: B('RT'), rev: B('LT'), c1: B('1', 'Digit1'), c2: B('2', 'Digit2'), c3: B('3', 'Digit3'), pause: B('II', 'Escape', 'KeyP') } as never,
  start: 'title',
  scenes: { title: page((ctx) => new Title(ctx)) as never, calls: page((ctx) => new Calls(ctx)) as never, snow: page((ctx) => new Snow(ctx)) as never, train: page((ctx) => new Train(ctx)) as never, wall: page((ctx) => new Wall(ctx)) as never, wish: page((ctx) => new Wishes(ctx)) as never, route: page((ctx, d: { mode: Mode; n: number } | undefined) => new Route(ctx, d ?? { mode: 'story', n: 0 })) as never, ride: page((ctx, d: Setup | undefined) => new Ride(ctx, d ?? { mode: 'story', n: 0, route: [[0, 0], [0, 1], [0, 2], [0, 3]] as Node[], seat: 0 })) as never },
});
