// Front page, the twelve villages on a table, the shop, the album, help, the end.
import type { Actor } from '../../../engine/api/core';
import { ART, C } from './art';
import { artFit, fix, ICON } from './day';
import { fold, inOut, look, wide, type Btn, type Stage } from './kit';
import { Nico, Ring } from './ring';
import { AIR, CELLS, Day, gold, NAMES, Pilot, SILVER, VILLAGES, WARES, type Thing } from './rules';
import { hear, music } from './sounds';
import { halted, isOpen, load, store, type Saved } from './state';
import { HELP, VILLAGENAMES, WARENAMES, WORDS } from './words';

type Made = (Actor | Btn)[];
const wipe = (l: Made): void => { for (const a of l) if ('remove' in a) a.remove(); else a.kill(); l.length = 0; }, SOFT = '#7d5530';
/** Paints pictures ahead of time, one now and then, so that the next scene is there at once. */
function ahead(s: Stage, names: string[]): void { let t = 0.8; const l = names.filter((n) => ART[n]); s.each((dt) => { t -= dt; if (t > 0 || !l.length || s.layers > 1) return; t = 0.05; look(s.ctx, l.shift()!); }); }
const THINGPICS = ['p-wall', 'p-pole', 'rope', 'p-cloth-0', 'p-cloth-1', 'crate', 'tea', 'p-puddle', 'flower', 'school', 'kennel', 'p-dog', 'mill-jump', 'mill-slide', 'sail-jump', 'sail-slide', 'bakery', 'bakery-shut', 'spring', 'p-goose', 'clock', 'barn'];
let noted: Actor[] = [];
function say(s: Stage, t: string, y = -318): void { for (const a of noted) if (a.alive) a.kill(); const w = Math.min(900, Math.ceil((wide(t) * 30 + 80) / 40) * 40), all = (noted = [s.face('tag', 0, y, w, 60, 57), s.text(t, 0, y + 1, 30, { layer: 58, color: C.sun, fit: w - 40 })]); void s.wait(2.2).then(() => all.forEach((a) => a.alive && a.kill())); }

/** A road that runs by itself, never tripping: for the front page, the album and the end. */
function stroll(s: Stage, cells: (Thing | null)[]): { ring: Ring; set: (cells: (Thing | null)[]) => void } {
  const ring = new Ring(s, cells), nico = new Nico(s), pilot = new Pilot(); let d = new Day(1e9, { slack: 0.05, buttons: 3, many: 3, pads: false }, []), carry = 0, fly: [number, number] | null = null; d.cells = cells;
  s.each((dt) => {
    if (s.layers > 1) return; const was = d.pos, lap = d.lap; carry = Math.min(0.1, carry + dt); while (carry >= 1 / 120) { carry -= 1 / 120; pilot.step(d); d.step(1 / 120); } d.buttons = 3; if (d.lap > 7) d.lap = d.lap % 2; if (d.stride > 14) d.stride = 14;
    for (const n of d.news) { if (n.what === 'milk') { const p = ring.at(n.cell, 0.85); s.fx.burst({ look: 'star', speed: [60, 200], size: [16, 0], gravity: 260, count: 5, color: '#ffffff' }, p.x, p.y + 50); } if (n.what === 'spring') fly = [d.pos, d.pos + 2.5]; } d.news.length = 0; if (lap !== d.lap) { fly = fly && [fly[0] - CELLS, fly[1] - CELLS]; pilot.forget(); } if (fly && d.pos > fly[1]) fly = null;
    const t = d.time - d.jumped, k = fly ? (d.pos - fly[0]) / (fly[1] - fly[0]) : t / d.airs, up = fly ? 480 * k * (1 - k) : d.airborne ? 4 * (d.airs > AIR ? 98 : 78) * k * (1 - k) : 0; ring.pos = d.pos; ring.lap = d.lap; ring.cells = d.cells; ring.turn(); nico.show(up > 0 ? 'jump' : d.low ? 'slide' : 'run', Math.max(0, up), Math.max(0, d.pos - was), d.stride, dt);
  });
  return { ring, set: (c) => { const p = d.pos; d = new Day(1e9, { slack: 0.05, buttons: 3, many: 3, pads: false }, []); d.cells = c; d.pos = p; pilot.forget(); fly = null; } };
}
const roadOf = (i: number): (Thing | null)[] => { const c: (Thing | null)[] = Array(CELLS).fill(null); for (const [k, n] of VILLAGES[i].has) c[n - 1] = k; return c; };

