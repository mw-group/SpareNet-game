// The Lost-Property Tower: the plates that open over the board: talk, trade, the monster book, flying, bookmarks, the menu, help.

import type { Actor, Ctx } from '../../../engine/api/core';
import { cost } from './board';
import { Panel, type Stage } from './kit';
import { BROWN, GOLD, GREEN, HIGH, INK, RED, SIZES } from './look';
import { type Game, type Good, grown, LEVEL, lanternGives, lanternPrice, mothGives, mothPrice, nextHit, type State, TOWER } from './rules';
import { hear } from './sounds';
import { TRADERS } from './story';
import { NAMES } from './words';
import { type Beast, type Page, zoneOf } from './zones';

/** A bookmark; number 0 is written by itself after everything that counts. */
export interface Kept { s: State }
/**
 * A climb kept from the time when one could choose goes on at the one level there is. One that stands higher than the
 * zones that are open to this player (kept by somebody else on this device) is left alone.
 */
export const kept = (ctx: Ctx, n: number): Kept | null => { const k = ctx.save.get<Kept | null>('place' + n, null); return k && zoneOf(k.s.top) <= ctx.content.reached('zones') ? { ...k, s: { ...k.s, level: LEVEL } } : null; };

/** What a panel may ask of the climb behind it. */
export interface Desk {
  s: Stage; g: Game;
  buy(from: 'moth' | 'lantern', good: Good): boolean;
  flyTo(floor: number): void; load(n: number): void; keep(n: number): void; leave(): void;
}

/** The picture of whoever speaks and its size, where they differ from the name and the usual. */
const FACES: Record<string, [string, number]> = { letter: ['note', 1.7], bram: ['cook', 1.5], pim: ['hero', 1.5], linnet: ['linnet', 0.5], gloam: ['gloam', 0.5], stand: ['stand', 0.86], bear: ['bear', 0.86], index: ['index', 0.86], clock: ['clock', 0.8] };

/** Somebody speaks, page after page. The last page may offer a choice. */
export function talkPanel(d: { s: Stage }, pages: Page[], done: () => void, choice?: [string, () => void][]): void {
  const { s } = d, p = pages[0], high = 500;
  hear(s.ctx, 'page', { volume: 0.6 });
  const box = new Panel(s, high, '', 690), [name, k] = FACES[p.who] ?? [p.who, 1.5];
  const face = box.pic(name, -238, 60, k);
  void s.run(0.3, (v) => { face.scaleX = face.scaleY = 0.9 + 0.1 * v; });
  title(s, box, -132, high / 2 - 62, s.pick(NAMES[p.who]), 29);
  hang(s, box, -132, high / 2 - 96, s.pick(p.text), s.lang === 'en' ? 25 : 27, 428);
  if (p.mark) footprint(s, box, -238, -84, p.mark);
  const shut = (then: () => void): void => { box.close(); then(); };
  if (choice && pages.length === 1) choice.forEach(([label, fn], i) => box.button(-158 + i * 316, -high / 2 + 72, 296, 84, label, i ? 'blue' : 'red', i ? 'stay' : 'goback', () => shut(() => { fn(); done(); })));
  else box.button(196, -high / 2 + 72, 230, 80, s.say(pages.length > 1 ? 'next' : 'ok'), 'red', 'ok', () => shut(() => (pages.length > 1 ? talkPanel(d, pages.slice(1), done, choice) : done())));
}
/** A name at the left. The heavy Japanese letters run together at this size, so Japanese takes the reading font. */
function title(s: Stage, box: Panel, x: number, y: number, text: string, size: number): void {
  if (s.lang === 'ja') box.text(x, y, text, size + 1, { color: '#6b3a1a', align: 'left' }); else box.sign(x, y, text, size, BROWN, 'left');
}
/** Who really wrote a letter: three toes of a sparrow, or the print of a button. */
function footprint(s: Stage, box: Panel, x: number, y: number, mark: 'bird' | 'coat'): void {
  const l = box.layer + 3, put = (a: Actor): void => { a.alpha = 0.72; box.add(a); };
  if (mark === 'bird') {
    for (const [dx, dir] of [[-20, 1], [20, -1]] as const) { for (const turn of [-34, 0, 34]) { const r = (turn * Math.PI) / 180; put(s.box(x + dx + 9 * Math.sin(r), y + dir * 5 + 9 * Math.cos(r), 4, 20, BROWN, l, 2, -turn)); } put(s.box(x + dx, y + dir * 5 - 7, 4, 14, BROWN, l, 2)); }
  } else {
    put(s.dot(x, y, 25, RED, l)); put(s.dot(x, y, 19, '#f3dcb4', l)); put(s.dot(x, y, 16, RED, l));
    for (const [dx, dy] of [[-5, -5], [5, -5], [-5, 5], [5, 5]]) put(s.dot(x + dx, y + dy, 2.6, '#f3dcb4', l + 1));
  }
}
/** Text that hangs from its upper edge. */
function hang(s: Stage, box: Panel, x: number, top: number, text: string, size: number, width: number): Actor {
  const a = box.text(x, top, text, size, { width: width, align: 'left' });
  a.y = top - a.height / 2;
  return a;
}

