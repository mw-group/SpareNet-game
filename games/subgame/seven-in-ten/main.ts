// Seven Times in Ten: every evening omens are read and a board is hung from one to nine; the next day it rains, or not. Scenes outside of an evening.
// Files: rules.ts (omens, honest numbers, beans; proved by check-odds.mjs), state.ts (what is remembered), play.ts (one evening), dish.ts (a hundred beans),
// village.ts (the street, night and rain), away.ts (villages without a book), art.ts and pix.ts (pixels), kit.ts, words.ts, sounds.ts.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { awayScene } from './away';
import { CREAM, FILES, forget, H, INK, ORANGE, RAIN, ROSE, STRAW, W as WIDE } from './art';
import { easeOut, Stage } from './kit';
import { playScene } from './play';
import { hear, MUSIC, SOUNDS } from './sounds';
import { book, have, nowOf, purse, roofOn, type Done } from './state';
import { L, rainOn } from './village';
import { CLOTH, ROOF, say, TENTHS, W } from './words';

function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx), t = (key: string): string => say(W[key], s.lang), now = nowOf(ctx), old = now.week > 0 || now.day > 0;
  for (let i = 0; i < 5; i++) forget(ctx, 'scene' + i);
  ctx.audio.music('evening', { volume: 0.4, fade: 1 });
  s.pic('title', 0, 0, L.back);
  t('title').split('\n').forEach((x, i, all) => { const y = 520 - i * 128, a = s.print(all.length > 1 && s.lang !== 0 ? (i ? 60 : -90) : 0, y, x, s.lang ? 132 : 112, CREAM, L.text, 640, '#241a3e'); a.alpha = 0; void s.run(0.5, (k) => { a.alpha = k; a.y = y + 24 * (1 - easeOut(k)); }, 0.1 + i * 0.2); });
  // The board swings very little, like a thing on two hooks.
  const big = s.pic('big', -176, 170, L.front);
  void s.run(0.5, (k) => { big.y = 170 + 40 * (1 - easeOut(k)); });
  s.plate('veil', 0, -238, 672, 128, L.low);
  s.text(0, -238, t('intro'), 29, CREAM, L.text, { width: 632, max: 3 });
  s.button(0, -380, 500, 116, t(old ? 'goOn' : 'start'), L.low, 'start', () => { if (ctx.save.get<Done | null>('done', null)) ctx.goto('book'); else ctx.goto('play'); }, { look: 'primary', size: 46, first: true });
  if (old) {
    s.button(-154, -516, 292, 88, t('book'), L.low, 'book', () => ctx.goto('book'), { icon: 'book', size: 30 });
    s.button(154, -516, 292, 88, t('shop'), L.low, 'shop', () => ctx.goto('shop'), { icon: 'bag', size: 30 });
    if (now.week >= 10) s.button(0, -606, 500, 64, t('away'), L.low, 'away', () => ctx.goto('away'), { look: 'dark', size: 28 });
  }
}

export function head(s: Stage, title: string, go: () => void): { set: (n: number) => void } {
  s.button(-304, 588, 88, 76, '', L.head, 'back', go, { icon: 'back', back: true });
  s.print(-34, 588, title, 38, CREAM, L.head, 400);
  s.plate('say', 268, 588, 148, 64, L.head); s.pic('bean', 222, 588, L.head + 1);
  const n = s.print(286, 588, String(purse(s.ctx)), 34, INK, L.head + 1, 90);
  return { set: (v) => n.setText(String(v)) };
}

// ───────── The ledger ─────────

