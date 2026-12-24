// Soap Knows the Way: soap films between two panes of glass always find the shortest way. The player only sets the pegs,
// and the spot where three films meet slides to the bells by itself.
//
// film.ts is the law of the film, sheets.ts the twenty-four puzzles (check.mjs proves them), table.ts the board in the
// player's hands, view.ts the film as it is seen, play.ts one puzzle, free.ts the bare board, window.ts the room where
// finished films hang, store.ts what is remembered, words.ts all texts, art.ts and brush.ts all pictures, ui.ts buttons.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { FILES, prepare } from './art';
import { Free } from './free';
import { FONTS, STYLE } from './look';
import { Play, type Setup } from './play';
import { helpSheet, music } from './sheets-ui';
import { MUSIC, SOUNDS, hear } from './sounds';
import { allDone, gifts, memory } from './store';
import { Table } from './table';
import { Panel, dress } from './ui';
import { Glass } from './view';
import { Room } from './window';
import { TEXT, langOf } from './words';

const open = (ctx: Ctx): void => { dress(ctx, STYLE, (c) => hear(c, 'tap', { volume: 0.6 })); music(ctx); };
let front: { panel: Panel; over: Panel | null; table: Table; idle: number } | null = null;
let now: { update(dt: number): void; leave?(): void } | null = null;

/** The first page: the name stands on the glass, and the film round it can already be played with. */
function title(ctx: Ctx): void {
  const lang = langOf(ctx), w = TEXT[lang], mem = memory(ctx), n = allDone(mem);
  prepare(ctx, ['desk', 'board', 'peg-own', 'peg-nailed', 'glow', 'cursor', 'granny-calm', 'kid-glad', 'basin']);
  ctx.world.spawn({ x: 0, y: 0, image: 'desk', size: { width: 1720, height: 968 }, layer: -9 });
  ctx.world.spawn({ x: 0, y: 46, image: 'board', size: { width: 760, height: 614 }, layer: 0 });
  const glass = new Glass(ctx, 0, 44, 3, 1.108), table = new Table(ctx, glass, { own: 5, tray: () => ({ x: 9999, y: 0 }) });
  glass.light = n ? mem.room % 4 : 0;
  table.set([], [[1, 5], [15, 5], [2, 11], [14, 11], [8, 9]], true);
  const p = new Panel(ctx, 10, 0.2);
  p.text(0, 182, w.title, lang === 'zh' ? 84 : lang === 'ja' ? 70 : 60, { font: 'title', gradient: ['#ffffff', '#cfeaf0'], shadow: { color: '#0a141cd0', dy: -4, blur: 6 }, spacing: lang === 'zh' ? 8 : 0, fit: 660 }, -4);
  p.text(0, 122, w.line, 20, { color: '#d5e6ea', fit: 640 }, -4);
  ctx.world.spawn({ x: -392, y: -182, image: 'kid-glad', layer: 5 }); ctx.world.spawn({ x: 392, y: -172, image: 'granny-calm', layer: 5 });
  p.button(0, -172, 320, 66, 'main', () => { if (!n) ctx.goto('play', { sheet: 0 } satisfies Setup); else ctx.goto('window'); }, n ? w.go : w.start, 28);
  if (gifts(mem).board) { p.button(-88, -236, 168, 48, 'side', () => ctx.goto('free'), w.free, 19); p.button(88, -236, 168, 48, 'side', () => { front!.over = helpSheet(ctx, false, () => { front!.over = null; }); }, w.help, 19); }
  else p.button(0, -236, 200, 48, 'side', () => { front!.over = helpSheet(ctx, false, () => { front!.over = null; }); }, w.help, 19);
  front = { panel: p, over: null, table, idle: 0 };
}

export default defineGame({
  screen: { width: 960, height: 540, orientation: 'landscape' },
  assets: { images: Object.fromEntries(FILES.map((n) => [n, `img/${n}.png`])), fonts: FONTS, sounds: SOUNDS, music: MUSIC },
  // In the order of a gamepad's buttons: A, X, B, Y, RB, LB.
  actions: {
    move: { kind: 'stick', label: '+', keys: 'both' }, ok: { kind: 'button', label: 'A', keys: ['Space', 'Enter', 'NumpadEnter'] }, dip: { kind: 'button', label: 'X', keys: ['KeyR'] }, back: { kind: 'button', label: 'B', keys: ['Backspace'] },
    pop: { kind: 'button', label: 'Y', keys: ['KeyF'] }, take: { kind: 'button', label: 'RB', keys: ['KeyE'] }, blow: { kind: 'button', label: 'LB', keys: ['KeyQ'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
  },
  start: 'title',
  scenes: {
    title: {
      controls: 'none',
      enter(ctx) { open(ctx); title(ctx); },
      update(ctx, dt) {
        const f = front;
        if (!f) return;
        const p = ctx.input.pointer;
        if (f.over) f.over.update(dt); else { f.panel.update(dt); if (front === f && p.pressed && !f.panel.hit(p.x, p.y)) f.table.press(p.x, p.y); f.table.control(dt, true); }
        // Nobody touches it: now and then a peg wanders to another hole, and the film follows.
        f.idle = f.table.hand ? 0 : f.idle + dt;
        if (f.idle > 4.5) { f.idle = 0; const q = ctx.random.pick(f.table.own), a = ctx.random.next() * 6.28, x = Math.max(1, Math.min(15, Math.round(q.x + Math.cos(a) * 2))), y = Math.max(5, Math.min(11, Math.round(q.y + Math.sin(a) * 2))); if (f.table.own.every((o) => o === q || Math.hypot(o.x - x, o.y - y) >= 2.2)) { q.x = x; q.y = y; } }
        f.table.update(dt);
      },
      leave() { front = null; },
    },
    window: { controls: 'none', enter(ctx, data) { open(ctx); now = new Room(ctx, (data as { lit?: number } | undefined) ?? {}); }, update(_, dt) { now?.update(dt); }, leave() { now = null; } },
    play: { controls: 'none', enter(ctx, data) { open(ctx); now = new Play(ctx, (data as Setup | undefined) ?? { sheet: 0 }); }, update(_, dt) { now?.update(dt); }, leave() { now?.leave?.(); now = null; } },
    free: { controls: 'none', enter(ctx, data) { open(ctx); now = new Free(ctx, (data as object | undefined) ?? {}); }, update(_, dt) { now?.update(dt); }, leave() { now?.leave?.(); now = null; } },
  },
});
