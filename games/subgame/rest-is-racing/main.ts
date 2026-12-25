// Rest Is Racing: eight dogs that never say they are tired, and somebody at the brake.
//
// race.ts snow, dogs, sleep and the eight races (moves in, state out), band.ts the time strip, view.ts the road from the side,
// play.ts a race with hands, sheets-ui.ts what lies over it, pages.ts title, races, team, gear and other trails, store.ts what
// is remembered, words.ts all texts, art.ts and brush.ts all pictures, sound-make.py the sounds, ui.ts the buttons, check.mjs
// programs that run every race many times.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { FILES } from './art';
import { FONTS, STYLE } from './look';
import { Gear, More, Races, Team, Title } from './pages';
import { Trail } from './play';
import { hear, SOUNDS } from './sounds';
import { memory, type Kind, type Setup } from './store';
import { dress } from './ui';

let now: { update(dt: number): void } | null = null;
const page = (make: (ctx: Ctx, data: never) => { update(dt: number): void }): object => ({ controls: 'none', enter(ctx: Ctx, data: unknown) { dress(ctx, STYLE, (c) => hear(c, 'tap', { volume: 0.7 })); now = make(ctx, data as never); }, update(_: Ctx, dt: number) { now?.update(dt); }, leave() { now = null; } }), B = (label: string, ...keys: string[]): object => ({ kind: 'button', label, keys });
export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: { images: Object.fromEntries(FILES.map((n) => [n, `img/${n}.png`])), fonts: FONTS, sounds: SOUNDS },
  // Buttons in the order of a gamepad: A, X, B, Y, right and left shoulder, right and left trigger.
  actions: { move: { kind: 'stick', label: '+', keys: 'both' }, ok: B('A', 'Enter', 'NumpadEnter'), soup: B('X', 'Space', 'KeyX'), back: B('B', 'Backspace'), front: B('Y', 'KeyL'), more: B('RB', 'Equal', 'KeyE', 'WheelUp'), less: B('LB', 'Dash', 'KeyQ', 'WheelDown'), fast: B('RT', 'KeyF'), pause: B('II', 'Escape', 'KeyP') } as never,
  start: 'title',
  scenes: { title: page((ctx) => new Title(ctx)) as never, races: page((ctx) => new Races(ctx)) as never, team: page((ctx, d: { kind: Kind; n: number } | undefined) => new Team(ctx, d ?? { kind: 'race', n: 0 })) as never, gear: page((ctx, d: { kind?: Kind; n?: number } | undefined) => new Gear(ctx, d ?? {})) as never, more: page((ctx) => new More(ctx)) as never, trail: page((ctx, d: Setup | undefined) => new Trail(ctx, d ?? { kind: 'race', n: 0, team: [...memory(ctx).team], lead: 0 })) as never },
});
