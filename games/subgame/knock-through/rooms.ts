// Around the days: the title, the calendar with its twelve pages, improvements and the shelf, a year of one's own.

import type { Ctx } from '../../../engine/api/core';
import { pic } from './art';
import { Inn, weather } from './inn';
import { AMBER, CREAM, Heap, INK, lengthOf, LIT, NIGHT, PAPER, RED, SOFT, Stage, wrap, Z } from './kit';
import { goalsFor, HOUSES, MONTHS, REGULARS, THINGS, type Guest, type Rooms } from './rules';
import { hear, loop } from './sounds';
import { begin, buy, goalsOf, has, kindOf, load, save, type Saved, type Slot } from './state';
import { BACK, MONTH, THING } from './words';

const purse = (s: Stage, h: Heap, g: Saved, x: number): void => { h.add(s.panel(x, 316, 168, 68, Z.hud, PAPER)); h.add(pic(s.ctx, 'coin', x - 50, 316, Z.hud + 2, 0.62)); h.add(s.text(x + 20, 316, String(g.purse), 32, INK, Z.hud + 2)); };
const back = (s: Stage, go: () => void): void => { s.onBack = go; s.button({ x: -580, y: 316, w: 92, h: 70, label: '<', size: 38, layer: Z.hud, tag: 'back', go: go }); };

export function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx), g = load(ctx), sea = loop(ctx, 'waves', 0.24), song = loop(ctx, 'song', 0.2), y = g[g.slot]; pic(ctx, 'sky1', 0, 0, Z.back); weather(s, 3); const h = { rows: 3, cols: 4, stair: 0, goals: [] }, inn = new Inn(s, h, 322, 206, 138, 140);
  const who = (n: number, w = -1, k = 0): Guest => ({ n: n, view: '', days: 2, who: w, look: k }), room: Rooms = { gaps: [506, 610, 1011], fresh: [], busy: Array(12).fill(2) as number[], guest: Array(12).fill(null) as (Guest | null)[] }, put = (q: number[], v: Guest): void => { for (const i of q) room.guest[i] = v; }; put([5, 6, 10, 11], who(4, 5, 1)); put([0], who(1, 0)); put([3], who(1, 6)); put([8], who(1, -1, 1)); put([4], who(1, 2)); for (const i of [1, 2, 7, 9]) room.busy[i] = 0; inn.draw(room, 10); if (g.full) pic(ctx, 'full', 322, -254, Z.hud, 1.5);
  const rows = s.lang === 'en' ? ['Knock It', 'Through'] : s.lang === 'ja' ? ['壁をひとつ', '抜けば'] : ['敲掉', '一堵墙'], size = s.lang === 'en' ? 122 : s.lang === 'ja' ? 104 : 140; rows.forEach((r, i) => { const yy = (s.lang === 'zh' ? 246 : 222) - i * size * 1.12; for (const [dx, dy, c, q] of [[5, -7, '#1d2b3a', 0], [0, 0, CREAM, 1]] as const) s.text(-322 + dx, yy + dy, s.lang === 'en' ? ` ${r} ` : r, size, c, Z.hud + q, { font: 'title', dark: true }); });
  const t = s.say('tagline'), w = lengthOf(t, 29); s.panel(-322, -58, w * 1.05 + 56, 58, Z.hud, PAPER); s.text(-322, -58, t, 29, INK, Z.hud + 2); const go = (): void => { sea.stop(); song.stop(); if (!y) { g.slot = 'first'; begin(ctx, g); ctx.goto('play'); } else ctx.goto('book'); };
  s.button({ x: -322, y: -168, w: 400, h: 100, label: s.say('start'), size: 44, main: true, layer: Z.hud + 4, tag: 'start', go: go }); if (g.best) { const b = s.say('bestYear', g.best); s.panel(-322, -266, lengthOf(b, 28) + 60, 50, Z.hud, NIGHT); s.text(-322, -266, b, 28, AMBER, Z.hud + 2, { dark: true }); } s.lead('start');
}