export function title(s: Stage): void {
  const { ctx } = s, saved = load(ctx), fresh = !saved.days, roads = saved.roads.filter(Boolean); music(ctx, 'title', 0.45); s.pic('sky-1', 0, 0, -30); s.pic('sun', 430, 110, -24); s.pic('cloud', -420, 250, -23);
  stroll(s, roads.length ? roads[saved.days % roads.length] : roadOf(11)); const size = s.lang === 0 ? 104 : 116; s.sign(s.say('title'), 0, 268, size, { color: C.cream, outline: { color: C.ink, width: 16 }, layer: 45, fit: 900 });
  const sub = s.say('sub'), w = Math.min(900, wide(sub) * 30 + 70); s.face('tag', 0, 176, w, 56, 42); s.text(sub, 0, 177, 30, { layer: 43, color: C.sun, fit: w - 30 });
  s.button({ x: 0, y: 18, w: 440, h: 124, label: s.say(fresh ? 'go' : 'on'), id: 'go', size: 54, layer: 46, go: () => (fresh ? ctx.goto('day', { v: 0 }) : ctx.goto('map')) }); s.button({ x: 0, y: -98, w: 300, h: 80, label: s.say('help'), kind: 'quiet', id: 'help', size: 34, layer: 46, go: () => helpSheet(s) }); s.focus('go'); ahead(s, [...THINGPICS.slice(0, 7), 'sky-2', 'table']);
}

const NEWS: Thing[] = ['wall', 'line', 'flower', 'school', 'dog', 'mill', 'bakery', 'spring', 'geese', 'clock', 'barn', 'crate'];
export function map(s: Stage, data: unknown): void {
  const { ctx } = s, saved = load(ctx), q = (data ?? {}) as { at?: number; open?: boolean; endless?: boolean }; music(ctx, 'title', 0.4); s.pic('table', 0, 0, -30); s.scope.back = () => ctx.goto('title'); s.button({ x: -582, y: 304, w: 84, h: 78, icon: 'i-back', kind: 'round', id: 'back', go: () => ctx.goto('title') }); s.sign(s.say('toMap'), 0, 304, 56, { fit: 420 });
  s.face('tag', 500, 304, 210, 62, 42); s.pic('i-mark', 428, 304, 43, { w: 44 }); s.text(String(saved.stamps), 516, 305, 34, { layer: 43, color: C.sun });
  VILLAGES.forEach((_, i) => {
    const x = -500 + (i % 6) * 200, y = i < 6 ? 142 : -62, open = isOpen(saved, i), cap = saved.cap[i] ?? 0; s.pic('mini', x, y, 2); const p = s.pic(ICON[NEWS[i]], x, y + 34, 4, artFit(NEWS[i], 104, 84)); if (!open) p.alpha = 0.3;
    s.face(open ? 'jump' : 'quiet', x - 62, y - 26, 48, 44, 5); s.text(String(i + 1), x - 62, y - 23, 28, { layer: 6, font: 'sign', color: open ? C.cream : SOFT }); if (cap) s.pic(['', 'cap-done', 'cap-silver', 'cap-gold'][cap], x + 62, y - 26, 6, { w: 48 }); s.text(VILLAGENAMES[i][s.lang], x, y - 74, 27, { layer: 6, fit: 190, color: open ? C.ink : '#a8804e' });
    if (open && !cap) { const h = s.pic('i-hand', x + 34, y + 10, 8, { w: 48 }); s.each(() => { h.y = y + 8 + Math.sin(s.now * 4) * 7; }); } s.hot({ x, y, w: 190, h: 176, id: 'v' + i, go: () => { if (!open) { hear(ctx, 'nope'); say(s, s.say('locked')); return; } hear(ctx, 'tap'); villageSheet(s, saved, i); } });
  });
  const can = WARES.find((w) => !saved.wares.includes(w.id)), rich = !!can && saved.stamps >= can.price; s.button({ x: -390, y: -268, w: 300, h: 92, label: s.say('shop'), icon: 'i-shop', kind: rich ? 'gold' : 'quiet', id: 'shop', size: 36, go: () => shopSheet(s, saved) }); s.button({ x: -60, y: -268, w: 300, h: 92, label: s.say('album'), icon: 'i-book', kind: 'quiet', id: 'album', size: 36, go: () => (saved.roads.some(Boolean) ? ctx.goto('album') : say(s, s.say('albumNo'))) });
  s.button({ x: 335, y: -268, w: 430, h: 92, label: s.say('endless'), icon: 'i-lap', kind: saved.cap[11] ? 'main' : 'quiet', id: 'endless', size: 36, go: () => (saved.cap[11] ? endlessSheet(s, saved) : (hear(ctx, 'nope'), say(s, s.say('endLock')))) });
  const next = VILLAGES.findIndex((_, i) => isOpen(saved, i) && !saved.cap[i]), at = Math.min(11, q.at ?? (next < 0 ? saved.at : next)); s.focus('v' + at); if (q.endless) endlessSheet(s, saved); else if (q.open && isOpen(saved, at)) villageSheet(s, saved, at); ahead(s, ['sky-1', 'sky-2', 'sky-3', 'disc', ...THINGPICS, 'nico-stand', 'nico-cheer', 'per', 'peg', 'shoe', 'home-0', 'home-1', 'home-per', 'tree', 'bush', 'daisy', 'i-jump', 'i-slide', 'i-pause']);
}

