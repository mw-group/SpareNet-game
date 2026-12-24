// Everything around the bouts: the title, five halls with their tags on the wall, footwork, two people, the wall of a hundred,
// and what happens after a match.

import type { Actor, Ctx } from '../../../engine/api/core';
import { pic } from './art';
import { Doll, floor, hallOf, type What } from './bout';
import { AMBER, BLACK, BLUE, CREAM, easeOut, Heap, INK, lengthOf, PAPER, RED, SOFT, Stage, wrap, Z, type Button } from './kit';
import { FOES, LIVES, OPENS, SKILLS } from './rules';
import { hear } from './sounds';
import { count, current, learn, load, open, reds, rowOpen, save, type Won } from './state';
import { FOE, HALL, SAYS, SKILL } from './words';

const back = (s: Stage, go: () => void): Button => { s.onBack = go; return s.button({ x: -545, y: 316, w: 140, h: 62, label: s.say('back'), layer: Z.hud, tag: 'back', go: go, size: 27 }); };
function purse(s: Stage, h: Heap, n: number, x = 540): void { h.add(s.panel(x, 316, 160, 62, Z.hud, PAPER)); h.add(pic(s.ctx, 'tag', x - 48, 316, Z.hud + 2, 0.22)); h.add(s.text(x + 20, 316, String(n), 32, INK, Z.hud + 2, { font: 'title' })); }
/** Somebody made of the same three pictures as in a bout, but any size. */
function stand(s: Stage, kind: 'me' | 'foe' | 'robe', head: string, dir: 1 | -1, reach: number, layer: number, scale: number, x: number, y: number, pose: () => string, sway = 1.5): Doll { const d = new Doll(s, kind, head, dir, reach, layer, scale), at = Math.random() * 6; let t = at; s.each((dt) => { t += dt; d.put(x, y, pose(), dt, Math.sin(t * 2) * sway); }, () => d.all[0].alive); for (let i = 0; i < 12; i++) d.put(x, y, pose(), 0.1); return d; }
const kindOf = (id: number): 'foe' | 'robe' => (id === 19 ? 'robe' : 'foe');

export function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx), g = load(ctx), n = count(g); s.box(0, 0, 2600, 1600, RED, Z.back); s.dot(262, 58, 262, '#f7c65a', Z.back + 1);
  // The floor: eight fields, light and dark. The two stand exactly four apart.
  const T = 96, y0 = -196; s.box(0, y0 - 220, 2600, 440, INK, Z.far); for (let i = 0; i < 18; i++) s.box(262 + (i - 8.5) * T, y0 - 34, T - 6, 74, i % 2 ? '#f4d7a0' : '#dfb06c', Z.far + 1, 2);
  let t = 0; const beat = (): string => (t % 7 < 4.6 ? 'ready' : t % 7 < 5.2 ? 'lift' : 'ready'); s.each((dt) => { t += dt; });
  stand(s, 'me', 'me', 1, 4.8, Z.tree, 1.92, 262 - 2 * T, y0, () => (beat() === 'lift' ? 'out' : 'ready'), 2.5); stand(s, 'foe', String(n >= 29 ? 30 : n ? current(g) : 6), -1, 4.8, Z.thing, 1.92, 262 + 2 * T, y0, beat, 2.5);
  // The name, cut large.
  const rows = s.lang === 'en' ? ['Half', 'a Step'] : [s.say('title')], size = s.lang === 'en' ? 136 : 236; rows.forEach((r, i) => { const y = (s.lang === 'en' ? 272 : 190) - i * 134; for (const [dx, dy, c, z] of [[8, -9, INK, 0], [0, 0, CREAM, 1]] as const) s.text(-610 + dx, y + dy, r, size, c, Z.hud + z, { align: 'left', font: 'title', dark: true }); });
  const w = 470, line = wrap(s.say('tagline'), 30, w - 50), two = line.includes('\n'); s.panel(-372, 10, w, two ? 100 : 66, Z.hud, BLACK); s.text(-372, 10, line, 30, CREAM, Z.hud + 2, { dark: true });
  s.button({ x: -372, y: -108, w: w, h: 100, label: n ? `${s.say('start')} · ${s.line(FOE[current(g) - 1].name)}` : s.say('start'), size: 42, main: true, gold: true, layer: Z.hud, tag: 'start', go: () => (n ? ctx.goto('halls', {}) : ctx.goto('bout', { id: 1 })) }); s.button({ x: -372, y: -222, w: w, h: 80, label: s.say('duo'), size: 34, layer: Z.hud, tag: 'duo', go: () => ctx.goto('duo') });
  if (n) s.text(-372, -304, `${s.say('tags')} ${n} / 30     ${s.say('reds')} ${reds(g)}`, 28, CREAM, Z.hud + 1); s.lead('start');
}