/** Twelve pages: who comes, how many rooms they want, what the ledger wants. Those too far away are still blank. */
export function bookScene(ctx: Ctx, data?: unknown): void {
  const d = (data ?? {}) as { turned?: boolean }, s = new Stage(ctx), g = load(ctx); if (!g[g.slot]) { if (g.slot === 'own' && !g.goals.length) g.slot = 'first'; if (!g[g.slot]) begin(ctx, g); } const y = g[g.slot]!, goals = goalsOf(g), ahead = has(g, 'calendar') ? 3 : 2, h = new Heap(); pic(ctx, 'sky' + [0, 0, 1, 1, 1, 2, 2, 2, 3, 3, 3, 0][kindOf(g, y.month)], 0, 0, Z.back); back(s, () => ctx.goto('title')); purse(s, h, g, -432); if (d.turned) hear(ctx, 'page', { volume: 0.6 });
  const slots: Slot[] = ['first', ...(has(g, 'second') ? ['second' as Slot] : []), ...(g.first?.done || g.best ? ['own' as Slot] : [])]; if (slots.length > 1) slots.forEach((k, i) => { s.button({ x: -196 + i * 196, y: 316, w: 186, h: 70, label: s.say(k), size: 25, main: g.slot === k, layer: Z.hud, tag: 'slot-' + k, go: () => { if (k === 'own') { ctx.goto('own'); return; } g.slot = k; if (!g[k]) begin(ctx, g); save(ctx); ctx.goto('book'); } }); }); else { const t = s.say('first'); s.panel(-130, 316, 380, 68, Z.hud, PAPER); s.text(-130, 316, t, 34, INK, Z.hud + 2); }
  s.button({ x: 508, y: 316, w: 216, h: 70, label: s.say('shop'), size: 28, main: THINGS.some((t) => !has(g, t.id) && g.purse >= t.cost), layer: Z.hud, tag: 'shop', go: () => ctx.goto('shop') });
  for (let m = 0; m < 12; m++) {
    const k = kindOf(g, m), x = -530 + (m % 6) * 212, yy = 156 - Math.floor(m / 6) * 246, now = m === y.month && !y.done, past = m < y.month || y.done, known = g.slot === 'own' || past || m <= y.month + ahead || (g.slot === 'first' ? g.best > 0 : false), M = MONTHS[k], cut = s.lang === 'en' ? ', ' : ' ', name = [s.line(MONTH[m].name).split(cut)[0], s.line(MONTH[k].name).split(cut)[1]]; s.panel(x, yy, 202, 234, Z.thing, now ? LIT : past ? { ...PAPER, color: '#d6e2d0', color2: '#d6e2d0' } : PAPER); s.text(x, yy + 94, name[0], 28, INK, Z.thing + 2); s.text(x, yy + 62, name[1] ?? '', Math.min(24, 180 / Math.max(1, lengthOf(name[1] ?? 'a', 1))), SOFT, Z.thing + 2);
    if (known) { pic(ctx, `k${k}-${m % 3}`, x - 58, yy - 2, Z.thing + 2, 0.82); s.text(x - 58, yy - 64, '×' + M.per, 25, SOFT, Z.thing + 2); M.mix.forEach((v, i) => { const t = Math.max(3, v * 90), bx = x + 2 + i * 17; s.box(bx, yy - 42 + t / 2, 13, t, i > 2 ? '#ee6c4d' : '#5f9aa6', Z.thing + 2); s.text(bx, yy - 60, String(i + 1), 20, INK, Z.thing + 2); }); if (M.views) pic(ctx, 'v-sea', x + 78, yy + 32, Z.thing + 3, 0.36); if (!past && !now && has(g, 'calendar')) s.text(x + 34, yy + 40, String(M.mix.length), 24, RED, Z.thing + 4); } else s.text(x, yy + 4, '?', 74, '#c9b48e', Z.thing + 2, { font: 'title' });
    s.text(x, yy - 95, past ? String(y.starts[m + 1]?.ledger ?? y.ledger) : String(goals[m]), 28, past ? '#2f7f68' : INK, Z.thing + 2);
  }
  const L = -310; if (y.done) { const t = s.say('total', y.ledger); s.panel(-250, L, 460, 74, Z.hud, PAPER); s.text(-250, L, t, 36, INK, Z.hud + 2); s.button({ x: 230, y: L, w: 420, h: 80, label: s.say('newYear'), size: 36, main: true, layer: Z.hud, tag: 'open', go: () => { begin(ctx, g); ctx.goto('play'); } }); }
  else { const t = s.line(MONTH[kindOf(g, y.month)].say); s.panel(-200, L, 720, 74, Z.hud, PAPER); pic(ctx, 'keeper', -520, L + 14, Z.hud + 3, 0.86); s.text(-190, L, wrap(t, 28, 640), 28, INK, Z.hud + 2); s.button({ x: 406, y: L, w: 420, h: 80, label: y.day ? s.say('goOn', y.day + 1) : s.say('open'), size: 36, main: true, layer: Z.hud, tag: 'open', go: () => ctx.goto('play') }); } s.lead('open');
}

