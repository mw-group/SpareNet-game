// Front page with a run that never ends, the paper fan of streets, the shop, the help.
import type { Actor } from '../../../engine/api/core';
import { fold, type Btn, type Stage } from './kit';
import { gearOf, Run, STREETS, WARES, type Case, type Street } from './rules';
import { hear, music } from './sounds';
import { allRung, homeRung, isOpen, load, Pim, store, Town } from './view';
import { END, HELP, STREET } from './words';

const WARE: Record<string, [string, string, string]> = { bag1: ['bag1', 'bag1Do', 'i-bag1'], heavy: ['heavy1', 'heavyDo', 'i-heavy'], tall: ['tall', 'tallDo', 'i-tall'], hand: ['hand', 'handDo', 'i-hand'], wedge: ['wedge', 'wedgeDo', 'i-wedge'], bag2: ['bag2', 'bag2Do', 'i-bag2'], lead: ['lead1', 'leadDo', 'i-lead'] };

export function title(s: Stage): void {
  const { ctx } = s, saved = load(ctx);
  music(ctx, 'festival', 0.42);
  // Pim runs for ever, the dominoes behind her for ever.
  const street: Street = { n: 1, long: 1e6, bag: 1e6, spare: 0, close: 0, things: [], slopes: [], home: false, endless: true };
  const run = new Run(street), town = new Town(s, street, 1); town.marks = false; town.base = -190;
  let left = 0, last = 0;
  const go = (dt: number): void => { left += dt; while (left > 1 / 60) { left -= 1 / 60; if (run.x - last >= (run.front < 0 ? 2 : 2 + Math.sin(run.x * 0.21) * 0.35)) { if (run.stand()) { last = run.x; town.pim.placing = 1; } } run.step(1 / 60); } };
  go(9);
  s.each((dt) => { if (s.layers > 1) return; go(Math.min(dt, 0.1)); town.span = 17; town.S = 1280 / 17; town.cx = run.x - 1.2; town.draw(run, dt); });
  const veil = s.keep(ctx.world.spawn({ x: 0, y: 238, layer: 36, shape: { kind: 'rect', width: 1400, height: 250, color: '#22395a' } })); veil.alpha = 0.86;
  s.sign(s.say('title'), 0, 268, s.lang === 0 ? 100 : 112, { layer: 40, color: '#f6ecd6', fit: 1180 });
  s.text(s.say('sub'), 0, 166, 30, { layer: 40, color: '#f4bd45', fit: 1100 });
  s.button({ x: 0, y: -290, w: 420, h: 116, label: s.say('run'), id: 'run', size: 50, kind: 'gold', go: () => { if (!saved.stamps.length) ctx.goto('play', { street: 0 }); else ctx.goto('map', { at: saved.at, home: saved.home }); } });
  s.button({ x: 440, y: -290, w: 330, h: 88, label: s.say('help'), kind: 'quiet', id: 'help', size: 30, go: () => helpSheet(s) });
  if (saved.stamps.length) s.button({ x: -440, y: -290, w: 330, h: 88, label: s.say('shop'), icon: 'i-shop', kind: 'quiet', id: 'shop', size: 30, go: () => shopSheet(s) });
  s.focus('run');
}

export function helpSheet(s: Stage): void {
  const o = s.open({ w: 1120, h: 640, back: () => o.close() });
  s.sign(s.say('help'), 0, 262, 44, { layer: 43 });
  const pics: [string, number][] = [['pim-body', 78], ['arc', 84], ['domino-3', 24], ['domino-4', 24]];
  HELP.forEach((l, i) => { const y = 172 - i * 112; s.face('card', 0, y, 1040, 102, 2); if (i === 2) for (const k of [-16, 4, 24]) s.pic('domino-3', -452 + k, y, 43, { w: 15 }); else if (i === 3) { s.pic('door', -470, y, 43, { w: 36 }); s.pic('domino-2', -432, y, 43, { w: 17 }); } else s.pic(pics[i][0], -452, y, 43, { w: pics[i][1] * (i ? 1 : 0.76) }); s.text(fold(l[s.lang], 26, 860), -390, y, 26, { align: 'left', layer: 43 }); });
  s.button({ x: 0, y: -268, w: 300, h: 78, label: s.say('close'), id: 'close', size: 32, go: () => o.close() });
  s.focus('close');
}