/** A tag with a face on it. Won ones carry a blue ribbon, three to nil a red seal. */
function tag(s: Stage, h: Heap, g: ReturnType<typeof load>, id: number, x: number, y: number, k: number, layer: number): Actor[] {
  const c = s.ctx, off = !open(g, id), list: Actor[] = []; if (g.best[id]) list.push(s.box(x, y + 96 * k + 26, 12, 56, BLUE, layer), s.box(x, y + 80 * k, 130 * k, 14, BLUE, layer + 2)); else list.push(s.box(x, y + 96 * k + 26, 5, 56, INK, layer));
  list.push(pic(c, off ? 'tag-back' : 'tag', x, y, layer + 1, k)); if (off) list.push(pic(c, 'lock', x, y, layer + 3, 1)); else { list.push(pic(c, 'head-' + id, x, y + 14 * k, layer + 3, 0.96 * k), s.text(x, y - 76 * k, String(id), 34 * k, INK, layer + 3, { font: 'title' })); if (g.best[id] === 2) list.push(pic(c, 'seal', x + 48 * k, y - 74 * k, layer + 4, 0.9)); } for (const a of list) h.add(a); return list;
}
export function hallsScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx), g = load(ctx), from = (data as { id?: number } | undefined)?.id; let pick = from && open(g, from) ? from : current(g), at = hallOf(pick);
  // Coming back from a win, the next one is already chosen.
  if (from && g.best[from]) { pick = current(g); if (hallOf(pick) !== hallOf(from) && pick < from) pick = from; at = hallOf(pick); }
  floor(s, at); const all = new Heap(), low = new Heap(); s.box(0, 268, 2600, 16, INK, Z.far + 6); back(s, () => ctx.goto('title')); purse(s, all, g.coins);
  const afford = SKILLS.some(([k, cost]) => !g.skills.includes(k) && g.coins >= cost); s.button({ x: 350, y: 316, w: 200, h: 62, label: s.say('steps'), main: afford, size: 27, layer: Z.hud, tag: 'steps', go: () => ctx.goto('steps', { id: pick }) }); if (count(g) >= 30) s.button({ x: 124, y: 316, w: 230, h: 62, label: s.say('row'), size: 27, layer: Z.hud, tag: 'row', go: () => ctx.goto('row') });
  const name = s.line(HALL[at]), wide = lengthOf(name, 38) + 56; s.panel(-450 + wide / 2, 316, wide, 62, Z.hud, BLACK); s.text(-450 + wide / 2, 316, name, 38, CREAM, Z.hud + 2, { font: 'title', dark: true });
  const lift: Record<number, { a: Actor[]; y: number[]; k: number }> = {}; for (let i = 0; i < 6; i++) { const id = at * 6 + 1 + i, x = -450 + i * 180, a = tag(s, all, g, id, x, 84, 1, Z.tree); lift[id] = { a: a, y: a.map((q) => q.y), k: 0 }; s.spot({ x: x, y: 84, w: 168, h: 260, layer: Z.tree, tag: 'foe' + id, alive: () => a[0].alive, go: () => { if (!open(g, id)) { hear(ctx, 'nope', { volume: 0.5 }); return; } if (pick === id) { go(); return; } hear(ctx, 'tag', { volume: 0.6 }); pick = id; choose(); } }); }
  // The chosen tag comes forward a little.
  s.each((dt) => { for (const [id, q] of Object.entries(lift)) { q.k += ((Number(id) === pick ? 1 : 0) - q.k) * Math.min(1, dt * 12); q.a.forEach((a, i) => { if (a.alive) a.y = q.y[i] - 18 * q.k; }); } }); const mark = s.box(0, -52, 130, 8, CREAM, Z.tree + 8, 4); s.each((dt) => { const x = -450 + ((pick - 1) % 6) * 180; mark.x += (x - mark.x) * Math.min(1, dt * 14); }); mark.x = -450 + ((pick - 1) % 6) * 180;
  for (const [d, x] of [[-1, -602], [1, 602]] as const) if (at + d >= 0 && at + d < 5) s.button({ x: x, y: 84, w: 66, h: 120, label: d < 0 ? '<' : '>', size: 40, layer: Z.hud, tag: d < 0 ? 'prev' : 'more', go: () => { const id = (at + d) * 6 + 1; if (!open(g, id)) hear(ctx, 'nope', { volume: 0.5 }); else ctx.goto('halls', { id: id, only: true }); } });
  if ((data as { only?: boolean } | undefined)?.only && from) { pick = from; }
  const go = (): void => { ctx.goto('bout', { id: pick }); }; function choose(): void {
    low.clear(); const f = FOE[pick - 1], n = g.lost[pick] ?? 0, o = FOES[pick - 1]; low.add(s.panel(-150, -218, 860, 236, Z.hud, PAPER)); low.add(s.text(-548, -138, s.line(f.name), 42, INK, Z.hud + 2, { align: 'left', font: 'title' }));
    // What is on the back: his habit after the first loss or a win, how to beat him after the second.
    const lines: [string, string][] = [[n || g.best[pick] ? s.line(f.habit) : s.say('blank'), INK], ...(n > 1 || g.best[pick] ? [[s.line(f.win), RED] as [string, string]] : [])]; let y = -192; for (const [t, c] of lines) { const w = wrap(t, 30, 780), rows = w.split('\n').length; y -= (rows - 1) * 18; low.add(s.text(-548, y, w, 30, t === s.say('blank') ? '#a89f90' : c, Z.hud + 2, { align: 'left' })); y -= rows * 20 + 26; }
    low.add(s.text(-548, -312, `${s.say('tags')} +${7 + pick}${o.reach > 4 ? '     ' + s.say('five') : ''}`, 26, SOFT, Z.hud + 2, { align: 'left' }));
    low.add(s.button({ x: 446, y: -218, w: 290, h: 150, label: s.say('start'), size: 48, main: true, layer: Z.hud, tag: 'go', go: go }));
  } choose(); s.at = s.open().find((v) => v.tag === 'go') ?? null;
}

