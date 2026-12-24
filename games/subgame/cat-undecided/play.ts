// The Cat Has Not Decided, one house: cards, what both sides of a question would leave, the answer, the look back.
import type { Actor, Ctx } from '../../../engine/api/core';
import { CORAL, CREAM, GREEN, INK, LAMP } from './art';
import { clamp, L, Panel, Stage } from './kit';
import { bribe, HOUSES, LIVES, SNEEZE } from './houses';
import { Face, place, showHelp } from './pieces';
import { canGive, count, found, load, lost, next, open, store } from './progress';
import { all, Mind, parts, rooms, size, type House } from './rules';
import { hear, meow, music } from './sounds';
import { only, View } from './view';
import { TALK } from './words';

export interface Job { n?: number; friend?: House }
interface Step { card: number; yes: boolean; before: number; left: number; then: number; used: number }
const BAND = -236;

export function playScene(ctx: Ctx, job?: Job): void {
  const s = new Stage(ctx), n = job?.friend ? -1 : job?.n ?? 0, h = job?.friend ?? HOUSES[n], cat = n < 0 ? 0 : LIVES[n], mind = new Mind(h), p = load(ctx);
  let m = all(h), used = 0, asked = 0, total = h.ask, helped = false, chosen = -1, busy = false, over = false, bless = -1, blessed: Actor | null = null;
  const steps: Step[] = [];
  music(ctx);
  s.pic('bg-play', 0, 0, L.back);
  const view = new View(s, h, cat);

  // ── Above: how many questions are left, as tails ──
  s.button(-300, 638, 92, 84, '', 'dark', L.hud, 'pause', () => pause(), 'i-pause');
  s.sheet(0, 638, 456, 82, L.hud, '#36263f'); const name = n < 0 ? s.say('friend') : String(n + 1);
  s.sign(n < 0 ? -112 : -186, 638, name, n < 0 ? Math.min(32, 190 / s.wide(name)) : 44, LAMP, L.hud + 1);
  s.sheet(297, 638, 112, 82, L.hud, '#36263f'); s.pic('dried', 276, 638, L.hud + 1, 0.72); const purse = s.sign(326, 638, String(p.fish), 34, CREAM, L.hud + 1);
  let tails: Actor[] = [];
  const counter = (): void => { for (const a of tails) a.kill(); const from = n < 0 ? 20 : -130, step = Math.min(42, (218 - from) / Math.max(1, total)); tails = Array.from({ length: total }, (_v, i) => s.pic(i < total - asked ? 'ask-1' : 'ask-0', from + 14 + i * step, 638, L.hud + 1, 1)); };
  counter();

  // ── The band between house and cards: the cat, and what it would say ──
  const face = s.pic('cat-' + cat, -276, BAND + 4, L.hud + 3, 0.92);
  let band: Actor[] = [], mood = 0, shake = 0;
  s.each((dt) => { mood -= dt; shake = Math.max(0, shake - dt * 2.4); face.setImage(s.art.need(`cat-${cat}${over ? (m && size(m) === 1 ? '-caught' : '-smug') : mood > 0 ? '-smug' : ''}`)); face.scaleY = 0.92 * (1 + 0.012 * Math.sin(ctx.time.now * 2) + 0.07 * Math.sin(shake * Math.PI)); });
  const clearBand = (): void => { for (const a of band) if (a.alive) a.kill(); band = []; };
  const say = (t: string, color = INK, fish = false): void => { clearBand(); const w = fish ? 370 : 540, x = fish ? -18 : 66; let z = 33, f = s.fold(t, z, w - 70); while (z > 26 && f.split('\n').length > 2) { z--; f = s.fold(t, z, w - 70); } band = [s.sheet(x, BAND, w, 122, L.hud), s.text(x + 14, BAND, f, z, color, L.hud + 1)]; if (fish) band.push(...s.button(266, BAND, 176, 122, '', 'green', L.hud + 1, 'fish', () => give()), s.pic('dried', 240, BAND + 26, L.hud + 2, 0.86), s.sign(302, BAND + 26, String(bribe(p.given)), 34, CREAM, L.hud + 2), s.text(266, BAND - 24, s.say('more'), Math.min(27, 150 / s.wide(s.say('more'))), CREAM, L.hud + 2)); };
  const idle = (): void => {
    const start = asked === 0, t = bless >= 0 && start ? s.say('sneeze') : start && !steps.length && n === 0 ? s.say('first') : start && n === 2 ? s.say('tight') : start && h.slips.length ? s.say(h.slips.length > 1 ? 'flaps2' : 'flaps') : start ? s.say('pickCard') : total - asked === 1 ? s.say('left1') : s.say('left', total - asked);
    say(t, INK, start && n >= 0 && !helped && total === h.ask && canGive(p));
  };
  const give = (): void => { if (helped || asked || !canGive(p)) return; p.fish -= bribe(p.given); p.given++; store(ctx, p); purse.setText(String(p.fish)); helped = true; total++; hear(ctx, 'fish'); counter(); shake = 1; mood = 1.5; idle(); ctx.platform.event('fish_given', { level: n + 1, given: p.given }); };

  // ── Cards ──
  const cards = h.cards.map((c, i) => new Face(s, h, c, ...place(i, h.cards.length)));
  const paint = (): void => { cards.forEach((c, i) => c.set(i === chosen ? 'on' : used >> i & 1 ? 'off' : '')); };
  /** What both answers would leave. */
  const weigh = (i: number): void => {
    const c = h.cards[i], u = used | 1 << i, left = total - asked - 1; clearBand();
    [m & c.yes, m & ~c.yes].forEach((side, k) => {
      const x = k ? 122 : -88, count = size(side), room = !count ? s.say('noRooms') : count === 1 ? s.say('oneRoom') : s.say('nRooms', count), q = parts(h, side, u), can = !count ? '' : count === 1 ? s.say('found1') : q === 1 ? s.say('onePart') : s.say('nParts', q), late = count > 2 ** left, fit = (t: string, z: number): number => Math.min(z, 178 / s.wide(t));
      band.push(s.sheet(x, BAND, 200, 132, L.hud, k ? '#ffd9cd' : '#cdeedd'), s.sign(x, BAND + 38, s.say(k ? 'no' : 'yes'), 38, k ? CORAL : GREEN, L.hud + 1), s.text(x, BAND - 4, room, fit(room, 30), late ? CORAL : INK, L.hud + 1), s.text(x, BAND - 38, can, fit(can, 26), INK, L.hud + 1));
    });
    band.push(...s.button(290, BAND, 124, 132, s.say('ask'), 'red', L.hud, 'ask', () => { if (chosen >= 0) void ask(chosen); }));
    view.marks(m & c.yes, m & ~c.yes);
  };
  const choose = (i: number): void => { if (busy || over || (i >= 0 && used >> i & 1)) return; if (i === chosen) return; chosen = i; hear(ctx, 'card'); paint(); if (i < 0) { view.marks(0, 0); idle(); } else weigh(i); };
  const unbless = (): void => { if (blessed) { blessed.kill(); blessed = null; } };

  const ask = async (i: number): Promise<void> => {
    if (busy || over) return;
    busy = true; unbless();
    const yes = mind.answer(m, used, asked, i), sides = mind.sides(m, used, asked, i), before = m, was = used;
    m = yes ? sides.yes : sides.no; used |= 1 << i; asked++; chosen = -1; paint(); counter(); view.marks(0, 0);
    meow(ctx, cat, yes); shake = 1; mood = 0.9;
    clearBand(); band = [s.sheet(66, BAND, 540, 122, L.hud, yes ? '#cdeedd' : '#ffd9cd'), s.sign(66, BAND + 2, s.say(yes ? 'yes' : 'no'), 70, yes ? GREEN : CORAL, L.hud + 1)];
    await s.wait(0.35); await view.show(m);
    const then = mind.after(m, asked), step: Step = { card: i, yes: yes, before: before, left: m, then: then, used: was }; steps.push(step);
    if (then !== m) { say(s.say('slipped')); await view.slip(m, then, h.doors); m = then; await s.wait(0.5); }
    busy = false;
    if (size(m) === 1) win(); else if (asked >= total || h.cards.every((_c, k) => used >> k & 1)) lose(); else idle();
  };

  // ── Finger, mouse, keys ──
  let was = [0, 0], shown = 0;
  s.each((dt) => {
    if (shown > 0 && (shown -= dt) <= 0) { view.marks(0, 0); if (chosen >= 0) weigh(chosen); paint(); }
    const q = ctx.input.pointer, moved = q.x !== was[0] || q.y !== was[1]; was = [q.x, q.y];
    if (s.covered || busy || over) return;
    const on = cards.findIndex((c, i) => !(used >> i & 1) && c.hit(q.x, q.y));
    if (ctx.input.device === 'keys' && moved && on >= 0 && on !== chosen) choose(on);
    if (q.pressed) {
      if (on >= 0) { if (on === chosen) void ask(on); else choose(on); return; }
      const r = view.at(q.x, q.y);
      // A room shows which cards it says yes to.
      if (r >= 0) { choose(-1); cards.forEach((c, i) => { if (!(used >> i & 1)) c.set(h.cards[i].yes >> r & 1 ? 'on' : ''); }); view.marks(1 << r, 0); shown = 1.6; hear(ctx, 'card'); return; }
      if (q.y < -330) choose(-1);
    }
    if (s.dx || s.dy) {
      const free = cards.map((_c, i) => i).filter((i) => !(used >> i & 1)); if (!free.length) return;
      if (chosen < 0) { choose(free[0]); return; }
      const from = cards[chosen]; let best = -1, least = Infinity;
      for (const i of free) { const u = cards[i].x - from.x, v = cards[i].y - from.y, to = u * s.dx + v * (s.dx ? 0 : s.dy), side = s.dx ? Math.abs(v) : Math.abs(u); if (to > 10 && to + 2 * side < least) { least = to + 2 * side; best = i; } }
      if (best >= 0) choose(best);
    }
    if (ctx.input.pressed('ok')) { if (chosen >= 0) void ask(chosen); else choose(cards.findIndex((_c, i) => !(used >> i & 1))); }
    if (ctx.input.pressed('back')) choose(-1);
    if (ctx.input.pressed('fish')) give();
  });

  // ── Found ──
  const buttons = (list: [string, string, string, () => void][]): Actor[] => { s.menu = true; s.first = list[0][0]; return list.flatMap(([tag, kind, label, fn], i) => i ? s.button((i - (list.length) / 2) * 330, -628, 310, 92, label, kind, L.hud, tag, fn) : s.button(0, -510, 440, 112, label, kind, L.hud, tag, fn)); };
  const win = (): void => {
    over = true; const at = only(m), got = n < 0 ? 0 : found(p, n, helped); if (n >= 0) store(ctx, p);
    view.sit(at, true); hear(ctx, 'find'); hear(ctx, 'purr', { volume: 0.5 }); shake = 1;
    s.fx.burst({ look: 'star', count: 22, life: [0.4, 0.9], speed: [120, 380], size: [26, 6], color: ['#fff3da', '#ffc24d'], alpha: [1, 0] }, view.cells[at].x, view.cells[at].y);
    for (const c of cards) c.kill();
    const lines = TALK[cat], line = s.pick(lines[(n + 3) % lines.length]);
    say(line);
    const note = n < 0 ? s.say('found') : s.say(p.done[n] > 1 ? (helped ? 'found' : 'awake') : 'asleep');
    s.sheet(0, -374, 676, 88, L.hud, '#36263f'); s.text(got ? -56 : 0, -374, note, Math.min(31, (got ? 500 : 620) / s.wide(note)), CREAM, L.hud + 1);
    if (got) { s.pic('dried', 254, -374, L.hud + 1, 0.9); s.sign(312, -374, '+' + got, 38, LAMP, L.hud + 1); purse.setText(String(p.fish)); }
    ctx.platform.event('level_end', { level: n + 1, helped: helped, lost: p.lost[n] ?? 0 });
    void s.wait(0.5).then(() => { const to = next(p, n), end = n >= 0 && count(p) === HOUSES.length && !p.ended; buttons([['next', 'red', n < 0 ? s.say('ok') : end || to >= 0 ? s.say('next') : s.say('street'), () => { if (n < 0) ctx.goto('own'); else if (end) ctx.goto('end'); else if (to >= 0) ctx.goto('play', { n: to }); else ctx.goto('street'); }], ['again', 'dark', s.say('again'), () => ctx.goto('play', job)], ['street', 'lamp', n < 0 ? s.say('back') : s.say('street'), () => ctx.goto(n < 0 ? 'title' : 'street')]]); });
  };

  // ── Not found ──
  let foot: Actor[] = [];
  const lose = (): void => {
    over = true; const left = rooms(m), at = left[ctx.random.int(0, left.length - 1)], took = n < 0 ? 0 : lost(p, n); if (n >= 0) store(ctx, p);
    ctx.platform.event('level_fail', { level: n + 1, rooms: left.length });
    void (async () => { await s.wait(0.4); const a = view.sit(at, false); hear(ctx, 'sigh'); say(took ? s.say('gone') + (s.lang === 'en' ? ', ' : s.lang === 'ja' ? '。' : '，') + s.say('took') : s.say('gone')); purse.setText(String(p.fish)); void a; await s.wait(1.1); for (const c of cards) for (const q of c.parts) q.visible = false; after(); })();
  };
  const after = (): void => { for (const a of foot) if (a.alive) a.kill(); foot = buttons([['again', 'red', s.say('again'), () => restart(0)], ['look', 'lamp', s.say('look'), () => review(steps.length - 1)], ['street', 'dark', n < 0 ? s.say('back') : s.say('street'), () => ctx.goto(n < 0 ? 'title' : 'street')]]); };
  /** Takes the house back to just before question `i`. */
  const restart = (i: number): void => {
    for (const a of foot) if (a.alive) a.kill(); foot = []; over = false; s.menu = false;
    if (i < steps.length) { m = steps[i].before; used = steps[i].used; asked = i; } steps.length = Math.min(steps.length, i);
    for (const c of cards) for (const q of c.parts) q.visible = true; chosen = -1; view.reset(m); paint(); cards.forEach((c, k) => c.set(used >> k & 1 ? 'off' : 'on')); paint(); counter(); if (!i) sneeze(); idle();
  };
  /** One question looked at again: what each answer would still have cost. */
  const review = (i: number): void => {
    for (const a of foot) if (a.alive) a.kill(); hear(ctx, 'page');
    const st = steps[i], c = h.cards[st.card], z = mind.sides(st.before, st.used, i, st.card), left = total - i - 1, worst = Math.max(z.a, z.b), was = mind.need(st.before, st.used, i) <= left + 1;
    view.reset(st.before); view.marks(z.yes, z.no); clearBand();
    [z.a, z.b].forEach((v, k) => { const x = k ? 196 : -66, t = v < 0 ? s.say('empty') : v === 0 ? s.say('stillNone') : v > 90 ? s.say('never') : s.say('still', v), it = (k === 0) === st.yes; band.push(s.sheet(x, BAND, 246, 122, L.hud, k ? '#ffd9cd' : '#cdeedd'), s.sign(x, BAND + 26, s.say(k ? 'no' : 'yes'), 40, k ? CORAL : GREEN, L.hud + 1), s.text(x, BAND - 28, t, Math.min(31, 220 / s.wide(t)), v > left ? CORAL : INK, L.hud + 1)); if (it) band.push(s.pic('paw', x + 92, BAND + 34, L.hud + 2, 1.2)); });
    const head = s.say('asked', i + 1).replace('~', s.say(st.yes ? 'yes' : 'no')), tell = worst > left ? (was ? s.say('late', left) : s.say('already')) : s.say('fine', left), card = new Face(s, h, c, -270, -420);
    foot = [...card.parts, s.sheet(76, -420, 510, 156, L.hud, '#36263f'), s.text(80, -384, head, Math.min(32, 460 / s.wide(head)), CREAM, L.hud + 1), s.text(80, -444, s.fold(tell, 29, 460), 29, worst > left && was ? '#ff9a80' : LAMP, L.hud + 1),
      ...s.button(-285, -560, 130, 96, '', i ? 'plain' : 'off', L.hud, 'prev', () => { if (i) review(i - 1); }, 'i-back'), ...s.button(285, -560, 130, 96, '', i < steps.length - 1 ? 'plain' : 'off', L.hud, 'nextStep', () => { if (i < steps.length - 1) review(i + 1); }, 'i-next'),
      ...s.button(0, -560, 420, 100, s.say('from'), 'red', L.hud, 'from', () => restart(i)), ...s.button(0, -654, 300, 74, s.say('back'), 'dark', L.hud, 'done', () => { clearBand(); view.reset(st.before); view.marks(0, 0); say(s.say('gone')); after(); })];
    s.menu = true; s.first = 'from';
  };
  const sneeze = (): void => {
    if (n < 0 || (!SNEEZE.includes(n) && (p.lost[n] ?? 0) < 4)) return;
    const good = mind.good(all(h), 0, 0, total); if (!good.length) return;
    bless = good[0]; unbless(); const c = cards[bless]; blessed = s.sheet(c.x + 42, c.y + 62, 62, 52, L.hud + 3, CORAL); const b = blessed, mark = s.pic('bless', c.x + 42, c.y + 64, L.hud + 4, 0.62); s.each(() => { if (!mark.alive) return; if (!b.alive) mark.kill(); else mark.scaleX = mark.scaleY = 0.62 + 0.06 * Math.sin(ctx.time.now * 4); });
  };
  const pause = (): void => {
    ctx.platform.mayLeave(true);
    const q = new Panel(s, 580, 690, s.say('pause')), shut = (): void => { q.close(); ctx.platform.mayLeave(false); };
    s.first = 'resume';
    ([['resume', 'red', shut], ['restart', 'lamp', () => { shut(); if (!busy) { if (over && size(m) === 1) ctx.goto('play', job); else restart(0); } }], ['help', 'green', () => { q.close(); showHelp(s, () => ctx.platform.mayLeave(false)); }], ['street', 'dark', () => { shut(); ctx.goto(n < 0 ? 'title' : 'street'); }]] as [string, string, () => void][]).forEach(([k, c, fn], i) => q.button(0, 160 - i * 122, 470, 100, s.say(n < 0 && k === 'street' ? 'back' : k), c, k, fn));
  };
  sneeze(); idle();
  if (n === 0 && !count(p)) { const c = cards[0], hand = s.pic('hand', c.x + 20, c.y - 40, L.hud + 5, 1.1); s.each(() => { if (!hand.alive) return; if (chosen >= 0 || asked) { hand.kill(); return; } hand.y = c.y - 46 - 14 * clamp(Math.sin(ctx.time.now * 3.4), 0, 1); hand.visible = !s.covered; }); }
  ctx.platform.event('level_start', { level: n + 1 });
}
export const begin = (ctx: Ctx, n: number): void => { if (open(load(ctx), n)) ctx.goto('play', { n: n }); };
