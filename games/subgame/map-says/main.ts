// What the Map Says: people walk by the map and not by their eyes, and the land follows. Scenes outside of a map.
// Files: rules.ts (how people walk, the solver), levels.ts (36 maps, made by check-levels.mjs), play.ts (one map), own.ts (blank map), art.ts, kit.ts, words.ts, sounds.ts.
import { defineGame, type Actor, type Ctx } from '../../../engine/api/core';
import { BLUE, CORAL, CREAM, dress, FILES, forget, GOLD, H, INK, PALE, provinceAt, W as WIDE } from './art';
import { easeOut, Stage } from './kit';
import { LEVELS } from './levels';
import { ownScene } from './own';
import { best, cellAt, doneIn, L, orderOf, playScene, type Order } from './play';
import { weekly, type Level } from './rules';
import { hear, MUSIC, SOUNDS } from './sounds';
import { PLACES, say, W } from './words';

const done = (ctx: Ctx): number => LEVELS.filter((_l, i) => best(ctx)['m' + i]).length;
/** A province is open when two maps of the one before are done. */
const open = (ctx: Ctx, province: number): boolean => province === 0 || doneIn(ctx, province - 1) >= 2 || doneIn(ctx, province) > 0;
const purse = (ctx: Ctx): number => Object.values(best(ctx)).reduce((n, x) => n + x, 0) + ctx.save.get('bonus', 0) - ctx.save.get('spent', 0);
interface Desk { have: number[]; ink: number; rim: number; paper: number; rose: number }
const deskOf = (ctx: Ctx): Desk => ctx.save.get<Desk>('desk', { have: [], ink: 0, rim: 0, paper: 0, rose: -1 });
const wear = (ctx: Ctx): void => { const d = deskOf(ctx); dress(ctx, d.ink, d.rim, d.paper); };
const AFTER = 18;

function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx), t = (key: string): string => say(W[key], s.lang), n = done(ctx);
  forget(ctx, 'sheet'); forget(ctx, 'country');
  wear(ctx);
  ctx.audio.music('map', { volume: 0.4, fade: 1 });
  s.pic('title', 0, 0, L.back);
  const lines = t('title').split('\n');
  lines.forEach((x, i) => { const y = (lines.length > 1 ? 536 : 480) - i * 112, a = s.print(0, y + 26, x, s.lang === 2 ? 128 : s.lang ? 112 : 104, CREAM, L.panelText, 680, '#0b2140'); a.alpha = 0; void s.run(0.6, (k) => { a.alpha = k; a.y = y + 26 * (1 - easeOut(k)); }, 0.1 + i * 0.15); });
  s.text(0, -352, t('intro'), 28, CREAM, L.panelText, { width: 640, max: 3 });
  const next = LEVELS.findIndex((_l, i) => !best(ctx)['m' + i] && open(ctx, Math.floor(i / 3)));
  s.button(0, -474, 460, 104, t(n ? 'goOn' : 'start'), L.panel, 'start', () => (next < 0 ? ctx.goto('country') : ctx.goto('play', orderOf(ctx, next))), { look: 'primary', size: 42, first: true });
  s.button(-176, -584, 330, 80, t('country'), L.panel, 'country', () => ctx.goto('country'), { size: 28 });
  s.button(176, -584, 330, 80, t('desk'), L.panel, 'desk', () => ctx.goto('desk'), { size: 28 });
}

function head(s: Stage, title: string, back: string): void {
  s.button(-312, 588, 76, 72, '', L.panel, 'back', () => s.ctx.goto(back), { icon: 'undo', back: true });
  s.print(-20, 590, title, 44, CREAM, L.panelText, 440);
}
function money(s: Stage): void { s.pic('stamp', 262, 590, L.panelText, 1.05); s.print(318, 591, String(purse(s.ctx)), 38, CREAM, L.panelText, 80); }

