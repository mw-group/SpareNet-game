// Example: a minimal 2048-style game written against the middle engine API only (core + grid module).
// It exists to check that the API is sufficient and pleasant to write; it is not a real game.
import { defineGame, type Actor, type Ctx } from '../engine/api/core';
import { grid, type Cell, type Dir } from '../engine/api/grid';

interface Tile { value: number; actor: Actor }

export default defineGame({
  screen: { width: 540, height: 960, orientation: 'portrait' },
  assets: { sounds: { merge: 'merge.wav' } },
  actions: {},
  start: 'play',
  scenes: {
    play: {
      enter(ctx: Ctx) {
        const board = grid<Tile>(ctx, { cols: 4, rows: 4, cell: 120 });
        let score = 0;
        const label = ctx.ui.text({ anchor: 'top', dy: -40, text: '0', size: 48 });

        const add = () => {
          const free = board.empty();
          if (free.length === 0) return;
          const cell = ctx.random.pick(free);
          const value = ctx.random.chance(0.9) ? 2 : 4;
          const pos = board.toWorld(cell.col, cell.row);
          const actor = ctx.world.spawn({ x: pos.x, y: pos.y, text: { text: String(value), size: 56 } });
          board.set(cell.col, cell.row, { value, actor });
        };

        const slide = (dir: Dir) => {
          let moved = false;
          // Walk the cells starting from the side the tiles move towards.
          const order = board.cells();
          if (dir === 'right' || dir === 'down') order.reverse();
          for (const start of order) {
            const tile = board.get(start.col, start.row);
            if (!tile) continue;
            let at: Cell = start;
            for (let to = board.next(at, dir); to; to = board.next(at, dir)) {
              const other = board.get(to.col, to.row);
              if (other && other.value !== tile.value) break;
              board.set(at.col, at.row, null);
              if (other) {
                other.actor.kill();
                tile.value *= 2;
                tile.actor.setText(String(tile.value));
                score += tile.value;
                ctx.audio.play('merge');
              }
              board.set(to.col, to.row, tile);
              at = to;
              moved = true;
              if (other) break;
            }
            if (at !== start) void board.place(tile.actor, at, 0.08);
          }
          if (!moved) return;
          label.set(String(score));
          add();
          if (board.empty().length === 0) ctx.goto('over', { score });
        };

        board.onSwipe(slide);
        add();
        add();
      },
    },
    over: {
      async enter(ctx: Ctx, data) {
        const score = (data as { score: number }).score;
        ctx.platform.rank.submit(score);
        ctx.platform.event('game_over', { score });
        await ctx.platform.ads.break();
        await ctx.ui.dialog({ title: `Score ${score}`, buttons: ['Play again'] });
        ctx.goto('play');
      },
    },
  },
});