export function stepsScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx), g = load(ctx), id = (data as { id?: number } | undefined)?.id; s.box(0, 0, 2600, 1600, '#2456b8', Z.back); for (let i = 0; i < 14; i++) s.box(-650 + i * 100, -20, 50, 1600, '#1d479b', Z.back + 1); const top = new Heap(), cards = new Heap(), low = new Heap(); let pick = SKILLS.find(([k]) => !g.skills.includes(k))?.[0] ?? 'breath'; back(s, () => ctx.goto('halls', { id: id })); s.sign(0, 316, s.say('steps'), 46, CREAM, Z.hud);
  function draw(): void {
    top.clear(); cards.clear(); purse(s, top, g.coins); SKILLS.forEach(([k, cost], i) => {
      const x = -444 + (i % 4) * 296, y = 176 - Math.floor(i / 4) * 200, has = g.skills.includes(k), on = pick === k; cards.add(s.panel(x, y, 276, 180, Z.thing, on ? { ...PAPER, border: { color: AMBER, width: 9 } } : PAPER)); cards.add(pic(ctx, 'k-' + k, x - 78, y + 26, Z.thing + 2, 1.15)); const name = s.line(SKILL[k].name); cards.add(s.text(x, y - 56, name, Math.min(32, 250 / lengthOf(name, 1)), INK, Z.thing + 2, { font: 'title' }));
      if (has) cards.add(pic(ctx, 'seal', x + 60, y + 26, Z.thing + 2, 1.3)); else { cards.add(pic(ctx, 'tag', x + 20, y + 26, Z.thing + 2, 0.24)); cards.add(s.text(x + 80, y + 26, String(cost), 38, g.coins >= cost ? RED : SOFT, Z.thing + 2, { font: 'title' })); }
      const a = cards.add(s.box(x, y, 1, 1, INK, Z.far)); s.spot({ x: x, y: y, w: 276, h: 180, layer: Z.thing, tag: 'k-' + k, alive: () => a.alive, go: () => { hear(ctx, 'tag', { volume: 0.5 }); if (pick === k && !has) { buy(); return; } pick = k; draw(); s.lead('k-' + k); } });
    });
    low.clear(); const has = g.skills.includes(pick), cost = SKILLS.find((k) => k[0] === pick)![1]; low.add(s.panel(-130, -230, 900, 160, Z.hud, PAPER)); low.add(s.text(-556, -188, s.line(SKILL[pick].name), 36, INK, Z.hud + 2, { align: 'left', font: 'title' })); const t = wrap(s.line(SKILL[pick].text), 30, 840); low.add(s.text(-556, -248, t, 30, SOFT, Z.hud + 2, { align: 'left' })); low.add(s.button({ x: 460, y: -230, w: 250, h: 110, label: has ? s.say('known') : s.say('cost', cost), size: 34, main: !has, off: has || g.coins < cost, layer: Z.hud, tag: 'learn', go: buy }));
  }
  function buy(): void { if (!learn(ctx, g, pick)) { hear(ctx, 'nope', { volume: 0.5 }); return; } hear(ctx, 'learn', { volume: 0.7 }); ctx.platform.event('learn', { what: pick }); draw(); s.lead('learn'); const i = SKILLS.findIndex((k) => k[0] === pick); s.fx.burst({ look: 'soft', count: 16, life: [0.4, 0.8], speed: [80, 240], drag: 2.5, size: [12, 2], color: [CREAM, AMBER, RED], pickColor: true, alpha: [1, 0] }, -444 + (i % 4) * 296 + 60, 202 - Math.floor(i / 4) * 200); }
  draw(); s.lead('k-' + pick);
}

