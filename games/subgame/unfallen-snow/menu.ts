// The Unfallen Snow: panels that lie over the game: the company and what it wears, the bag, what was said, settings, a shop.

import { Heap, HUE, INK, L, lengthOf, MOSS, SOFT, THREAD, wrap, type Stage } from './kit';
import { MEMORIES } from './chapters';
import { GOODS, type Good } from './goods';
import { ACTS, amountOf, statsOf } from './rules';
import { hear } from './sounds';
import { FORCE, has, level, put, save, taste, things, type Game } from './state';
import type { Talk } from './talk';
import { ARTS, NAMES } from './words';

type Page = 'party' | 'bag' | 'log' | 'options';

/** Dims the game and shows a sheet; resolves when it is closed. `draw` fills it and is called again after every change. */
async function sheet(s: Stage, title: string, draw: (heap: Heap, again: () => void, close: () => void) => void): Promise<void> {
  const base = new Heap(), heap = new Heap(), back = s.onBack, steer = s.steer, ground = s.onGround, use = s.onUse;
  s.deep++;
  s.steer = true;
  s.onGround = null;
  s.onUse = null;
  base.add(s.box(0, 0, 1700, 1000, '#141d26b8', L.menu));
  base.add(s.panel('ui-paper', 0, -6, 1160, 660, L.menu + 1));
  if (title) base.add(s.sign(0, 278, title, 36, INK, L.menu + 3));
  await new Promise<void>((done) => {
    const close = (): void => done();
    const again = (): void => { const tag = s.at?.tag; heap.clear(); draw(heap, again, close); if (tag) s.lead(tag); };
    base.add(s.button({ x: 500, y: 278, w: 120, h: 54, label: s.say('close'), size: 24, layer: L.menu + 5, tag: 'close', go: close }));
    s.onBack = close;
    draw(heap, again, close);
  });
  heap.clear();
  base.clear();
  s.deep--;
  s.onBack = back;
  s.steer = steer;
  s.onGround = ground;
  s.onUse = use;
}

/** The menu button of a fight or a trial, which can stop at any moment; gives back what the button does. */
export function halt(s: Stage, heap: Heap, leave: () => void, layer = L.panel): () => void {
  const ask = (): void => { void s.ctx.ui.dialog({ title: s.say('menu'), buttons: [s.say('goOn'), s.say('toTitle')], back: 0 }).then((n) => { if (n === 1) leave(); }); };
  heap.add(s.button({ x: 556, y: 314, w: 138, h: 60, label: s.say('menu'), size: 25, layer, tag: 'menu', go: ask }));
  return ask;
}

