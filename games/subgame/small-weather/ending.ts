// Small Weather, the thirty-first morning: it becomes a weather and goes out.
import { Cloud } from './cloud';
import * as FX from './effects';
import { FORMS } from './forms';
import { CREAM, easeOut, Heap, INK, L, SOFT, type Stage } from './kit';
import { FORM_IDS, formOf, type Life } from './rules';
import { hear, MUSIC } from './sounds';
import { loadBook, saveBook, saveLife } from './state';
import { hint } from './trips';
import { NAMES } from './words';

export async function ending(s: Stage, l: Life): Promise<void> {
  const { ctx } = s, form = formOf(l), name = s.line(NAMES[l.name]), h = new Heap(), veil = s.box(0, 0, 1700, 1700, CREAM, L.top);
  await ctx.load(['bg-room', 'w-' + form, 'z-' + form, 'c-' + l.kid]);
  if (MUSIC.last) ctx.audio.music('last', { volume: 0.6, fade: 1.5 });
  h.add(s.pic('bg-room', 0, 0, L.back));
  const c = new Cloud(s, 'c-' + l.kid, L.cloud);
  c.life = l; c.jump(0, 140); c.open = false; c.size = 1.35;
  // Written down at once: whoever leaves now has met it all the same.
  const b = loadBook(ctx), first = !b.forms[form];
  b.forms[form] = (b.forms[form] ?? 0) + 1;
  b.last = { form: form, name: l.name };
  saveBook(ctx, b); saveLife(ctx, null);
  ctx.platform.event('level_end', { form: form });
  await s.run(0.9, (k) => { veil.alpha = 1 - k; });
  hint(s, s.say('goodbye').split('*').join(name), -420, L.hud, 3.6);
  await s.wait(1.6); c.feel('unsure', 1.6); c.tx = -70; await s.wait(1.4); c.tx = 0; c.feel('glad', 1.4); await s.wait(1.2);
  hear(ctx, 'form', { volume: 0.8 });
  for (let i = 0; i < 3; i++) { s.fx.burst(FX.PUFF, c.x, c.y); await s.wait(0.18); }
  c.wear('w-' + form); c.push(5); c.mood = 'joy'; s.fx.burst(FX.GLAD, c.x, c.y);
  const say = h.add(s.text(0, -300, s.say('became').split('*').join(name), 32, CREAM, L.hud)), sign = h.add(s.sign(0, -366, s.line(FORMS[form].name), 60, CREAM, L.hud));
  void s.run(0.6, (k) => { say.alpha = sign.alpha = k; });
  await s.wait(3.4);
  c.haste = 1.1; c.mood = 'glad'; c.tx = 60; c.ty = 330; c.size = 0.2; hear(ctx, 'wind', { volume: 0.6 });
  await s.wait(2.3);
  await s.run(0.8, (k) => { veil.alpha = k; });
  c.kill(); h.clear();

  const far = s.pic('z-' + form, 0, 0, L.back, 1.06), text = s.wrapped(s.line(FORMS[form].end), 29, 580), n = text.split('\n').length;
  void s.run(9, (k) => { far.y = -22 + 44 * k; });
  await s.run(1.2, (k) => { veil.alpha = 1 - k; });
  await s.wait(1.4);
  const tall = n * 40 + 250, y = -616 + tall / 2, top = -616 + tall, met = FORM_IDS.filter((f) => b.forms[f]).length;
  const all = [s.panel('ui-paper', 0, y, 690, tall, L.talk), s.sign(0, top - 54, s.line(FORMS[form].name), 40, INK, L.talk + 1), s.text(0, top - 96 - (n * 40) / 2, text, 29, INK, L.talk + 1),
    s.text(0, -480, s.say(first ? 'newPage' : 'oldPage', met), 22, SOFT, L.talk + 1)];
  for (const a of all) { const to = a.y; a.alpha = 0; void s.run(0.7, (k) => { a.alpha = k; a.y = to - 30 * (1 - easeOut(k)); }); }
  await s.wait(1.2);
  s.button({ x: -160, y: -556, w: 290, h: 86, label: s.say('toBook'), layer: L.talk + 2, tag: 'book', go: () => ctx.goto('book', { from: 'title', open: form }) });
  s.button({ x: 160, y: -556, w: 290, h: 86, label: s.say('again'), main: true, layer: L.talk + 2, tag: 'again', go: () => ctx.goto('home', { fresh: true }) });
  s.lead('again');
}
