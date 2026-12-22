// Implementation of the grid module.
// Board logic is plain data; gestures are read from the core's pointer, so nothing here
// depends on the base engine except the arrow-key lookup on the runtime.

import type { Actor, Off, Vec2 } from '../api/core';
import type { Board, Cell, Dir, GridOpts } from '../api/grid';
import { registerModule, type Runtime } from './runtime';

const STEP: Record<Dir, [number, number]> = { up: [0, -1], down: [0, 1], left: [-1, 0], right: [1, 0] };
const ARROWS: [string, Dir][] = [['ArrowUp', 'up'], ['ArrowDown', 'down'], ['ArrowLeft', 'left'], ['ArrowRight', 'right']];
/** A drag shorter than this many pixels counts as a tap. */
const SWIPE_MIN = 28;

function listeners<F>() {
  const list: F[] = [];
  return { list, add(fn: F): Off { list.push(fn); return () => { const i = list.indexOf(fn); if (i >= 0) list.splice(i, 1); }; } };
}

function create(rt: Runtime, opts: GridOpts) {
  const { cols, rows, cell } = opts;
  const cx = opts.center?.x ?? 0, cy = opts.center?.y ?? 0;
  const left = cx - (cols * cell) / 2, top = cy + (rows * cell) / 2;
  const data: (unknown | null)[] = new Array(cols * rows).fill(null);
  const swipes = listeners<(dir: Dir) => void>();
  const taps = listeners<(cell: Cell) => void>();
  const drags = listeners<(from: Cell, to: Cell) => void>();

  const inside = (col: number, row: number) => col >= 0 && row >= 0 && col < cols && row < rows;
  const toWorld = (col: number, row: number): Vec2 => ({ x: left + (col + 0.5) * cell, y: top - (row + 0.5) * cell });
  const toCell = (x: number, y: number): Cell | null => {
    const col = Math.floor((x - left) / cell), row = Math.floor((top - y) / cell);
    return inside(col, row) ? { col, row } : null;
  };
  const get = (col: number, row: number) => (inside(col, row) ? data[row * cols + col] : null);
  const set = (col: number, row: number, value: unknown | null) => { if (inside(col, row)) data[row * cols + col] = value; };

  const api: Board<unknown> = {
    cols, rows, inside, toWorld, toCell, get, set,
    swap(a, b) { const t = get(a.col, a.row); set(a.col, a.row, get(b.col, b.row)); set(b.col, b.row, t); },
    cells() { const out: Cell[] = []; for (let row = 0; row < rows; row++) for (let col = 0; col < cols; col++) out.push({ col, row }); return out; },
    empty() { return api.cells().filter((c) => get(c.col, c.row) == null); },
    next(c, dir) { const [dc, dr] = STEP[dir]; return inside(c.col + dc, c.row + dr) ? { col: c.col + dc, row: c.row + dr } : null; },
    matches(min, same = (a, b) => a === b) {
      const runs: Cell[][] = [];
      const scan = (count: number, len: number, at: (line: number, i: number) => Cell) => {
        for (let line = 0; line < count; line++) {
          let run: Cell[] = [];
          for (let i = 0; i <= len; i++) {
            const c = i < len ? at(line, i) : null;
            const v = c ? get(c.col, c.row) : null;
            const prev = run.length ? get(run[0].col, run[0].row) : null;
            if (c && v != null && prev != null && same(prev, v)) { run.push(c); continue; }
            if (run.length >= min) runs.push(run);
            run = c && v != null ? [c] : [];
          }
        }
      };
      scan(rows, cols, (row, col) => ({ col, row }));
      scan(cols, rows, (col, row) => ({ col, row }));
      return runs;
    },
    fall() {
      const moves: { from: Cell; to: Cell }[] = [];
      for (let col = 0; col < cols; col++) {
        let free = rows - 1;
        for (let row = rows - 1; row >= 0; row--) {
          const v = get(col, row);
          if (v == null) continue;
          if (row !== free) { set(col, free, v); set(col, row, null); moves.push({ from: { col, row }, to: { col, row: free } }); }
          free--;
        }
      }
      return moves;
    },
    place(actor: Actor, c: Cell, seconds = 0) {
      const p = toWorld(c.col, c.row);
      if (seconds <= 0) { actor.x = p.x; actor.y = p.y; return Promise.resolve(); }
      return actor.tween(p, seconds);
    },
    onSwipe: (fn) => swipes.add(fn),
    onTapCell: (fn) => taps.add(fn),
    onDragCell: (fn) => drags.add(fn),
  };

  // Gesture tracking: remember where the press began, decide on release (swipe or tap),
  // and report a cell drag as soon as the finger has crossed into a neighbouring cell.
  let start: Vec2 | null = null;
  let dragged = false;
  let wasDown = false;
  const dirOf = (dx: number, dy: number): Dir => (Math.abs(dx) > Math.abs(dy) ? (dx > 0 ? 'right' : 'left') : dy > 0 ? 'up' : 'down');

  return {
    api,
    update() {
      for (const [code, dir] of ARROWS) if (rt.keyPressed(code)) for (const fn of [...swipes.list]) fn(dir);

      const p = rt.ctx.input.pointer;
      if (p.pressed) { start = { x: p.x, y: p.y }; dragged = false; }
      if (start && p.down && !dragged && drags.list.length) {
        const from = toCell(start.x, start.y);
        const dx = p.x - start.x, dy = p.y - start.y;
        if (from && Math.max(Math.abs(dx), Math.abs(dy)) > cell / 2) {
          dragged = true;
          const to = api.next(from, dirOf(dx, dy));
          if (to) for (const fn of [...drags.list]) fn(from, to);
        }
      }
      // A quick tap can go down and up inside one frame, so a fresh press counts as having been down.
      if (start && (wasDown || p.pressed) && !p.down) {
        const dx = p.x - start.x, dy = p.y - start.y;
        if (Math.hypot(dx, dy) >= SWIPE_MIN) { for (const fn of [...swipes.list]) fn(dirOf(dx, dy)); }
        else if (!dragged) { const c = toCell(start.x, start.y); if (c) for (const fn of [...taps.list]) fn(c); }
        start = null;
      }
      wasDown = p.down;
    },
  };
}

registerModule('grid', (rt, opts) => create(rt, opts as GridOpts));
