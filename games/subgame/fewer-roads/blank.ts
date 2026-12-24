// The blank sheet: nine houses, the player's own roads and cars, and the program says at once which signs would help.
import type { Actor, Ctx } from '../../../engine/api/core';
import { CREAM, FADED, H, INK, W as WIDE } from './art';
import { Stage } from './kit';
import { houseAt, MAP } from './plan';
import { L, type Order } from './play';
import { cutOff, everyShut, settle, type Town } from './rules';
import { hear } from './sounds';
import { Roads } from './traffic';
import { QUARTERS, say, W } from './words';

type Tool = 'lane' | 'broad' | 'crowd' | 'rub';
interface Drawn { roads: [number, number, number, number][]; trips: [number, number, number][] }
const LANES: [number, number][] = [[2, 1], [1, 1], [1, 2], [2, 2], [3, 1]], BROADS = [16, 18, 20, 10, 14], CARS = [6, 8, 10, 4];

/** Whether two houses are neighbours, corners included. */
const near = (a: number, b: number): boolean => a !== b && Math.abs(a % 3 - b % 3) < 2 && Math.abs(Math.floor(a / 3) - Math.floor(b / 3)) < 2;
/** The other diagonal of the same square: two roads must not cross. */
const crossing = (a: number, b: number): [number, number] | null => (a % 3 === b % 3 || Math.floor(a / 3) === Math.floor(b / 3) ? null : [Math.floor(a / 3) * 3 + b % 3, Math.floor(b / 3) * 3 + a % 3]);

