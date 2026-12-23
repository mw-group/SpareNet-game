// The Unfallen Snow: the new promise. The player puts it together, piece by piece, from words learned on the way.
// Nothing can go wrong: to a piece that does not fit, Winter has an answer.

import * as FX from './effects';
import { CREAM, easeOut, Heap, L, lengthOf, THREAD, wrap, type Stage } from './kit';
import { halt } from './menu';
import { hear } from './sounds';
import { NAMES, type Line } from './words';

const SONG: Line = ['the skipping song', '縄とびの歌', '跳绳的歌'];
/** The promise, in its order, which the three languages share. `from`: from whom it was learned. */
const RIGHT: { say: Line; from: Line }[] = [
  { say: ['Every year', '毎年、', '每年'], from: SONG },
  { say: ['somebody comes up to you', 'だれかが、のぼってくる。', '有一个人上山来'], from: SONG },
  { say: ['and stays till it gets light.', '明るくなるまで、そばにいる。', '陪你到天亮。'], from: NAMES.corvin },
  { say: ['Then goes home.', 'それから、家へ帰る。', '然后回家。'], from: NAMES.saya },
  { say: ['And comes back.', 'そして、またもどってくる。', '明年，再回来。'], from: NAMES.piri },
];
const WRONG: { say: Line; from: Line; reply: Line }[] = [
  { say: ['for ever and ever', 'ずっと、ずっと、', '永远永远'], from: NAMES.winter, reply: ['Then somebody would be waiting for her for ever and ever.', 'じゃあ、だれかが、ずっとずっと待つことになるよ。', '那就有人要永远永远等下去了。'] },
  { say: ['I won\'t let go.', 'はなさない。', '我不会放手。'], from: NAMES.doran, reply: ['If you don\'t let go, nobody can go home.', 'はなさないと、おうちに帰れないよ。', '不放手，就回不了家呀。'] },
  { say: ['Nobody gets hurt.', 'だれも、傷つかない。', '谁也不会受伤。'], from: NAMES.iori, reply: ['You can\'t know that.', 'それは、わからないよ。', '这个谁也说不准。'] },
  { say: ['before the first snow', '初雪が降る前に、', '第一场雪以前'], from: NAMES.saya, reply: ['I am the first snow.', '初雪って、ぼくのことだよ。', '第一场雪，就是我呀。'] },
];
const EARLY: Line = ['And before that?', 'そのまえは？', '在那之前呢？'];
const ASK: Line = ['What will you promise me?', 'ぼくに、なにを約束してくれる？', '你要答应我什么？'];
/** How the pieces lie on the table: five and up are the ones that do not fit. */
const TABLE = [5, 3, 0, 7, 1, 8, 4, 6, 2];

export async function newword(s: Stage, leave: () => void): Promise<void> {
  const all = new Heap(), told = new Heap(), line = new Heap(), was = { steer: s.steer, use: s.onUse, back: s.onBack, ground: s.onGround };
  s.deep++;
  s.steer = true;
  s.onUse = s.onGround = null;
  s.onBack = halt(s, all, leave, L.talk + 44);
  const veil = all.add(s.box(0, 0, 1700, 1000, '#141d26e0', L.talk + 40)), face = all.add(s.pic('p-winter', -440, 86, L.talk + 41, 0.74));
  await s.run(0.7, (k) => { veil.alpha = k; face.alpha = k; });
  const say = (l: Line): void => {
    told.clear();
    const rows = wrap(s.line(l), 28, 760).split('\n');
    rows.forEach((r, i) => told.add(s.text(-280, 60 + (rows.length - 1) * 19 - i * 38, r, 28, CREAM, L.talk + 42, 'left')));
  };
  /** The sentence as far as it is tied, with the cord under it. */
  const show = (n: number): void => {
    line.clear();
    const gap = 14, units = RIGHT.reduce((w, r) => w + lengthOf(s.line(r.say), 1), 0), size = Math.min(34, (1180 - gap * 4) / units);
    let x = -(units * size + gap * 4) / 2;
    RIGHT.forEach((r, i) => {
      const w = lengthOf(s.line(r.say), size);
      if (i < n) line.add(s.text(x + w / 2, 268, s.line(r.say), size, CREAM, L.talk + 43));
      line.add(s.box(x + w / 2, 236, w, 4, i < n ? THREAD : '#5d6c76', L.talk + 42, 2));
      if (i < n) line.add(s.pic('knot', x + w + gap / 2, 236, L.talk + 43, 0.5));
      x += w + gap;
    });
  };
  show(0);
  say(ASK);
  let next = 0, gone: number[] = [];
  while (next < RIGHT.length) {
    const cards = new Heap();
    let open = true;
    const n = await new Promise<number>((done) => {
      TABLE.forEach((id, i) => {
        const c = id < 5 ? RIGHT[id] : WRONG[id - 5];
        cards.add(s.button({ x: (i % 3 - 1) * 400, y: -100 - Math.floor(i / 3) * 98, w: 384, h: 88, label: s.line(c.say).replace(/[、。]$/, ''), note: s.line(c.from), size: 25, layer: L.talk + 44, tag: 'word' + id, off: gone.indexOf(id) >= 0, go: () => { if (open) { open = false; done(id); } } }));
      });
      if (s.ctx.input.device !== 'touch') s.lead('word' + TABLE.filter((id) => gone.indexOf(id) < 0)[0]);
    });
    cards.clear();
    if (n === next) { next++; gone = [...gone, n]; hear(s.ctx, 'knot', { volume: 0.8 }); told.clear(); show(next); }
    else if (n < 5) say(EARLY);
    else { gone = [...gone, n]; say(WRONG[n - 5].reply); }
  }
  told.clear();
  await s.wait(0.5);
  await s.run(0.9, (k) => { face.alpha = 1 - k; });
  await s.wait(0.6);
  const knot = all.add(s.pic('x-newknot', 60, -40, L.talk + 45));
  hear(s.ctx, 'vow', { volume: 0.9 });
  await s.run(1.4, (k) => { knot.alpha = k; knot.scaleX = knot.scaleY = 0.7 + 0.5 * easeOut(k); });
  s.fx.burst(FX.kept, 60, -40, { layer: L.talk + 46 });
  await s.wait(2.6);
  line.clear();
  await s.run(0.9, (k) => { for (const a of [veil, knot]) a.alpha = 1 - k; });
  all.clear();
  s.deep--;
  s.steer = was.steer; s.onUse = was.use; s.onBack = was.back; s.onGround = was.ground;
}