const GOODS: [Good, string][] = [['atk', 'gem-red'], ['def', 'gem-blue'], ['hp', 'potion-s']];
export function traderPanel(d: Desk, who: 'moth' | 'lantern'): void {
  const { s, g } = d, box = new Panel(s, 860, s.pick(NAMES[who]), 670), h = g.s, zone = g.zone, moth = who === 'moth';
  box.pic(who, -224, 262, 1.75);
  hang(s, box, -124, 358, s.pick(TRADERS[who][(moth ? h.bought : h.lit) ? 1 : 0]), s.lang === 'en' ? 24 : 26, 416);
  const price = moth ? mothPrice(h.bought) : lanternPrice(zone), have = moth ? h.gold : h.light;
  box.pic(moth ? 'coin' : 'light', -98, 106, 0.9);
  box.text(-68, 106, s.say('price', have).replace('$', String(price)), 28, { align: 'left', color: have < price ? '#b3261a' : INK });
  GOODS.forEach(([good, pic], i) => {
    const y = 18 - i * 112;
    box.pic(pic, -250, y, 0.98);
    box.sign(-204, y, s.say(good) + ' +' + (moth ? mothGives(good, zone) : lanternGives(good, zone)), 30, BROWN, 'left');
    const b = box.button(196, y, 210, 80, s.say('buy'), have >= price ? 'gold' : 'blue', 'buy-' + good, () => { if (d.buy(who, good)) { box.close(); traderPanel(d, who); } });
    if (have < price) for (const a of b) a.alpha = 0.5;
  });
  box.button(0, -352, 280, 84, s.say('leave'), 'red', 'back', () => box.close());
}

/** The colours of the costs on the board are light; on paper the same meaning needs a dark one. */
const ON_PAPER: Record<string, string> = { [GREEN]: '#3f7a1c', [GOLD]: '#94600a', [HIGH]: '#b4510c', [RED]: '#b3261a' };
export function bookPanel(d: Desk): void {
  const { s, g } = d, all = new Map<string, Beast>();
  TOWER[g.s.floor].plan.forEach((_, c) => { const w = g.here(c); if (w.kind === 'beast') all.set(w.beast.id, w.beast); });
  const list = [...all.values()], high = Math.max(420, 230 + list.length * 142), box = new Panel(s, high, s.say('book'), 690);
  if (!list.length) box.text(0, 20, s.say('booknone'), 28);
  list.forEach((b, i) => {
    const y = high / 2 - 128 - i * 142, m = grown(b, g.s.level), [n, color] = cost(g, b), more = nextHit(g.s, b, g.s.level), [w, h] = SIZES[b.id];
    if (i % 2 === 0) { const a = s.box(0, y, 630, 136, '#b98a52', box.layer + 1, 18); a.alpha = 0.16; box.add(a); }
    box.pic(b.id, -258, y, Math.min(1.25, 104 / Math.max(w, h)));
    title(s, box, -196, y + 42, s.pick(NAMES[b.id]), 26);
    if (b.trait || b.lord) box.text(306, y + 42, s.say(b.trait ?? 'lord'), 22, { color: BROWN, align: 'right' });
    ([['heart', m.hp], ['ic-sword', m.atk], ['ic-shield', m.def], ['coin', b.gold], ['light', b.light]] as [string, number][]).forEach(([pic, v], k) => {
      const x = -184 + k * 104;
      box.pic(pic, x, y + 2, 0.7);
      box.sign(x + 20, y + 3, String(v), 25, INK, 'left');
    });
    box.sign(-196, y - 40, n === '×' ? s.say('cannot') : n === '0' ? s.say('nocost') : s.say('costs', n), 25, ON_PAPER[color] ?? INK, 'left');
    if (more > 0 && n !== '0') box.text(306, y - 40, s.say(n === '×' ? 'missing' : 'sooner', more), 21, { color: BROWN, align: 'right' });
  });
  box.button(0, -high / 2 + 62, 260, 80, s.say('close'), 'red', 'back', () => box.close());
}