function villageSheet(s: Stage, saved: Saved, i: number): void {
  const { ctx } = s, v = VILLAGES[i], o = s.open({ w: 760, h: 560, back: () => o.close() }), h = halted(ctx), going = !!h && h.v === i && h.lap > 0; s.button({ x: 322, y: 226, w: 80, h: 74, icon: 'i-back', kind: 'round', id: 'x', go: () => o.close() }); s.sign(`${i + 1}  ${VILLAGENAMES[i][s.lang]}`, -20, 220, 48, { layer: 44, fit: 520 });
  s.pic('i-lap', -190, 158, 44, { w: 44 }); s.text(s.say('laps', v.laps), -100, 158, 32, { layer: 44 }); s.pic('bottle', 70, 158, 44, { w: 28 }); s.text(s.say('need', v.goal), 164, 158, 32, { layer: 44 });
  const kinds = NAMES.filter((k) => v.has.some(([q]) => q === k)), n = kinds.length, step = Math.min(126, 640 / n); s.face('soft', 0, 48, 680, 146, 43); kinds.forEach((k, j) => { const x = (j - (n - 1) / 2) * step; s.pic(ICON[k], x, 66, 44, artFit(k, step - 16, 84)); s.text('×' + v.has.filter(([q]) => q === k).length, x, 0, 27, { layer: 45, color: SOFT }); });
  const cap = saved.cap[i] ?? 0; (['cap-done', 'cap-silver', 'cap-gold'] as const).forEach((c, j) => { const x = (j - 1) * 216, need = j === 0 ? v.goal : Math.ceil(v.goal * (j === 1 ? SILVER : gold(i))); s.pic(cap > j ? c : 'cap', x - 46, -66, 44, { w: 58 }); s.text(String(need), x + 30, -66, 31, { layer: 44, color: cap > j ? C.ink : SOFT }); });
  if (saved.best[i]) s.text(s.say('got2', fix(saved.best[i])), 0, -118, 27, { layer: 44, color: '#9a5a10' });
  if (going) { s.button({ x: -150, y: -200, w: 380, h: 96, label: s.say('resume', h!.lap + 1), id: 'resume', size: 34, go: () => ctx.goto('day', { v: i, go: true }) }); s.button({ x: 190, y: -200, w: 270, h: 84, label: s.say('restart'), kind: 'quiet', id: 'start', size: 28, go: () => ctx.goto('day', { v: i }) }); s.focus('resume'); } else { s.button({ x: 0, y: -200, w: 400, h: 104, label: s.say('start'), id: 'start', size: 46, go: () => ctx.goto('day', { v: i }) }); s.focus('start'); }
}
function endlessSheet(s: Stage, saved: Saved): void {
  const { ctx } = s, h = halted(ctx), going = !!h && h.v < 0 && h.lap > 0, o = s.open({ w: 760, h: 480, back: () => o.close() }); s.button({ x: 322, y: 186, w: 80, h: 74, icon: 'i-back', kind: 'round', id: 'x', go: () => o.close() }); s.sign(s.say('endless'), -20, 180, 48, { layer: 44, fit: 520 }); s.text(fold(s.say('endSub'), 30, 640), 0, 82, 30, { layer: 44 }); if (saved.endLap) s.text(s.say('endBest', saved.endLap, fix(saved.endMilk)), 0, -24, 30, { layer: 44, color: '#9a5a10' });
  if (going) { s.button({ x: -150, y: -140, w: 380, h: 96, label: s.say('resume', h!.lap + 1), id: 'start', size: 34, go: () => ctx.goto('day', { v: -1, go: true }) }); s.button({ x: 190, y: -140, w: 270, h: 84, label: s.say('restart'), kind: 'quiet', id: 're', size: 28, go: () => ctx.goto('day', { v: -1 }) }); } else s.button({ x: 0, y: -140, w: 400, h: 104, label: s.say('start'), id: 'start', size: 46, go: () => ctx.goto('day', { v: -1 }) }); s.focus('start');
}
function shopSheet(s: Stage, saved: Saved): void {
  const { ctx } = s, shut = (): void => { o.close(); ctx.goto('map', { at: saved.at }); }, o = s.open({ w: 1200, h: 660, back: shut }), made: Made = []; s.sign(s.say('shop'), -430, 278, 50, { layer: 44 }); s.text(s.say('shopSub'), 40, 278, 28, { layer: 44, color: SOFT, fit: 640 }); s.button({ x: 544, y: 274, w: 80, h: 74, icon: 'i-back', kind: 'round', id: 'x', go: shut });
  const draw = (at?: string): void => { wipe(made); const next = WARES.findIndex((w) => !saved.wares.includes(w.id)); made.push(s.pic('i-mark', 392, 278, 43, { w: 40 }), s.text(String(saved.stamps), 446, 279, 32, { layer: 44 }));
    WARES.forEach(({ id, price }, i) => { const x = -429 + (i % 4) * 286, y = i < 4 ? 98 : -186, have = saved.wares.includes(id), now = i === next, [n, t] = WARENAMES[id]; made.push(s.face(have ? 'soft' : now ? 'on' : 'card', x, y, 274, 266, 42)); const p = s.pic('w-' + id, x, y + 76, 43, { w: 100 }); if (!have && !now) p.alpha = 0.45; made.push(p, s.text(n[s.lang], x, y + 14, 30, { layer: 44, fit: 250 }), s.text(fold(t[s.lang], 25, 246), x, y - 38, 25, { layer: 44, color: SOFT })); if (have) made.push(s.text(s.say('bought'), x, y - 100, 27, { layer: 44, color: C.moss })); else made.push(s.pic('i-mark', x - 34, y - 100, 44, { w: 36 }), s.text(String(price), x + 18, y - 100, 30, { layer: 44 }));
      s.scope.hots = s.scope.hots.filter((q) => q.id !== id); s.hot({ x, y, w: 274, h: 266, id, go: () => { if (have) return; if (!now) { hear(ctx, 'nope'); say(s, s.say('later')); return; } if (saved.stamps < price) { hear(ctx, 'nope'); say(s, s.say('poor', price - saved.stamps)); return; } saved.stamps -= price; saved.wares.push(id); store(ctx, saved); hear(ctx, 'buy'); s.fx.burst('confetti', x, y); draw(id); } }); }); if (at) s.focus(at); };
  draw(WARES.find((w) => !saved.wares.includes(w.id))?.id ?? 'shoes');
}