export function shopSheet(s: Stage, after?: () => void): void {
  const { ctx } = s, saved = load(ctx);
  const o = s.open({ w: 1060, h: 640, back: () => { o.close(); after?.(); } });
  s.sign(s.say('shop'), -470, 252, 50, { align: 'left', layer: 43 }); s.text(s.say('shopSub'), -470, 200, 24, { align: 'left', layer: 43, color: '#3b5674', fit: 640 });
  s.pic('i-coin', 330, 246, 43, { w: 60 }); s.sign(String(saved.coins), 372, 246, 46, { align: 'left', layer: 43 });
  const next = WARES.find((w) => !saved.own.includes(w.id));
  if (next) {
    const [name, does, icon] = WARE[next.id];
    s.face('card', 0, 40, 980, 230, 2); s.pic(icon, -370, 40, 43, { w: 170 });
    s.sign(s.say(name), -250, 98, 46, { align: 'left', layer: 43, fit: 400 }); s.text(fold(s.say(does), 28, 420), -250, 14, 28, { align: 'left', layer: 43 });
    s.pic('i-coin', 280, 98, 43, { w: 48 }); s.sign(String(next.price), 314, 98, 42, { align: 'left', layer: 43 });
    s.button({ x: 330, y: 0, w: 270, h: 100, label: s.say('buy'), kind: 'gold', id: 'buy', size: 40, off: saved.coins < next.price, quiet: true, go: () => { saved.coins -= next.price; saved.own.push(next.id); store(ctx, saved); hear(ctx, 'coin'); o.close(); shopSheet(s, after); } });
    const then = WARES[WARES.indexOf(next) + 1]; if (then) s.text(s.say('after', s.say(WARE[then.id][0])) + `  ${then.price}`, 470, -104, 24, { align: 'right', layer: 43, color: '#3b5674' });
  } else s.sign(s.say('soldOut'), 0, 40, 38, { layer: 43, fit: 900 });
  if (saved.own.length) s.text(s.say('have'), -470, -104, 26, { align: 'left', layer: 43 });
  saved.own.forEach((id, i) => { const x = -424 + i * 141; s.face('card', x, -176, 130, 100, 2); s.pic(WARE[id][2], x, -176, 43, { w: 78 }); });
  s.button({ x: 0, y: -272, w: 300, h: 78, label: s.say('close'), kind: 'main', id: 'close', size: 32, go: () => { o.close(); after?.(); } });
  s.focus(next && saved.coins >= next.price ? 'buy' : 'close');
}

/** The end: twelve bells one after the other, then the way home. */
export function finale(s: Stage): void {
  const { ctx } = s;
  s.pic('sky-3', 0, 0, -30); s.pic('far', 0, -90, -26); s.pic('tower', 0, 20, -10, { w: 250 });
  for (let i = 0; i < 5; i++) s.pic('road', (i - 2) * 430, -420, 0, { w: 436 });
  const o = s.pic('ode-stand', -190, -128, 12, { w: 112 }), pim = new Pim(s, 20); void o;
  s.each(() => { pim.pose(196, -216, 1.02, s.now, 0, true, rings > 0); pim.face('glad'); });
  let rings = 0;
  s.face('tag', 0, 306, 1140, 84, 40); s.text(fold(END[s.lang], 28, 1100), 0, 306, 28, { layer: 41, color: '#f6ecd6', fit: 1100 });
  const all = Array.from({ length: 12 }, (_, i) => { const k = i < 6 ? i : i + 1.4, x = -600 + k * 97, y = 190 - Math.sin((k / 12.4) * Math.PI) * 46; return s.pic('bell', x, y, 30, { w: 74, alpha: 0.4 }); });
  const go = async (): Promise<void> => {
    await s.wait(1);
    for (let i = 0; i < 12; i++) { rings++; hear(ctx, 'bell', { volume: 0.55, rate: 0.8 + i * 0.045 }); const a = all[i]; a.alpha = 1; const t0 = s.now; s.each(() => { a.angle = Math.sin((s.now - t0) * 9) * 22 * Math.max(0.12, 1 - (s.now - t0) / 3); }); s.fx.burst({ look: 'ring', count: 1, life: 0.9, size: [40, 190], color: '#f4bd45', alpha: [0.8, 0] }, a.x, a.y); s.fx.burst({ look: 'paper', count: 6, life: [1.2, 2.2], speed: [60, 200], angle: 270, spread: 120, gravity: 120, size: [14, 10], color: ['#f4bd45', '#f6ecd6', '#6d8fa1'], pickColor: true, spin: [90, 300], alpha: [1, 1, 0] }, a.x, a.y - 20); await s.wait(0.42); }
    await s.wait(0.6);
    s.button({ x: 0, y: -292, w: 460, h: 108, label: s.say('home'), icon: 'i-home', kind: 'gold', id: 'home', size: 42, go: () => ctx.goto('map', { at: 11, home: true, news: 'homeNews' }) });
    s.focus('home');
  };
  void go(); s.scope.back = () => ctx.goto('map', { at: 11, home: true });
}