export async function openMenu(s: Stage, g: Game, talk: Talk, page: Page = 'party'): Promise<'title' | ''> {
  let out: 'title' | '' = '', who = 0, slot: '' | 'weapon' | 'coat' | 'charm' = '', from = 0;
  s.ctx.platform.mayLeave(true);
  await sheet(s, '', (heap, again, close) => {
    const pages: Page[] = ['party', 'bag', 'log', 'options'];
    pages.forEach((p, i) => heap.add(s.button({ x: -462 + i * 196, y: 278, w: 184, h: 56, label: s.say(p), size: 25, red: p === page, layer: L.menu + 5, tag: 'page-' + p, go: () => { page = p; slot = ''; from = 0; again(); } })));
    const top = L.menu + 4;
    if (page === 'party') {
      const lv = level(g);
      heap.add(s.text(-440, 215, s.say('level', lv) + '   ·   ' + s.say('coins', g.coins), 25, MOSS, top));
      g.party.forEach((id, i) => {
        heap.add(s.button({ x: -455, y: 150 - i * 84, w: 200, h: 72, label: s.line(NAMES[id]), layer: top, tag: 'who' + i, red: i === who, go: () => { who = i; slot = ''; again(); } }));
      });
      const id = g.party[who], st = statsOf({ id: id, gear: g.gear[id] }, lv);
      heap.add(s.text(60, 170, `${s.say('life')} ${st.hp}     ${s.say('power')} ${st.power}     ${s.say('cover')} ${st.guard}`, 27, INK, top));
      (['weapon', 'coat', 'charm'] as const).forEach((k, i) => {
        const name = g.gear[id][k], good = GOODS[name];
        heap.add(s.button({ x: -120, y: 96 - i * 92, w: 420, h: 80, label: good ? s.line(good.name) : s.say('none'), note: s.say(k), layer: top, tag: 'slot-' + k, red: slot === k, go: () => { slot = slot === k ? '' : k; again(); } }));
      });
      if (slot) {
        const now = slot, fits = things(g, now).filter((n) => !GOODS[n].who || GOODS[n].who === id);
        const free = (n: string): boolean => (g.bag[n] ?? 0) > g.party.concat().filter((o) => g.gear[o][now] === n).length;
        const list = fits.filter((n) => g.gear[id][now] !== n).slice(0, 5);
        const wear = (n: string): void => {
          const old = g.gear[id][now];
          // What somebody else wears is exchanged.
          if (n && !free(n)) for (const o of g.party) if (g.gear[o][now] === n) { g.gear[o][now] = now === 'charm' ? '' : old; break; }
          g.gear[id][now] = n;
          hear(s.ctx, 'wear', { volume: 0.7 });
          slot = '';
          again();
        };
        if (!list.length) heap.add(s.text(345, 60, s.say('none'), 25, SOFT, top));
        list.forEach((n, i) => {
          const o = g.party.filter((h) => g.gear[h][now] === n)[0];
          heap.add(s.button({ x: 345, y: 96 - i * 80, w: 420, h: 70, label: s.line(GOODS[n].name), note: o && !free(n) ? s.say('worn', s.line(NAMES[o])) : s.line(GOODS[n].note), layer: top, tag: 'wear' + i, go: () => wear(n) }));
        });
      } else {
        const w = GOODS[g.gear[id].weapon];
        if (w) wrap(s.line(w.note), 22, 400).split('\n').forEach((t, i) => heap.add(s.text(345, 96 - i * 32, t, 22, SOFT, top)));
      }
      // What this one can do, with its explanation.
      ACTS.filter((a) => a.who === id && a.level <= lv).forEach((a, i) => {
        const y = -172 - i * 38, note = s.line(ARTS[a.id][1]).replace('#', String(amountOf(a.id, st)));
        heap.add(s.text(-540, y, s.line(ARTS[a.id][0]), 24, INK, top, 'left'));
        heap.add(s.pic('knot', -330, y, top, 0.45));
        heap.add(s.text(-306, y, String(a.cost), 22, THREAD, top));
        heap.add(s.text(-280, y, note, Math.min(21, 800 / Math.max(1, lengthOf(note, 1))), SOFT, top, 'left'));
      });
    } else if (page === 'bag') {
      const use = things(g, 'use');
      heap.add(s.text(-440, 215, s.say('coins', g.coins), 25, MOSS, top));
      if (!use.length) heap.add(s.text(-280, 120, s.say('none'), 26, SOFT, top));
      use.forEach((n, i) => {
        heap.add(s.text(-520, 160 - i * 70, `${s.line(GOODS[n].name)}  × ${g.bag[n]}`, 27, INK, top, 'left'));
        heap.add(s.text(-520, 130 - i * 70, s.line(GOODS[n].note), 21, SOFT, top, 'left'));
      });
      // Memories: what foes have forgotten.
      const m = Object.keys(MEMORIES).filter((k) => has(g, k)).slice(-3);
      m.forEach((k, i) => {
        heap.add(s.text(40, 170 - i * 160, s.line(MEMORIES[k][0]), 27, THREAD, top, 'left'));
        wrap(s.line(MEMORIES[k][1]), 22, 470).split('\n').forEach((t, j) => heap.add(s.text(40, 134 - i * 160 - j * 31, t, 22, SOFT, top, 'left')));
      });
    } else if (page === 'log') {
      // Newest at the bottom; whole entries only.
      const rows: { t: string; who?: string }[] = [];
      for (const e of talk.log) wrap(e.text, 23, 830).split('\n').forEach((t, i) => rows.push({ t: t, who: i ? undefined : e.who }));
      const fit = 13, end = Math.max(fit, rows.length - from), start = Math.max(0, end - fit);
      rows.slice(start, end).forEach((r, i) => {
        const y = 205 - i * 36;
        if (r.who && NAMES[r.who]) heap.add(s.text(-535, y, s.line(NAMES[r.who]), Math.min(22, 170 / Math.max(1, lengthOf(s.line(NAMES[r.who]), 1))), HUE[r.who] ?? SOFT, top, 'left'));
        heap.add(s.text(-350, y, r.t, 23, INK, top, 'left'));
      });
      if (start > 0) heap.add(s.button({ x: 505, y: 150, w: 90, h: 70, label: '▲', layer: top, tag: 'up', go: () => { from += 11; again(); } }));
      if (from > 0) heap.add(s.button({ x: 505, y: -230, w: 90, h: 70, label: '▼', layer: top, tag: 'down', go: () => { from = Math.max(0, from - 11); again(); } }));
    } else {
      const t = taste(s.ctx);
      const row = (y: number, key: 'force' | 'speed', now: number, set: (n: number) => void): void => {
        heap.add(s.text(-520, y, s.say(key), 28, INK, top, 'left'));
        for (let i = 0; i < 3; i++) heap.add(s.button({ x: 20 + i * 200, y: y, w: 186, h: 70, label: s.say(key + i), layer: top, tag: key + i, red: i === now, go: () => { set(i); again(); } }));
      };
      row(140, 'force', g.force, (n) => { g.force = n; });
      row(40, 'speed', t.speed, (n) => { t.speed = n; s.ctx.save.set('taste', t); });
      heap.add(s.button({ x: 0, y: -190, w: 380, h: 80, label: s.say('toTitle'), layer: top, tag: 'totitle', go: () => { out = 'title'; close(); } }));
    }
  });
  save(s.ctx, g);
  s.ctx.platform.mayLeave(false);
  return out;
}

