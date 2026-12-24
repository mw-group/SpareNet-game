// Boxes in Boxes: a shelf with three to five places, and boxes that must go into each other to make room.
//
// rules.ts    the rules, the solver, the shop of every day, a shop as a line of letters; no drawing
// levels.ts   the 30 shops, written by make-levels.py from the design; check-levels.mjs proves them
// brush.ts    the painter, art.ts every picture (finished files take the place of painted ones there)
// kit.ts      texts, buttons, sheets, movement, keys and gamepad
// play.ts     one shop; own.ts the player's own; main.ts title, drawers, papers, keepsakes, days
// words.ts    every word; sounds.ts every sound
import { defineGame, type Actor, type Ctx } from '../../../engine/api/core';
import { CREAM, drawerAt, FADED, FILES, forget, H, INK, PAPERS, pasteOn, W as WIDE } from './art';
import { easeOut, Stage } from './kit';
import { LEVELS } from './levels';
import { ownScene } from './own';
import { best, decos, doneDrawers, isOpen, L, orderOf, playScene, type Order } from './play';
import { daily } from './rules';
import { hear, MUSIC, SOUNDS } from './sounds';
import { ITEMS, NAMES, say, W } from './words';

const PRICE = [0, 5, 5, 5, 6, 6, 6, 6, 7, 7, 7, 8, 8], DECO = ['curtain', 'lantern', 'cushion'], DECO_PRICE = [14, 12, 12];
const purse = (ctx: Ctx): number => Object.values(best(ctx)).reduce((n, x) => n + x, 0) - ctx.save.get('spent', 0);

function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx), t = (key: string, ...v: (string | number)[]): string => say(W[key], s.lang, ...v), n = doneDrawers(ctx);
  forget(ctx, 'shop'); forget(ctx, 'chest'); forget(ctx, 'cloth');
  ctx.audio.music('shop', { volume: 0.4, fade: 1 });
  s.pic('title', 0, 0, L.back);
  const name = s.print(0, 520, t('title'), s.lang === 0 ? 78 : s.lang === 1 ? 128 : 112, CREAM, L.text, 670, '#1b2a44');
  name.alpha = 0;
  void s.run(0.7, (k) => { name.alpha = k; name.y = 500 + 20 * easeOut(k); }, 0.15);
  s.plate('dim', 0, -392, 690, 84, L.panel);
  s.text(0, -391, t('intro'), 26, CREAM, L.panelText, { width: 650, max: 2 });
  const next = LEVELS.findIndex((_l, i) => !best(ctx)['n' + i]);
  s.button(0, -492, 440, 96, t(n ? 'goOn' : 'open'), L.panel, 'start', () => ctx.goto(next < 0 ? 'chest' : 'play', next < 0 ? undefined : orderOf(ctx, next)), { look: 'primary', size: 40, first: true });
  s.button(-176, -590, 330, 78, t('chest'), L.panel, 'chest', () => ctx.goto('chest'), { size: 28 });
  s.button(176, -590, 330, 78, t('papers'), L.panel, 'papers', () => ctx.goto('papers'), { size: 28 });
}

function chestScene(ctx: Ctx): void {
  const s = new Stage(ctx), t = (key: string, ...v: (string | number)[]): string => say(W[key], s.lang, ...v), got = best(ctx), n = doneDrawers(ctx);
  forget(ctx, 'title'); forget(ctx, 'shop'); forget(ctx, 'cloth');
  ctx.audio.music('shop', { volume: 0.4, fade: 1 });
  s.pic('chest', 0, 0, L.back);
  head(s, t('chest'), 'title', purse(ctx));
  const next = LEVELS.findIndex((_l, i) => !got['n' + i]);
  LEVELS.forEach((_l, i) => {
    const p = drawerAt(i), open = isOpen(ctx, i), have = got['n' + i] ?? 0;
    if (!open) { s.pic('label', p.x, p.y + 12, L.panel, 1).alpha = 0.45; s.print(p.x, p.y + 14, String(i + 1), 28, FADED, L.panelText, 70).alpha = 0.7; s.pic('knob', p.x, p.y - 36, L.panel, 0.9).alpha = 0.6; return; }
    const face = s.box(p.x, p.y, 120, 120, i === next ? '#ffe08a' : '#ffffff', L.glow, 10);
    face.alpha = i === next ? 0.4 : 0.06;
    const plate = s.pic('label', p.x, p.y + 20, L.panel, 1.12), no = s.print(p.x, p.y + 23, String(i + 1), 34, INK, L.panelText, 80), all = [face, plate, no];
    if (have) for (let k = 0; k < 3; k++) { const a = s.pic(k < have ? 'tally' : 'notally', p.x + (k - 1) * 24, p.y - 36, L.panel, 0.44); a.angle = (1 - k) * 6; all.push(a); }
    else all.push(s.pic('knob', p.x, p.y - 36, L.panel, 1));
    s.press(all, 122, 122, 'drawer-' + (i + 1), () => ctx.goto('play', orderOf(ctx, i)), { first: i === (next < 0 ? 0 : next) });
  });
  s.button(-176, -384, 330, 88, t('things'), L.panel, 'things', () => ctx.goto('things'), { size: 28 });
  s.button(176, -384, 330, 88, t('papers'), L.panel, 'papers', () => ctx.goto('papers'), { size: 28 });
  const free = n >= 15;
  for (const [x, key, scene] of [[-176, 'daily', 'daily'], [176, 'own', 'own']] as [number, string, string][]) {
    if (free) s.button(x, -490, 330, 88, t(key), L.panel, scene, () => ctx.goto(scene), { look: 'blue', size: 28 });
    else { s.plate('dim', x, -490, 330, 88, L.panel); s.print(x, -474, t(key), 26, '#e0c493', L.panelText, 300); s.text(x, -510, t('later', 15), 24, '#c9a875', L.panelText, { width: 310, max: 1 }); }
  }
}
/** The strip on top of a page: the way back, its name, the tallies. */
function head(s: Stage, name: string, back: string, tallies = -1): void {
  s.button(-306, 578, 80, 74, '', L.panel, 'back', () => s.ctx.goto(back), { icon: 'undo', back: true });
  s.plate('dim', 14, 578, 500, 84, L.panel);
  s.print(tallies < 0 ? 14 : -36, 580, name, 38, CREAM, L.panelText, tallies < 0 ? 470 : 350);
  if (tallies >= 0) { s.pic('sticks', 186, 578, L.panelText, 0.86); s.print(228, 580, String(tallies), 32, CREAM, L.panelText, 60); }
}

