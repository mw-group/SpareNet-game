// The Gear and Clock Shop: the pages that explain.
import type { Actor } from '../../../engine/api/core';
import { INK, IVORY, RED } from './art';
import { FAINT, L, Panel, type Stage } from './kit';

export function showHelp(s: Stage, done: () => void): void {
  let page = 0, live = 0; const last = 4;
  const open = (): void => {
    const mine = ++live, p = new Panel(s, 1160, 700, s.say('help')), on = L.panel + 1, y = 30, t = 2.1; p.add(s.sheet(-270, y, 520, 380, on, '#cfc9b8'));
    const pic = (n: string, x: number, v: number, k = 1, l = on + 4): Actor => { const a = s.pic(n, x, v, l, k); p.add(a); return a; }, num = (x: number, v: number, w: string, color = INK, z = 44): void => { p.add(s.sign(x, v, w, z, color, on + 6, color === IVORY ? INK : '')); };
    const gear = (x: number, v: number, n: number, l = on + 2, label = true): Actor => { const a = s.ctx.world.spawn({ x: x, y: v, layer: l + 1, image: s.art.gear(n, t) }), u = s.pic('under', x + 4, v - 7, l, n * t / 84); p.add(u, a); pic('shaft', x, v, 0.6, on + 5); if (label) num(x, v + 34, String(n), IVORY, 34); return a; };
    let a: Actor | null = null, b: Actor | null = null, c: Actor | null = null, d: Actor | null = null;
    if (page === 0) { pic('dial', -160, y, 0.8); const h = pic('hand', -160, y, 0.7, on + 5), f = pic('fig-frog-ok', -160, y + 70, 0.4, on + 6); num(-440, y + 80, '2'); const k = pic('key', -440, y - 10, 0.75); num(-330, y - 6, ':'); s.each((dt) => { if (mine !== live || !h.alive) return; k.angle -= 90 * dt; h.angle = k.angle / 2; const q = -h.angle * Math.PI / 180; f.x = -160 + Math.sin(q) * 68; f.y = y + Math.cos(q) * 68; }); }
    if (page === 1) { a = gear(-360, y, 21); b = gear(-360 + 63 * t, y - 0, 42); p.add(s.sheet(-314, y - 140, 100, 60, on + 5)); num(-314, y - 138, '63'); num(-270, y + 150, '21 + 42 = 63', RED, 46); }
    if (page === 2) { a = gear(-400, y, 18); b = gear(-400 + 72 * t, y, 54); num(-400, y - 90, '3', RED, 60); num(-400 + 72 * t, y - 155, '1', RED, 60); }
    if (page === 3) { a = gear(-450, y + 40, 18); b = gear(-450 + 60 * t, y + 40, 42, on + 2, false); c = gear(-450 + 60 * t, y + 40, 15, on + 4, false); d = gear(-450 + 60 * t + 53 * t, y + 40, 38); }
    if (page === 4) { [0, 1, 2].forEach((i) => pic('key', -430 + i * 160, y + 60, 0.85)); [0, 1, 2, 3].forEach((i) => pic('tool-' + i, -450 + i * 120, y - 100, 0.85)); }
    if (a && b) { let u = 0; const n = [21, 18, 18][page - 1], m = [42, 54, 42][page - 1], e = a, f = b; s.each((dt) => { if (mine !== live || !e.alive) return; u += dt * 40; e.angle = u; f.angle = 180 - 180 / m - u * n / m; if (c && d) { c.angle = f.angle; d.angle = 180 - 180 / 38 - f.angle * 15 / 38; } }); }
    p.text(290, y, s.fold(s.say('help' + (page + 1)), 34, 480), 34); p.text(0, -276, `${page + 1} / ${last + 1}`, 30, 'center', FAINT);
    p.button(-330, -270, 280, 92, s.say(page ? 'back' : 'ok'), 'wood', 'prev', () => { p.close(); if (page) { page--; open(); } else done(); });
    p.button(330, -270, 280, 92, page < last ? '' : s.say('ok'), 'red', page < last ? 'next' : 'ok', () => { p.close(); if (page < last) { page++; open(); } else done(); }, page < last ? 'i-next' : undefined);
  };
  s.first = 'next'; open();
}
