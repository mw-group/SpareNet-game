// The Red Pencil: a detective story for a proofreader. Seven people, one snowed-in inn, and lines that do not agree.
//
// types.ts   what a case is made of
// cases.ts   the list of cases; each case has its own files (bell.ts, bell-cards.ts, bell-talk.ts ...)
// rules.ts   one night of work without any drawing; check-cases.mjs proves every case with it
// words.ts   every word outside the cases
// look.ts    every picture with its size
// kit.ts     pictures, texts, buttons, movement, keys and gamepad
// night.ts   rooms, talks, notebook, last sentence
// main.ts    the title, the end of a case, and the game itself
import { defineGame, type Ctx } from '../../../engine/api/core';
import { CASES } from './cases';
import { CREAM, easeOut, GREY, H, INK, L, RED, Stage, W } from './kit';
import { HAVE, IMAGES, LATER } from './look';
import { nightScene, showHelp } from './night';
import { MUSIC, SOUNDS } from './sounds';

const progress = (ctx: Ctx): Record<string, number> => ctx.save.get<Record<string, number>>('done', {});

function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx);
  void ctx.load(LATER);
  if (MUSIC.inn) ctx.audio.music('inn', { volume: 0.5, fade: 1 });
  if (HAVE.has('title')) s.pic('title', 0, 0, L.back);
  else s.box(0, 0, 760, H + 40, '#18233f', L.back);
  s.snow(H / 2 + 20);
  s.print(0, 520, s.say('title'), s.lang ? 84 : 92, CREAM, L.top);
  s.line(0, 452, 430, L.top, 8);
  s.text(0, 398, s.say('subtitle'), 29, CREAM, L.top, { width: 600 });

  const done = progress(ctx);
  const high = 160, first = -235 - (3 - CASES.length) * 60;
  CASES.forEach((c, i) => {
    const y = first - i * (high + 12), open = i === 0 || !!done[CASES[i - 1].id];
    const saved = ctx.save.get<{ marks: string[] } | null>('night-' + c.id, null);
    const plate = s.plate('paper', 0, y, 660, high, L.paper);
    if (!open) plate.alpha = 0.7;
    s.text(-188, y + 40, s.say('case', i + 1), 24, RED, L.text, { width: 200, align: 'left' });
    s.print(0, y + 38, s.t(c.title), 34, INK, L.text, 390);
    s.text(0, y - 24, open ? s.t(c.teaser) : s.say('shut', i), 24, GREY, L.text, { width: 580, max: 2 });
    if (done[c.id]) for (let k = 0; k < done[c.id]; k++) s.line(218 + k * 34, y + 40, 26, L.text, 6);
    const go = (): void => {
      if (!open) return;
      if (!done[c.id] || !saved) { ctx.goto('night', i); return; }
      void ctx.ui.dialog({ title: s.say('restart'), buttons: [s.say('resume'), s.say('yes'), s.say('later')], back: 2 }).then((b) => { if (b === 2) return; if (b) ctx.save.set('night-' + c.id, null); ctx.goto('night', i); });
    };
    s.press([plate], 660, high, 'case-' + (i + 1), go, { first: open && !done[c.id] });
  });
  s.button(292, 634, 110, 60, '?', L.paper, 'help', () => showHelp(s, () => undefined), { size: 30 });
}

/** The end of a case: how clean the page is. */
function doneScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx);
  const { index, pencils, clock, lost } = data as { index: number; pencils: number; clock: string; lost: number };
  const c = CASES[index], done = progress(ctx);
  done[c.id] = Math.max(done[c.id] ?? 0, pencils);
  ctx.save.set('done', done);
  ctx.save.set('night-' + c.id, null);
  ctx.platform.event('level_end', { level: index + 1, won: true, pencils: pencils, lost: lost });
  ctx.platform.rank.submit(Object.values(done).reduce((a, b) => a + b, 0) * 100);

  s.pic('desk', 0, 0, L.back);
  s.plate('paper', 0, 60, 680, 1000, L.paper);
  s.print(0, 470, s.say('doneTitle'), 58, INK, L.text);
  s.text(0, 400, s.say('case', index + 1), 28, RED, L.text);
  s.print(0, 340, s.t(c.title), 40, INK, L.text, 600);
  for (let i = 0; i < 3; i++) {
    const a = s.pic('pencil', 0, 220 - i * 78, L.text, 0.95), on = i < pencils, x = a.x;
    a.alpha = on ? 0 : 0.18;
    if (on) void s.run(0.4, (k) => { a.alpha = k; a.x = x - 120 * (1 - easeOut(k)); }, 0.4 + i * 0.35);
  }
  s.text(0, -30, s.say(pencils === 3 ? 'best' : pencils === 2 ? 'good' : 'fair'), 32, INK, L.text, { width: 560 });
  s.text(0, -120, s.say('time', clock), 30, GREY, L.text);
  s.text(0, -168, s.say('lost', lost), 30, GREY, L.text);
  const more = index + 1 < CASES.length;
  if (more) s.button(0, -290, 460, 104, s.say('case', index + 2), L.text, 'next-case', () => { void ctx.platform.ads.break().then(() => ctx.goto('night', index + 1)); }, { look: 'red', size: 36, first: true });
  else s.text(0, -280, s.say('soon'), 28, GREY, L.text);
  s.button(0, -530, 460, 96, s.say('toTitle'), L.text, 'title', () => ctx.goto('title'), { size: 32, first: !more, back: true });
}

const key = (label: string, ...keys: string[]): { kind: 'button'; label: string; keys: string[] } => ({ kind: 'button', label: label, keys: keys });

export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait' },
  assets: {
    images: IMAGES, later: LATER, sounds: SOUNDS, music: MUSIC,
    fonts: { print: { ja: 'print-ja.ttf', en: 'print-ja.ttf', zh: 'print-zh.ttf' }, body: 'body.ttf' },
  },
  actions: {
    // The first two are A and X of a gamepad, the fourth is B.
    walk: { kind: 'stick', label: 'Choose', keys: 'both' },
    use: key('OK', 'Enter', 'Space'), book: key('Notebook', 'KeyN'), back: key('Back', 'Escape', 'Backspace'),
  },
  start: 'title',
  scenes: {
    title: { enter: titleScene, controls: 'none' },
    night: { enter: nightScene, controls: 'none' },
    done: { enter: doneScene, controls: 'none' },
  },
});
