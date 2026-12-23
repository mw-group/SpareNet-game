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

        // Second part: the paged panel, the list, the places to save in and the log.
        const long = [
          'The ferry left the pier at half past six, when the fog still lay on the water and the gulls had not yet made up their minds about the day.',
          '',
          'Nobody on board had asked for the letter. It was simply there, under the sugar bowl, addressed in a hand that none of them knew, and it grew heavier the longer it was left unopened.',
          '',
          '渡船在六点半离开码头，雾还压在水面上。没有人要过那封信，它就放在糖罐下面，信封上的字迹谁也不认识，越是不拆，越是觉得沉。',
          '',
          '手紙は砂糖つぼの下にあった。だれも頼んでいないのに、そこにあった。開けないでいるほど、重くなっていくようだった。',
          '',
          'By noon the cook had read it twice, the deckhand had read it once and pretended he had not, and the captain had put it in the drawer where she kept things that were going to matter later.',
        ].join('\n');
        await s.read(long + '\n\n' + long, { title: 'The letter under the sugar bowl' });
        ctx.platform.event('read', { busy: s.busy });
        const places = s.slots<{ chapter: number }>(3);
        places.put(1, 'Chapter 2, the inn', { chapter: 2 });
        const where = await s.pickSlot(places, { title: 'Load', back: 'Back', none: 'Empty', empty: 'dead' });
        ctx.platform.event('slot', { where, chapter: places.get(where)?.data.chapter ?? null, log: s.log.length });
        const menu = await s.pick(['One', 'Two', 'Three', 'Four', 'Five', 'Six'], { title: 'Six rows', back: 'Back' });
        ctx.platform.event('menu', { menu });
        await s.showLog({ title: 'Log' });
        ctx.platform.event('logged', { busy: s.busy });
      },
    },
  },
});