export function flyPanel(d: Desk): void {
  const { s, g } = d, n = g.s.top + 1, high = 270 + Math.ceil(n / 5) * 108, box = new Panel(s, high, s.say('fly'), 660);
  for (let f = 0; f < n; f++) box.button(-232 + (f % 5) * 116, high / 2 - 116 - ((f / 5) | 0) * 108, 104, 90, String(f + 1), f === g.s.floor ? 'gold' : 'blue', 'fly-' + f, () => { box.close(); d.flyTo(f); });
  box.button(0, -high / 2 + 66, 260, 82, s.say('close'), 'red', 'back', () => box.close());
}

export const clock = (t: number): string => `${(t / 60) | 0}:${String((t | 0) % 60).padStart(2, '0')}`;
export function savesPanel(d: Desk): void {
  const { s } = d, box = new Panel(s, 940, s.say('saves'), 690);
  for (let n = 0; n < 5; n++) {
    const y = 318 - n * 140, k = kept(s.ctx, n), a = s.box(0, y, 630, 130, '#b98a52', box.layer + 1, 18);
    a.alpha = 0.16; box.add(a);
    const name = box.sign(-292, y + 30, n ? String(n) : s.say('auto'), 26, BROWN, 'left');
    box.text(-292, y - 24, k ? `${s.say('floor', k.s.floor + 1)}   ${clock(k.s.time)}` : s.say('empty'), 24, { align: 'left' });
    if (k) {
      box.text(-270 + name.width, y + 30, `${k.s.hp} · ${k.s.atk} · ${k.s.def}`, 23, { align: 'left' });
      box.button(238, y, 136, 80, s.say('load'), 'blue', 'load-' + n, () => { box.close(); d.load(n); });
    }
    if (n) box.button(72, y, 176, 80, s.say('saveit'), 'gold', 'keep-' + n, () => { box.close(); d.keep(n); });
  }
  box.button(0, -404, 260, 82, s.say('close'), 'red', 'back', () => box.close());
}

export function menuPanel(d: Desk): void {
  const { s } = d, box = new Panel(s, 560, s.say('paused'), 560), on = (): void => s.ctx.platform.mayLeave(false);
  s.ctx.platform.mayLeave(true);
  box.button(0, 130, 380, 90, s.say('resume'), 'red', 'resume', () => { box.close(); on(); });
  box.button(0, 18, 380, 90, s.say('help'), 'blue', 'help', () => { box.close(); helpPanel(s, on); });
  box.button(0, -94, 380, 90, s.say('toTitle'), 'blue', 'title', () => { box.close(); d.leave(); });
}

export function helpPanel(s: Stage, done: () => void): void {
  const box = new Panel(s, 1100, s.say('help'), 690);
  (['hero', 'mitten', 'ic-sword', 'key-green', 'coin', 'b-undo'] as const).forEach((pic, i) => {
    const y = 382 - i * 146;
    box.pic(pic, -262, y, pic === 'ic-sword' || pic === 'coin' ? 1.7 : pic === 'b-undo' ? 0.86 : 1.15);
    if (pic === 'mitten') box.sign(-262, y - 40, '14', 26, '#ffffff');
    box.text(-194, y, s.say('help' + [1, 2, 3, 4, 6, 5][i]), s.lang === 'en' ? 25 : 27, { align: 'left' });
  });
  box.button(0, -472, 280, 86, s.say('ok'), 'red', 'ok', () => { box.close(); done(); });
}
