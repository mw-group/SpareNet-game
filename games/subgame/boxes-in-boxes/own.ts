// The player's own shop: fill the lines with boxes, let the program prove it, send it to a friend as a line of letters.
import type { Actor, Ctx } from '../../../engine/api/core';
import { CREAM, FADED, forget, INK, W as WIDE } from './art';
import { Stage } from './kit';
import { L, type Order } from './play';
import { begin, COLORS, decode, encode, layers, solve, type Level } from './rules';
import { clack, hear } from './sounds';
import { say, W } from './words';

interface Draft { slots: number; shelf: string[]; asks: { want: string; then: string[] }[] }

export function ownScene(ctx: Ctx): void {
  const s = new Stage(ctx), t = (key: string, ...v: (string | number)[]): string => say(W[key], s.lang, ...v);
  const d: Draft = ctx.save.get<Draft>('draft', { slots: 3, shelf: ['r3', 'b2'], asks: [{ want: 'r3b2', then: [] }, { want: '', then: [] }, { want: '', then: [] }, { want: '', then: [] }] });
  // Which line is filled: 0 the shelf, then for each guest his wish and what comes after him.
  let line = 0, parts: Actor[] = [], said: Actor[] = [];
  forget(ctx, 'title'); forget(ctx, 'cloth');
  s.pic('chest', 0, 0, L.back);
  s.box(0, 100, WIDE + 60, 830, '#4a2b1b', L.deco);
  s.button(-306, 578, 80, 74, '', L.panel, 'back', () => ctx.goto('chest'), { icon: 'undo', back: true });
  s.plate('dim', 14, 578, 500, 84, L.panel);
  s.print(14, 580, t('own'), 38, CREAM, L.panelText, 470);

  const speak = (text: string): void => { for (const a of said) a.kill(); const keep = s.sheet.actors.length; s.plate('dim', 0, -178, 700, 58, L.panel); s.text(0, -178, text, 25, CREAM, L.panelText, { width: 670, max: 1 }); said = s.sheet.actors.slice(keep); };
  const level = (): Level => ({ slots: d.slots, shelf: d.shelf, asks: d.asks.filter((a) => a.want).map((a) => ({ want: a.want, then: a.then })), steps: 0, seals: 0 });

  const draw = (): void => {
    for (const a of parts) if (a.alive) a.kill();
    const keep = s.sheet.actors.length;
    ctx.save.set('draft', d);
    const row = (i: number, x: number, y: number, w: number, list: string[], label: string): void => {
      const face = s.plate(line === i ? 'now' : 'card', x, y, w, 92, L.panel);
      if (line === i) s.box(x, y - 40, w - 40, 5, '#d8644a', L.panelText, 2);
      if (label) s.text(x - w / 2 + 10, y, label, 24, FADED, L.panelText, { width: 110, align: 'left', max: 2 });
      list.forEach((b, k) => s.pic('chip-' + b, x - w / 2 + (label ? 146 : 40) + k * 56, y + 2, L.panelText, 1.12));
      s.press([face], w, 92, 'line-' + i, () => { line = i; hear(ctx, 'tap', { volume: 0.4 }); draw(); }, { quiet: true });
    };
    row(0, -88, 474, 520, d.shelf, t('ownShelf'));
    s.button(266, 474, 160, 84, t('places', d.slots), L.panel, 'places', () => { d.slots = d.slots === 5 ? 3 : d.slots + 1; d.shelf = d.shelf.slice(0, d.slots); draw(); }, { size: 26 });
    d.asks.forEach((a, i) => {
      const y = 352 - i * 118;
      s.pic('guest' + i, -300, y + 2, L.panel, 0.46);
      row(1 + i * 2, -120, y, 256, layers(a.want), '');
      s.print(28, y, '+', 34, CREAM, L.panelText, 40);
      row(2 + i * 2, 196, y, 296, a.then, '');
    });
    parts = s.sheet.actors.slice(keep);
  };
  const add = (b: string): void => {
    const i = Math.floor((line - 1) / 2), a = d.asks[i];
    if (line === 0) { if (d.shelf.length >= d.slots) { hear(ctx, 'nope'); return; } d.shelf.push(b); }
    else if (line % 2) { if (a.want && Number(b[1]) >= Number(a.want[a.want.length - 1])) { hear(ctx, 'nope'); speak(t('big')); return; } if (a.want.length >= 8) { hear(ctx, 'nope'); return; } a.want += b; }
    else { if (a.then.length >= Math.min(4, d.slots)) { hear(ctx, 'nope'); return; } a.then.push(b); }
    clack(ctx, Number(b[1]));
    draw();
  };
  // The boxes to choose from, one row for each colour.
  for (let c = 0; c < 4; c++) for (let n = 1; n <= 5; n++) { const x = -290 + (n - 1) * 82 , y = -262 - c * 66, b = COLORS[c] + n, a = s.pic('chip-' + b, x, y, L.panelText, 1.5); s.press([a], 78, 62, 'add-' + b, () => add(b), { quiet: true, first: c === 0 && n === 1 }); }
  s.button(232, -268, 230, 78, t('rub'), L.panel, 'rub', () => {
    const a = d.asks[Math.floor((line - 1) / 2)];
    if (line === 0) d.shelf.pop(); else if (line % 2) a.want = a.want.slice(0, -2); else a.then.pop();
    hear(ctx, 'undo', { volume: 0.5 }); draw();
  }, { size: 25 });
  s.button(232, -366, 230, 90, t('prove'), L.panel, 'prove', () => {
    const l = level();
    if (!l.asks.length || !l.shelf.length) { hear(ctx, 'nope'); speak(t('missing')); return; }
    const a = solve(l, begin(l));
    if (!a) { hear(ctx, 'nope'); speak(t('cannot')); return; }
    l.steps = a.steps; l.seals = a.seals;
    hear(ctx, 'star', { volume: 0.6 });
    field.remove();
    s.open(() => {
      const T = L.sheetText;
      s.plate('veil', 0, 0, WIDE + 60, 1480, L.veil);
      s.plate(undefined, 0, 60, 660, 560, L.sheet);
      s.text(0, 236, t('can', a.steps, a.seals), 30, INK, T, { width: 580, max: 4 });
      // In a field, so that it can be marked and copied.
      const f = ctx.ui.input({ anchor: 'center', dy: 110, width: 580, height: 68, size: 26, max: 120, color: INK, background: '#fffdf6', value: encode(l) });
      s.button(0, -40, 420, 92, t('playIt'), T, 'play', () => { f.remove(); ctx.goto('play', { id: 'own', level: l, name: t('mine'), drawer: -1 } as Order); }, { look: 'primary', size: 34, first: true });
      s.button(0, -150, 420, 80, t('back'), T, 'shut', () => { f.remove(); ctx.goto('own'); }, { size: 28, back: true });
    });
  }, { look: 'blue', size: 26 });
  // A line that came from somebody else.
  s.text(232, -430, t('friend'), 24, CREAM, L.panelText, { width: 250, max: 1 });
  const field = ctx.ui.input({ anchor: 'center', dx: 0, dy: -574, width: 690, height: 66, size: 26, max: 120, color: INK, background: '#fffdf6', placeholder: t('friend'), onEnter: () => open() });
  const open = (): void => {
    const l = decode(field.value);
    if (!l) { hear(ctx, 'nope'); speak(t('badLine')); return; }
    ctx.goto('play', { id: 'own', level: l, name: t('friendShop'), drawer: -1 } as Order);
  };
  s.button(232, -486, 230, 74, t('playIt'), L.panel, 'friend', () => open(), { size: 26 });
  draw();
  speak(t('ownText'));
  ctx.audio.music('shop', { volume: 0.32, fade: 1 });
}
