// Around the evenings: the title, the hallway with twenty-four posters, the repairs, and an evening of one's own.

import type { Ctx } from '../../../engine/api/core';
import { pic } from './art';
import { AMBER, CREAM, Heap, INK, lengthOf, LIT, PAPER, RED, SOFT, Stage, wrap, Z, type Button } from './kit';
import { CURTAIN_COST, CURTAINS, dice, evening, REPAIRS, SHOWS, wished, type Wish } from './rules';
import { hear, loop } from './sounds';
import { current, extraOpen, gate, hang, has, load, open, repair, save, stars, starsOf } from './state';
import { PLAYS, REPAIR } from './words';

const walls = (s: Stage): void => { for (let i = -2; i < 3; i++) pic(s.ctx, 'wall', i * 326 + 12, 0, Z.back + i * 0.1); }, back = (s: Stage, go: () => void): Button => { s.onBack = go; return s.button({ x: -576, y: 316, w: 92, h: 70, label: '<', size: 38, layer: Z.hud, tag: 'back', go: go }); };
function purse(s: Stage, h: Heap, name: string, n: number, x: number): void { h.add(s.panel(x, 316, 148, 68, Z.hud, PAPER)); h.add(pic(s.ctx, name, x - 36, 316, Z.hud + 2, name === 'star' ? 0.7 : 0.86)); h.add(s.text(x + 28, 316, String(n), 34, INK, Z.hud + 2)); }

export function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx), g = load(ctx), n = stars(g), hall = loop(ctx, 'hall', 0.26); pic(ctx, 'floor', 0, 0, Z.back, 1.34); s.box(0, 0, 700, 760, '#1f7a6a', Z.far - 2); const light = pic(ctx, 'beam', 0, 10, Z.far - 1, 1.9); light.alpha = 0.7; for (const q of [-1, 1]) pic(ctx, 'drape' + g.curtain, q * 610, 0, Z.far, 0.98); pic(ctx, 'valance' + g.curtain, 0, 318, Z.far + 3, 1.46);
  // Two of a family sit still. Now and then the third one looks for a seat, and thinks better of it.
  const z = 1.24, row: [number, string][] = [[0, 'B1'], [1, 'R0'], [2, 'R4'], [4, 'Y2'], [5, 'B6'], [6, 'Y7']];
  for (let i = 0; i < 8; i++) { const x = -560 + i * 160, q = row.find((r) => r[0] === i); pic(ctx, q ? 'seat-full' : 'seat-on', x, -300, Z.thing + 2, z); if (q) { pic(ctx, 'b-' + q[1], x, -300 + 88 * z, Z.thing + 1, z * 0.9); pic(ctx, 'tag-' + q[1][0], x, -302, Z.thing + 3, z * 0.8); } }
  const third = pic(ctx, 'b-R5', -80, -520, Z.thing + 1, z * 0.9), bub = pic(ctx, 'bubble', -170, -72, Z.effect, 1.1); let t = 0; s.each((dt) => { t += dt; const k = t % 7, up = k < 1 ? k : k < 3.4 ? 1 : k < 4.2 ? 1 - (k - 3.4) / 0.8 : 0; third.y = -300 + 88 * z - (1 - up) * 230; bub.visible = k > 1.2 && k < 3.3; });
  const rows = s.lang === 'en' ? ['Not Next to', 'Each Other'] : s.lang === 'ja' ? ['はなれて', '座って'] : ['坐开一点'], size = s.lang === 'en' ? 108 : s.lang === 'ja' ? 104 : 168; rows.forEach((r, i) => { const y = (rows.length > 1 ? 220 : 160) - i * size * 1.03; for (const [dx, dy, c, q] of [[6, -8, INK, 0], [0, 0, AMBER, 1]] as const) s.text(dx, y + dy, s.lang === 'en' ? ` ${r} ` : r, size, c, Z.hud + q, { font: 'title', dark: true }); });
  const tag = s.say('tagline'), w = lengthOf(tag, 29); s.panel(0, 18, w * 1.05 + 60, 58, Z.hud, PAPER); s.text(0, 18, tag, 29, INK, Z.hud + 2);
  const go = (to: string, d?: unknown) => (): void => { hall.stop(); ctx.goto(to, d); }; s.button({ x: 0, y: -68, w: 380, h: 92, label: s.say('start'), size: 44, main: true, layer: Z.effect + 4, tag: 'start', go: n ? go('map') : go('play', { id: 1 }) }); if (n) purse(s, new Heap(), 'star', n, 552); s.lead('start');
}

