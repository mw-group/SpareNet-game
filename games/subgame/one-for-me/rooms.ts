// Around the jars: the title, the shelf with thirty of them, the gifts for the neighbours, and a jar filled by oneself.

import type { Ctx } from '../../../engine/api/core';
import { cellOf, pic } from './art';
import { CREAM, Heap, INK, lengthOf, LIT, PAPER, RED, SOFT, Stage, wrap, Z, type Button } from './kit';
import { shop, tool } from './play';
import { GIFTS, heaps, JARS, most, OWN_COLS, OWN_ROWS, pack, PAPER_COST, PAPERS, shuffled, unpack, type Jar, type Kind } from './rules';
import { hear, tune } from './sounds';
import { chapterOf, current, gate, give, has, load, open, paper, save, stars, starsOf } from './state';
import { GIFT, GUESTS } from './words';

const back = (s: Stage, go: () => void): Button => { s.onBack = go; return s.button({ x: -290, y: 588, w: 112, h: 74, label: '<', size: 40, layer: Z.hud, tag: 'back', go: go }); };
function purse(s: Stage, h: Heap, name: string, n: number, x: number): void { h.add(s.panel(x, 588, 150, 70, Z.hud, PAPER)); h.add(pic(s.ctx, name, x - 38, 588, Z.hud + 2, name === 'star' ? 0.72 : 0.86)); h.add(s.text(x + 26, 588, String(n), 36, INK, Z.hud + 2)); }

export function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx), g = load(ctx), n = stars(g), chapter = n ? Math.min(9, chapterOf(current(g))) : 0, music = tune(ctx, 0, 0.28); shop(s, chapter);
  // A full jar on the counter; now and then one sweet is missing, and somebody chews.
  const cell = cellOf(6, 6) * 0.72, look = 0.72; pic(ctx, 'jar-6x6', -96, -196, Z.thing - 2, look); pic(ctx, 'front-6x6', -96, -196, Z.water, look); const j = JARS[7].jar; j.forEach((c, x) => c.forEach((k, r) => pic(ctx, 's-' + k, -96 + (x - 2.5) * cell, -196 - (6 * cell) / 2 + (r + 0.5) * cell - 8, Z.thing, (cell / 108) * 0.97)));
  let face = pic(ctx, 'xm-calm', 222, -258, Z.thing + 4, 1.5), t = 0, full = false; s.each((dt) => { t += dt; const now = t % 5 > 3.4; if (now !== full) { full = now; face.kill(); face = pic(ctx, full ? 'xm-full' : 'xm-calm', 222, -258, Z.thing + 4, 1.5); } }); pic(ctx, 'counter', 0, -540, Z.thing + 8);
  const rows = s.lang === 'en' ? ['One for', 'Me First'] : s.lang === 'ja' ? ['ひとつ', '味見して'] : ['替你', '尝一颗'], size = s.lang === 'en' ? 150 : s.lang === 'ja' ? 150 : 176;
  rows.forEach((r, i) => { const y = 500 - i * size * 1.02; for (const [dx, dy, c, z] of [[0, -9, '#5a1430', 0], [0, 0, RED, 1]] as const) s.text(dx, y + dy, s.lang === 'en' ? ` ${r} ` : r, size, c, Z.hud + z, { font: 'title', dark: true }); });
  const q = wrap(s.say('tagline'), 30, 650), many = q.split('\n').length; s.panel(0, 186, Math.min(680, Math.max(...q.split('\n').map((l) => lengthOf(l, 30))) * 1.06 + 70), 34 + many * 42, Z.hud, PAPER); s.text(0, 186, q, 30, INK, Z.hud + 2);
  const go = (to: string, d?: unknown) => (): void => { music.stop(); ctx.goto(to, d); }; s.button({ x: 0, y: -520, w: 460, h: 118, label: s.say('start'), size: 50, main: true, layer: Z.hud, tag: 'start', go: n ? go('shelf') : go('play', { id: 1 }) }); if (n) { const h = new Heap(); purse(s, h, 'star', n, 262); } s.lead('start');
}