function papersScene(ctx: Ctx): void {
  const s = new Stage(ctx), t = (key: string, ...v: (string | number)[]): string => say(W[key], s.lang, ...v), mine = ctx.save.get<number[]>('papers', [0]), deco = decos(ctx), now = ctx.save.get('paper', 0);
  forget(ctx, 'title'); forget(ctx, 'cloth');
  s.pic('chest', 0, 0, L.back);
  s.box(0, 100, WIDE + 60, 830, '#4a2b1b', L.deco);
  head(s, t('papers'), 'chest', purse(ctx));
  s.plate('note', 0, -470, 690, 110, L.panel);
  const said = s.text(0, -470, t('papersText'), 27, INK, L.panelText, { width: 640, max: 2 }).actor;
  const pay = (price: number, then: () => void): void => {
    if (purse(ctx) < price) { hear(ctx, 'nope'); said.setText(t('poor')); return; }
    ctx.save.set('spent', ctx.save.get('spent', 0) + price); hear(ctx, 'buy', { volume: 0.6 }); then(); ctx.goto('papers');
  };
  const cell = (i: number): [number, number] => [(i % 4 - 1.5) * 172, 414 - Math.floor(i / 4) * 206];
  const tag = (x: number, y: number, state: string, price: number): void => { if (price) { s.pic('sticks', x - 20, y, L.panelText, 0.56); s.print(x + 16, y, String(price), 26, CREAM, L.panelText, 50); } else s.text(x, y, state, 24, '#ffe08a', L.panelText, { width: 164, max: 1 }); };
  PAPERS.forEach((_p, i) => {
    const [x, y] = cell(i), have = mine.includes(i), a = s.pic('paper' + i, x, y + 16, L.panel, 0.82);
    if (i === now) s.box(x, y + 18, 146, 148, '#ffe08a', L.deco + 1, 22);
    tag(x, y - 72, t(i === now ? 'using' : 'owned'), have ? 0 : PRICE[i]);
    s.press([a], 156, 190, 'paper-' + i, () => { if (have) { ctx.save.set('paper', i); pasteOn(ctx, i); hear(ctx, 'page'); ctx.goto('papers'); } else pay(PRICE[i], () => { ctx.save.set('papers', [...mine, i]); ctx.save.set('paper', i); pasteOn(ctx, i); }); }, { first: i === now });
  });
  DECO.forEach((d, i) => {
    const [x, y] = cell(13 + i), have = deco.includes(i), a = s.pic(d, x, y + 18, L.panel, [0.2, 0.72, 0.72][i]);
    tag(x, y - 72, t('owned'), have ? 0 : DECO_PRICE[i]);
    s.press([a], 156, 190, 'deco-' + i, () => { if (!have) pay(DECO_PRICE[i], () => ctx.save.set('decos', [...deco, i])); });
  });
}