export function shopScene(ctx: Ctx): void {
  const s = new Stage(ctx), g = load(ctx), h = new Heap(); pic(ctx, 'sky2', 0, 0, Z.back); back(s, () => ctx.goto('book')); s.panel(-60, 316, 380, 68, Z.hud, PAPER); s.text(-60, 316, s.say('shop'), 36, INK, Z.hud + 2);
  function draw(lead = ''): void {
    h.clear(); purse(s, h, g, 540); const first = THINGS.findIndex((t) => !has(g, t.id));
    THINGS.forEach((t, i) => { const x = -496 + i * 248, got = has(g, t.id), now = i === first; h.add(s.panel(x, 100, 234, 330, Z.thing, now ? LIT : got ? PAPER : { ...PAPER, color: '#cdd8cf', color2: '#cdd8cf' })); const p = h.add(pic(ctx, t.id, x, 200, Z.thing + 2, 1.2)), name = s.line(THING[t.id].name); if (!got && !now) p.alpha = 0.55; h.add(s.text(x, 132, name, Math.min(28, 214 / lengthOf(name, 1)), INK, Z.thing + 2)); if (got || now) h.add(s.text(x, 60, wrap(s.line(THING[t.id].text), 24, 212), 24, SOFT, Z.thing + 2)); if (got) h.add(s.text(x, -34, s.say('have'), 28, '#2f7f68', Z.thing + 2)); else if (now) h.add(s.button({ x: x, y: -26, w: 204, h: 68, label: s.say('cost', t.cost), size: 28, off: g.purse < t.cost, layer: Z.hud, tag: 'buy', go: () => { if (!buy(ctx, g, t.id)) return; hear(ctx, t.id === 'mason' ? 'trowel' : 'gift', { volume: 0.5 }); ctx.platform.event('buy', { what: t.id }); draw('buy'); } })); else h.add(s.text(x, -26, s.say('cost', t.cost), 28, INK, Z.thing + 2)); });
    // The shelf: who comes back, how often they were content, what they left.
    h.add(s.panel(0, -212, 1236, 262, Z.thing, NIGHT)); h.add(s.text(0, -106, s.say('shelf'), 28, AMBER, Z.thing + 2, { dark: true })); h.add(s.box(0, -242, 1190, 12, '#9a6240', Z.thing + 1, 3)); BACK.forEach((q, i) => { const x = -526 + i * 150, got = g.gifts.includes(i); if (got) h.add(pic(ctx, 'gift' + i, x, -194, Z.thing + 2, 1.1)); else { const a = h.add(pic(ctx, 'r' + i, x, -182, Z.thing + 2, 0.82)); a.alpha = g.kept[i] ? 1 : 0.4; } const t = wrap(s.line(got ? q.gift : q.name), 21, 144); h.add(s.text(x, -284, t, t.split('\n').length > 2 ? 19 : 21, CREAM, Z.thing + 2, { dark: true })); if (!got && REGULARS[i].months.length) for (let k = 0; k < 3; k++) h.add(s.dot(x - 18 + k * 18, -258, 6, k < g.kept[i] ? AMBER : '#4a6a88', Z.thing + 3)); });
    s.lead(lead && s.open().some((q) => q.tag === lead) ? lead : 'back');
  }
  draw('buy');
}

/** Twelve times one chooses who comes; a simple innkeeper works out what the ledger can ask for. */
export function ownScene(ctx: Ctx): void {
  const s = new Stage(ctx), g = load(ctx), h = new Heap(); pic(ctx, 'sky3', 0, 0, Z.back); back(s, () => { if (g.slot === 'own' && !g.own) g.slot = 'first'; ctx.goto('book'); }); s.panel(-60, 316, 520, 68, Z.hud, PAPER); const t = s.say('own'); s.text(-60, 316, t, 34, INK, Z.hud + 2); let changed = !g.goals.length;
  function draw(lead = ''): void {
    h.clear(); g.kinds.forEach((k, m) => { const x = -530 + (m % 6) * 212, y = 156 - Math.floor(m / 6) * 222, name = s.line(MONTH[k].name).split(s.lang === 'en' ? ', ' : ' ')[1] ?? ''; h.add(s.panel(x, y, 202, 208, Z.thing, PAPER)); h.add(s.dot(x - 78, y + 80, 18, INK, Z.thing + 2)); h.add(s.text(x - 78, y + 80, String(m + 1), 24, CREAM, Z.thing + 3, { dark: true })); h.add(pic(ctx, `k${k}-${m % 3}`, x, y + 24, Z.thing + 2, 0.98)); h.add(s.text(x, y - 52, name, Math.min(26, 186 / lengthOf(name, 1)), INK, Z.thing + 2)); if (!changed) h.add(s.text(x, y - 84, String(g.goals[m]), 24, SOFT, Z.thing + 2)); const dot = h.add(s.dot(x, y, 1, CREAM, Z.back - 5)); s.spot({ x: x, y: y, w: 198, h: 204, layer: Z.thing, tag: 'm' + m, alive: () => dot.alive, go: () => { hear(ctx, 'page', { volume: 0.4 }); g.kinds[m] = (k + 1) % 12; changed = true; g.goals = []; g.own = null; if (g.slot === 'own') g.slot = 'first'; save(ctx); draw('m' + m); } }); });
    h.add(s.panel(-250, -290, 660, 70, Z.hud, PAPER)); const q = s.say('ownText'); h.add(s.text(-250, -290, q, Math.min(29, 620 / lengthOf(q, 1)), INK, Z.hud + 2));
    h.add(s.button({ x: 350, y: -290, w: 480, h: 86, label: s.say(changed ? 'calc' : g.own && !g.own.done ? 'go' : 'open'), size: 34, main: true, layer: Z.hud, tag: 'open', go: () => { if (changed) { g.goals = goalsFor(HOUSES[0], g.kinds, 7); changed = false; g.own = null; save(ctx); hear(ctx, 'gift', { volume: 0.4 }); draw('open'); return; } g.slot = 'own'; if (!g.own || g.own.done) begin(ctx, g); save(ctx); ctx.goto('book'); } })); s.lead(lead || 'open');
  }
  draw();
}
