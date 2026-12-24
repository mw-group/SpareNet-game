// One Thing Apart, the pages that explain.
import { L, NAVY_SOFT, Panel, type Stage } from './kit';
import { Figure } from './men';
import { man } from './rules';

export function showHelp(s: Stage, done: () => void): void {
  let page = 0;
  const open = (): void => {
    const p = new Panel(s, 980, 640, s.say('help')), y = 30, on = L.panel + 1;
    const stand = (code: string, x: number, k = 1.05): void => { const f = new Figure(s, man(code), x, y, k); f.layer = on; f.tick(0); p.add(...f.parts); };
    const sign = (n: string, x: number, v = y - 8, k = 1): void => { p.add(s.pic(n, x, v, on + 1, k)); };
    if (page === 0) { ['0012', '0112', '0122', '2122'].forEach((c, i) => stand(c, (i - 1.5) * 150)); ['link-1', 'link-2', 'link-0'].forEach((n, i) => sign(n, (i - 1) * 150)); }
    if (page === 1) { sign('halo-pick', 0, y - 2, 1.05); for (const d of [-1, 1]) { const a = s.pic('string', d * 105, y + 62, on, 1); a.scaleX = 12; p.add(a); a.setImage(s.art.need('string-dark')); sign('halo', d * 210, y - 2, 1.05); } stand('0122', 0); stand('1122', -210); stand('0112', 210); }
    if (page === 2) { ['2002', '2102', '2112', '1112'].forEach((c, i) => stand(c, (i - 1.5) * 150 + (i > 1 ? 50 : -50))); sign('link-1', -200); sign('link-0', 200); sign('gap', 0, y - 8, 1.1); }
    if (page === 3) { ['1200', '1220', '1221', '0221', '0021'].forEach((c, i) => stand(c, (i - 2) * 138, 0.98)); sign('note', -210, y + 215); sign('note-2', 60, y + 222); sign('note', 260, y + 212); }
    p.text(0, -100, s.fold(s.say('help' + (page + 1)), 36, 860), 36);
    p.text(0, -178, `${page + 1} / 4`, 28, 'center', NAVY_SOFT);
    p.button(-170, -252, 300, 88, page ? s.say('back') : s.say('ok'), 'dark', 'prev', () => { p.close(); if (page) { page--; open(); } else done(); });
    p.button(170, -252, 300, 88, page < 3 ? '' : s.say('ok'), 'red', page < 3 ? 'next' : 'ok', () => { p.close(); if (page < 3) { page++; open(); } else done(); }, page < 3 ? 'i-next' : undefined);
  };
  s.first = 'next';
  open();
}