/** The whole country: twelve provinces, three maps in each. What hides in a province shows when it is finished. */
function countryScene(ctx: Ctx): void {
  const s = new Stage(ctx), t = (key: string, ...v: (string | number)[]): string => say(W[key], s.lang, ...v), got = best(ctx), n = done(ctx), d = deskOf(ctx);
  forget(ctx, 'title'); forget(ctx, 'sheet');
  wear(ctx);
  s.pic('ground', 0, 0, L.back);
  s.pic('country', 0, 34, L.sheet);
  head(s, t('country'), 'title');
  money(s);
  if (d.rose >= 0) s.pic('rose' + d.rose, 262, 500, L.sheet + 1, 0.62);
  if (d.have.includes(11)) s.pic('monster', -270, 512, L.sheet + 1, 0.66);
  const next = LEVELS.findIndex((_l, i) => !got['m' + i] && open(ctx, Math.floor(i / 3)));
  for (let p = 0; p < 12; p++) {
    const { x, y } = provinceAt(p), free = open(ctx, p), full = doneIn(ctx, p) === 3;
    if (full) { const a = s.pic('secret' + p, x, y + 18, L.wash, 0.96); a.alpha = 0.95; }
    const name = s.text(x, y + 82, say(PLACES[p], s.lang), 25, free ? CREAM : PALE, L.panelText, { width: 210, max: 1 }).actor;
    if (!free) name.alpha = 0.6;
    for (let k = 0; k < 3; k++) {
      const i = p * 3 + k, sx = x + (k - 1) * 66, sy = full ? y - 66 : y - 26 + (k === 1 ? 26 : 0), st = got['m' + i] ?? 0, a = s.pic(!free ? 'spotShut' : st ? 'spotDone' : 'spot', sx, sy, L.mark, i === next ? 1.08 : 0.92);
      if (free) {
        s.print(sx, sy + 1, String(i + 1), 28, INK, L.mark + 1, 50);
        for (let j = 0; j < 2; j++) if (st > j) s.box(sx + (j ? 8 : -8) * (st > 1 ? 1 : 0), sy - 37, 11, 11, CORAL, L.mark + 1, 5.5);
        s.press([a], 66, 84, 'map-' + (i + 1), () => ctx.goto('play', orderOf(ctx, i)), { first: i === Math.max(0, next) });
      } else if (k === 1) s.pic('lock', sx, sy, L.mark + 1, 0.56);
    }
  }
  const ready = n >= AFTER;
  s.plate('dim', 0, -510, 704, 56, L.panel);
  s.text(0, -510, t('countryText'), 25, CREAM, L.panelText, { width: 690, max: 1 });
  [['week', 'week', -176], ['blank', 'own', 176]].forEach(([key, scene, x]) => {
    if (ready) s.button(x as number, -592, 330, 72, t(key as string), L.panel, scene as string, () => ctx.goto(scene as string), { look: 'light', size: 27 });
    else { s.plate('dim', x as number, -592, 330, 72, L.panel); s.print(x as number, -578, t(key as string), 24, PALE, L.panelText, 300); s.text(x as number, -608, t('later', AFTER), 24, PALE, L.panelText, { width: 320, max: 1 }); }
  });
  if (next === 0) hear(ctx, 'page', { volume: 0.4 });
}

// ───────── The desk: what the maps look like ─────────

/** Ink 0 to 2, borders 3 to 6, paper 7, compass 8 to 10, the monster 11. */
const PRICE = [6, 6, 6, 4, 4, 4, 4, 7, 6, 6, 6, 14];
function deskScene(ctx: Ctx): void {
  const s = new Stage(ctx), t = (key: string, ...v: (string | number)[]): string => say(W[key], s.lang, ...v), d = deskOf(ctx);
  forget(ctx, 'title'); forget(ctx, 'country');
  wear(ctx);
  s.pic('ground', 0, 0, L.back);
  head(s, t('desk'), 'title');
  money(s);
  const on = (i: number): boolean => (i < 3 ? d.ink === i + 1 : i < 7 ? d.rim === i - 2 : i === 7 ? d.paper === 1 : i < 11 ? d.rose === i - 8 : d.have.includes(11));
  const set = (i: number): void => {
    const off = on(i) && i !== 11;
    if (i < 3) d.ink = off ? 0 : i + 1; else if (i < 7) d.rim = off ? 0 : i - 2; else if (i === 7) d.paper = off ? 0 : 1; else if (i < 11) d.rose = off ? -1 : i - 8;
    ctx.save.set('desk', d);
  };
  for (let i = 0; i < 12; i++) {
    const x = (i % 3 - 1) * 232, y = 402 - Math.floor(i / 3) * 236, have = d.have.includes(i), used = have && on(i), face = s.plate(used ? 'on' : 'card', x, y, 216, 218, L.panel);
    s.pic(i < 11 ? 'thing' + i : 'monster', x, y + 24, L.panelText, i < 11 ? 1 : 0.92);
    if (have) s.text(x, y - 82, t(used ? 'using' : 'owned'), 25, used ? GOLD : PALE, L.panelText, { width: 200, max: 1 });
    else { s.pic('stamp', x - 26, y - 82, L.panelText, 0.74); s.print(x + 20, y - 81, String(PRICE[i]), 32, CREAM, L.panelText, 60); }
    s.press([face], 216, 218, 'thing-' + i, () => {
      if (have) { set(i); hear(ctx, 'page'); ctx.goto('desk'); return; }
      if (purse(ctx) < PRICE[i]) { hear(ctx, 'nope', { volume: 0.5 }); note(t('poor')); return; }
      ctx.save.set('spent', ctx.save.get('spent', 0) + PRICE[i]);
      d.have.push(i); if (!on(i)) set(i); ctx.save.set('desk', d);
      hear(ctx, 'stamp'); ctx.goto('desk');
    }, { first: i === 0 });
  }
  let words: Actor[] = [];
  const note = (text: string): void => { for (const a of words) a.kill(); const k = s.sheet.actors.length; s.plate('say', 0, -528, 690, 110, L.panel); s.text(0, -528, text, 27, INK, L.panelText, { width: 640, max: 3 }); words = s.sheet.actors.slice(k); };
  note(t('deskText'));
}