function bookScene(ctx: Ctx): void {
  const s = new Stage(ctx), t = (key: string, ...v: (string | number)[]): string => say(W[key], s.lang, ...v), done = ctx.save.get<Done | null>('done', null), b = book(ctx);
  ctx.audio.music('evening', { volume: 0.4, fade: 1 });
  hear(ctx, 'page', { volume: 0.6 });
  if (done) ctx.save.set('done', null);
  s.box(0, 0, WIDE, H, '#3a2c50', L.back);
  for (let i = 0; i < 40; i++) s.box(0, 624 - i * 32, WIDE, 4, '#423358', L.back);
  head(s, done ? t('weekDone') : t('book'), () => ctx.goto('title'));
  const y0 = done ? 60 : 300;
  if (done) {
    s.plate('say', 0, 392, 680, 264, L.low);
    s.text(-312, 484, t('got'), 30, ROSE, L.text, { width: 300, align: 'left', max: 1 });
    for (let i = 0; i < 21; i++) { const a = s.pic(i < done.beans ? 'bean' : 'noBean', -20 + (i % 7) * 50, 500 - Math.floor(i / 7) * 40, L.text, 0.86); if (i < done.beans) { a.alpha = 0; void s.run(0.12, (k) => { a.alpha = k; }, 0.3 + i * 0.05); } }
    [t('rainDays', done.rain), t('weekLine', done.same), t('weekHead', done.plain)].forEach((x, i) => s.text(-312, 376 - i * 40, x, 27, INK, L.text, { width: 640, align: 'left', max: 1 }));
    s.pic('cloth' + done.week % 10, -260, 196, L.low, 0.9);
    s.text(-158, 196, t(done.cloth >= 3 ? 'clothDry' : 'clothWet', say(CLOTH[done.week % 10], s.lang)), 27, CREAM, L.text, { width: 490, align: 'left', max: 3 });
  } else if (have(ctx).includes('gauge')) { s.pic('gauge', -170, 478, L.low); s.text(20, 478, t('mm', ctx.save.get('mm', 0)), 30, CREAM, L.text, { width: 420, max: 1 }); }
  // Nine columns.
  s.print(0, y0 + 66, t('bookHead'), 34, STRAW, L.text, 660);
  const floor = y0 - 370, tall = 380;
  s.box(0, floor + tall / 2, 684, tall + 12, '#241a3a', L.low);
  for (let i = 1; i < 10; i++) s.box(0, floor + tall * i / 10, 676, 2, '#392c56', L.low + 1);
  let n = 0, rained = 0, bold = 0, spread = 0;
  for (let i = 1; i <= 9; i++) {
    const [c, r] = b[i], x = (i - 5) * 74, share = c ? r / c : 0;
    n += c; rained += r;
    // How far the numbers said are from the middle, against how far the sky went to the same side.
    bold += Math.abs(i - 5) / 10 * c; spread += (i >= 5 ? share - 0.5 : 0.5 - share) * c;
    if (c >= 10) {
      const h = Math.max(8, tall * share), a = s.box(x, floor + h / 2, 52, h, RAIN, L.low + 2), d = s.box(x, floor + h - 4, 52, 8, '#c4e6fa', L.low + 3);
      void s.run(0.6, (k) => { const v = Math.max(8, h * easeOut(k)); a.scaleY = v / h; a.y = floor + v / 2; d.y = floor + v - 4; }, 0.4 + i * 0.05);
    } else for (let k = 0; k < c; k++) s.pic(k < r ? 'drop' : 'sun', x + (k % 2 ? 13 : -13), floor + 20 + Math.floor(k / 2) * 28, L.low + 2, 0.75);
    s.box(x, floor + tall * i / 10, 64, 6, CREAM, L.low + 4);
    s.print(x, floor - 34, String(i), 38, c >= 10 ? ORANGE : CREAM, L.text, 60);
    s.print(x, floor - 74, c ? '×' + c : '·', 25, '#b9add4', L.text, 70);
  }
  let words = '';
  const ripe = [1, 2, 3, 4, 5, 6, 7, 8, 9].filter((i) => b[i][0] >= 10), hit = ripe.find((i) => Math.round(b[i][1] / b[i][0] * 10) === i && i !== 1) ?? ripe.find((i) => Math.round(b[i][1] / b[i][0] * 10) === i);
  if (n >= 20) { const over = (bold - spread) / n; words = over > 0.07 ? t('vSure') : over < -0.07 ? t('vShy') : hit ? t('vGood', say(TENTHS[hit], s.lang), say(TENTHS[hit], s.lang)) : t('vStraight'); }
  s.plate('say', 0, floor - 158, 684, 104, L.low);
  s.text(0, floor - 158, words || t(ripe.length ? 'bookHelp' : 'tooFew'), 29, INK, L.text, { width: 644, max: 2 });
  const y = floor - 268;
  if (done) {
    s.button(done.week === 9 ? 0 : 124, y, done.week === 9 ? 460 : 420, 92, t('nextWeek'), L.low, 'next', () => ctx.goto('play'), { look: 'primary', size: 36, first: true });
    if (done.week !== 9) s.button(-216, y, 236, 92, t('shop'), L.low, 'shop', () => ctx.goto('shop'), { icon: 'bag', size: 28 });
    ctx.platform.mayLeave(true);
    if (done.week === 9) void s.run(1.4, () => undefined).then(() => yearSheet(s));
  } else s.button(0, y, 460, 92, t('goOn'), L.low, 'next', () => ctx.goto('play'), { look: 'primary', size: 36, first: true });
  void rained;
}
/** After ten times seven days. */
function yearSheet(s: Stage): void {
  hear(s.ctx, 'win', { volume: 0.8 });
  s.open((close) => {
    const z = L.over;
    s.plate('veil', 0, 0, WIDE, H, z);
    s.pic('house0', 30, 330, z + 1, 1.1); s.pic('cloth9', 136, 326, z + 2, 0.62); s.pic('glad0', -210, 270, z + 1, 1.2);
    s.text(0, 40, say(W.yearEnd, s.lang), 40, CREAM, z + 1, { width: 600, max: 4 });
    s.plate('say', 0, -170, 640, 210, z + 1); s.text(0, -170, say(W.yearText, s.lang), 29, INK, z + 2, { width: 590, max: 5 });
    s.button(0, -400, 440, 104, say(W.resume, s.lang), z + 1, 'close', close, { look: 'primary', size: 40, first: true, back: true });
    s.ctx.platform.event('level_end', { level: 'year', clear: true });
  });
}

