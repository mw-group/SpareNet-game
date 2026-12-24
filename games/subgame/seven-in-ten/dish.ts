// The dish of a hundred beans: blue for days with rain, yellow for dry ones. An omen takes away the beans that do not fit.
import type { Actor } from '../../../engine/api/core';
import { CREAM, INK, STRAW } from './art';
import { easeBoth, Sheet, type Stage } from './kit';
import { sift, type Eve } from './rules';
import { hear } from './sounds';
import { have } from './state';
import { into, L } from './village';
import type { Shown } from './play';
import { OMEN, say, W } from './words';

const PITCH = 48;
const place = (i: number, big: boolean): [number, number] => [(i % 10 - 4.5) * PITCH - (big ? 70 : 0), 420 - Math.floor(i / 10) * PITCH];

export function dishSheet(s: Stage, eve: Eve, shown: Shown, closed: () => void): void {
  const { ctx } = s, t = (key: string, ...v: (string | number)[]): string => say(W[key], s.lang, ...v), second = have(ctx).includes('bowl2');
  s.open((close) => {
    const z = L.over + 1, used = new Set<number>();
    let rain = shown.base * 10, dry = 100 - rain, beans: { a: Actor; wet: boolean }[] = [], busy = false, words = new Sheet(), picks = new Sheet(), before = new Sheet();
    s.plate('veil', 0, 0, 720, 1280, L.over);
    s.print(0, 580, t('dishHead'), 40, CREAM, z, 640);
    const home = s.sheet;
    const count = (): [number, number] => [Math.round(rain), Math.round(dry)];
    const tell = (text: string): void => { words.kill(); words = into(s, new Sheet(), () => { s.plate('say', 0, -150, 680, 128, z); s.text(0, -150, text, 30, INK, z + 1, { width: 640, max: 3 }); }); };
    const lay = (): void => {
      for (const b of beans) b.a.kill();
      const [a, b] = count();
      into(s, home, () => { beans = Array.from({ length: a + b }, (_v, i) => { const [x, y] = place(i, second); return { a: s.pic(i < a ? 'beanRain' : 'beanDry', x, y, z + 1), wet: i < a }; }); });
    };
    /** The second bowl keeps a small copy of what was there before the last step. */
    const keep = (a: number, b: number): void => {
      if (!second) return;
      before.kill();
      before = into(s, new Sheet(), () => { s.plate('base', 270, 330, 148, 236, z); s.text(270, 424, t('dishBefore'), 24, CREAM, z + 1, { width: 140, max: 1 }); for (let i = 0; i < a + b; i++) s.box(270 + (i % 10 - 4.5) * 12, 384 - Math.floor(i / 10) * 13, 9, 9, i < a ? '#5f9fd8' : '#f0b040', z + 1); });
    };
    const take = async (i: number): Promise<void> => {
      const o = eve.omens[i], v = shown.table[o];
      if (busy || used.has(i) || !v) { hear(ctx, 'nope', { volume: 0.4 }); return; }
      busy = true; used.add(i);
      const [a0, b0] = count();
      keep(a0, b0);
      [rain, dry] = sift(rain, dry, v, eve.seen[i]);
      const [a, b] = count(), out: typeof beans = [], stay: typeof beans = [];
      let k0 = 0, k1 = 0;
      for (const q of beans) { if (q.wet ? k0++ < a : k1++ < b) stay.push(q); else out.push(q); }
      hear(ctx, 'sift', { volume: 0.5 }); draw();
      const from = out.map((q) => [q.a.x, q.a.y]);
      await s.run(0.5, (k) => out.forEach((q, j) => { if (q.a.alive) { q.a.y = from[j][1] - 60 * k * k; q.a.alpha = 1 - k; } }));
      for (const q of out) q.a.kill();
      const now = stay.map((q) => [q.a.x, q.a.y]);
      await s.run(0.45, (k) => stay.forEach((q, j) => { if (!q.a.alive) return; const [x, y] = place(j, second); q.a.x = now[j][0] + (x - now[j][0]) * easeBoth(k); q.a.y = now[j][1] + (y - now[j][1]) * easeBoth(k); }));
      if (home.gone) return;
      beans = stay;
      hear(ctx, 'bean' + (i % 2), { volume: 0.7 });
      if (a + b < 16) {
        tell(t('dishMore'));
        await s.run(1.1, () => undefined);
        if (home.gone) return;
        const f = Math.min(4, 90 / Math.max(1, rain + dry)); rain *= f; dry *= f; lay(); hear(ctx, 'sift', { volume: 0.4, rate: 1.2 });
      }
      busy = false;
      const [x, y] = count();
      tell(t('dishLeft', x, y));
      draw();
    };
    const draw = (): void => {
      picks.kill();
      picks = into(s, new Sheet(), () => {
        const n = eve.omens.length;
        eve.omens.forEach((o, i) => {
          const x = n === 1 || (n === 3 && i === 2) ? 0 : (i % 2 - 0.5) * 350, y = -280 - Math.floor(i / 2) * 112, seen = eve.seen[i], gone = used.has(i), face = s.plate(gone ? 'base' : seen ? 'seen' : 'card', x, y, 340, 102, z), ink = seen && !gone ? INK : CREAM;
          s.box(x - 120, y, 84, 84, '#8f78b0', z + 0.5); s.pic((seen ? 'om' : 'un') + o, x - 120, y, z + 1, 0.8);
          s.print(x + 46, y + 18, say(OMEN[o], s.lang), 30, ink, z + 1, 220);
          s.text(x + 46, y - 26, t(seen ? 'seen' : 'unseen'), 24, gone ? CREAM : seen ? '#8c4068' : STRAW, z + 1, { width: 200, max: 1 });
          if (gone) s.pic('tick', x + 138, y - 26, z + 1, 0.8); else s.press([face], 340, 102, 'sift-' + i, () => { void take(i); }, { quiet: true, first: i === 0 });
        });
        s.button(-172, -548, 320, 90, t('dishAgain'), z, 'again', () => { if (busy) return; used.clear(); rain = shown.base * 10; dry = 100 - rain; before.kill(); lay(); tell(t('dishBase')); draw(); hear(ctx, 'sift', { volume: 0.4 }); }, { size: 30 });
        s.button(172, -548, 320, 90, t('dishShut'), z, 'shut', close, { look: 'primary', size: 32, back: true });
      });
    };
    s.plate('base', second ? -70 : 0, 204, 508, 508, z);
    lay(); tell(t('dishBase')); draw();
    // What was made in sheets of its own goes when the dish goes.
    const end = home.kill.bind(home);
    home.kill = () => { words.kill(); picks.kill(); before.kill(); end(); };
  }, closed);
}
