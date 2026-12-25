// Home Is a Piece of Ice: a floe that melts all day and is poured bigger at night, forty days to the shore.
//
// ice.ts the rules (moves in, state out), view.ts the floe with everybody on it, play.ts a voyage with hands, sheets-ui.ts what
// lies over it, pages.ts title and shore, store.ts what is remembered, words.ts all texts, art.ts and brush.ts all pictures,
// sound-make.py the sounds, ui.ts the buttons, check.mjs programs that drift home many times.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { FILES } from './art';
import { FONTS, STYLE } from './look';
import { Shore, Title } from './pages';
import { Drift } from './play';
import { hear, SOUNDS } from './sounds';
import { cast, memory } from './store';
import { dress } from './ui';

let now: { update(dt: number): void } | null = null;
const page = (make: (ctx: Ctx, data: never) => { update(dt: number): void }): object => ({ controls: 'none', enter(ctx: Ctx, data: unknown) { dress(ctx, STYLE, (c) => hear(c, 'tap', { volume: 0.7 })); now = make(ctx, data as never); }, update(_: Ctx, dt: number) { now?.update(dt); }, leave() { now = null; } }), B = (label: string, ...keys: string[]): object => ({ kind: 'button', label, keys });
export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: { images: Object.fromEntries(FILES.map((n) => [n, `img/${n}.png`])), fonts: FONTS, sounds: SOUNDS },
  // Buttons in the order of a gamepad: A, X, B, Y, right and left shoulder, right and left trigger.
  actions: { move: { kind: 'stick', label: '+', keys: 'both' }, ok: B('A', 'Enter', 'NumpadEnter'), water: B('X', 'Space'), back: B('B', 'Backspace'), go: B('Y', 'KeyN'), fire: B('RB', 'KeyF'), lift: B('LB', 'KeyG'), build: B('RT', 'KeyT'), things: B('LT', 'KeyH'), fast: B('>>', 'KeyV'), pause: B('II', 'Escape', 'KeyP') } as never,
  start: 'title',
  scenes: { title: page((ctx) => new Title(ctx)) as never, drift: page((ctx) => { if (!memory(ctx).rest) cast(ctx, 0); return new Drift(ctx); }) as never, shore: page((ctx, d: { fresh?: boolean } | undefined) => new Shore(ctx, !!d?.fresh)) as never },
});