export function mapScene(ctx: Ctx, data?: unknown): void {
  const d = (data ?? {}) as { id?: number; extra?: boolean }, s = new Stage(ctx), g = load(ctx), now = current(g), n = stars(g), extra = !!d.extra && extraOpen(g), h = new Heap(), music = loop(ctx, 'hall', 0.2), go = (to: string, q?: unknown) => (): void => { music.stop(); ctx.goto(to, q); }; walls(s); back(s, go('title')); purse(s, h, 'star', n, -440); purse(s, h, 'ticket', g.tickets, -282);
  s.button({ x: 530, y: 316, w: 184, h: 70, label: s.say('repairs'), size: 28, main: REPAIRS.some((r) => !has(g, r.id) && g.tickets >= r.cost), layer: Z.hud, tag: 'repairs', go: go('repairs') }); if (has(g, 'book')) s.button({ x: 300, y: 316, w: 252, h: 70, label: s.say('own'), size: 28, layer: Z.hud, tag: 'own', go: go('own') }); if (extraOpen(g)) s.button({ x: 32, y: 316, w: 262, h: 70, label: s.say(extra ? 'usual' : 'extra'), size: 28, main: extra, layer: Z.hud, tag: 'extra', go: go('map', { extra: !extra }) });
  SHOWS.forEach((q, i) => {
    const x = -553 + (i % 8) * 158, y = 184 - Math.floor(i / 8) * 194, can = open(g, q.id), got = starsOf(g, q.id), here = q.id === now && !extra; pic(ctx, got === 2 ? 'frame' : can ? 'frame-new' : 'frame-off', x, y, Z.thing, 0.93); if (here) s.panel(x, y, 168, 190, Z.thing - 1, LIT);
    if (can) { pic(ctx, 'p' + q.id, x, y + 18, Z.thing + 2, 0.58); s.dot(x - 58, y + 72, 21, here ? RED : INK, Z.thing + 3); s.text(x - 58, y + 72, String(q.id), 26, CREAM, Z.thing + 4, { dark: true }); for (let e = 0; e < 2; e++) pic(ctx, e < got ? 'star' : 'star-off', x - 21 + e * 42, y - 60, Z.thing + 3, 0.62); if (extra && g.extra[q.id]) { s.dot(x + 56, y + 70, 21, AMBER, Z.thing + 3); s.text(x + 56, y + 70, '+' + g.extra[q.id], 24, INK, Z.thing + 4); } }
    else { pic(ctx, 'star', x - 24, y, Z.thing + 2, 0.7); s.text(x + 26, y, String(gate(q.id)), 36, CREAM, Z.thing + 2, { font: 'title' }); }
    const m = s.dot(x, y, 1, CREAM, Z.back - 5); s.spot({ x: x, y: y, w: 152, h: 180, layer: Z.thing, tag: 's' + q.id, alive: () => m.alive, go: () => { if (!can) { hear(ctx, 'nope', { volume: 0.5 }); return; } hear(ctx, 'tap', { volume: 0.6 }); go('play', { id: q.id, extra: extra })(); } });
  });
  // The name of the poster one points at.
  const line = new Heap(), title = (id: number): void => { line.clear(); const t = `${id}  ${s.line(PLAYS[id - 1].name)}` + (g.best[id] ? `   ${s.say('best', g.best[id])}` : ''); line.add(s.panel(0, -332, Math.max(460, lengthOf(t, 28) + 70), 48, Z.hud, PAPER)); line.add(s.text(0, -332, t, 28, INK, Z.hud + 2)); }; let was = 0; title(now);
  s.each(() => { const p = ctx.input.pointer, at = s.at ?? (ctx.input.device !== 'touch' ? s.under(p.x, p.y) : undefined), id = at && /^s\d/.test(at.tag) ? Number(at.tag.slice(1)) : 0; if (id && id !== was && open(g, id)) { was = id; title(id); } }); s.lead('s' + (d.id && starsOf(g, d.id) < 1 ? d.id : now));
}

