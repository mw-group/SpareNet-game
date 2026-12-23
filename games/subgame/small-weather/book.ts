// Small Weather, the book of weathers: twelve pages, a hint for what is missing, and the shelf of keepsakes.
import { FORMS } from './forms';
import { CREAM, Heap, INK, L, SOFT, type Stage } from './kit';
import { FORM_IDS, type FormId } from './rules';
import { hear } from './sounds';
import { loadBook } from './state';
import { KEEPS } from './words';

export async function book(s: Stage, from: string, open?: FormId): Promise<void> {
  const { ctx } = s, b = loadBook(ctx), veil = s.box(0, 0, 1700, 1700, CREAM, L.top);
  await ctx.load(['i-book', ...FORM_IDS.map((f) => 'w-' + f), ...b.keeps.map((k) => 's-' + k)]);
  s.pic('bg-title', 0, 0, L.back, 1.02);
  s.panel('ui-paper', 0, 10, 706, 1220, L.thing);
  s.sign(0, 550, s.say('book'), 46, INK, L.thing + 1);
  const met = FORM_IDS.filter((f) => b.forms[f]).length;
  s.text(0, 500, met === 12 ? s.say('allBook') : s.say('bookHint'), Math.min(23, 600 / s.long(met === 12 ? s.say('allBook') : s.say('bookHint'), 1)), SOFT, L.thing + 1);
  FORM_IDS.forEach((f, i) => {
    const x = -214 + (i % 3) * 214, y = 390 - Math.floor(i / 3) * 204, known = !!b.forms[f];
    const q = s.button({ x: x, y: y, w: 202, h: 192, label: '', layer: L.thing + 1, tag: 'page-' + f, go: () => page(f) });
    const pic = s.pic('w-' + f, x, y + 18, L.thing + 2, 0.4), label = known ? s.line(FORMS[f].name) : '？';
    pic.alpha = known ? 1 : 0.24;
    q.all.push(pic, s.text(x, y - 66, label, Math.min(22, 176 / s.long(label, 1)), known ? INK : SOFT, L.thing + 2));
  });
  s.text(0, -408, s.say('shelf'), 24, SOFT, L.thing + 1);
  ['kite', 'peg', 'button', 'compass', 'glass'].forEach((k, i) => {
    const x = -248 + i * 124;
    s.box(x, -466, 104, 92, '#e9e4d6', L.thing + 1, 16);
    if (b.keeps.indexOf(k) < 0) { s.text(x, -466, '？', 26, SOFT, L.thing + 2); return; }
    s.pic('s-' + k, x, -466, L.thing + 2, 0.62);
    const name = s.line(KEEPS[k]);
    s.spot({ x: x, y: -466, w: 110, h: 100, layer: L.thing + 2, tag: 'keep-' + k, alive: () => true, go: () => { hear(ctx, 'tap', { volume: 0.5 }); s.float(0, -390, name, 30, CREAM, 1.2); } });
  });
  const leave = (): void => ctx.goto(from);
  s.button({ x: 0, y: -556, w: 280, h: 80, label: s.say('back'), main: true, layer: L.thing + 1, tag: 'back', go: leave });
  let shutPage: (() => void) | null = null;
  s.onBack = () => { if (shutPage) shutPage(); else leave(); };

  function page(f: FormId): void {
    const n = b.forms[f] ?? 0, h = new Heap();
    s.deep++;
    const shut = (): void => { shutPage = null; h.clear(); s.deep--; };
    shutPage = shut;
    hear(ctx, 'page', { volume: 0.6 });
    h.add(s.box(0, 0, 1700, 1700, '#27375f90', L.menu));
    const text = s.wrapped(s.line(n ? FORMS[f].page : FORMS[f].hint), 28, 560), lines = text.split('\n').length, tall = 640 + lines * 38, top = tall / 2;
    h.add(s.panel('ui-paper', 0, 0, 670, tall, L.menu + 1));
    h.add(s.sign(0, top - 60, n ? s.line(FORMS[f].name) : '？？？', 44, INK, L.menu + 3));
    const pic = h.add(s.pic('w-' + f, 0, top - 280, L.menu + 3, 0.95));
    if (!n) pic.alpha = 0.24;
    h.add(s.text(0, top - 490 - (lines * 38) / 2, text, 28, INK, L.menu + 3));
    if (n) h.add(s.text(0, top - 466, n === 1 ? s.say('once') : s.say('raised', n), 22, SOFT, L.menu + 3));
    h.add(s.button({ x: 0, y: -top + 78, w: 260, h: 80, label: s.say('back'), layer: L.menu + 3, tag: 'shut', go: shut }));
    s.lead('shut');
  }
  s.lead('back');
  await s.run(0.4, (k) => { veil.alpha = 1 - k; });
  veil.kill();
  if (open) page(open);
}