export function duoScene(ctx: Ctx): void {
  const s = new Stage(ctx); let points = 3, steps = false; floor(s, 0); back(s, () => ctx.goto('title')); s.panel(0, 316, 420, 62, Z.hud, BLACK); s.sign(0, 316, s.say('duo'), 40, CREAM, Z.hud + 2); stand(s, 'me', 'me', 1, 4, Z.tree, 1.25, -480, -112, () => 'ready'); stand(s, 'foe', '28', -1, 4, Z.tree, 1.25, 480, -112, () => 'ready'); const h = new Heap();
  function draw(): void {
    h.clear(); [3, 5, 10].forEach((n, i) => h.add(s.button({ x: -200 + i * 200, y: 206, w: 180, h: 90, label: s.say('points', n), size: 30, main: points === n, layer: Z.hud, tag: 'p' + n, go: () => { points = n; draw(); s.lead('p' + n); } }))); [false, true].forEach((v, i) => h.add(s.button({ x: -150 + i * 300, y: 92, w: 280, h: 90, label: s.say(v ? 'all' : 'none'), size: 30, main: steps === v, layer: Z.hud, tag: v ? 'all' : 'none', go: () => { steps = v; draw(); s.lead(v ? 'all' : 'none'); } })));
  } draw(); s.button({ x: 0, y: -40, w: 420, h: 110, label: s.say('start'), size: 48, main: true, layer: Z.hud, tag: 'go', go: () => ctx.goto('bout', { duo: { points: points, steps: steps } }) }); if (ctx.input.device !== 'touch') { const t = wrap(s.say('duokeys'), 30, 900); s.panel(0, -270, Math.min(960, lengthOf(t, 30) + 70), 70, Z.hud, PAPER); s.text(0, -270, t, 30, INK, Z.hud + 2); } s.lead('go');
}

export function rowScene(ctx: Ctx): void {
  const s = new Stage(ctx), g = load(ctx); s.box(0, 0, 2600, 1600, '#c9872f', Z.back); for (let i = 0; i < 5; i++) s.box(0, 260 - i * 150, 2600, 5, '#8f5a1c', Z.back + 1); back(s, () => ctx.goto('halls', {})); s.sign(0, 316, s.say('row'), 46, INK, Z.hud); const t = wrap(s.say('lives', LIVES), 28, 1100); s.panel(0, -290, Math.min(1180, lengthOf(t.split('\n')[0], 28) * 1.1 + 80), 100, Z.hud, PAPER); s.text(0, -272, t.split('\n')[0], 28, INK, Z.hud + 2); s.text(0, -310, s.say('opens'), 28, RED, Z.hud + 2);
  for (let i = 0; i < 10; i++) { const x = -480 + (i % 5) * 240, y = 128 - Math.floor(i / 5) * 234, on = rowOpen(g, i, OPENS), best = g.rows[i] ?? 0; s.panel(x, y, 216, 210, Z.thing, on ? PAPER : BLACK); s.box(x, y + 124, 6, 40, INK, Z.far); s.text(x, y + 62, s.say('rowof', i + 1), 32, on ? INK : CREAM, Z.thing + 2, { font: 'title' }); if (on) { s.text(x, y - 10, String(best), 68, best >= OPENS ? RED : INK, Z.thing + 2, { font: 'title' }); s.box(x, y - 68, 170, 14, '#d9cdb4', Z.thing + 2, 3); if (best) s.box(x - 85 + best * 0.85, y - 68, best * 1.7, 14, RED, Z.thing + 3, 3); s.box(x - 85 + OPENS * 1.7, y - 68, 3, 24, INK, Z.thing + 4); } else pic(ctx, 'lock', x, y - 16, Z.thing + 2, 1.2).alpha = 0.6; const a = s.box(x, y, 1, 1, INK, Z.far); s.spot({ x: x, y: y, w: 216, h: 210, layer: Z.thing, tag: 'row' + i, alive: () => a.alive, go: () => { if (on) { hear(ctx, 'tag', { volume: 0.6 }); ctx.goto('bout', { row: i }); } else hear(ctx, 'nope', { volume: 0.5 }); } }); }
  s.lead('row' + Math.max(0, g.rows.findIndex((_, i) => rowOpen(g, i, OPENS) && (g.rows[i] ?? 0) < OPENS)));
}