export function album(s: Stage): void {
  const { ctx } = s, saved = load(ctx), list = VILLAGES.map((_, i) => i).filter((i) => saved.roads[i]); let at = Math.max(0, list.indexOf(saved.at)); if (!list.length) { ctx.goto('map'); return; } music(ctx, 'title', 0.4); s.pic('sky-2', 0, 0, -30); s.pic('sun', 380, 200, -24); const w = stroll(s, saved.roads[list[at]]); const name = s.sign('', 0, 306, 54, { layer: 45, color: C.cream, outline: { color: C.ink, width: 10 } }); s.face('tag', 0, 246, 320, 52, 42); const milk = s.text('', 0, 247, 30, { layer: 43, color: C.sun });
  const show = (by: number): void => { at = (at + by + list.length) % list.length; const i = list[at]; name.setText(` ${i + 1}  ${VILLAGENAMES[i][s.lang]} `); milk.setText(s.say('got2', fix(saved.best[i]))); if (by) { hear(ctx, 'tap'); w.set(saved.roads[i]); } }; show(0);
  s.scope.back = () => ctx.goto('map'); s.button({ x: -582, y: 304, w: 84, h: 78, icon: 'i-back', kind: 'round', id: 'back', go: () => ctx.goto('map') }); s.button({ x: -140, y: -20, w: 130, h: 100, icon: 'i-back', kind: 'quiet', id: 'l', layer: 46, quiet: true, go: () => show(-1) }); s.button({ x: 140, y: -20, w: 130, h: 100, icon: 'i-next', kind: 'quiet', id: 'r', layer: 46, quiet: true, go: () => show(1) }); s.focus('r');
}

