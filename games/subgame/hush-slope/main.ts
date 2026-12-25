// Hush, the Mountain: no enemy, only snow that remembers every step. The way up opens where an empty strip has been
// brought down first.
//
// slope.ts holds all rules and a player that finds ways, hills.ts the fifteen hills, prices and new hills, play.ts a day on
// a hill, sheets-ui.ts what lies over it, pages.ts title, hills, shop, fire and snow days, store.ts what is remembered,
// words.ts all texts, art.ts and brush.ts all pictures, sound-make.py the sounds, ui.ts the buttons, check.mjs a program
// that walks every hill many times.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { FILES } from './art';
import { FONTS, STYLE } from './look';
import { Fire, Hills, More, Shop, Title } from './pages';
import { Climb, type Setup } from './play';
import { hear, SOUNDS } from './sounds';
import { dress } from './ui';

let now: { update(dt: number): void } | null = null;
const page = (make: (ctx: Ctx, data: never) => { update(dt: number): void }): object => ({ controls: 'none', enter(ctx: Ctx, data: unknown) { dress(ctx, STYLE, (c) => hear(c, 'tap', { volume: 0.7 })); now = make(ctx, data as never); }, update(_: Ctx, dt: number) { now?.update(dt); }, leave() { now = null; } });
export default defineGame({
  screen: { width: 720, height: 1280, orientation: 'portrait', fill: true },
  assets: { images: Object.fromEntries(FILES.map((n) => [n, `img/${n}.png`])), fonts: FONTS, sounds: SOUNDS },
  // In the order of a gamepad's buttons: A, X, B, Y, then the shoulders.
  actions: { move: { kind: 'stick', label: '+', keys: 'both' }, ok: { kind: 'button', label: 'A', keys: ['Enter', 'NumpadEnter'] }, whistle: { kind: 'button', label: 'X', keys: ['Digit1'] }, back: { kind: 'button', label: 'B', keys: ['Backspace'] }, pole: { kind: 'button', label: 'Y', keys: ['Digit2'] }, swap: { kind: 'button', label: 'LB', keys: ['KeyQ'] }, here: { kind: 'button', label: 'RB', keys: ['Space'] }, undo: { kind: 'button', label: 'Z', keys: ['KeyZ'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] } } as never,
  start: 'title',
  scenes: { title: page((ctx) => new Title(ctx)) as never, hills: page((ctx) => new Hills(ctx)) as never, shop: page((ctx) => new Shop(ctx)) as never, fire: page((ctx) => new Fire(ctx)) as never, more: page((ctx) => new More(ctx)) as never, climb: page((ctx, d: Setup | undefined) => new Climb(ctx, d ?? { mode: 'story', n: 0 })) as never },
});
