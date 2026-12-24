// Big Bubble, Little Bubble: the pages that explain.
import { NAVY, radius, WHITE } from './art';
import { FAINT, L, Panel, type Stage } from './kit';

export function showHelp(s: Stage, done: () => void): void {
  let page = 0;
  const open = (): void => {
    const p = new Panel(s, 660, 900, s.say('help')), on = L.panel + 1, y = 120;
    const pic = (n: string, x: number, v: number, k = 1, l = on): void => { p.add(s.pic(n, x, v, l, k)); };
    const bub = (n: number, x: number, v: number, k = 1): void => { p.add(s.pic('bub-' + n, x, v, on + 1, k), s.sign(x, v, String(n), Math.min(46, radius(n) * 0.85) * k, WHITE, on + 2, NAVY)); };
    // A pane of water behind the pictures.
    p.add(s.sheet(0, y + 10, 580, 340, on - 0.5, '#4fb7de'));
    if (page === 0) { [1, 2, 3, 4].forEach((n, i) => { pic('frog-' + n, -210 + i * 140, y - 76, 0.8); bub(n, -210 + i * 140, y + 54 + i * 6, 0.92); }); }
    if (page === 1) { bub(1, -190, y + 90); bub(4, -190, y - 50); pic('i-next', -70, y + 10, 0.8); bub(5, 50, y + 60, 1.05); bub(2, 210, y + 110, 0.8); bub(2, 210, y + 10, 0.8); bub(2, 210, y - 90, 0.8); }
    if (page === 2) [0, 1, 3].forEach((r, i) => { const x = (i - 1) * 190; pic('raft-' + r, x, y - 90, 0.9); pic('guest-' + [2, 4, 7][i], x, y - 34, 0.9, on + 1); bub([3, 5, 8][i], x, y + 98, 58 / radius([3, 5, 8][i]) * 0.95); });
    if (page === 3) { [1, 1, 1, 4].forEach((n, i) => bub(n, -230 + i * 82 + (i > 2 ? 16 : 0), y, 0.86)); p.add(s.sign(106, y, '=', 60, WHITE, on + 2, NAVY)); bub(7, 200, y, 0.86); pic('turtle', -200, y - 110, 0.9); }
    const t = s.fold(s.say('help' + (page + 1)), 32, 570); p.text(0, -142, t, 32);
    p.text(0, -276, `${page + 1} / 4`, 28, 'center', FAINT);
    p.button(-155, -364, 280, 96, page ? s.say('back') : s.say('ok'), 'dark', 'prev', () => { p.close(); if (page) { page--; open(); } else done(); });
    p.button(155, -364, 280, 96, page < 3 ? '' : s.say('ok'), 'red', page < 3 ? 'next' : 'ok', () => { p.close(); if (page < 3) { page++; open(); } else done(); }, page < 3 ? 'i-next' : undefined);
  };
  s.first = 'next';
  open();
}
