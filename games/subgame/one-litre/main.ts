// The Whole Litre: one litre, one old truck, twelve roads. Hold to burn, let go to roll.
//
// truck.ts is the law of the road and knows no pictures, roads.ts the twelve roads and the prices, lines.ts how three other
// drivers get along (written by lines-make.mjs), check.mjs plays everything with made-up players, view.ts paints the road,
// play.ts is a drive, sheets-ui.ts help and the end of a road, pages.ts title, road signs and yard, store.ts what is remembered,
// words.ts all texts, art.ts and brush.ts all pictures, sound-make.py the sounds, ui.ts the buttons.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { FILES } from './art';
import { FONTS, STYLE } from './look';
import { Roads, Title, Yard } from './pages';
import { Play, type Setup } from './play';
import { SOUNDS, hear } from './sounds';
import { dress } from './ui';

const open = (ctx: Ctx): void => { dress(ctx, STYLE, (c) => hear(c, 'tap', { volume: 0.7 })); };
let now: { update(dt: number): void; leave?(): void } | null = null;
const page = (make: (ctx: Ctx, data: never) => { update(dt: number): void; leave?(): void }): object => ({ controls: 'none', enter(ctx: Ctx, data: unknown) { open(ctx); now = make(ctx, data as never); }, update(_: Ctx, dt: number) { now?.update(dt); }, leave() { now?.leave?.(); now = null; } });
export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape' },
  assets: { images: Object.fromEntries(FILES.map((n) => [n, `img/${n}.png`])), fonts: FONTS, sounds: SOUNDS },
  // In the order of a gamepad's buttons: A, X, B, Y, both bumpers, right and left trigger.
  actions: { move: { kind: 'stick', label: '+', keys: 'both' }, ok: { kind: 'button', label: 'A', keys: ['Space', 'Enter', 'NumpadEnter'] }, swap: { kind: 'button', label: 'X', keys: ['KeyX'] }, back: { kind: 'button', label: 'B', keys: ['Backspace'] }, more: { kind: 'button', label: 'Y', keys: ['KeyY'] }, r1: { kind: 'button', label: 'R', keys: ['KeyR'] }, l1: { kind: 'button', label: 'L', keys: ['KeyL'] }, gas: { kind: 'button', label: 'RT', keys: ['KeyG'] }, stop: { kind: 'button', label: 'LT', keys: ['KeyB'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] } },
  start: 'title',
  scenes: {
    title: page((ctx) => new Title(ctx)) as never, roads: page((ctx, d: { end?: boolean }) => new Roads(ctx, d)) as never, play: page((ctx, d: Setup) => new Play(ctx, d ?? { road: 0 })) as never,
    yard: page((ctx, d: { at?: number; sound?: string }) => { if (d?.sound) hear(ctx, d.sound); return new Yard(ctx, d?.at); }) as never,
  },
});
