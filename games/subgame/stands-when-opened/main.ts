// It Stands When You Open It: a pop-up book. How far from the spine and how tall, together at most twelve, or it will not shut.
//
// fold.ts is the law of the folded page, pages-data.ts the twelve pages, desk.ts the book and the hands on it, play.ts one book
// of the story, own.ts one's own book, side.ts the sheet of paper and the line of words, sheets-ui.ts what lies over the book,
// pages.ts title and shelf, store.ts what is remembered, words.ts all texts, art.ts and brush.ts all pictures, sound-make.py
// the sounds, ui.ts the buttons, check.mjs tries every written answer and how many changes people need.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { FILES } from './art';
import { FONTS, STYLE } from './look';
import { Own } from './own';
import { Shelf, Title } from './pages';
import { Book } from './play';
import { SOUNDS, hear } from './sounds';
import { dress } from './ui';

let now: { update(dt: number): void } | null = null;
const page = (make: (ctx: Ctx, data: never) => { update(dt: number): void }): object => ({ controls: 'none', enter(ctx: Ctx, data: unknown) { dress(ctx, STYLE, (c) => hear(c, 'tap', { volume: 0.7 })); now = make(ctx, data as never); }, update(_: Ctx, dt: number) { now?.update(dt); }, leave() { now = null; } });
export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape' },
  assets: { images: Object.fromEntries(FILES.map((n) => [n, `img/${n}.png`])), fonts: FONTS, sounds: SOUNDS },
  // In the order of a gamepad's buttons: A, X, B, Y, bumpers, triggers.
  actions: { move: { kind: 'stick', label: '+', keys: 'both' }, ok: { kind: 'button', label: 'A', keys: ['Space', 'Enter', 'NumpadEnter'] }, next: { kind: 'button', label: 'X', keys: ['KeyX', 'Tab'] }, back: { kind: 'button', label: 'B', keys: ['Backspace'] }, help: { kind: 'button', label: 'Y', keys: ['KeyH'] }, open: { kind: 'button', label: 'RB', keys: ['KeyE', 'PageUp'] }, shut: { kind: 'button', label: 'LB', keys: ['KeyQ', 'PageDown'] }, p1: { kind: 'button', label: '1', keys: ['Digit1'] }, p2: { kind: 'button', label: '2', keys: ['Digit2'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] }, p3: { kind: 'button', label: '3', keys: ['Digit3'] } } as never,
  start: 'title',
  scenes: { title: page((ctx) => new Title(ctx)) as never, shelf: page((ctx) => new Shelf(ctx)) as never, own: page((ctx) => new Own(ctx)) as never, book: page((ctx, d: { book: number; read?: boolean }) => new Book(ctx, d ?? { book: 0 })) as never },
});
