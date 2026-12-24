// Swap or Not: the pages that explain, and the socks of the seasons.
import { FAINT, L, Panel, type Stage } from './kit';
import { MUSTARD } from './art';

/** Which six of the twelve kinds a season uses; a kind keeps its look all season, for it stays in the drawer overnight. */
export const KINDS = [[0, 1, 2, 3, 4, 5], [9, 7, 8, 11, 2, 10], [6, 5, 1, 3, 7, 11]];

export function showHelp(s: Stage, done: () => void): void {
  let page = 0; const last = 4;
  const open = (): void => {
    const p = new Panel(s, 660, 940, s.say('help')), on = L.panel + 1, y = 110;
    const pic = (n: string, x: number, v: number, k = 1, l = on, turn = 0): void => { const a = s.pic(n, x, v, l, k); a.angle = turn; p.add(a); };
    p.add(s.sheet(0, y + 20, 590, 400, on - 0.5, '#cfeef0'));
    const box = (x: number, n: number[]): void => { p.add(s.ctx.world.spawn({ x: x, y: y - 150, layer: on, shape: { kind: 'rect', width: 256, height: 8, color: '#1d1a2e', radius: 4 } })); n.forEach((k, i) => pic('sock-' + k, x, y - 118 + i * 46, 0.86)); };
    if (page === 0) { pic('sock-0', -140, y + 130, 0.95); pic('sock-1', 140, y + 130, 0.95); pic('swap', 0, y + 30, 1.3); pic('sock-1', -140, y - 80, 0.95); pic('sock-0', 140, y - 80, 0.95); }
    if (page === 1) { box(-140, [2, 0]); pic('sock-0', -140, y + 90, 0.86); pic('i-dark', 0, y - 30, 1.3); box(140, [2]); pic('roll-0', 140, y + 70, 1.4); }
    if (page === 2) { [1, 2, 3, 4].forEach((n, i) => { const x = -210 + i * 140; pic('roll-' + [0, 2, 1, 5][i], x, y - 60, 1.15); pic('bang', x, y + 80 + i * 8, 0.44 + i * 0.03); p.add(s.sign(x, y + 80 + i * 8, String(n), 54, '#ffffff', on + 1, '#1d1a2e')); if (n > 2) p.add(s.sign(x, y - 134, '+2', 38, MUSTARD, on + 1, '#1d1a2e')); }); }
    if (page === 3) { box(-140, [4, 1, 0, 3, 2, 5].slice(0, 5)); [[70, -70, -28], [190, -20, 40], [120, 60, 12], [220, 130, -50], [60, 150, 24]].forEach(([x, v, a], i) => pic('sock-' + [4, 1, 0, 3, 2][i], x, y + v, 0.8, on, a)); }
    if (page === 4) { box(-140, [3, 0, 1]); box(140, [2, 5]); pic('who-0-glad', 0, y + 104, 0.72, on + 1); }
    const t = s.fold(s.say('help' + (page + 1)), 32, 580); p.text(0, -196, t, 32);
    p.text(0, -306, `${page + 1} / ${last + 1}`, 28, 'center', FAINT);
    p.button(-155, -390, 280, 96, page ? s.say('back') : s.say('ok'), 'dark', 'prev', () => { p.close(); if (page) { page--; open(); } else done(); });
    p.button(155, -390, 280, 96, page < last ? '' : s.say('ok'), 'red', page < last ? 'next' : 'ok', () => { p.close(); if (page < last) { page++; open(); } else done(); }, page < last ? 'i-next' : undefined);
  };
  s.first = 'next';
  open();
}
