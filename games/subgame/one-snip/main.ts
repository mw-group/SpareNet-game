// Fold, Fold, Snip: red paper is folded up to three times, cut, and opened; one snip makes up to eight holes. Scenes outside of a window.
// Files: rules.ts (folds, scissors, the solver), levels.ts (36 patterns, made by check-levels.mjs), paper.ts (the sheet: look, folding by hand), blades.ts (the scissors),
// play.ts (one window), own.ts (blank paper), art.ts, kit.ts, words.ts, sounds.ts.
import { defineGame, type Actor, type Ctx } from '../../../engine/api/core';
import { CREAM, FILES, FOG, forget, H, INK, lampOn, LAMP, RED, W as WIDE, WINDOWS } from './art';
import { easeOut, Stage } from './kit';
import { LEVELS } from './levels';
import { blankScene, ownScene } from './own';
import { forgetSheets, inCells, samplePicture, sheetPicture } from './paper';
import { best, doneIn, houseName, INTRO, isOpen, L, lookOf, nextWindow, orderOf, playScene, snowfall, type Order } from './play';
import { daily, type Level } from './rules';
import { hear, MUSIC, SOUNDS } from './sounds';
import { HOUSES, say, W } from './words';

/** When the drawer of daily patterns and the blank paper come. */
const DAILY = 12, OWN = 18;
const windows = (ctx: Ctx): number => Object.keys(best(ctx)).filter((k) => k[0] === 'm').length;
interface Box { have: number[]; color: number; pattern: number; lamp: number }
const boxOf = (ctx: Ctx): Box => ctx.save.get<Box>('box', { have: [], color: 0, pattern: 0, lamp: 0 });
/** Coloured scraps: up to three for each window of the street. */
const purse = (ctx: Ctx): number => Object.entries(best(ctx)).reduce((n, [k, v]) => n + (k[0] === 'm' ? v : 0), 0) - ctx.save.get('spent', 0);
const wear = (ctx: Ctx): void => lampOn(ctx, boxOf(ctx).lamp);
const begin = (ctx: Ctx, lang: number): void => {
  if (!ctx.save.get('intro', 0)) { ctx.goto('play', { id: 'intro', map: -1, level: INTRO, name: say(HOUSES[11], lang), back: 'street' } as Order); return; }
  const n = nextWindow(ctx);
  if (n < 0) ctx.goto('street', { house: 11 }); else ctx.goto('play', orderOf(ctx, n, lang));
};

function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx), t = (key: string): string => say(W[key], s.lang), n = windows(ctx), old = !!ctx.save.get('intro', 0);
  for (const x of ['table', 'street', 'night']) forget(ctx, x);
  wear(ctx);
  ctx.audio.music('snow', { volume: 0.4, fade: 1 });
  s.pic('title', 0, 0, L.back);
  snowfall(s, 18, L.back + 1);
  t('title').split('\n').forEach((x, i) => { const y = 226 - i * 116, a = s.print(312, y, x, s.lang ? 108 : 90, CREAM, L.text, 550, '#101a2e'); a.alpha = 0; void s.run(0.5, (k) => { a.alpha = k; a.x = 312 + 30 * (1 - easeOut(k)); }, 0.1 + i * 0.18); });
  s.plate('dim', 304, -36, 570, 116, L.table);
  s.text(304, -36, t('intro'), 27, CREAM, L.text, { width: 530, max: 3 });
  s.button(304, -168, 440, 108, t(n ? 'goOn' : 'start'), L.tool, 'start', () => begin(ctx, s.lang), { look: 'primary', size: 42, first: true });
  if (old) {
    s.button(192, -288, 212, 80, t('street'), L.tool, 'street', () => ctx.goto('street'), { size: 27 });
    s.button(416, -288, 212, 80, t('shop'), L.tool, 'shop', () => ctx.goto('box'), { size: 27 });
  }
}