export function repairScene(ctx: Ctx): void {
  const s = new Stage(ctx), g = load(ctx), h = new Heap(); walls(s); back(s, () => ctx.goto('map')); s.panel(-60, 316, 380, 70, Z.hud, PAPER); s.text(-60, 316, s.say('repairs'), 36, INK, Z.hud + 2);
  function draw(lead = ''): void {
    h.clear(); purse(s, h, 'ticket', g.tickets, 552); const first = REPAIRS.findIndex((r) => !has(g, r.id));
    REPAIRS.forEach((r, i) => {
      const x = -496 + i * 248, got = has(g, r.id), now = i === first; h.add(s.panel(x, 92, 234, 340, Z.thing, now ? LIT : got ? PAPER : { ...PAPER, color: '#5f9a98', color2: '#5f9a98' })); const p = h.add(pic(ctx, 'g-' + r.id, x, 196, Z.thing + 2, 1.35)); if (!got && !now) { p.alpha = 0.5; h.add(pic(ctx, 'ticket', x - 34, 60, Z.thing + 2, 0.9)); h.add(s.text(x + 34, 60, String(r.cost), 34, INK, Z.thing + 2)); return; }
      const name = s.line(REPAIR[r.id].name); h.add(s.text(x, 130, name, Math.min(28, 214 / lengthOf(name, 1)), INK, Z.thing + 2)); h.add(s.text(x, 50, wrap(s.line(REPAIR[r.id].text), 25, 222), 25, SOFT, Z.thing + 2)); if (got) h.add(s.text(x, -48, s.say('have'), 28, RED, Z.thing + 2)); else h.add(s.button({ x: x, y: -40, w: 204, h: 68, label: s.say('cost', r.cost), size: 28, off: g.tickets < r.cost, layer: Z.hud, tag: 'fix', go: () => { if (!repair(ctx, g, r.id)) return; hear(ctx, 'fix', { volume: 0.6 }); ctx.platform.event('buy', { what: r.id }); draw('fix'); } }));
    });
    h.add(s.panel(0, -226, 1230, 210, Z.thing, PAPER)); h.add(s.text(0, -146, `${s.say('curtains')}   ${s.say('curtain', CURTAIN_COST)}`, 28, INK, Z.thing + 2));
    for (let i = 0; i < CURTAINS; i++) { const x = -510 + i * 170; if (g.curtain === i) h.add(s.panel(x, -246, 150, 124, Z.thing + 1, LIT)); const a = h.add(pic(ctx, 'sample' + i, x, -246, Z.thing + 3, 1.08)); if (!g.curtains.includes(i) && g.tickets < CURTAIN_COST) a.alpha = 0.45; const m = h.add(s.dot(x, -246, 1, CREAM, Z.back - 5)); s.spot({ x: x, y: -246, w: 146, h: 120, layer: Z.thing + 1, tag: 'c' + i, alive: () => m.alive, go: () => { if (!hang(ctx, g, i)) { hear(ctx, 'nope', { volume: 0.5 }); return; } hear(ctx, 'curtain', { volume: 0.5 }); draw('c' + i); } }); }
    s.lead(lead && s.open().some((q) => q.tag === lead) ? lead : 'back');
  }
  draw('fix');
}

