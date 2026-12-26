// Check game for the gate (engine/cocos/gate.ts): saves are there when the first scene reads them, whoever
// keeps them (this device for a guest, the platform for a signed-in player), and a save written here is kept.
// Each start reads `count`, says it, and writes one more. Then it plays one level of the content the platform keeps
// for it (content/): reads the level that is open, hands in results, and says what came back. Nothing to press.

import { defineGame, type Ctx } from '../../engine/api/core';

/** One level, as content/levels.ts holds it. The type lives with the game; the data does not. */
export interface Level { secret: string; size: number }

// The game code knows no browser types, so the console is reached through the global object.
const say = (what: string, data: unknown): void => (globalThis as { console?: { log(line: string): void } }).console?.log('[check] ' + what + ' ' + JSON.stringify(data));

/** What the game keeps on the platform: read the level that is open, win it, and try what must be refused. */
async function content(ctx: Ctx): Promise<void> {
  const c = ctx.content;
  if (!c.count('levels')) { say('content', 'none'); return; }
  // Asked quietly first: nothing may cover the game and its clock runs on; without an answer the game tries again itself.
  let ticks = 0;
  ctx.time.every(0.1, () => { ticks++; });
  const quiet = (): Promise<unknown> => c.get('prices', 0, { quiet: true });
  await quiet().then(
    (p) => say('quiet', { got: !!p, ticks }),
    async (e: Error) => { say('quiet failed', { ticks, said: e.message.slice(0, 40) }); await ctx.time.wait(1); say('quiet again', { got: !!(await quiet()), ticks }); },
  );
  const at = c.reached('levels');
  say('content', { count: c.count('levels'), info: c.info('levels', 2), reached: at, done: c.done('levels'), best: c.best('levels', 0) });
  const level = await c.get<Level>('levels', at);
  say('level', level);
  say('prices', await c.get<{ sword: number }>('prices'));
  // A level that is not open yet is not handed out.
  if (at + 5 < c.count('levels')) await c.get('levels', at + 5).then(() => say('locked', 'HANDED OUT'), (e: Error) => say('locked', e.message.includes('locked')));
  say('too soon', await c.result('levels', at, { won: true, score: 50 }));
  await ctx.time.wait(1.3);
  say('too high', await c.result('levels', at, { won: true, score: 101 }));
  say('won', await c.result('levels', at, { won: true, score: 40 + at, rank: 40 + at }));
  say('now', { reached: c.reached('levels'), done: c.done('levels'), best: c.best('levels', at) });
  // Songs open by groups of two: the harder level of the song that is open is played and won.
  const top = c.reached('songs');
  say('songs', { count: c.count('songs'), reached: top, done: c.done('songs') });
  say('song', await c.get('songs', top));
  if (top + 1 < c.count('songs')) await c.get('songs', top + 1).then(() => say('next song', 'HANDED OUT'), (e: Error) => say('next song locked', e.message.includes('locked')));
  await c.result('songs', top, { won: true, score: 1 });
  say('songs now', { reached: c.reached('songs'), done: c.done('songs') });
  // Trick shots open two ahead of those won: the last one that is open is won, skipping the one before it.
  const shot = c.reached('shots');
  say('shots', { reached: shot, done: c.done('shots'), won: [0, 1, 2, 3, 4, 5].filter((i) => c.won('shots', i)) });
  await c.get('shots', shot);
  await c.result('shots', shot, { won: true, score: 1 });
  say('shots now', { reached: c.reached('shots'), done: c.done('shots'), won: [0, 1, 2, 3, 4, 5].filter((i) => c.won('shots', i)) });
}

export default defineGame({
  screen: { width: 640, height: 360, orientation: 'landscape' },
  assets: {},
  actions: {},
  start: 'first',
  scenes: {
    first: {
      controls: 'none',
      enter(ctx) {
        const count = ctx.save.get('count', 0), words = ctx.save.get<{ text: string } | null>('words', null);
        say('read', { count, words });
        ctx.save.set('count', count + 1);
        ctx.save.set('words', { text: 'start ' + (count + 1) });
        say('wrote', { count: ctx.save.get('count', 0) });
        ctx.ui.text({ anchor: 'center', text: 'starts: ' + (count + 1), size: 40, color: '#ffffff' });
        void content(ctx);
      },
    },
  },
});
