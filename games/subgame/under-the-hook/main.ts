// Mind the Hook: a lighthouse is built part by part under a swinging hook, by one in the cab and one on the load.
//
// hook.ts the rules (levers in, state out, and the old hand who takes the other end), view.ts the site, play.ts one low tide,
// sheets-ui.ts what lies over it, pages.ts title, list and the lighting of the lamp, store.ts what is remembered, words.ts all
// texts, art.ts and brush.ts all pictures, sound-make.py the sounds, ui.ts the buttons, check.mjs programs that build the tower.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { FILES } from './art';
import { FONTS, STYLE } from './look';
import { Light, List, Title } from './pages';
import { Shift } from './play';
import { hear, SOUNDS } from './sounds';
import { dress } from './ui';

let now: { update(dt: number): void } | null = null;
const page = (make: (ctx: Ctx, data: never) => { update(dt: number): void }): object => ({ controls: 'none', enter(ctx: Ctx, data: unknown) { dress(ctx, STYLE, (c) => hear(c, 'tap', { volume: 0.7 })); now = make(ctx, data as never); }, update(_: Ctx, dt: number) { now?.update(dt); }, leave() { now = null; } }), B = (label: string, ...keys: string[]): object => ({ kind: 'button', label, keys }), B2 = (label: string): object => ({ kind: 'button', label, keys: [], player: 2 });
export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: { images: Object.fromEntries(FILES.map((n) => [n, `img/${n}.png`])), fonts: FONTS, sounds: SOUNDS },
  // Buttons in the order of a gamepad: A, X, B, Y, right and left shoulder, right and left trigger. The second gamepad works below.
  actions: { move: { kind: 'stick', label: '+', keys: 'both' }, crane: { kind: 'stick', label: 'WASD', keys: 'wasd' }, walk: { kind: 'stick', label: '<>', keys: 'arrows' }, mate: { kind: 'stick', label: '<>', keys: 'none', player: 2 }, ok: B('A', 'Enter', 'NumpadEnter'), x: B('X', 'Space'), back: B('B', 'Backspace'), y: B('Y'), rb: B('RB'), lb: B('LB'), up: B('RT', 'KeyR'), low: B('LT', 'KeyF'), pause: B('II', 'Escape', 'KeyP'), mok: B2('A'), mx: B2('X'), mb: B2('B'), my: B2('Y'), mrb: B2('RB'), mlb: B2('LB') } as never,
  start: 'title',
  scenes: { title: page((ctx) => new Title(ctx)) as never, site: page((ctx) => new Shift(ctx, { tower: true }).ready()) as never, again: page((ctx, d: { n?: number } | undefined) => new Shift(ctx, { again: d?.n ?? 0 }).ready()) as never, yard: page((ctx) => new Shift(ctx, { yard: true })) as never, list: page((ctx) => new List(ctx)) as never, light: page((ctx) => new Light(ctx)) as never },
});
