// You Cut, I Choose: the pages that explain.
import type { Actor } from '../../../engine/api/core';
import { FAINT, L, Panel, type Stage } from './kit';
import { CHERRY, KIND, MILK, PLUM } from './art';
import { sketch } from './cake';
import type { Cake } from './rules';

const CAKE: Cake = { shape: 'round', slant: 0, to: 0, bits: [[0, -150, 90], [0, -110, -40], [0, -170, -20], [0, -60, 150], [3, 130, 80], [3, 90, -90], [3, 160, -30], [3, 40, 160], [1, 60, 20], [2, -30, -150]].map(([k, x, y]) => ({ k: k, x: x, y: y })) };
export function showHelp(s: Stage, done: () => void): void {
  let page = 0; const last = 4;
  const open = (): void => {
    const p = new Panel(s, 660, 980, s.say('help')), on = L.panel + 1, y = 120, pic = (n: string, x: number, v: number, k = 1, l = on + 2): Actor => { const a = s.pic(n, x, v, l, k); p.add(a); return a; };
    p.add(s.sheet(0, y, 590, 400, on, '#a9c4de')); const cake = (x: number, v: number, k: number): void => { const a = s.ctx.world.spawn({ x: x, y: v, layer: on + 1, image: sketch(s.art, 'help-cake', CAKE, [{ a: 0.1, d: -15, of: 0 }], [], KIND) }); a.scaleX = a.scaleY = k; p.add(a); };
    if (page === 0) { cake(0, y, 1.9); pic('knife', 120, y + 60, 0.62).angle = 12; }
    if (page === 1) { cake(-150, y, 1.3); [[3, '8'], [1, '3'], [0, '2'], [2, '1']].forEach(([k, v], i) => { pic('bit-' + k, 70, y + 126 - i * 84, 0.85); p.add(s.sign(160, y + 126 - i * 84, String(v), 58, PLUM, on + 2)); }); }
    if (page === 2) { cake(0, y - 40, 1.6); pic('who-0-yum', -200, y + 80, 0.55); pic('heart', -120, y + 150, 0.9); p.add(s.sheet(150, y - 40, 110, 64, on + 3, MILK), s.sign(150, y - 38, '72', 48, CHERRY, on + 4)); }
    if (page === 3) { pic('who-5-yum', -170, y + 20, 0.8); pic('bit-0', -20, y + 90, 1); pic('heart', 70, y + 90, 0.9); pic('bit-1', -20, y - 50, 1); pic('heart', 60, y - 50, 0.6); pic('bit-3', 150, y - 50, 1); pic('rim', 230, y - 50, 0.9); }
    if (page === 4) { pic('who-16-calm', 0, y + 70, 0.7); pic('ask', 130, y + 120, 1); [0, 1, 2, 3, 4].forEach((i) => pic('tool-' + i, -224 + i * 112, y - 130, 0.86)); }
    p.text(0, -192, s.fold(s.say('help' + (page + 1)), 32, 570), 32); p.text(0, -312, `${page + 1} / ${last + 1}`, 28, 'center', FAINT);
    p.button(-155, -400, 280, 96, page ? s.say('back') : s.say('ok'), 'dark', 'prev', () => { p.close(); if (page) { page--; open(); } else done(); });
    p.button(155, -400, 280, 96, page < last ? '' : s.say('ok'), 'red', page < last ? 'next' : 'ok', () => { p.close(); if (page < last) { page++; open(); } else done(); }, page < last ? 'i-next' : undefined);
  };
  s.first = 'next'; open();
}
