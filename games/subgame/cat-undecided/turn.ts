// The Cat Has Not Decided, the other way round: the house asks as well as it can, and the player answers as late as possible.
import type { Actor, Ctx } from '../../../engine/api/core';
import { CREAM, INK, LAMP } from './art';
import { L, Stage } from './kit';
import { HOUSES, LIVES } from './houses';
import { Face, nameOf } from './pieces';
import { load, store } from './progress';
import { all, Mind, size } from './rules';
import { hear, meow, music } from './sounds';
import { only, View } from './view';

const BAND = -236;
export function turnScene(ctx: Ctx, data?: { n?: number }): void {
  const s = new Stage(ctx), n = data?.n ?? 0, h = HOUSES[n], cat = LIVES[n], mind = new Mind(h), most = mind.need(all(h), 0, 0);
  let m = all(h), used = 0, asked = 0, card = -1, open = false, things: Actor[] = [];
  music(ctx, 'evening');
  s.pic('bg-night', 0, 0, L.back);
  const view = new View(s, h, cat);
  s.menu = true;
  s.button(-300, 638, 92, 84, '', 'dark', L.hud, 'back', () => ctx.goto('street', { turn: true }), 'i-back');
  s.sheet(50, 638, 560, 82, L.hud, '#36263f'); s.text(50, 638, s.say('turn'), Math.min(36, 330 / s.wide(s.say('turn'))), CREAM, L.hud + 1);
  const count = s.sign(280, 638, '0', 46, LAMP, L.hud + 1);
  const wipe = (): void => { for (const a of things) if (a.alive) a.kill(); things = []; };
  const plate = (t: string): void => { let z = 33, f = s.fold(t, z, 470); while (z > 26 && f.split('\n').length > 2) { z--; f = s.fold(t, z, 470); } things.push(s.sheet(66, BAND, 540, 122, L.hud), s.text(80, BAND, f, z, INK, L.hud + 1)); };
  const face = s.pic('cat-' + cat, -276, BAND + 4, L.hud + 3, 0.92);

  /** The next question: the card whose worse side is done soonest. */
  const next = (): void => {
    let best = 999; card = -1;
    h.cards.forEach((_c, i) => { if (used >> i & 1) return; const z = mind.sides(m, used, asked, i); if (!z.yes || !z.no) return; const v = Math.max(z.a, z.b) * 100 + Math.max(size(z.yes), size(z.no)); if (v < best) { best = v; card = i; } });
    if (card < 0) { done(); return; }
    const c = h.cards[card], yes = m & c.yes, no = m & ~c.yes; wipe();
    plate(asked ? s.say('catAsks').replace('~', nameOf(s, c.kind)) : s.say('catHow'));
    things.push(...new Face(s, h, c, 0, -420).parts); view.marks(yes, no); open = true; s.first = 'yes';
    [['yes', 'green', yes, -1], ['no', 'red', no, 1]].forEach(([k, kind, side, d]) => { const x = (d as number) * 170, r = size(side as number); things.push(...s.button(x, -580, 310, 128, '', kind as string, L.hud, k as string, () => answer(k === 'yes')), s.sign(x, -560, s.say(k as string), 46, CREAM, L.hud + 1), s.text(x, -606, r === 1 ? s.say('oneRoom') : s.say('nRooms', r), 27, CREAM, L.hud + 1)); });
  };
  const answer = (yes: boolean): void => {
    if (!open) return; open = false;
    const c = h.cards[card], was = m; m = yes ? was & c.yes : was & ~c.yes; used |= 1 << card; asked++; count.setText(String(asked)); meow(ctx, cat, yes); view.marks(0, 0); wipe();
    face.setImage(s.art.need(`cat-${cat}-smug`));
    void (async () => { await view.show(m); const then = mind.after(m, asked); if (then !== m) { plate(s.say('slipped')); await view.slip(m, then, h.doors); m = then; await s.wait(0.5); } face.setImage(s.art.need('cat-' + cat)); if (size(m) === 1) done(); else next(); })();
  };
  const done = (): void => {
    const p = load(ctx), top = asked >= most; p.cat[n] = Math.max(p.cat[n] ?? 0, asked); store(ctx, p); wipe();
    if (size(m) === 1) view.sit(only(m), true); hear(ctx, top ? 'find' : 'purr'); face.setImage(s.art.need(`cat-${cat}-${top ? 'smug' : 'caught'}`));
    plate(s.say('catEnd', asked)); const note = top ? s.say('catBest') : s.say('catMore', most); s.first = 'again';
    things.push(s.sheet(0, -384, 676, 88, L.hud, '#36263f'), s.text(0, -384, note, Math.min(32, 620 / s.wide(note)), top ? LAMP : CREAM, L.hud + 1), ...s.button(0, -510, 440, 112, s.say('again'), 'red', L.hud, 'again', () => ctx.goto('turn', { n: n })), ...s.button(0, -632, 440, 92, s.say('street'), 'dark', L.hud, 'street', () => ctx.goto('street', { turn: true })));
    ctx.platform.event('cat_end', { level: n + 1, held: asked, best: top });
  };
  s.each(() => { if (open && ctx.input.pressed('left')) answer(true); else if (open && ctx.input.pressed('right')) answer(false); });
  next();
}
