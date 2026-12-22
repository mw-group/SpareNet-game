// Check game for the story module. Not a real game: a few lines, a choice, and a line that depends on it,
// with every step reported through platform events so a build can be tested by a script.
import { defineGame, type Ctx } from '../../engine/api/core';
import { story } from '../../engine/api/story';

export default defineGame({
  screen: { width: 960, height: 540, orientation: 'landscape' },
  assets: { images: { hero: 'img/hero.png' } },
  actions: { ok: { kind: 'button', keys: ['Space', 'Enter'], label: 'OK' } },
  start: 'talk',
  scenes: {
    talk: {
      controls: 'none',
      async enter(ctx: Ctx) {
        const s = story(ctx, { speed: 30 });
        ctx.platform.event('ready', { busy: s.busy });
        await s.say([
          { name: 'Mika', portrait: 'hero', text: 'This first line is long on purpose, so that it has to wrap onto a second row inside the box and takes a while to type out.' },
          { name: 'Ren', portrait: 'hero', side: 'right', text: '第二句是中文，用来确认换行和逐字显示对中文也有效。' },
          'A line without a speaker.',
        ]);
        ctx.platform.event('said', { busy: s.busy });
        const picked = await s.choose(['Go left', 'Go right', 'Stay here'], { name: 'Mika', text: 'Which way?' });
        ctx.platform.event('picked', { picked });
        s.clear();
        await s.say(picked === 1 ? 'You went right.' : 'You did not go right.');
        ctx.platform.event('done', { busy: s.busy });
      },
    },
  },
});