/** A few wishes make an evening; an usher rehearses it forty times to tell how many can sit. */
export function ownScene(ctx: Ctx): void {
  const s = new Stage(ctx), g = load(ctx), h = new Heap(), told = new Heap(); walls(s); back(s, () => ctx.goto('map')); const t = s.say('own'); s.panel(-60, 316, 440, 70, Z.hud, PAPER); s.text(-60, 316, t, Math.min(36, 400 / lengthOf(t, 1)), INK, Z.hud + 2); let w: Wish = g.wish ?? { rows: 4, cols: 6, aisle: false, two: false, pairs: 3, hats: 1, kids: 2, seed: 1 }, busy = false;
  const tell = (q: string): void => { told.clear(); if (!q) return; told.add(s.panel(-250, -306, 640, 70, Z.hud, PAPER)); told.add(s.text(-250, -306, q, Math.min(31, 600 / lengthOf(q, 1)), INK, Z.hud + 2)); }, set = (x: Partial<Wish>, lead: string): void => { if (busy) return; w = { ...w, ...x }; g.wish = w; g.ownBest = 0; save(ctx); draw(); s.lead(lead); tell(''); };
  function draw(): void {
    h.clear(); const dial = (i: number, key: string, v: number, lo: number, hi: number, f: (n: number) => void): void => { const x = -424 + (i % 3) * 424, y = 184 - Math.floor(i / 3) * 122; h.add(s.panel(x, y, 402, 104, Z.thing, PAPER)); h.add(s.text(x, y + 22, s.say(key), 28, SOFT, Z.thing + 2)); h.add(s.text(x, y - 22, String(v), 42, INK, Z.thing + 2)); for (const q of [-1, 1]) h.add(s.button({ x: x + q * 146, y: y, w: 84, h: 78, label: q < 0 ? '<' : '>', size: 36, off: q < 0 ? v <= lo : v >= hi, layer: Z.thing + 3, tag: key + (q < 0 ? '-' : '+'), go: () => f(v + q) })); };
    const to = (key: string) => (n: number): void => set({ [key]: n }, key + '+'); dial(0, 'rows', w.rows, 3, 8, to('rows')); dial(1, 'cols', w.cols, 4, 8, to('cols')); dial(2, 'fams', w.two ? 2 : 3, 2, 3, (n) => set({ two: n === 2 }, 'fams+')); dial(3, 'pairs', w.pairs, 0, 12, to('pairs')); dial(4, 'hats', w.hats, 0, 8, to('hats')); dial(5, 'kids', w.kids, 0, 10, to('kids'));
    h.add(s.button({ x: -212, y: -86, w: 400, h: 88, label: `${s.say('aisleOf')}  ${w.aisle ? '×1' : '×0'}`, size: 32, layer: Z.hud, tag: 'aisle', go: () => set({ aisle: !w.aisle }, 'aisle') })); h.add(s.button({ x: 212, y: -86, w: 400, h: 88, label: s.say('other'), size: 32, layer: Z.hud, tag: 'other', go: () => set({ seed: (w.seed * 7 + 5) % 9973 }, 'other') }));
    h.add(s.button({ x: -250, y: -206, w: 440, h: 100, label: s.say('test'), size: 36, main: !g.ownBest, layer: Z.hud, tag: 'test', go: () => { if (!busy) rehearse(); } })); if (g.ownBest) h.add(s.button({ x: 330, y: -250, w: 420, h: 130, label: s.say('play'), size: 42, main: true, layer: Z.hud, tag: 'play', go: () => { if (!busy) ctx.goto('play', { own: true }); } }));
  }
  function rehearse(): void { busy = true; g.wish = w; const q = wished(w), r = dice(w.seed); let n = 0, top = 0; hear(ctx, 'step', { volume: 0.5 }); s.each(() => { if (!busy) return; top = Math.max(top, evening(q, q.guests, r)); n++; tell(`${s.say('testing')}  ${n} / 40`); if (n < 40) return; busy = false; g.ownBest = top; save(ctx); hear(ctx, 'fix', { volume: 0.5 }); draw(); tell(s.say('found', top)); s.lead('play'); }, () => busy); }
  draw(); tell(g.ownBest ? s.say('found', g.ownBest) : ''); s.lead('test');
}