export function blankScene(ctx: Ctx): void {
  const s = new Stage(ctx), lang = s.lang, t = (key: string, ...v: (string | number)[]): string => say(W[key], lang, ...v);
  const now: Drawn = ctx.save.get<Drawn>('blank', { roads: [[0, 1, 2, 2], [3, 4, 1, 2], [0, 3, 16, 0], [0, 4, 3, 1.5], [1, 4, 18, 0]], trips: [[1, 3, 4]] });
  let tool: Tool = 'lane', from = -1, roads: Roads | null = null, parts: Actor[] = [], chosen: Actor | null = null, said: Actor[] = [];
  s.pic('desk', 0, 0, L.back);
  s.pic('map8', MAP.x, MAP.y, L.map);
  s.button(-308, 592, 74, 66, '', L.panel, 'maps', () => ctx.goto('maps'), { icon: 'menu', back: true });
  s.print(0, 596, say(QUARTERS[8], lang), 40, CREAM, L.panel, 400);
  s.plate('strip', 0, 476, 700, 112, L.panel);
  s.plate('strip', 0, -494, 704, 268, L.panel - 1);

  const speak = (text: string): void => { for (const a of said) a.kill(); said = [s.text(0, 476, text, 27, CREAM, L.text, { width: 640, max: 3 }).actor]; };
  const town = (): Town => ({ signs: 2, now: 0, best: 0, shut: [], roads: now.roads, trips: now.trips });
  const pick = (h: number): void => { chosen?.kill(); chosen = null; from = h; if (h >= 0) { const p = houseAt(-1, h); chosen = s.pic('chalk', p.x, p.y + 6, L.house - 1, 1.35); } };

  const draw = (): void => {
    for (const a of parts) a.kill();
    parts = [];
    ctx.save.set('blank', now);
    const keep = s.sheet.actors.length;
    // The painted roads belong to the scene: only when their number or place changed are they laid again.
    if (now.roads.length) {
      const day = { ways: [], flow: [], load: new Array<number>(now.roads.length * 2).fill(0), time: [], average: 0 };
      if (roads) roads.clear();
      roads = new Roads(ctx, town(), -1, L.road);
      roads.paint(day, []);
      now.roads.forEach(([, , base, slow], i) => {
        const m = roads!.middle(i), text = slow ? `${base}+${slow}` : String(base);
        const plate = s.plate('pill', m.x, m.y, 62, 30, L.label);
        s.text(m.x, m.y + 3, text, 20, INK, L.label + 1, { width: 90 });
        s.press([plate], 62, 34, 'road', () => {
          if (tool === 'rub') { now.roads.splice(i, 1); hear(ctx, 'unsign'); draw(); return; }
          const r = now.roads[i];
          if (r[3]) { const k = LANES.findIndex(([a, b]) => a === r[2] && b === r[3]); [r[2], r[3]] = LANES[(k + 1) % LANES.length]; } else r[2] = BROADS[(BROADS.indexOf(r[2]) + 1) % BROADS.length];
          hear(ctx, 'sign', { volume: 0.5 }); draw();
        });
      });
    } else if (roads) { roads.clear(); roads = null; }
    now.trips.forEach(([a, b, n], i) => {
      const x = (i - 1) * 226, y = -404, plate = s.plate('note', x, y, 216, 66, L.panel + 1);
      s.pic('house' + a, x - 78, y, L.text, 0.44); s.pic('house' + b, x + 6, y, L.text, 0.44); s.pic('car' + i, x - 36, y - 2, L.text + 1, 0.9);
      s.print(x + 72, y, '×' + n, 28, INK, L.text, 60);
      s.press([plate], 216, 66, 'crowd', () => { if (tool === 'rub') { now.trips.splice(i, 1); hear(ctx, 'unsign'); } else { const r = now.trips[i]; r[2] = CARS[(CARS.indexOf(r[2]) + 1) % CARS.length]; hear(ctx, 'sign', { volume: 0.5 }); } draw(); });
      const p = houseAt(-1, b); s.pic('flag', p.x + 48, p.y + 34 + i * 6, L.house + 3, 0.72); s.pic('dot' + i, p.x + 36, p.y + 12 + i * 6, L.house + 4, 0.9);
    });
    parts = s.sheet.actors.slice(keep);
  };

  for (let h = 0; h < 9; h++) {
    const p = houseAt(-1, h), a = s.pic('house' + h, p.x, p.y + 8, L.house, 0.86);
    s.press([a], 100, 90, 'house', () => {
      if (tool === 'rub') return;
      if (from < 0 || from === h) { pick(from === h ? -1 : h); return; }
      const a1 = from;
      pick(-1);
      if (tool === 'crowd') {
        if (now.trips.length >= 3) { hear(ctx, 'nope'); speak(t('full')); return; }
        now.trips.push([a1, h, 6]); hear(ctx, 'sign'); draw(); return;
      }
      if (!near(a1, h)) { hear(ctx, 'nope'); speak(t('tooFar')); return; }
      const both = (r: [number, number, number, number], x: number, y: number): boolean => (r[0] === x && r[1] === y) || (r[0] === y && r[1] === x), x = crossing(a1, h);
      now.roads = now.roads.filter((r) => !both(r, a1, h) && !(x && both(r, x[0], x[1])));
      if (now.roads.length >= 12) { hear(ctx, 'nope'); return; }
      now.roads.push(tool === 'lane' ? [a1, h, 2, 1] : [a1, h, 16, 0]);
      hear(ctx, 'sign'); speak(t('tapRoad')); draw();
    }, { quiet: true });
  }

  const faces = new Map<Tool, Actor[]>();
  const choose = (k: Tool): void => { tool = k; pick(-1); for (const [n, f] of faces) f[1].alpha = n === k ? 1 : 0.55; bar.x = faces.get(k)![0].x; speak(t(k === 'crowd' ? 'carHint' : k === 'rub' ? 'rubHint' : 'drawHint')); };
  const bar = s.box(0, -454, 120, 6, '#ffd45e', L.text, 3);
  (['lane', 'broad', 'crowd', 'rub'] as Tool[]).forEach((k, i) => faces.set(k, s.button(-284 + i * 134, -492, 126, 66, t(k), L.panel, k, () => choose(k), { size: 25 })));
  s.button(276, -492, 126, 66, t('clear'), L.panel, 'clear', () => { now.roads = []; now.trips = []; draw(); choose('lane'); }, { size: 22 });
  s.button(0, -578, 460, 80, t('reckon'), L.panel, 'reckon', () => {
    pick(-1);
    const w = town();
    if (!w.trips.length) { hear(ctx, 'nope'); speak(t('noCars')); return; }
    if (cutOff(w, []) >= 0) { hear(ctx, 'nope'); speak(t('noWay')); return; }
    const plain = settle(w, []).average, one = everyShut(w, 1)[0], all = everyShut(w, 2), best = all[0], g1 = one ? plain - one.average : 0, g2 = best ? plain - best.average : 0;
    const signs = g2 > g1 + 0.3 ? 2 : 1, gain = signs === 2 ? g2 : g1;
    hear(ctx, gain > 0.3 ? 'star' : 'page');
    s.open((close) => {
      const T = L.sheetText;
      s.plate('veil', 0, 0, WIDE + 60, H + 200, L.veil);
      s.plate('news', 0, 0, 620, 700, L.sheet).angle = -0.6;
      s.print(0, 284, plain.toFixed(1), 70, INK, T, 300); s.text(0, 228, t('average'), 22, FADED, T);
      const say1 = gain <= 0.3 ? t('honest') : signs === 1 ? t('gain1', g1.toFixed(1)) : g1 <= 0.3 ? t('gain2', g2.toFixed(1)) : t('gain12', g1.toFixed(1), g2.toFixed(1));
      s.text(0, 130, say1, 31, INK, T, { width: 520, max: 4 });
      if (gain > 0.3) {
        const answers = (signs === 2 ? all : everyShut(w, 1)).filter((x) => x.average < plain - gain + 0.05).map((x) => x.shut), target = plain - gain;
        const show = s.button(0, -10, 380, 74, t('showIt'), T, 'show', () => {
          for (const a of show) a.kill();
          const list = answers[0];
          list.forEach((r, i) => { const x = (i - (list.length - 1) / 2) * 270, [a, b] = w.roads[r]; s.pic('house' + a, x - 78, -10, T, 0.6); s.pic('sign', x, -14, T, 0.7); s.pic('house' + b, x + 78, -10, T, 0.6); });
        }, { size: 27 });
        s.button(0, -140, 420, 88, t('play'), T, 'play', () => ctx.goto('play', { map: -1, town: { ...w, signs: signs, now: plain, best: target, shut: answers } } as Order), { look: 'road', first: true });
      }
      s.button(0, -256, 420, 82, t('edit'), T, 'edit', close, { back: true, first: gain <= 0.3 });
    });
  }, { look: 'primary', first: true });
  draw();
  choose('lane');
  ctx.audio.music('town', { volume: 0.32, fade: 1 });
}