function thingsScene(ctx: Ctx): void {
  const s = new Stage(ctx), t = (key: string): string => say(W[key], s.lang), have = ctx.save.get<number[]>('items', []);
  forget(ctx, 'title'); forget(ctx, 'cloth');
  s.pic('chest', 0, 0, L.back);
  s.box(0, 100, WIDE + 60, 830, '#5a3623', L.deco);
  head(s, t('things'), 'chest');
  s.plate('note', 0, -466, 700, 180, L.panel);
  let words: Actor[] = [];
  const tell = (i: number): void => {
    for (const a of words) a.kill();
    const keep = s.sheet.actors.length;
    if (i < 0) s.text(0, -466, t(have.length ? 'thingsText' : 'empty'), 28, INK, L.panelText, { width: 640, max: 3 });
    else { s.pic('who' + i, -262, -462, L.panelText, 0.82); s.text(76, -416, say(NAMES[i], s.lang), 26, '#a5412c', L.panelText, { width: 500, max: 1 }); s.text(76, -486, say(ITEMS[i], s.lang), 27, INK, L.panelText, { width: 500, max: 3 }); }
    words = s.sheet.actors.slice(keep);
  };
  for (let r = 0; r < 4; r++) { const y = 268 - r * 200; s.box(0, y, WIDE + 20, 18, '#8a5a36', L.deco + 1, 3); s.box(0, y - 13, WIDE + 20, 10, '#2b170e', L.deco + 1).alpha = 0.5; }
  for (let i = 0; i < 10; i++) {
    const r = i < 3 ? 0 : i < 5 ? 1 : i < 8 ? 2 : 3, k = [3, 2, 3, 2][r], c = i - [0, 3, 5, 8][r], x = (c - (k - 1) / 2) * 220, y = 268 - r * 200 + 66;
    if (have.includes(i)) { const a = s.pic('item' + i, x, y, L.panel, 1.14); s.press([a], 170, 150, 'thing-' + i, () => tell(i), { first: i === have[0] }); }
    else { const a = s.box(x, y - 14, 74, 74, '#3a2110', L.panel, 14); a.alpha = 0.45; s.print(x, y - 14, '?', 34, '#a57b55', L.panelText, 40).alpha = 0.8; }
  }
  tell(have.length ? have[have.length - 1] : -1);
}

const today = (): number => Math.floor((Date.now() - new Date().getTimezoneOffset() * 60000) / 86400000);
function dailyScene(ctx: Ctx): void {
  const s = new Stage(ctx), t = (key: string, ...v: (string | number)[]): string => say(W[key], s.lang, ...v), got = best(ctx), day = today();
  forget(ctx, 'title'); forget(ctx, 'cloth');
  s.pic('chest', 0, 0, L.back);
  s.box(0, 100, WIDE + 60, 830, '#4a2b1b', L.deco);
  head(s, t('daily'), 'chest');
  for (let i = 0; i < 6; i++) {
    const y = 424 - i * 130, level = daily(day - i), id = 'd' + (day - i), have = got[id] ?? 0, name = i === 0 ? t('today') : i === 1 ? t('yesterday') : t('ago', i), first = level.asks[0].want;
    const face = s.plate(i ? 'card' : 'now', 0, y, 660, 116, L.panel);
    s.print(-190, y, name, i ? 30 : 36, INK, L.panelText, 230);
    for (let k = 0; k < first.length; k += 2) s.pic('chip-' + first.slice(k, k + 2), -30 + k * 24, y, L.panelText, 0.95);
    for (let k = 0; k < 3; k++) { const a = s.pic(k < have ? 'tally' : 'notally', 210 + k * 38, y, L.panelText, 0.78); a.angle = (1 - k) * 5; }
    s.press([face], 660, 116, 'day-' + i, () => ctx.goto('play', { id: id, level: level, name: name, drawer: -1 } as Order), { first: i === 0 });
  }
  s.plate('note', 0, -474, 690, 120, L.panel);
  s.text(0, -474, t('dayText'), 27, INK, L.panelText, { width: 640, max: 2 });
}

const key = (label: string, ...keys: string[]): { kind: 'button'; label: string; keys: string[] } => ({ kind: 'button', label: label, keys: keys });

export default defineGame({
  screen: { width: WIDE, height: H, orientation: 'portrait' },
  assets: {
    images: FILES, sounds: SOUNDS, music: MUSIC,
    fonts: { sign: { ja: 'sign-ja.ttf', en: 'sign-ja.ttf', zh: 'sign-zh.ttf' }, body: 'body.ttf' },
  },
  actions: {
    // The first four are A, X, B and Y of a gamepad.
    walk: { kind: 'stick', label: 'Choose', keys: 'both' },
    use: key('Take', 'Space'), try: key('Hand over', 'Enter'), back: key('Back', 'Escape', 'Backspace'), undo: key('Undo', 'KeyZ'),
    cut1: key('1', 'Digit1'), cut2: key('2', 'Digit2'), cut3: key('3', 'Digit3'),
  },
  start: 'title',
  scenes: {
    title: { enter: titleScene, controls: 'none' },
    chest: { enter: chestScene, controls: 'none' },
    play: { enter: playScene, controls: 'none' },
    papers: { enter: papersScene, controls: 'none' },
    things: { enter: thingsScene, controls: 'none' },
    daily: { enter: dailyScene, controls: 'none' },
    own: { enter: ownScene, controls: 'none' },
  },
});
