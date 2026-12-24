// Fewer Roads, Please: every driver takes his quickest way, and that is why everybody is slow. Close a road.
//
// rules.ts    how the cars spread over the roads, without any drawing
// maps.ts     the 24 maps, written by make-maps.py; check-maps.mjs proves them
// plan.ts     where the houses stand and how the roads bend
// brush.ts    the painter, art.ts every picture (finished files take the place of painted ones there)
// kit.ts      texts, buttons, sheets, movement, keys and gamepad
// traffic.ts  the roads and cars on the map
// play.ts     one map; blank.ts the player's own; main.ts title, choice of map, end
// words.ts    every word; sounds.ts every sound
import { defineGame, type Ctx } from '../../../engine/api/core';
import { CREAM, FADED, FILES, H, INK, W as WIDE } from './art';
import { blankScene } from './blank';
import { easeOut, Stage } from './kit';
import { mapsOf } from './plan';
import { doneMaps, L, playScene, type Order } from './play';
import { MUSIC, SOUNDS } from './sounds';
import { HOW, QUARTERS, say, W } from './words';

function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx), t = (key: string): string => say(W[key], s.lang), done = Object.keys(doneMaps(ctx)).length, next = Math.min(done, 23);
  ctx.audio.music('town', { volume: 0.4, fade: 1 });
  s.pic('title', 0, 0, L.back);
  const lines = t('title').split('\n');
  lines.forEach((x, i) => { const y = 520 - i * 104 - (lines.length === 1 ? 40 : 0), a = s.print(0, y + 40, x, s.lang ? 110 : 92, '#c9503a', L.text, 640, CREAM); a.alpha = 0; void s.run(0.6, (k) => { a.alpha = k; a.y = y + 40 * (1 - easeOut(k)); }, 0.15 + i * 0.12); });
  s.text(0, 314, t('intro'), 26, INK, L.text, { width: 600, max: 3 });
  const go = (): void => ctx.goto(done >= 24 ? 'maps' : 'play', { map: next } as Order);
  s.button(0, -430, 430, 108, t(done ? 'go' : 'start'), L.text, 'start', go, { look: 'road', size: 44, first: true });
  s.button(done ? -118 : 0, -554, done ? 220 : 300, 76, t('how'), L.text, 'how', () => how(s), { size: 25 });
  if (done) s.button(118, -554, 220, 76, t('maps'), L.text, 'maps', () => ctx.goto('maps'), { size: 25 });
}

function how(s: Stage): void {
  s.open((close) => {
    const T = L.sheetText;
    s.plate('veil', 0, 0, WIDE + 60, H + 200, L.veil);
    s.plate('news', 0, 0, 640, 1010, L.sheet).angle = -0.7;
    s.print(0, 436, say(W.how, s.lang), 46, INK, T, 560);
    const y = [262, 0, -262];
    HOW.forEach((x, i) => {
      s.box(0, y[i] + 134, 560, 2, FADED, T);
      if (i === 0) for (let k = 0; k < 3; k++) s.pic('car' + k, -84 + k * 84, y[i] + 78, T, 1.9);
      if (i === 1) for (let k = 0; k < 7; k++) s.pic('car' + (k % 3), -126 + k * 42, y[i] + 78, T, 1.5);
      if (i === 2) { s.pic('sign', 0, y[i] + 82, T, 1.1); for (const [k, x1] of [[0, -190], [1, -110], [2, 110], [0, 190]]) s.pic('car' + k, x1, y[i] + 78, T, 1.5); }
      s.text(0, y[i] - 26, say(x, s.lang), 26, INK, T, { width: 540, max: 6 });
    });
    s.button(0, -440, 280, 78, say(W.back, s.lang), T, 'back', close, { back: true, first: true });
  });
}