export function shelfScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx), g = load(ctx), d = (data ?? {}) as { id?: number; page?: number }, now = current(g), page = d.page ?? (chapterOf(d.id && starsOf(g, d.id) < 1 ? d.id : now) > 4 ? 1 : 0), n = stars(g), h = new Heap(), music = tune(ctx, page * 5, 0.24); shop(s, page ? 7 : 2, false);
  const go = (to: string, q?: unknown) => (): void => { music.stop(); ctx.goto(to, q); }; back(s, go('title')); purse(s, h, 'star', n, -140); purse(s, h, 'sugar', g.sugar, 24);
  const next = GIFTS.find((q) => !has(g, q.id)); s.button({ x: 230, y: 588, w: 216, h: 74, label: s.say('gifts'), size: 30, main: !!next && g.sugar >= next.cost, layer: Z.hud, tag: 'gifts', go: go('gifts') });
  for (let i = 0; i < 5; i++) {
    const c = page * 5 + i, y = 400 - i * 204, on = n >= gate(c); pic(ctx, 'shelf', 0, y - 84, Z.thing); const who = pic(ctx, 'c' + c, -278, y + 2, Z.thing + 1, 0.7); if (!on) { who.alpha = 0.35; s.panel(-278, y - 8, 118, 62, Z.hud, PAPER); pic(ctx, 'star', -306, y - 8, Z.hud + 2, 0.62); s.text(-256, y - 8, String(gate(c)), 34, INK, Z.hud + 2); }
    for (let k = 0; k < 3; k++) {
      const id = c * 3 + k + 1, x = -110 + k * 176, can = open(g, id), got = starsOf(g, id); if (can && id === now) { const a = pic(ctx, 'glow', x, y, Z.thing, 1.15); a.alpha = 0.9; } pic(ctx, can ? 'mini' + id : 'shut', x, y + 2, Z.thing + 2, 1.06);
      if (can) { s.dot(x - 50, y + 60, 24, id === now ? RED : CREAM, Z.thing + 4); s.text(x - 50, y + 60, String(id), 28, id === now ? CREAM : INK, Z.thing + 5, { dark: true }); for (let q = 0; q < 2; q++) pic(ctx, q < got ? 'star' : 'star-off', x - 20 + q * 40, y - 84, Z.thing + 3, 0.6); }
      const a = s.dot(x, y, 1, CREAM, Z.back - 5); s.spot({ x: x, y: y, w: 160, h: 176, layer: Z.thing, tag: 'j' + id, alive: () => a.alive, go: () => { if (!can) { hear(ctx, 'nope', { volume: 0.5 }); return; } hear(ctx, 'tap', { volume: 0.6 }); go('play', { id: id })(); } });
    }
  }
  s.button({ x: page ? -250 : 250, y: -588, w: 180, h: 80, label: page ? '<  1–15' : '16–30  >', size: 30, layer: Z.hud, tag: 'page', go: go('shelf', { page: 1 - page }) }); if (has(g, 'empty')) s.button({ x: 0, y: -588, w: 290, h: 80, label: s.say('own'), size: 30, layer: Z.hud, tag: 'own', go: go('own') });
  s.lead(Math.floor(chapterOf(now) / 5) === page ? 'j' + now : 'j' + (page * 15 + 1));
}