function head(s: Stage, title: string, back: string): void {
  s.button(-586, 312, 76, 72, '', L.tool, 'back', () => s.ctx.goto(back), { icon: 'back', back: true });
  s.plate('dim', -340, 312, 370, 64, L.tool);
  s.print(-340, 313, title, 38, CREAM, L.text, 340);
}
function money(s: Stage): void { s.plate('dim', 548, 312, 160, 64, L.tool); s.pic('scrap', 508, 312, L.text, 0.86); s.print(576, 313, String(purse(s.ctx)), 38, CREAM, L.text, 80); }

/** The street, four houses at a time. */
function streetScene(ctx: Ctx, data: unknown): void {
  const s = new Stage(ctx), t = (key: string): string => say(W[key], s.lang), got = best(ctx), next = nextWindow(ctx), n = windows(ctx), given = data as { house?: number; page?: number } | undefined;
  const page = given?.page ?? Math.floor((given?.house ?? (next < 0 ? 0 : next / 3)) / 4), look = lookOf(ctx);
  for (const x of ['title', 'table', 'night', 'frame']) forget(ctx, x);
  wear(ctx);
  ctx.audio.music('snow', { volume: 0.4, fade: 1 });
  s.pic('street', 0, 0, L.back);
  snowfall(s, 16, L.table + 6);
  head(s, t('here'), 'title');
  money(s);
  for (let j = 0; j < 4; j++) {
    const h = page * 4 + j, x = (j - 1.5) * 306, y = -4, free = isOpen(ctx, h), full = doneIn(ctx, h) === 3;
    s.pic('house' + h, x, y, L.table);
    if (full) s.pic('glad' + h, x + 70, y - 183, L.table + 2, 0.4);
    s.print(x, -276, houseName(ctx, h, s.lang), 27, INK, L.table + 5, 290);
    WINDOWS.forEach(([u, v], k) => {
      const i = h * 3 + k, px = x + u, py = y + v - 16, st = got['m' + i] ?? 0;
      if (st) { s.pic('halo', px, py, L.table + 0.5); }
      const parts = [s.pic(!free ? 'paneShut' : st ? 'paneLit' : 'paneDark', px, py, L.table + 1)];
      if (st) {
        parts.push(s.sheet.add(ctx.world.spawn({ x: px, y: py, image: sheetPicture(ctx, 'w' + i, 94, inCells(LEVELS[i].holes), look), layer: L.table + 2 })));
        for (let q = 0; q < 3; q++) s.box(px - 20 + q * 20, py - 62, 13, 13, q < st ? RED : FOG, L.table + 3, 3).angle = 12;
      } else if (free) { parts.push(s.print(px, py, String(i + 1), 42, i === next ? LAMP : CREAM, L.table + 2, 80)); if (i === next) s.pic('ring', px, py, L.table + 2); }
      if (free) s.press(parts, 116, 116, 'window-' + (i + 1), () => ctx.goto('play', orderOf(ctx, i, s.lang)), { first: i === next });
    });
  }
  s.pic('bank', 0, -300, L.table + 4);
  if (page > 0) s.button(-592, -324, 80, 62, '', L.tool, 'left', () => ctx.goto('street', { page: page - 1 }), { icon: 'back' });
  if (page < 2) s.button(592, -324, 80, 62, '', L.tool, 'right', () => ctx.goto('street', { page: page + 1 }), { icon: 'forth' });
  const more: [string, string][] = [['shop', 'box'], ...(n >= DAILY ? [['daily', 'daily'] as [string, string]] : []), ...(n >= OWN ? [['own', 'own'] as [string, string]] : [])];
  more.forEach(([key, scene], i) => s.button((i - (more.length - 1) / 2) * 336, -326, 316, 58, t(key), L.tool, scene, () => ctx.goto(scene), { size: 26 }));
  // A new thing says one sentence when it comes.
  for (const [at, id, key] of [[DAILY, 'toldDaily', 'dailyText'], [OWN, 'toldOwn', 'ownText']] as [number, string, string][]) if (n >= at && !ctx.save.get(id, 0)) { ctx.save.set(id, 1); s.plate('say', 120, 312, 500, 82, L.tool); s.text(120, 312, t(key), 25, INK, L.text, { width: 470, max: 2 }); hear(ctx, 'star', { volume: 0.6 }); break; }
}