export async function openShop(s: Stage, g: Game, wares: string[]): Promise<void> {
  const fit = 8, pages = Math.ceil(wares.length / fit);
  let word = s.say('shopTitle'), page = 0;
  await sheet(s, '', (heap, again) => {
    const top = L.menu + 4;
    heap.add(s.text(-60, 278, word, 28, INK, top));
    heap.add(s.text(-450, 278, s.say('coins', g.coins), 26, MOSS, top));
    wares.slice(page * fit, page * fit + fit).forEach((n, i) => {
      const good: Good = GOODS[n], col = i % 2, y = 180 - Math.floor(i / 2) * 118, x = col ? 285 : -285, price = good.price ?? 0;
      const got = g.bag[n] ?? 0;
      heap.add(s.button({
        x: x, y: y, w: 540, h: 106, label: `${s.line(good.name)}   ${price}`, note: s.line(good.note) + (got ? '  ·  ' + s.say('have', got) : ''), layer: top, tag: 'buy-' + n, off: g.coins < price,
        go: () => { g.coins -= price; put(g, n); word = s.say('sold'); hear(s.ctx, 'coin', { volume: 0.7 }); again(); },
      }));
    });
    // More than one sheet holds: leaf through.
    if (pages > 1) for (let i = 0; i < pages; i++) heap.add(s.button({ x: (i - (pages - 1) / 2) * 140, y: -276, w: 120, h: 66, label: String(i + 1), layer: top, tag: 'page' + i, red: i === page, go: () => { page = i; again(); } }));
  });
  save(s.ctx, g);
}

/** A short explanation on a sheet of its own. */
export async function explain(s: Stage, text: string): Promise<void> {
  const heap = new Heap(), lines = wrap(text, 29, 780).split('\n'), h = lines.length * 44 + 170;
  s.deep++;
  heap.add(s.box(0, 0, 1700, 1000, '#141d2690', L.menu));
  heap.add(s.panel('ui-paper', 0, 20, 900, h, L.menu + 1));
  lines.forEach((t, i) => heap.add(s.text(0, 20 + h / 2 - 60 - i * 44, t, 29, INK, L.menu + 3)));
  await new Promise<void>((done) => { heap.add(s.button({ x: 0, y: 20 - h / 2 + 58, w: 200, h: 66, label: s.say('ok'), layer: L.menu + 3, tag: 'ok', red: true, go: () => done() })); if (s.ctx.input.device !== 'touch') s.lead('ok'); });
  heap.clear();
  s.deep--;
}
export const forceOf = (g: Game): number => FORCE[g.force] ?? 1;