export function map(s: Stage, data: unknown): void {
  const { ctx } = s, d = (data ?? {}) as { at?: number; home?: boolean; news?: string }, saved = load(ctx);
  music(ctx, 'festival', 0.36);
  let home = !!d.home && saved.ended, at = d.at ?? 0;
  if (d.at === undefined || !isOpen(saved, at, home)) { at = home ? 11 : 0; for (let i = 0; i < 12; i++) { const q = home ? 11 - i : i; if (isOpen(saved, q, home)) at = q; } }
  s.pic('sky-3', 0, 0, -30); s.pic('far', 0, -120, -26).alpha = 0.5;
  const CX = 0, CY = -262, fan: Actor[] = [], leafs: Actor[] = [], marks: Actor[][] = [];
  s.pic('fan-ribs', CX, CY + 110, 5);
  const turn = (i: number): number => 82.5 - i * 15, at2 = (i: number, r: number): [number, number] => { const a = (90 + turn(i)) / 57.2958; return [CX + Math.cos(a) * r, CY + Math.sin(a) * r]; };
  const state = (i: number): string => { const n = (home ? saved.blue : saved.stamps)[i]?.filter(Boolean).length ?? 0; return n === 3 ? 'leaf-full' : isOpen(saved, i, home) ? 'leaf-open' : 'leaf-shut'; };
  const paintFan = (): void => {
    for (const a of [...fan, ...leafs]) a.kill(); fan.length = leafs.length = 0;
    for (let i = 0; i < 12; i++) {
      const [x, y] = at2(i, 380), g = turn(i), open = isOpen(saved, i, home), mine: Actor[] = [];
      leafs.push(s.pic(state(i), x, y, 4, { angle: g }));
      const put = (name: string, r: number, w: number, alpha = 1): void => { const [a, b] = at2(i, r); mine.push(s.pic(name, a, b, 8, { w, angle: g * 0.9, alpha })); };
      const [nx, ny] = at2(i, 528); const t = s.text(String(i + 1), nx, ny, 32, { font: 'sign', layer: 8, color: open ? '#22395a' : '#5e7a8a' }); t.angle = g * 0.9; mine.push(t);
      if (open) { const row = (home ? saved.blue : saved.stamps)[i] ?? []; for (let k = 0; k < 3; k++) put(row[k] ? (home ? 'blue-' : 'stamp-') + k : 'stamp-none', 464 - k * 66, 60, row[k] ? 1 : 0.8); } else put('i-lock', 400, 44, 0.55);
      put('emblem-' + i, 264, 48, open ? 1 : 0.35); marks.push(mine); fan.push(...mine);
    }
  };
  paintFan();
  // The chosen street
  let card: Actor[] = [];
  const bits: Btn[] = [];
  const show = (): void => {
    for (const a of card) a.kill(); for (const b of bits.splice(0)) b.remove(); card = [];
    const st = STREETS[at], k = home ? null : saved.stamps[at];
    leafs.forEach((a, i) => { const on = i === at, [x, y] = at2(i, on ? 396 : 380); a.x = x; a.y = y; a.scaleX = a.scaleY = on ? 1.05 : 1; a.layer = on ? 6 : 4; });
    card.push(s.face('tag', 0, -164, 348, 116, 9), s.sign(STREET[at][s.lang], 0, -138, 38, { layer: 10, color: '#f6ecd6', fit: 340 }));
    if (home) card.push(s.text(s.say(saved.box + 'Do'), 0, -188, 24, { layer: 10, color: '#f4bd45', fit: 330 }));
    else { card.push(s.pic('stamp-1', -150, -190, 10, { w: 40 }), s.text(s.say('goalA', st.close.toFixed(1)), -124, -190, 24, { layer: 10, color: k?.[1] ? '#8aa3b0' : '#f6ecd6', align: 'left', fit: 120 }), s.pic('stamp-2', 28, -190, 10, { w: 40 }), s.text(s.say('goalB', st.spare), 54, -190, 24, { layer: 10, color: k?.[2] ? '#8aa3b0' : '#f6ecd6', align: 'left', fit: 120 })); }
    bits.push(s.button({ x: 0, y: -290, w: 340, h: 116, label: s.say('run'), kind: 'gold', id: 'run', size: 48, go: () => { saved.at = at; saved.home = home; store(ctx, saved); ctx.goto('play', { street: at, home }); } }));
    if (home) (['sunk', 'light', 'slow'] as Case[]).forEach((c, i) => bits.push(s.button({ x: -508 + i * 122, y: -290, w: 112, h: 104, icon: 'case-' + c, kind: c === saved.box ? 'gold' : 'quiet', id: c, size: 72, go: () => { saved.box = c; store(ctx, saved); show(); } })));
    else {
      bits.push(s.button({ x: -330, y: -290, w: 270, h: 96, label: s.say('shop'), icon: 'i-shop', kind: 'quiet', id: 'shop', size: 34, go: () => shopSheet(s, () => ctx.goto('map', { at, home })) }));
      if (saved.best[at]) bits.push(s.button({ x: -534, y: -290, w: 110, h: 96, icon: 'i-play', kind: 'quiet', id: 'watch', size: 54, go: () => ctx.goto('play', { street: at, replay: true }) }));
    }
  };
  show();
  const flip = saved.ended ? s.button({ x: -470, y: 292, w: 270, h: 84, label: s.say(home ? 'out' : 'home'), icon: home ? 'i-road' : 'i-home', kind: 'quiet', id: 'flip', size: 28, go: () => ctx.goto('map', { home: !home }) }) : null; void flip;
  if (allRung(saved) || saved.stamps.filter((a) => a?.[0]).length >= 3) { s.button({ x: 392, y: -290, w: 400, h: 96, label: s.say('long') + (saved.longBest ? `  ${saved.longBest}` : ''), icon: 'i-road', kind: 'quiet', id: 'long', size: 32, go: () => ctx.goto('play', { street: 0, endless: true }) }); }
  s.button({ x: saved.ended ? -588 + 24 : -564, y: saved.ended ? 200 : 292, w: 88, h: 80, icon: 'i-back', kind: 'round', id: 'title', go: () => ctx.goto('title') });
  s.face('tag', 508, 296, 210, 66, 9); s.pic('i-coin', 440, 296, 10, { w: 50 }); s.text(String(saved.coins), 522, 296, 36, { font: 'sign', color: '#f6ecd6', layer: 10 });
  const pick = (i: number): void => { if (i === at || i < 0 || i > 11) return; if (!isOpen(saved, i, home)) { hear(ctx, 'nope'); note(s.say('locked')); return; } at = i; hear(ctx, 'tap'); show(); s.focus('run'); };
  let sign: Actor[] = [];
  const note = (t: string): void => { for (const a of sign) a.kill(); sign = [s.face('tag', 0, 318, 620, 62, 60), s.text(t, 0, 318, 28, { layer: 61, color: '#f4bd45', fit: 590 })]; const all = sign; void s.wait(4).then(() => all.forEach((a) => a.kill())); };
  s.scope.free = (kind, x, y) => { if (kind !== 'down') return; const r = Math.hypot(x - CX, y - CY), a = Math.atan2(y - CY, x - CX) * 57.2958; if (r > 200 && r < 590 && a > 0 && a < 180) pick(Math.min(11, Math.floor((180 - a) / 15))); };
  s.scope.keys = (dx, dy) => { if (dx && (s.scope.at?.id === 'run' || !s.scope.at) && !dy) { let i = at + dx; while (i >= 0 && i < 12 && !isOpen(saved, i, home)) i += dx; if (i >= 0 && i < 12) { pick(i); return true; } } return false; };
  s.scope.back = () => ctx.goto('title');
  s.focus('run'); void homeRung; void gearOf;
  if (d.news) note(s.say(d.news));
}