// ───────── The paper box ─────────

/** 0 to 5 colours, 6 to 10 patterns, 11 to 14 lamps. */
const PRICE = (i: number): number => (i < 6 ? 6 : i < 11 ? 7 : 2);
function boxScene(ctx: Ctx): void {
  const s = new Stage(ctx), t = (key: string): string => say(W[key], s.lang), d = boxOf(ctx);
  for (const x of ['title', 'street', 'night']) forget(ctx, x);
  wear(ctx);
  s.pic('table', 0, 0, L.back);
  head(s, t('shop'), 'title');
  money(s);
  const on = (i: number): boolean => (i < 6 ? d.color === i + 1 : i < 11 ? d.pattern === i - 5 : d.lamp === i - 10);
  const set = (i: number): void => { const off = on(i); if (i < 6) d.color = off ? 0 : i + 1; else if (i < 11) d.pattern = off ? 0 : i - 5; else d.lamp = off ? 0 : i - 10; ctx.save.set('box', d); forgetSheets(ctx); };
  for (let i = 0; i < 15; i++) {
    const r = i < 6 ? 0 : i < 11 ? 1 : 2, c = i - [0, 6, 11][r], x = -552 + c * 154, y = 176 - r * 166, have = d.have.includes(i), used = have && on(i), face = s.plate(used ? 'toolOn' : 'tool', x, y, 144, 156, L.tool), ink = used ? INK : CREAM;
    if (i < 11) s.sheet.add(ctx.world.spawn({ x: x, y: y + 22, image: samplePicture(ctx, i), layer: L.text })); else s.pic('lamp' + (i - 10), x, y + 24, L.text, 0.86);
    if (have) s.text(x, y - 57, t(used ? 'using' : 'owned'), 24, ink, L.text, { width: 140, max: 1 });
    else { s.pic('scrap', x - 22, y - 57, L.text, 0.6); s.print(x + 20, y - 57, String(PRICE(i)), 30, ink, L.text, 60); }
    s.press([face], 144, 156, 'thing-' + i, () => {
      if (have) { set(i); hear(ctx, 'page'); ctx.goto('box'); return; }
      if (purse(ctx) < PRICE(i)) { hear(ctx, 'nope', { volume: 0.5 }); note(t('poor')); return; }
      ctx.save.set('spent', ctx.save.get('spent', 0) + PRICE(i));
      d.have.push(i); set(i); hear(ctx, 'star', { volume: 0.7 }); ctx.goto('box');
    }, { first: i === 0 });
  }
  // How it looks in a window.
  s.pic('pane', 474, 64, L.tool, 0.94);
  s.sheet.add(ctx.world.spawn({ x: 474, y: 64, image: sheetPicture(ctx, 'try', 276, inCells(LEVELS[24].holes), lookOf(ctx)), layer: L.text }));
  let words: Actor[] = [];
  const note = (text: string): void => { for (const a of words) a.kill(); const k = s.sheet.actors.length; s.plate('say', 0, -308, 1240, 72, L.tool); s.text(0, -308, text, 28, INK, L.text, { width: 1200, max: 1 }); words = s.sheet.actors.slice(k); };
  note(t('shopText'));
}

// ───────── A pattern for every day ─────────