export function giftScene(ctx: Ctx): void {
  const s = new Stage(ctx), g = load(ctx), h = new Heap(); shop(s, 4, false); back(s, () => ctx.goto('shelf')); const t = s.say('gifts'); s.panel(-40, 588, 330, 74, Z.hud, PAPER); s.text(-40, 589, t, Math.min(38, 290 / lengthOf(t, 1)), INK, Z.hud + 2);
  function draw(lead = ''): void {
    h.clear(); purse(s, h, 'sugar', g.sugar, 254); const first = GIFTS.findIndex((q) => !has(g, q.id));
    GIFTS.forEach((q, i) => {
      const y = 456 - i * 158, got = has(g, q.id), now = i === first; if (!got && !now) { h.add(s.panel(0, y, 664, 140, Z.thing, { ...PAPER, color: '#fff3e680', color2: '#fff3e680', border: { color: '#e8344f55', width: 4 } })); const a = h.add(pic(ctx, 'c' + q.who, -258, y - 2, Z.thing + 2, 0.56)); a.alpha = 0.4; h.add(pic(ctx, 'sugar', -140, y, Z.thing + 2, 0.9)); h.add(s.text(-76, y, String(q.cost), 34, SOFT, Z.thing + 2)); return; }
      h.add(s.panel(0, y, 664, 146, Z.thing, now ? LIT : PAPER)); h.add(pic(ctx, 'c' + q.who, -264, y - 2, Z.thing + 2, 0.58)); h.add(pic(ctx, 'g-' + q.id, -160, y, Z.thing + 2, 0.96)); const name = s.line(GIFT[q.id].name), text = wrap(s.line(GIFT[q.id].text), 26, now ? 254 : 410);
      h.add(s.text(-104, y + 46, name, Math.min(32, (now ? 260 : 400) / lengthOf(name, 1)), RED, Z.thing + 2, { align: 'left' })); h.add(s.text(-104, y - 18, text, 26, INK, Z.thing + 2, { align: 'left' })); if (now) h.add(s.button({ x: 240, y: y, w: 158, h: 100, label: s.say('cost', q.cost), size: 30, main: g.sugar >= q.cost, off: g.sugar < q.cost, layer: Z.hud, tag: 'give', go: () => { if (!give(ctx, g, q.id)) return; hear(ctx, 'give', { volume: 0.6 }); ctx.platform.event('buy', { what: q.id }); draw('give'); s.float(0, y, s.say('given'), 46, RED, 1); } }));
    });
    h.add(s.panel(0, -436, 664, 226, Z.thing, PAPER)); h.add(s.text(0, -352, `${s.say('papers')}  ${s.say('paper', PAPER_COST)}`, 28, INK, Z.thing + 2));
    for (let i = 0; i < PAPERS; i++) { const x = -270 + i * 108, got = g.papers.includes(i); if (g.paper === i) h.add(s.panel(x, -446, 106, 134, Z.thing + 1, LIT)); const a = h.add(pic(ctx, 'tied' + i, x, -446, Z.thing + 3, 0.62)); if (!got && g.sugar < PAPER_COST) a.alpha = 0.45; const m = h.add(s.dot(x, -446, 1, CREAM, Z.back - 5)); s.spot({ x: x, y: -446, w: 104, h: 130, layer: Z.thing + 1, tag: 'paper' + i, alive: () => m.alive, go: () => { if (!paper(ctx, g, i)) { hear(ctx, 'nope', { volume: 0.5 }); return; } hear(ctx, 'paper', { volume: 0.6 }); draw('paper' + i); } }); }
    s.lead(lead && s.open().some((q) => q.tag === lead) ? lead : 'back');
  }
  draw('give');
}

