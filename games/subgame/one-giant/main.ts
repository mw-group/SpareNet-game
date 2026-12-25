// One Giant Between Us: two villages bid bowls of rice for the only giant, and every bowl that is spent goes to the other side.
//
// rules.ts is the law of the valley with the table of what a day is worth and the elder's thinking, lands.ts the twelve
// places, the prices and the further years, stage.ts the giant and the valley, play.ts one season, sheets-ui.ts what lies over
// it, pages.ts title, road and the walk at the end, store.ts what is remembered, words.ts all texts, art.ts and brush.ts all
// pictures, sound-make.py the sounds, ui.ts the buttons, check.mjs plays the valley many times.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { FILES } from './art';
import { FONTS, STYLE } from './look';
import { Road, Stroll, Title } from './pages';
import { Season, type Setup } from './play';
import { hear, SOUNDS } from './sounds';
import { dress } from './ui';

let now: { update(dt: number): void } | null = null;
const page = (make: (ctx: Ctx, data: never) => { update(dt: number): void }): object => ({ controls: 'none', enter(ctx: Ctx, data: unknown) { dress(ctx, STYLE, (c) => hear(c, 'tap', { volume: 0.7 })); now = make(ctx, data as never); }, update(_: Ctx, dt: number) { now?.update(dt); }, leave() { now = null; } });
export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: { images: Object.fromEntries(FILES.map((n) => [n, `img/${n}.png`])), fonts: FONTS, sounds: SOUNDS },
  // In the order of a gamepad's buttons: A, X, B, Y.
  actions: { move: { kind: 'stick', label: '+', keys: 'both' }, ok: { kind: 'button', label: 'A', keys: ['Space', 'Enter', 'NumpadEnter'] }, help: { kind: 'button', label: 'X', keys: ['KeyH'] }, back: { kind: 'button', label: 'B', keys: ['Backspace'] }, book: { kind: 'button', label: 'Y', keys: ['KeyB'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] } } as never,
  start: 'title',
  scenes: { title: page((ctx) => new Title(ctx)) as never, road: page((ctx, d: { duo?: boolean } | undefined) => new Road(ctx, !!d?.duo)) as never, season: page((ctx, d: Setup) => new Season(ctx, d ?? { part: 0 })) as never, stroll: page((ctx) => new Stroll(ctx)) as never },
});
