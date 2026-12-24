// The blank map: put people, houses and marks on it, let the program say whether it can be done, and send it away as a line of letters.
import type { Actor, Ctx } from '../../../engine/api/core';
import { CREAM, forget, INK, W as WIDE } from './art';
import { Stage } from './kit';
import { cellAt, carrying, cellUnder, L, type Order } from './play';
import { decode, encode, solve, step, type Level, type Walker } from './rules';
import { hear } from './sounds';
import { say, W } from './words';

interface Draft { walkers: Walker[]; marks: number[]; stains: number[] }
const T = L.overText;

export function ownScene(ctx: Ctx): void {
  const s = new Stage(ctx), t = (key: string, ...v: (string | number)[]): string => say(W[key], s.lang, ...v);
  // `to` is -1 as long as somebody has no house.
  const d: Draft = ctx.save.get<Draft>('draft', { walkers: [{ who: 0, at: 4, face: 2, to: 5 }], marks: new Array<number>(25).fill(0), stains: [] });
  let tool = 'who1', things: Actor[] = [], said: Actor[] = [];
  forget(ctx, 'title'); forget(ctx, 'country');
  s.menu = false;
  s.pic('ground', 0, 0, L.back);
  s.pic('sheet', 0, 66, L.sheet);
  s.button(-312, 592, 76, 72, '', L.panel, 'back', () => ctx.goto('country'), { icon: 'undo', back: true });
  s.print(-60, 593, t('mine'), 38, CREAM, L.panelText, 380);
  const speak = (text: string): void => { for (const a of said) a.kill(); const k = s.sheet.actors.length; s.plate('say', 0, 486, 704, 104, L.panel); s.text(0, 487, text, 27, INK, L.panelText, { width: 670, max: 2 }); said = s.sheet.actors.slice(k); };

  const names = ['who0', 'who1', 'who2', 'who3', 'who4', 'm1', 'm2', 'm3', 'm4', 'stain', 'eraser'], plates: Record<string, [Actor, Actor]> = {};
  names.forEach((n, i) => {
    const up = i < 5, k = up ? i : i - 5, many = up ? 5 : 6, w = up ? 134 : 110, x = (k - (many - 1) / 2) * (w + 8), y = up ? -346 : -462, h = up ? 112 : 100;
    const off = s.plate('tool', x, y, w, h, L.panel), on = s.plate('toolOn', x, y, w, h, L.panel), pic = s.pic(n[0] === 'm' ? 'c' + n[1] : n, x, y, L.panelText, up ? 0.74 : n === 'eraser' ? 1.1 : 0.76);
    plates[n] = [off, on];
    s.press([off, on, pic], w, h, 'pick-' + n, () => { tool = n; dress(); }, { quiet: true });
  });
  const dress = (): void => { for (const n of names) { plates[n][0].visible = n !== tool; plates[n][1].visible = n === tool; } };

  const draw = (): void => {
    for (const a of things) if (a.alive) a.kill();
    const k = s.sheet.actors.length;
    d.marks.forEach((m, c) => { if (m) { const p = cellAt(c); s.pic('m' + m, p.x, p.y + 2, L.mark, 0.98); } });
    for (const c of d.stains) { const p = cellAt(c); s.pic('stain', p.x, p.y, L.sheet + 1); }
    for (const w of d.walkers) {
      if (w.to >= 0) { const p = cellAt(w.to); s.pic('home' + w.who, p.x, p.y, L.home, 1.08); }
      const p = cellAt(w.at); s.pic('who' + w.who, p.x, p.y, L.who, 0.84);
      const a = s.pic('look', p.x + [0, 60, 0, -60][w.face], p.y + [66, 0, -62, 0][w.face], L.who + 2, 0.9); a.angle = -90 * w.face;
    }
    things = s.sheet.actors.slice(k);
    ctx.save.set('draft', d);
  };
  const touch = (c: number): void => {
    if (c < 0) return;
    const here = d.walkers.find((w) => w.at === c), living = d.walkers.find((w) => w.to === c);
    if (tool.startsWith('who')) {
      const who = Number(tool[3]), mine = d.walkers.find((w) => w.who === who);
      if (mine && mine.at === c) { do mine.face = (mine.face + 1) % 4; while (step(c, mine.face) < 0); }
      else if (here || living || d.stains.includes(c)) { hear(ctx, 'nope', { volume: 0.5 }); return; }
      else if (mine) { if (d.marks[c]) d.marks[c] = 0; mine.to = c; }
      else {
        if (d.walkers.length >= 4) { hear(ctx, 'nope', { volume: 0.5 }); speak(t('four')); return; }
        let face = 2; while (step(c, face) < 0) face = (face + 1) % 4;
        d.walkers.push({ who: who, at: c, face: face, to: -1 });
      }
    } else if (tool === 'eraser') {
      if (living) living.to = -1; else if (here) d.walkers.splice(d.walkers.indexOf(here), 1);
      d.marks[c] = 0; d.stains = d.stains.filter((x) => x !== c);
    } else if (living) { hear(ctx, 'nope', { volume: 0.5 }); speak(t('home')); return; }
    else if (tool === 'stain') d.stains = d.stains.includes(c) ? d.stains.filter((x) => x !== c) : [...d.stains, c];
    else d.marks[c] = d.marks[c] === Number(tool[1]) ? 0 : Number(tool[1]);
    hear(ctx, tool === 'eraser' ? 'scratch' : 'scribble', { volume: 0.6 });
    draw();
  };
  for (let c = 0; c < 25; c++) { const p = cellAt(c), a = s.box(p.x, p.y, 124, 124, '#ffffff', L.glow); a.alpha = 0; s.press([a], 120, 120, 'cell-' + c, () => touch(c), { keys: true, first: c === 12 }); ctx.world.spawn({ x: p.x, y: p.y, tags: ['cell', 'cell-' + c] }); }
  let held = tool;
  const carry = carrying(ctx, s, (x, y) => { const i = names.findIndex((_n, i) => { const up = i < 5, k = up ? i : i - 5, w = up ? 142 : 118; return Math.abs(y - (up ? -346 : -462)) < (up ? 56 : 50) && Math.abs(x - (k - ((up ? 5 : 6) - 1) / 2) * w) < w / 2; }); if (i < 0) return null; held = names[i]; return [held[0] === 'm' ? 'c' + held[1] : held, 0.9]; },
    (x, y) => { const c = cellUnder(x, y); tool = held; dress(); if (c >= 0 && !(held[0] === 'm' && d.marks[c] === Number(held[1]))) touch(c); });
  ctx.world.spawn({ x: 0, y: 0, update: () => { carry(); const p = ctx.input.pointer; if (s.depth === 0 && p.pressed && s.calm <= 0) touch(cellUnder(p.x, p.y)); if (s.depth === 0 && ctx.input.pressed('go')) prove(); } });

  const prove = (): void => {
    if (!d.walkers.length || d.walkers.some((w) => w.to < 0)) { hear(ctx, 'nope', { volume: 0.5 }); speak(t(d.walkers.length ? 'noHome' : 'noWho')); return; }
    const l: Level = { walkers: d.walkers.map((w) => ({ ...w })), marks: d.marks.slice(), stains: d.stains.slice(), ink: 0, ways: 0 }, a = solve(l, 5, 3e6);
    if (!a) { hear(ctx, 'nope', { volume: 0.5 }); speak(t('cannot')); return; }
    if (!a.ink) { speak(t('easy')); return; }
    l.ink = a.ink; l.ways = a.ways;
    hear(ctx, 'stamp', { volume: 0.7 });
    field.remove();
    s.open(() => {
      s.plate('veil', 0, 0, WIDE + 60, 1480, L.veil);
      s.plate(undefined, 0, 40, 670, 620, L.over);
      s.text(0, 226, t('can', a.ink, a.ways), 29, INK, T, { width: 590, max: 5 });
      const f = ctx.ui.input({ anchor: 'center', dy: 84, width: 600, height: 70, size: 26, max: 120, color: INK, background: '#ffffff', value: encode(l) });
      s.button(0, -44, 430, 98, t('tryIt'), T, 'play', () => { f.remove(); ctx.goto('play', { id: 'own', map: -1, level: l, name: t('mine'), back: 'own' } as Order); }, { look: 'primary', size: 38, first: true });
      s.button(0, -162, 430, 84, t('back'), T, 'shut', () => { f.remove(); ctx.goto('own'); }, { size: 28, back: true });
    });
  };
  s.button(-176, -548, 344, 64, t('prove'), L.panel, 'prove', prove, { look: 'primary', size: 27 });
  s.button(176, -548, 344, 64, t('friend'), L.panel, 'friend', () => read(), { look: 'light', size: 25 });
  const field = ctx.ui.input({ anchor: 'center', dy: -609, width: 696, height: 54, size: 24, max: 120, color: INK, background: '#ffffff', placeholder: t('friend'), onEnter: () => read() });
  const read = (): void => {
    const l = decode(field.value), a = l && solve(l, 5, 3e6);
    if (!l || !a) { hear(ctx, 'nope', { volume: 0.5 }); speak(t('badLine')); return; }
    l.ink = a.ink; l.ways = a.ways;
    ctx.goto('play', { id: 'friend', map: -1, level: l, name: t('friend'), back: 'own' } as Order);
  };
  dress();
  draw();
  speak(t('ownText'));
  ctx.audio.music('map', { volume: 0.3, fade: 1 });
}