/** Fill a jar by hand, let three hundred quick tries tell how much can go into the bag, play it. */
export function ownScene(ctx: Ctx): void {
  const s = new Stage(ctx), g = load(ctx), h = new Heap(), sweets = new Heap(); shop(s, 7); const was = g.draft ? unpack(g.draft) : null; let jar: Jar = was?.jar ?? shuffled(5, 6, 4, Math.random), bites = was?.bites ?? 5, kind: Kind = 'R', found = -1, trying = false; back(s, () => ctx.goto('shelf'));
  const title = s.say('own'); s.panel(-40, 588, 360, 74, Z.hud, PAPER); s.text(-40, 589, title, Math.min(36, 310 / lengthOf(title, 1)), INK, Z.hud + 2); tool(s, 296, 588, 'g-redo', 'mix', () => { const kinds = Math.max(3, new Set(jar.flat().filter((k) => 'ROYGBP'.includes(k))).size); jar = shuffled(jar.length, jar[0].length, kinds, Math.random); hear(ctx, 'shake', { volume: 0.6 }); changed(); }); tool(s, 206, 588, 'g-photo', 'photo', () => { void ctx.platform.photo({ name: 'one-for-me' }); });
  const plate = new Heap(), tell = (t: string): void => { plate.clear(); plate.add(s.panel(0, 440, 664, 66, Z.hud, PAPER)); plate.add(s.text(0, 440, t, Math.min(29, 620 / lengthOf(t, 1)), INK, Z.hud + 2)); };
  const J = 10, K = 0.72, geo = (): { cell: number; base: number } => { const cell = cellOf(jar.length, jar[0].length) * K; return { cell: cell, base: J - (jar[0].length * cell) / 2 + cell / 2 - 8 }; };
  function changed(): void { found = -1; g.draft = pack(jar, bites); save(ctx); draw(); tell(heaps(jar).length ? s.say('ready') : s.say('empty')); }
  function draw(): void {
    sweets.clear(); h.clear(); const cols = jar.length, rows = jar[0].length, { cell, base } = geo(), bad = heaps(jar).flat(); sweets.add(pic(ctx, `jar-${cols}x${rows}`, 0, J + 8, Z.thing - 4, K)); sweets.add(pic(ctx, `front-${cols}x${rows}`, 0, J + 8, Z.water, K));
    jar.forEach((c, x) => c.forEach((k, r) => { const px = (x - (cols - 1) / 2) * cell, py = base + r * cell; sweets.add(pic(ctx, 's-' + k, px, py, Z.thing, (cell / 108) * 0.97)); if (bad.some((q) => q.c === x && q.r === r)) sweets.add(pic(ctx, 'ring', px, py, Z.water + 1, cell / 108)); const m = sweets.add(s.dot(px, py, 1, CREAM, Z.back - 5)); s.spot({ x: px, y: py, w: cell, h: cell, layer: Z.thing, tag: `c${x}r${r}`, alive: () => m.alive, go: () => { if (trying) return; jar[x][r] = kind; hear(ctx, 'land', { volume: 0.5 }); const at = `c${x}r${r}`, key = s.at !== null; changed(); if (key) s.lead(at); } }); }));
    (['R', 'O', 'Y', 'G', 'B', 'P', 'H', 'N'] as Kind[]).forEach((k, i) => { const x = -301 + i * 86; h.add(s.panel(x, -386, 82, 88, Z.hud, k === kind ? LIT : PAPER)); const m = h.add(pic(ctx, 's-' + k, x, -386, Z.hud + 2, 0.66)); s.spot({ x: x, y: -386, w: 82, h: 88, layer: Z.hud, tag: 'k' + k, alive: () => m.alive, go: () => { kind = k; hear(ctx, 'tap', { volume: 0.6 }); draw(); s.lead('k' + k); } }); });
    const dial = (x: number, key: string, v: number, all: number[], set: (n: number) => void): void => { h.add(s.panel(x, -482, 216, 84, Z.hud, PAPER)); h.add(s.text(x, -462, s.say(key), 25, SOFT, Z.hud + 2)); h.add(s.text(x, -498, String(v), 36, INK, Z.hud + 2)); for (const q of [-1, 1]) h.add(s.button({ x: x + q * 74, y: -482, w: 60, h: 72, label: q < 0 ? '<' : '>', size: 32, layer: Z.hud + 2, tag: key + (q < 0 ? '-' : '+'), go: () => { const i = all.indexOf(v) + q; if (i < 0 || i >= all.length || trying) return; set(all[i]); changed(); s.lead(key + (q < 0 ? '-' : '+')); } })); };
    const grow = (c: number, r: number): void => { const full = shuffled(c, r, 4, Math.random); jar = full.map((col, x) => col.map((k, y) => jar[x]?.[y] ?? k)); }; dial(-226, 'width', cols, OWN_COLS, (v) => grow(v, rows)); dial(0, 'height', rows, OWN_ROWS, (v) => grow(cols, v)); dial(226, 'bites', bites, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15], (v) => { bites = v; });
    const fine = !bad.length; h.add(s.button({ x: found > 2 ? -170 : 0, y: -584, w: found > 2 ? 310 : 420, h: 86, label: s.say('try'), size: 32, main: found < 3, off: !fine, layer: Z.hud, tag: 'try', go: () => { if (!trying) attempt(); } })); if (found > 2) h.add(s.button({ x: 170, y: -584, w: 310, h: 86, label: s.say('play'), size: 34, main: true, layer: Z.hud, tag: 'play', go: () => { const code = pack(jar, bites); let i = g.own.findIndex((q) => q.code === code); if (i < 0) { g.own.unshift({ code: code, most: found, best: 0 }); g.own.length = Math.min(6, g.own.length); i = 0; } save(ctx); ctx.goto('play', { own: i }); } }));
    g.own.forEach((q, i) => { const x = -290 + i * 116, u = unpack(q.code); if (!u) return; const m = h.add(s.panel(x, 354, 108, 70, Z.hud, q.code === g.draft ? LIT : PAPER)); h.add(s.text(x, 354, `${i + 1}`, 34, INK, Z.hud + 2)); s.spot({ x: x, y: 354, w: 108, h: 70, layer: Z.hud, tag: 'own' + i, alive: () => m.alive, go: () => { jar = u.jar; bites = u.bites; found = q.most; g.draft = q.code; save(ctx); hear(ctx, 'tap', { volume: 0.6 }); draw(); tell(s.say('found', found)); s.lead('play'); } }); });
  }
  /** Three hundred tries, a few in every frame, so that nothing stands still. */
  function attempt(): void { trying = true; hear(ctx, 'shake', { volume: 0.6 }); let n = 0, top = 0; s.each(() => { if (!trying) return; top = Math.max(top, most(jar, bites, 6, Math.random).packed); n += 6; tell(`${n} / 300`); if (n < 300) return; trying = false; found = top; hear(ctx, top ? 'give' : 'nope', { volume: 0.5 }); draw(); tell(top > 2 ? s.say('found', top) : s.say('none')); s.lead(top > 2 ? 'play' : 'try'); }, () => trying); }
  draw(); tell(heaps(jar).length ? s.say('ready') : s.say('empty')); s.lead('try');
}