interface After { id?: number; score?: number[]; got?: Won; duo?: What['duo']; row?: number; beaten?: number; was?: number; opens?: boolean }
export function resultScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx), g = load(ctx), r = (data ?? { id: 1, score: [3, 1], got: { coins: 13, win: true, first: true, red: false, line: 0 } }) as After; ctx.platform.mayLeave(true);
  const buttons = (list: [string, string, () => void][]): void => { const w = 320; list.forEach(([label, key, go], i) => s.button({ x: (i - (list.length - 1) / 2) * (w + 24), y: -292, w: w, h: 92, label: label, size: 34, main: i === 0, layer: Z.hud, tag: key, go: go })); s.lead(list[0][1]); s.onBack = list[list.length - 1][2]; };
  if (r.duo) { const won = r.score![0] > r.score![1] ? 0 : 1; floor(s, 0); stand(s, 'me', 'me', 1, 4, Z.tree, 1.4, -170, -112, () => (won ? 'bow' : 'ready')); stand(s, 'foe', '28', -1, 4, Z.tree, 1.4, 170, -112, () => (won ? 'ready' : 'bow')); s.panel(0, 270, 620, 130, Z.hud, PAPER); s.sign(0, 270, s.say('takes', s.say(won ? 'two' : 'one')), 62, INK, Z.hud + 2); s.panel(0, 164, 220, 66, Z.hud, BLACK); s.sign(0, 164, r.score!.join(' : '), 42, CREAM, Z.hud + 2); buttons([[s.say('again'), 'again', () => ctx.goto('bout', { duo: r.duo })], [s.say('back'), 'halls', () => ctx.goto('duo')]]); return; }
  if (r.row !== undefined) { floor(s, r.row % 5); s.panel(0, 110, 760, 330, Z.hud, PAPER); s.sign(0, 226, s.say(r.beaten! >= 100 ? 'hundred' : 'over'), Math.min(46, 700 / lengthOf(s.say(r.beaten! >= 100 ? 'hundred' : 'over'), 1)), INK, Z.hud + 2); const n = s.sign(0, 118, '0', 110, RED, Z.hud + 2); void s.run(0.9, (k) => { n.setText(String(Math.round(r.beaten! * easeOut(k)))); }).then(() => hear(ctx, 'tag')); s.text(0, 18, `${s.say('rowof', r.row + 1)}     ${s.say('best', Math.max(r.was!, r.beaten!))}`, 32, SOFT, Z.hud + 2); if (r.opens && r.row < 9) { s.panel(0, -100, 520, 64, Z.hud, BLACK); s.text(0, -100, `+ ${s.say('rowof', r.row + 2)}`, 32, CREAM, Z.hud + 2); } buttons([[s.say('again'), 'again', () => ctx.goto('bout', { row: r.row })], [s.say('back'), 'halls', () => ctx.goto('row')]]); return; }
  const id = r.id!, w = r.got!, hall = hallOf(id), f = FOE[id - 1], final = id === 30 && w.win && !g.ended; floor(s, hall); if (final) { g.ended = true; save(ctx); }
  // On the left who won, on the right his tag: given, or turned round and written on.
  let t = 0; s.each((dt) => { t += dt; }); stand(s, 'me', 'me', 1, 4, Z.tree, 1.25, -500, -112, () => (t < 0.5 ? 'ready' : w.win ? (t < 1.8 ? 'bow' : 'ready') : t < 1.4 ? 'bow' : 'ready')); stand(s, kindOf(id), String(id), -1, FOES[id - 1].reach, Z.thing, id === 1 ? 1 : 1.25, final ? -190 : -230, -112, () => (w.win && t > 0.5 && t < 1.8 ? 'bow' : 'ready'));
  const head = s.say(w.win ? (w.red ? 'red' : 'won') : 'lost'), size = Math.min(58, 560 / lengthOf(head, 1)); s.panel(-330, 292, lengthOf(head, size) + 80, 100, Z.hud, w.win ? { ...PAPER, color: '#e2472b', color2: '#e2472b' } : BLACK); s.sign(-330, 292, head, size, CREAM, Z.hud + 2); s.panel(-436, 198, 190, 66, Z.hud, PAPER); s.sign(-436, 198, r.score!.join(' : '), 40, INK, Z.hud + 2);
  const X = 330, Y = 70, front = [pic(ctx, 'tag', X, Y, Z.hud, 2.1), pic(ctx, 'head-' + id, X, Y + 46, Z.hud + 2, 1.7), s.text(X, Y - 112, s.line(f.name), Math.min(38, 250 / lengthOf(s.line(f.name), 1)), INK, Z.hud + 2, { font: 'title' })], word = w.win ? '' : w.line === 1 ? s.line(f.habit) : s.line(f.win); hear(ctx, 'tag', { volume: 0.6 });
  if (w.win) { if (w.red) void s.wait(0.7).then(() => { hear(ctx, 'seal', { volume: 0.8 }); const a = pic(ctx, 'seal', X + 92, Y + 112, Z.hud + 4, 2); void s.run(0.18, (k) => { a.scaleX = a.scaleY = 1.7 - 0.7 * easeOut(k); a.alpha = k; }); }); const ribbon = s.box(X, Y + 176, 272, 26, BLUE, Z.hud + 1); void ribbon; }
  else void s.wait(0.55).then(async () => { await s.run(0.16, (k) => { for (const a of front) a.scaleX = Math.max(0.02, 1 - k); }); for (const a of front) a.kill(); const b = pic(ctx, 'tag', X, Y, Z.hud, 2.1); hear(ctx, 'tag', { volume: 0.4, rate: 0.9 }); await s.run(0.16, (k) => { b.scaleX = Math.max(0.02, k); }); s.text(X, Y + 128, s.say('learn'), Math.min(26, 220 / lengthOf(s.say('learn'), 1)), SOFT, Z.hud + 2).visible = w.line > 0; const u = 34, q = wrap(word, u, 262), a = s.text(X, Y - 10, q, u, w.line === 1 ? INK : RED, Z.hud + 2, { font: 'title' }); hear(ctx, 'write', { volume: 0.6 }); await s.run(0.5, (k) => { a.alpha = k; }); });
  s.panel(-226, 198, 200, 66, Z.hud, PAPER); pic(ctx, 'tag', -274, 198, Z.hud + 2, 0.23); s.text(-206, 198, '+' + w.coins, 34, RED, Z.hud + 2, { font: 'title' });
  // After the last one of a hall the teacher says a word; at the very end he does what he taught.
  const says = final ? s.line(SAYS[4]) : w.first && id % 6 === 0 && hall < 4 ? s.line(SAYS[hall]) : ''; if (says) { const q = wrap(says, 32, 900), n = q.split('\n').length; s.panel(0, -188, 980, 44 + n * 40, Z.hud + 4, BLACK); s.text(0, -188, q, 32, CREAM, Z.hud + 6, { dark: true }); }
  if (final) void s.wait(3).then(() => { const q = wrap(s.say('end'), 40, 480), p = s.panel(-330, 40, 580, 80, Z.hud + 4, PAPER); void p; s.text(-330, 40, q, Math.min(40, 540 / lengthOf(s.say('end'), 1)), INK, Z.hud + 6, { font: 'title' }); hear(ctx, 'step', { volume: 0.6 }); });
  const next = current(g), list: [string, string, () => void][] = w.win ? (next !== id && !g.best[next] ? [[s.say('next'), 'next', () => ctx.goto(hallOf(next) === hall ? 'bout' : 'halls', { id: next })]] : []) : [[s.say('again'), 'again', () => ctx.goto('bout', { id: id })]]; list.push([s.say('halls'), 'halls', () => ctx.goto('halls', { id: id })]); if (w.win) list.push([s.say('again'), 'again', () => ctx.goto('bout', { id: id })]); const afford = SKILLS.some(([k, c]) => !g.skills.includes(k) && g.coins >= c); if (afford) list.push([s.say('steps'), 'steps', () => ctx.goto('steps', { id: id })]); buttons(list.slice(0, 3)); s.onBack = () => ctx.goto('halls', { id: id });
}