// ───────── A map for every week ─────────

const thisWeek = (): number => Math.floor((Math.floor((Date.now() - new Date().getTimezoneOffset() * 60000) / 86400000) + 3) / 7);
/** A map as a small picture. */
export function small(s: Stage, l: Level, x: number, y: number, k: number): void {
  s.box(x, y, 5 * 132 * k + 10, 5 * 132 * k + 10, BLUE, L.panelText, 8);
  for (let i = 1; i < 5; i++) { s.box(x, y + (i - 2.5) * 132 * k, 660 * k, 1.5, PALE, L.panelText + 0.1).alpha = 0.4; s.box(x + (i - 2.5) * 132 * k, y, 1.5, 660 * k, PALE, L.panelText + 0.1).alpha = 0.4; }
  const at = (c: number): { x: number; y: number } => { const p = cellAt(c); return { x: x + p.x * k, y: y + (p.y - 66) * k }; };
  l.marks.forEach((m, c) => { if (m) { const p = at(c); s.pic('m' + m, p.x, p.y, L.panelText + 0.2, k); } });
  for (const c of l.stains) { const p = at(c); s.pic('stain', p.x, p.y, L.panelText + 0.2, k); }
  for (const w of l.walkers) { const p = at(w.at), q = at(w.to); s.pic('home' + w.who, q.x, q.y, L.panelText + 0.3, k * 1.15); s.pic('who' + w.who, p.x, p.y, L.panelText + 0.4, k * 0.95); }
}
function weekScene(ctx: Ctx): void {
  const s = new Stage(ctx), t = (key: string, ...v: (string | number)[]): string => say(W[key], s.lang, ...v), got = best(ctx), w = thisWeek();
  forget(ctx, 'title'); forget(ctx, 'country');
  wear(ctx);
  s.pic('ground', 0, 0, L.back);
  head(s, t('week'), 'country');
  for (let i = 0; i < 6; i++) {
    const x = (i % 2 - 0.5) * 344, y = 352 - Math.floor(i / 2) * 336, level = weekly(w - i), id = 'w' + (w - i), have = got[id] ?? 0, name = i === 0 ? t('thisWeek') : i === 1 ? t('lastWeek') : t('weeksAgo', i), face = s.plate(i ? 'card' : 'on', x, y, 330, 322, L.panel);
    small(s, level, x, y + 32, 0.34);
    s.print(x - 40, y - 126, name, 30, CREAM, L.panelText, 210);
    for (let k = 0; k < 2; k++) s.pic(k < have ? 'stamp' : 'nostamp', x + 92 + k * 42, y - 126, L.panelText, 0.8);
    s.press([face], 330, 322, 'week-' + i, () => ctx.goto('play', { id: id, map: -1, level: level, name: name, back: 'week' } as Order), { first: i === 0 });
  }
  s.plate('dim', 0, -556, 700, 92, L.panel);
  s.text(0, -556, t('weekText'), 26, CREAM, L.panelText, { width: 660, max: 2 });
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
    walk: { kind: 'stick', label: 'Choose', keys: 'both' },
    use: key('Draw', 'Space'), go: key('Go', 'Enter'), back: key('Back', 'Escape', 'Backspace'), person: key('Next person', 'Tab'), undo: key('Undo', 'KeyZ'),
    mark0: key('Scrape off', 'Digit0'), mark1: key('Mountain', 'Digit1'), mark2: key('River', 'Digit2'), mark3: key('Wood', 'Digit3'), mark4: key('Tower', 'Digit4'),
  },
  start: 'title',
  scenes: {
    title: { enter: titleScene, controls: 'none' },
    country: { enter: countryScene, controls: 'none' },
    play: { enter: (ctx, data) => { wear(ctx); playScene(ctx, data); }, controls: 'none' },
    desk: { enter: deskScene, controls: 'none' },
    week: { enter: weekScene, controls: 'none' },
    own: { enter: (ctx) => { wear(ctx); ownScene(ctx); }, controls: 'none' },
  },
});