function mapsScene(ctx: Ctx): void {
  const s = new Stage(ctx), done = doneMaps(ctx), count = Object.keys(done).length, own = Object.values(done).filter((d) => d.alone).length;
  ctx.audio.music('town', { volume: 0.4, fade: 1 });
  s.pic('atlas', 0, 0, L.back);
  s.button(-308, 592, 74, 66, '', L.panel, 'title', () => ctx.goto('title'), { icon: 'menu', back: true });
  s.print(20, 600, say(W.maps, s.lang), 44, INK, L.text, 460);
  s.text(20, 552, say(W.done, s.lang, count, own), 21, FADED, L.text, { width: 560 });
  for (let q = 0; q < 8; q++) {
    const y = 458 - q * 118, list = mapsOf(q), right = q % 2 === 1;
    s.plate('pill', right ? 238 : -238, y - 3, 170, 46, L.panel);
    s.text(right ? 238 : -238, y, say(QUARTERS[q], s.lang), 27, INK, L.text, { width: 156, max: 1 });
    list.forEach((m, i) => {
      const x = (right ? -276 : -92) + i * (list.length > 3 ? 100 : 122), d = done[m], open = m <= count || !!d;
      if (!open) { s.plate('pill', x, y, 70, 70, L.panel).alpha = 0.45; s.print(x, y, String(m + 1), 30, FADED, L.text, 60); return; }
      s.button(x, y, 86, 82, String(m + 1), L.panel, 'map-' + (m + 1), () => ctx.goto('play', { map: m } as Order), { look: d ? 'road' : 'primary', size: 36, first: m === Math.min(count, 23) });
      if (d) s.pic(d.alone ? 'star' : 'hollow', x + 32, y + 32, L.text + 1, 0.5);
    });
  }
  if (count >= 24) s.button(0, -550, 400, 86, say(W.blank, s.lang), L.panel, 'blank', () => ctx.goto('blank'), { look: 'lit' });
}

function endScene(ctx: Ctx): void {
  const s = new Stage(ctx), t = (key: string): string => say(W[key], s.lang);
  s.pic('map7', 0, 300, L.map, 1.2);
  s.box(0, -330, WIDE + 60, 700, '#2f5d5a', L.road);
  s.pic('bench', 0, 60, L.text, 2.4);
  s.pic('mayor-laugh', -150, 210, L.text - 1, 1.2); s.pic('old', 120, 190, L.text - 1, 1.1);
  s.fx.burst('win', 0, 300, { glow: false });
  s.print(0, -130, t('finished'), 48, CREAM, L.text, 640);
  s.text(0, -236, t('finishedText'), 28, CREAM, L.text, { width: 580 });
  s.text(0, -340, t('paperMap'), 25, '#cfe0d2', L.text, { width: 580 });
  s.button(0, -440, 420, 92, t('blank'), L.text, 'blank', () => ctx.goto('blank'), { look: 'road', first: true });
  s.button(0, -556, 420, 80, t('maps'), L.text, 'maps', () => ctx.goto('maps'), { back: true });
  ctx.audio.play('win', { volume: 0.8 });
}

const key = (label: string, ...keys: string[]): { kind: 'button'; label: string; keys: string[] } => ({ kind: 'button', label: label, keys: keys });

export default defineGame({
  screen: { width: WIDE, height: H, orientation: 'portrait' },
  assets: {
    images: FILES, sounds: SOUNDS, music: MUSIC,
    fonts: { sign: { ja: 'sign-ja.ttf', en: 'sign-ja.ttf', zh: 'sign-zh.ttf' }, body: 'body.ttf' },
  },
  actions: {
    // The first three are A, X and B of a gamepad.
    walk: { kind: 'stick', label: 'Choose', keys: 'both' },
    use: key('OK', 'Space'), try: key('Try', 'Enter'), back: key('Back', 'Escape', 'Backspace'), eye: key('Look', 'Tab', 'KeyV'),
  },
  start: 'title',
  scenes: {
    title: { enter: titleScene, controls: 'none' },
    maps: { enter: mapsScene, controls: 'none' },
    play: { enter: playScene, controls: 'none' },
    blank: { enter: blankScene, controls: 'none' },
    end: { enter: endScene, controls: 'none' },
  },
});