const today = (): number => Math.floor((Date.now() - new Date().getTimezoneOffset() * 60000) / 86400000);
const drawer = new Map<number, Level>();
const patternOf = (day: number): Level => { const l = drawer.get(day) ?? daily(day); drawer.set(day, l); return l; };
function dailyScene(ctx: Ctx): void {
  const s = new Stage(ctx), t = (key: string, ...v: (string | number)[]): string => say(W[key], s.lang, ...v), got = best(ctx), d = today(), look = lookOf(ctx);
  for (const x of ['title', 'street', 'night']) forget(ctx, x);
  wear(ctx);
  s.pic('table', 0, 0, L.back);
  head(s, t('daily'), 'street');
  s.plate('dim', 246, 312, 760, 64, L.tool);
  s.text(246, 312, t('dailyText'), 25, CREAM, L.text, { width: 740, max: 1 });
  for (let i = 0; i < 8; i++) {
    const x = (i % 4 - 1.5) * 306, y = i < 4 ? 116 : -192, id = 'd' + (d - i), level = patternOf(d - i), have = got[id] ?? 0, name = i === 0 ? t('today') : i === 1 ? t('yesterday') : t('daysAgo', i), face = s.plate(i ? 'tool' : 'toolOn', x, y, 294, 298, L.tool);
    s.pic(have ? 'paneLit' : 'paneDark', x, y + 32, L.tool + 1, 1.95);
    s.sheet.add(ctx.world.spawn({ x: x, y: y + 32, image: sheetPicture(ctx, 'day' + (d - i), 184, inCells(level.holes), look), layer: L.text }));
    s.print(x - (have ? 54 : 0), y - 114, name, 28, i ? CREAM : INK, L.text, have ? 160 : 270);
    if (have) for (let k = 0; k < 3; k++) s.pic(k < have ? 'scrap' : 'noscrap', x + 50 + k * 38, y - 114, L.text, 0.56);
    s.press([face], 294, 298, 'day-' + i, () => ctx.goto('play', { id: id, map: -1, level: level, name: name, back: 'daily' } as Order), { first: i === 0 });
  }
}

const key = (label: string, ...keys: string[]): { kind: 'button'; label: string; keys: string[] } => ({ kind: 'button', label: label, keys: keys });

export default defineGame({
  screen: { width: WIDE, height: H, orientation: 'landscape' },
  assets: {
    images: FILES, sounds: SOUNDS, music: MUSIC,
    fonts: { sign: { ja: 'sign-ja.ttf', en: 'sign-ja.ttf', zh: 'sign-zh.ttf' }, body: { ja: 'body-ja.ttf', en: 'body-ja.ttf', zh: 'body-zh.ttf' } },
  },
  actions: {
    // The first four are A, X, B and Y of a gamepad.
    walk: { kind: 'stick', label: 'Move the scissors', keys: 'both' },
    use: key('Snip', 'Space'), turn: key('Turn', 'KeyR', 'Mouse2', 'WheelDown'), back: key('Menu', 'Escape', 'Backspace'), open: key('Open one layer', 'KeyU'),
    fold: key('Choose a fold', 'KeyC'), flip: key('Flip', 'KeyF'), undo: key('Take one back', 'KeyZ'), nextKind: key('Next scissors', 'Tab'),
    try: key('Snip', 'Enter'), turnBack: key('Turn back', 'WheelUp'), look: key('Larger pattern', 'KeyG'), light: key('Against the window', 'KeyL'),
    kind1: key('Scissors 1', 'Digit1'), kind2: key('Scissors 2', 'Digit2'), kind3: key('Scissors 3', 'Digit3'), kind4: key('Scissors 4', 'Digit4'),
  },
  start: 'title',
  scenes: {
    title: { enter: titleScene, controls: 'none' },
    street: { enter: streetScene, controls: 'none' },
    play: { enter: (ctx, data) => { wear(ctx); playScene(ctx, data); }, controls: 'none' },
    box: { enter: boxScene, controls: 'none' },
    daily: { enter: dailyScene, controls: 'none' },
    own: { enter: (ctx) => { wear(ctx); ownScene(ctx); }, controls: 'none' },
    blank: { enter: (ctx, data) => { wear(ctx); blankScene(ctx, data); }, controls: 'none' },
  },
});