// ───────── The bean shop ─────────

const THINGS: [string, number, string, string, string][] = [['bowl2', 12, 'bowls', 'bowl2', 'bowl2Text'], ['window', 20, 'window', 'window', 'windowText'], ['gauge', 20, 'gauge', 'gaugeName', 'gaugeText'], ['notes', 52, 'note', 'notes', 'notesText']];
const ROOF_PRICE = 11;
function shopScene(ctx: Ctx, data: unknown): void {
  const s = new Stage(ctx), t = (key: string): string => say(W[key], s.lang), own = have(ctx), year = nowOf(ctx).week >= 10;
  ctx.audio.music('evening', { volume: 0.3, fade: 1 });
  s.box(0, 0, WIDE, H, '#5a3a48', L.back);
  for (let i = 0; i < 11; i++) for (let k = 0; k < 6; k++) s.box(-300 + k * 128 + (i % 2) * 64, 600 - i * 128, 60, 60, '#623f4e', L.back);
  head(s, t('shop'), () => ctx.goto('title'));
  let sound: { stop: () => void } | null = null;
  const pay = (price: number, id: string): boolean => {
    if (purse(ctx) < price) { hear(ctx, 'nope', { volume: 0.5 }); note(t('poor')); return false; }
    ctx.save.set('beans', purse(ctx) - price); ctx.save.set('have', [...own, id]); hear(ctx, 'buy', { volume: 0.8 });
    return true;
  };
  const list = THINGS.filter(([id]) => id !== 'notes' || year);
  list.forEach(([id, price, pic, name, text], i) => {
    const y = 470 - i * 124, got = own.includes(id), face = s.plate(got ? 'seen' : 'say', 0, y, 680, 114, L.low);
    s.pic(pic, -284, y, L.text, 1.3);
    s.text(-228, y + 24, t(name), 31, INK, L.text, { width: 390, align: 'left', max: 1 });
    s.text(-228, y - 22, t(text), 25, '#6a4a5c', L.text, { width: 420, align: 'left', max: 2 });
    if (got) s.text(266, y, t('owned'), 28, ROSE, L.text, { width: 130, max: 1 }); else { s.pic('bean', 236, y, L.text); s.print(290, y, String(price), 38, INK, L.text, 70); }
    if (!got) s.press([face], 680, 114, 'buy-' + id, () => { if (pay(price, id)) ctx.goto('shop', { note: text }); }, { first: i === 0 });
  });
  const y0 = 470 - list.length * 124 + 14;
  s.plate('base', 0, y0, 680, 62, L.low); s.text(0, y0, t('roofs'), 26, CREAM, L.text, { width: 650, max: 1 });
  const step = list.length === 4 ? 132 : 152;
  for (let i = 0; i < 11; i++) {
    const row = i < 4 ? 0 : i < 8 ? 1 : 2, c = i - row * 4, x = (c - (row === 2 ? 1 : 1.5)) * 172, y = y0 - 110 - row * step, got = i === 0 || own.includes('roof' + i), on = roofOn(ctx) === i, face = s.plate(on ? 'seen' : 'say', x, y, 164, step - 8, L.low);
    // Only the roof of the house is shown: a small house is enough.
    s.pic('house' + i, x, y + 26, L.text, step > 140 ? 0.24 : 0.2);
    s.text(x, y - step / 2 + 33, say(ROOF[i], s.lang), 24, INK, L.text, { width: 156, max: 1 });
    if (on) s.pic('tick', x + 60, y + 42, L.text, 0.7);
    else if (!got) { s.print(x + 56, y + 44, String(ROOF_PRICE), 28, INK, L.text, 44); s.pic('bean', x - 56, y + 44, L.text, 0.62); }
    s.press([face], 164, step - 8, 'roof-' + i, () => {
      if (!got && !pay(ROOF_PRICE, 'roof' + i)) return;
      ctx.save.set('roof', i); ctx.goto('shop', { rain: i, note: 'roofs' });
    }, {});
  }
  let words: { kill: () => void }[] = [];
  const note = (text: string): void => { for (const a of words) a.kill(); const k = s.sheet.actors.length; s.plate('say', 0, -590, 680, 78, L.low + 5); s.text(0, -590, text, 26, INK, L.text + 5, { width: 650, max: 2 }); words = s.sheet.actors.slice(k); };
  const given = data as { rain?: number; note?: string } | undefined;
  note(t(given?.note ?? 'shopText'));
  if (given?.rain !== undefined) { sound = rainOn(s, given.rain); void s.run(4, () => undefined).then(() => sound?.stop()); }
}