export function helpSheet(s: Stage): void {
  let page = 0; const o = s.open({ w: 900, h: 620, back: () => o.close() }), made: Made = [], n = HELP.length + 1; s.sign(s.say('help'), 0, 256, 48, { layer: 44, fit: 500 }); s.button({ x: 390, y: 256, w: 80, h: 74, icon: 'i-back', kind: 'round', id: 'x', go: () => o.close() }); const next = s.button({ x: 0, y: -240, w: 300, h: 92, label: `1 / ${n}`, id: 'next', size: 40, go: () => { if (page >= n - 1) { o.close(); return; } page++; draw(); } });
  const draw = (): void => { wipe(made); next.set(`${page + 1} / ${n}`); const kind = HELP[page]?.[1] ?? 'keys', t = HELP[page]?.[0][s.lang] ?? WORDS.keys[s.lang]; made.push(s.text(t.split('\n').map((q) => fold(q, 31, 780)).join('\n'), 0, kind === 'keys' ? 30 : -104, 31, { layer: 44 })); if (kind === 'keys') return; made.push(s.face('soft', 0, 104, 800, 210, 42));
    const p = (a: string, x: number, y: number, w?: number, l = 43, angle = 0): void => { made.push(s.pic(a, x, y, l, { ...(w ? { w } : {}), angle })); }, bead = (x: number, y: number, m: number): void => { for (let i = 0; i < m; i++) p(i % 4 === 3 ? 'bead-red' : 'bead', x - i * 15, y + Math.sin(i) * 3, 20, 44); };
    if (kind === 'run') { p('nico-jump', -230, 120, 140); p('p-wall', -230, 34, 66); p('nico-slide', 180, 78, 150); p('p-pole', 100, 104, 26); p('p-pole', 280, 104, 26); p('p-cloth-0', 160, 150, 58); p('p-cloth-1', 220, 150, 58); } if (kind === 'put') { p('mini', 120, 80, 320); p('crate', 60, 124, 76); p('p-wall', 190, 70, 60); p('peg-on', 120, 34, 84); p('i-hand', 150, 14, 62, 45); p('per', -260, 104, 150); p('p-goose', -150, 110, 90); } if (kind === 'beads') { p('p-wall', -300, 60, 66); p('p-puddle', -160, 40, 130); p('nico-0', 40, 100, 140); bead(22, 122, 9); p('crate', 230, 104, 120); for (let i = 0; i < 4; i++) p('bottle', 310 + i * 22, 70, 26, 44); } if (kind === 'trip') { p('nico-trip', -200, 104, 150); p('p-wall', -110, 60, 66); for (let i = 0; i < 3; i++) p(i < 2 ? 'button' : 'button-off', 90 + i * 76, 130, 60); p('i-lap', 166, 56, 70); }
  }; draw(); s.focus('next');
}

export function ending(s: Stage): void {
  const { ctx } = s, saved = load(ctx); music(ctx, 'title', 0.5); s.pic('sky-2', 0, 0, -30); const sun = s.pic('sun', 380, 40, -24); void s.run(6, (k) => { sun.y = 40 + 180 * k; }, inOut); const w = stroll(s, saved.roads[11] ?? roadOf(11)); let words: Actor[] = [];
  const tell = (t: string, who: string): void => { for (const a of words) a.kill(); const q = fold(t, 32, 700), rows = q.split('\n').length; words = [s.face('say', 40, 258, 860, 60 + rows * 38, 50), s.pic(who, -340, 262, 51, { w: who === 'per' ? 96 : 104 }), s.text(q, 80, 259, 32, { layer: 51 })]; }, press = (label: string): Promise<void> => new Promise((done) => { const b = s.button({ x: 0, y: -4, w: 380, h: 104, label, id: 'go', size: 42, layer: 52, go: () => { b.remove(); done(); } }); s.focus('go'); });
  void (async () => { await s.wait(1); tell(s.say('e1'), 'nico-stand'); hear(ctx, 'won'); await s.wait(1.4); await press(s.say('goOn')); tell(s.say('e2'), 'nico-stand'); await s.wait(1.2); await press(s.say('goOn')); tell(s.say('e3'), 'per'); await s.wait(1.2); await press(s.say('goOn')); await s.run(0.8, (k) => { w.ring.middle = 1 - k; }); await s.run(0.8, (k) => { w.ring.middle = k; }); tell(s.say('fin'), 'nico-cheer'); s.fx.burst('confetti', 0, 100); hear(ctx, 'chime'); await press(s.say('toMap')); saved.ended = true; store(ctx, saved); ctx.goto('map', { endless: true }); })();
}
