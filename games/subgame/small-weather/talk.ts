// Small Weather, the sheet of paper with the words: who speaks, what is said, what may be answered.
import type { Actor } from '../../../engine/api/core';
import { INK, L, lengthOf, SOFT, type Button, type Stage } from './kit';
import { hear } from './sounds';
import { PEOPLE } from './words';

const LOW = -616, SIZE = 29, STEP = 40;

/** Shows a sheet and waits for "next" or for an answer; resolves to the number of the answer. */
export async function talk(s: Stage, who: string, text: string, answers: string[] = []): Promise<number> {
  const lines = s.wrapped(text, SIZE, 580), n = lines.split('\n').length, all: Actor[] = [], buttons: Button[] = [];
  const foot = answers.length ? answers.length * 88 + 10 : 0, tall = 92 + n * STEP + foot + (who ? 26 : 0), mid = LOW + tall / 2, top = LOW + tall;
  s.deep++;
  if (who && who !== 'cloud') all.push(s.pic('p-' + who, -210, top + 116, L.talk, 0.74));
  all.push(s.panel('ui-paper', 0, mid, 690, tall, L.talk + 1));
  if (who && who !== 'cloud') {
    const name = s.line(PEOPLE[who]), w = lengthOf(name, 26) + 60;
    all.push(s.panel('ui-button-main', -320 + w / 2, top - 6, w, 58, L.talk + 2), s.text(-320 + w / 2, top - 6, name, 26, '#fffaf0', L.talk + 3));
  }
  all.push(s.text(0, top - 46 - (who ? 26 : 0) - (n * STEP) / 2, lines, SIZE, INK, L.talk + 2));
  hear(s.ctx, 'page', { volume: 0.5 });
  await s.run(0.22, (k) => { for (const a of all) a.alpha = k; });
  const said = await new Promise<number>((done) => {
    if (!answers.length) {
      const mark = s.text(300, LOW + 32, '▼', 20, SOFT, L.talk + 3);
      all.push(mark);
      s.each(() => { mark.y = LOW + 32 + Math.sin(s.ctx.time.now * 3) * 3; }, () => mark.alive);
      // A tap anywhere reads on. The sheet waits a moment, so that a quick tap does not skip what nobody has read.
      s.spot({ x: 0, y: 0, w: 1700, h: 1700, layer: L.talk + 4, tag: 'next', alive: () => mark.alive, go: () => { hear(s.ctx, 'tap', { volume: 0.4 }); done(-1); } });
      return;
    }
    answers.forEach((a, i) => buttons.push(s.button({ x: 0, y: LOW + foot - 34 - i * 88, w: 620, h: 80, label: a, layer: L.talk + 4, tag: 'answer' + i, size: 28, go: () => done(i) })));
    if (s.ctx.input.device !== 'touch') s.lead('answer0');
  });
  for (const b of buttons) b.kill();
  for (const a of all) a.kill();
  s.deep--;
  return said;
}