const key = (label: string, ...keys: string[]): { kind: 'button'; label: string; keys: string[] } => ({ kind: 'button', label: label, keys: keys });

export default defineGame({
  screen: { width: WIDE, height: H, orientation: 'portrait' },
  assets: {
    images: FILES, sounds: SOUNDS, music: MUSIC,
    fonts: { sign: { ja: 'sign-ja.ttf', en: 'sign-ja.ttf', zh: 'sign-zh.ttf' }, body: { ja: 'body-ja.ttf', en: 'body-ja.ttf', zh: 'body-zh.ttf' } },
  },
  actions: {
    // The first four are A, X, B and Y of a gamepad.
    walk: { kind: 'stick', label: 'Move the board', keys: 'both' },
    use: key('Hang the board', 'Space'), beans: key('Beans', 'KeyB'), back: key('Menu', 'Escape', 'Backspace'), more: key('One more', 'WheelUp'),
    less: key('One less', 'WheelDown'), try: key('Hang the board', 'Enter'),
    ...Object.fromEntries([1, 2, 3, 4, 5, 6, 7, 8, 9].map((i) => ['n' + i, key(String(i) + ' in ten', 'Digit' + i)])),
  },
  start: 'title',
  scenes: {
    title: { enter: titleScene, controls: 'none' },
    play: { enter: playScene, controls: 'none' },
    book: { enter: bookScene, controls: 'none' },
    shop: { enter: shopScene, controls: 'none' },
    away: { enter: awayScene, controls: 'none' },
  },
});
