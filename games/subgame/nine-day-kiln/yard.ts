// The yard: one page where a firing is planned, burns, is opened and sold.
import type { Actor } from '../../../engine/api/core';
import { back, fold, wide, type Btn, type Stage } from './kit';
import { colOf, covered, fits, glazesOf, payOf, places, rowOf, shapesOf, TONE, TRIAL, type Baked, type Fire, type Glaze, type Kiln, type Load, type Shape } from './rules';
import { bookSheet, helpSheet, menuSheet, orderSheet, potSheet, pupilSheet, settleSheet, shopSheet, showSheet, trialSheet } from './sheets';
import { hear, music } from './sounds';
import { firesNow, giftDue, hasGift, kilnNow, load, priceNow, sealUp, store, takeOut, type Saved } from './state';
import { NAMES, TALK, TONES } from './words';

export const KY = 176;
export interface Cell { place: number; x: number; y: number; w: number; h: number; size: number; foot: number }
/** Where the places of a kiln are on the screen: the front on the left, the floor at the bottom. */
export function cells(k: Kiln, cx = 8, cy = KY, width = 608, height = 326): Cell[] {
  const w = width / k.cols, h = height / k.rows, size = Math.min(w * 1.02, h * 1.06, 164);
  return places(k).map((place) => { const x = cx - width / 2 + w * (colOf(place) + 0.5), foot = cy - height / 2 - 2 + h * rowOf(place) + 12; return { place, x, y: foot + size * 0.39, w, h, size, foot }; });
}
export const warm = (heat: number): number => (heat >= 1255 ? 0 : heat >= 1230 ? 1 : heat >= 1205 ? 2 : heat >= 1180 ? 3 : 4);
export const glazeWord: Record<Glaze, string> = { bare: 'bare', wood: 'woodG', iron: 'ironG', stone: 'stoneG' };
/** A pot on its place; a jar is taller than one level. */
export function potAt(s: Stage, c: Cell, shape: Shape, skin: string, layer: number): Actor { const jar = shape === 'jar', w = c.size * (jar ? Math.min(1.25, (c.h * 1.75) / c.size) : 1); return s.pic(`${shape}-${skin}`, c.x, jar ? c.foot + w * 1.485 * 0.5 - w * 0.02 : c.foot + w * 0.39, layer + (jar ? 0.3 : 0), { w }); }
export const span = (s: Stage, ms: number): string => { const q = Math.max(1, Math.ceil(ms / 1000)); return q < 90 ? s.say('sec', q) : q < 5400 ? s.say('min', Math.round(q / 60)) : s.say('hour', Math.floor(q / 3600), Math.round((q % 3600) / 60)); };

export function yard(s: Stage): void {
  const { ctx } = s, saved = load(ctx), now = (): number => Date.now(); store(ctx, saved); music(ctx, 'yard', 0.4);
  const again = (): void => ctx.goto('yard'), first = saved.n === 0;
  let plate: Actor[] = [], count = 0;
  s.pic('yard', 0, 0, -30);
  // ── The top: money, sheets
  s.button({ x: -308, y: 588, w: 88, h: 84, icon: 'i-menu', kind: 'round', id: 'menu', go: () => menuSheet(s) });
  s.face('tag', -150, 588, 200, 72, 5); s.pic('i-coin', -214, 588, 6, { w: 54 }); const money = s.text(String(saved.coins) + '  ', -178, 588, 38, { align: 'left', layer: 6, color: '#ffd98a' }); money.setText(String(saved.coins));
  if (!first) {
    const l: [string, string, () => void][] = [['i-shop', 'shop', () => shopSheet(s, again)], ['i-book', 'book', () => bookSheet(s, again)]]; if (saved.own.includes('rebuild')) l.push(['i-show', 'show', () => showSheet(s, again)]);
    l.forEach(([icon, id, go], i) => s.button({ x: 306 - (l.length - 1 - i) * 104, y: 588, w: 94, h: 84, icon, kind: 'round', id, size: 62, go }));
  }
  // ── The slips of paper
  const wide3 = saved.orders.length > 2, OW = wide3 ? 226 : 330;
  if (!first || saved.out) saved.orders.forEach((o, i) => {
    const x = (i - (saved.orders.length - 1) / 2) * (OW + 12), y = 476, w0 = o.want[0];
    s.button({ x, y, w: OW, h: 138, kind: 'slip', id: 'order' + i, go: () => orderSheet(s, i, again) });
    if (o.together) { o.want.forEach((w, k) => s.pic(`${w.shape}-${w.tone}`, x - 66 + k * 66, y + 20, 44, { w: 82 })); s.pic('i-coin', x - 34, y - 42, 44, { w: 34 }); s.text(String(payOf(o, saved.own)), x - 12, y - 42, 28, { align: 'left', layer: 44 }); return; }
    s.pic(`${w0.shape}-${w0.tone}`, x - OW / 2 + (wide3 ? 44 : 56), y + (wide3 ? -14 : 4), 44, { w: (wide3 ? 88 : 104) * (w0.shape === 'jar' ? 0.68 : 1) }); s.text(TONES[w0.tone][s.lang], wide3 ? x : x + 44, y + 38, 27, { layer: 44, fit: wide3 ? 206 : OW - 118 });
    s.text(`×${w0.n - w0.have}`, x + 44, y - 2, 30, { layer: 44, color: '#a03c24' }); s.pic('i-coin', x + 14, y - 40, 44, { w: 32 }); s.text(String(payOf(o, saved.own)), x + 36, y - 40, 27, { align: 'left', layer: 44 });
  });
  if (saved.out) opened(); else if (saved.burn) burning(); else plan();

  // ───────── Planning ─────────
  function plan(): void {
    const FIRES = firesNow(saved), k = kilnNow(saved), cs = cells(k), glazes = glazesOf(saved.own), gift = giftDue(saved), shapes: Shape[] = [...shapesOf(saved.own), ...(gift ? ['gift' as const] : [])];
    s.pic('chimney', 262, KY + 236, -2, { w: 92 }); s.pic('inside', 0, KY, 0);
    for (const c of cs) { if (rowOf(c.place) > 0) s.pic('shelf', c.x, c.foot - 10, 1, { w: c.w * 1.03, h: 20 }); if (saved.heat[c.place]) s.pic('spot-' + warm(saved.heat[c.place]), c.x, c.y - 6, 2, { w: c.w * 0.98, h: c.h * 0.95 }); }
    let glaze: Glaze = glazes[glazes.length - 1], shape: Shape = first ? 'cup' : 'bowl', brush: Fire = first ? 'pine' : 'hard'; const pots = new Map<number, Actor>(), holes = new Map<number, Actor>();
    const show = (p: number, pop = false): void => {
      pots.get(p)?.kill(); pots.delete(p); holes.get(p)?.kill(); holes.delete(p); const c = cs.find((q) => q.place === p)!, pot = saved.load[p];
      if (pot) { const a = potAt(s, c, pot.shape, 'wet-' + pot.glaze, 4); pots.set(p, a); if (pop) void s.run(0.22, (q) => { if (a.alive) a.scaleX = a.scaleY = 0.7 + 0.3 * q; }, back); }
      else if (!covered(saved.load, p)) holes.set(p, s.face('slot', c.x, c.y - 4, Math.round(c.w * 0.72), Math.round(c.h * 0.66), 3));
    };
    for (const p in saved.load) if (!cs.some((c) => c.place === +p) || !fits(k, saved.load, +p, saved.load[p].shape) || !glazes.includes(saved.load[p].glaze)) delete saved.load[p];
    cs.forEach((c) => show(c.place));
    const refresh = (): void => { const n = Object.keys(saved.load).length, days = saved.days.every(Boolean); why.visible = whyP.visible = !first; why.setText(!n ? s.say('noPots') : !days ? s.say('dayLeft') : `${s.say('wood', priceNow(saved))}`); sealB.enable(!!n && days); store(ctx, saved); guide(); };
    const put = (p: number, drag = false): boolean => {
      const had = saved.load[p], same = had && had.shape === shape && had.glaze === glaze; if (covered(saved.load, p)) { hear(ctx, 'nope'); return false; }
      if (same) { if (drag) return false; delete saved.load[p]; show(p); hear(ctx, 'lift'); refresh(); return false; }
      if (shape === 'jar') { if (rowOf(p) + 1 >= k.rows) { hear(ctx, 'nope'); note(s.say('jarNo')); return false; } const up = p + 1; delete saved.load[up]; }
      if (shape === 'gift') for (const q in saved.load) if (saved.load[q].shape === 'gift') { delete saved.load[q]; show(+q); }
      saved.load[p] = { shape, glaze }; show(p, true); if (rowOf(p) + 1 < k.rows) show(p + 1); hear(ctx, 'put'); refresh(); return true;
    };
    // The bench: glazes, then shapes
    const items: [string, () => boolean, () => void, string][] = [...(glazes.length > 1 ? glazes.map((g): [string, () => boolean, () => void, string] => ['cup-wet-' + g, () => glaze === g, () => { glaze = g; }, 'g-' + g]) : []), ...shapes.map((h): [string, () => boolean, () => void, string] => [h + '-wet-bare', () => shape === h, () => { shape = h; }, 's-' + h])];
    const BW = Math.min(104, 690 / items.length - 6), gap = items.length > glazes.length && glazes.length > 1 ? 14 : 0, total = items.length * (BW + 6) + gap; let bench: Btn[] = [];
    const benchUp = (): void => {
      if (first) return;
      for (const b of bench) b.remove(); bench = items.map(([pic, on, go, id], i) => { const x = -total / 2 + (BW + 6) * (i + 0.5) + (glazes.length > 1 && i >= glazes.length ? gap : 0); return s.button({ x, y: -92, w: BW, h: 92, icon: pic, kind: on() ? 'on' : 'quiet', id, size: Math.min(BW, 92) * (id === 's-jar' ? 0.66 : 1), go: () => { go(); benchUp(); s.focus(id); } }); });
      label.setText(`${s.say(glazeWord[glaze])}　${s.say(shape)}`);
    };
    if (!first) s.face('tag', 0, -162, 520, 40, 5); const label = s.text('　　　　　　　　　　', 0, -162, 25, { layer: 6, color: '#fbeed7' });
    // The nine days
    const DX = (i: number): number => (first ? (i - 7) * 166 : (i - 4) * 78), DY = first ? -190 : -238, DW = first ? 146 : 72, DH = first ? 156 : 88, open = first ? [6, 7, 8] : [0, 1, 2, 3, 4, 5, 6, 7, 8], fires: (Actor | null)[] = Array(9).fill(null) as null[];
    for (const i of open) s.face(i < 4 ? 'slot' : 'card', DX(i), DY, DW, DH, 5);
    const dayUp = (i: number, pop = false): void => { fires[i]?.kill(); fires[i] = null; const d = saved.days[i]; if (!d || !open.includes(i)) return; const a = s.pic('fire-' + d, DX(i), DY + 2, 7, { w: first ? 128 : 66 }); fires[i] = a; if (pop) void s.run(0.2, (q) => { if (a.alive) a.scaleX = a.scaleY = 0.6 + 0.4 * q; }, back); };
    for (let i = 0; i < 9; i++) dayUp(i);
    const setDay = (i: number, cycle: boolean): void => { const was = saved.days[i]; if (was === brush) { if (!cycle) return; brush = FIRES[(FIRES.indexOf(brush) + 1) % FIRES.length]; fireUp(); } saved.days[i] = brush; dayUp(i, true); hear(ctx, brush === 'rest' ? 'rest' : brush === 'shut' ? 'shut' : 'log'); refresh(); };
    // The four fires
    let fireB: { b: Btn; more: Actor[] }[] = [];
    const PIPS: Record<Fire, string[]> = { pine: ['p-heat', 'p-ash', 'p-ash', 'p-ash'], hard: ['p-heat', 'p-heat', 'p-ash'], shut: ['p-shut'], rest: ['p-cool'] };
    const fireUp = (): void => {
      for (const f of fireB) { f.b.remove(); f.more.forEach((a) => a.kill()); }
      if (first) { does.visible = false; return; }
      fireB = FIRES.map((f, i) => { const x = (i - (FIRES.length - 1) / 2) * 176, y = -356, b = s.button({ x, y, w: 168, h: 126, kind: brush === f ? 'on' : 'quiet', id: 'f-' + f, go: () => { brush = f; hear(ctx, 'tap'); fireUp(); s.focus('f-' + f); const e = saved.days.indexOf(null); if (e >= 0) setDay(e, false); } }); const pips = PIPS[f]; return { b, more: [s.pic('fire-' + f, x - 42, y + 20, 44, { w: 72 }), ...pips.map((p, q) => s.pic(p, x + 24 + (q % 2) * 32, y + 34 - Math.floor(q / 2) * 32, 44, { w: p === 'p-shut' ? 48 : 30 })), s.text(s.say(f), x, y - 38, 27, { layer: 44, font: 'sign', fit: 156 })] }; });
      does.setText(s.say(brush + 'Do'));
    };
    if (!first) s.face('tag', 0, -446, 700, 44, 5); const does = s.text(' '.repeat(60), 0, -446, 24, { layer: 6, color: '#fbeed7', width: 690, align: 'center' });
    const sealB = s.button({ x: 0, y: -521, w: 400, h: 92, label: s.say('seal'), id: 'seal', size: 46, quiet: true, go: () => seal() });
    const whyP = s.face('tag', 0, -594, 320, 40, 5), why = s.text('　　　　　　　　', 0, -594, 25, { layer: 6, color: '#ffd98a', width: 420, align: 'center' });
    if (!first) s.button({ x: -286, y: -521, w: 128, h: 92, icon: 'i-trial', kind: 'quiet', id: 'trial', size: 78, go: () => trialSheet(s, saved, again) });
    if (saved.own.includes('pupil')) s.button({ x: 286, y: -521, w: 128, h: 92, icon: 'i-pupil', kind: 'quiet', id: 'pupil', size: 78, go: () => pupilSheet(s, saved, again) });
    benchUp(); fireUp();
    // Keys walk over places and days like over buttons
    cs.forEach((c) => s.hot({ x: c.x, y: c.y, w: c.w - 6, h: c.h - 6, id: 'c' + c.place, go: () => put(c.place) }));
    for (const i of open) s.hot({ x: DX(i), y: DY, w: DW + 2, h: DH + 4, id: 'd' + i, go: () => setDay(i, true) });
    // A finger may also wipe over several places or days at once.
    let from = ''; const over = (x: number, y: number): string => { const c = cs.find((q) => Math.abs(x - q.x) < q.w / 2 && Math.abs(y - q.y) < q.h / 2); if (c) return 'c' + c.place; const i = open.find((q) => Math.abs(x - DX(q)) <= DW / 2 + 3); return Math.abs(y - DY) < DH / 2 + 6 && i !== undefined ? 'd' + i : ''; };
    const did = new Set<string>();
    s.each(() => {
      const p = ctx.input.pointer; if (s.layers > 1) return;
      if (p.pressed) { const h = [...s.scope.hots].reverse().find((q) => !q.dead && Math.abs(p.x - q.x) < q.w / 2 && Math.abs(p.y - q.y) < q.h / 2); from = over(p.x, p.y) || (h?.id?.startsWith('s-') || h?.id?.startsWith('g-') ? 'bench' : h?.id?.startsWith('f-') ? h.id : ''); did.clear(); did.add(from); if (from.startsWith('s-') || from === 'bench') h?.go(); if (h?.id?.startsWith('f-') && brush !== h.id.slice(2)) { brush = h.id.slice(2) as Fire; } }
      else if (p.down && from) { const o = over(p.x, p.y); if (o && !did.has(o)) { if (from[0] === 'c' || from[0] === 'd') { const f = from; if (f.length && !did.has('x')) { did.add('x'); if (f[0] === 'c' && o[0] === 'c' && !same(+f.slice(1))) put(+f.slice(1), true); if (f[0] === 'd' && o[0] === 'd') setDay(+f.slice(1), false); } } did.add(o); if (o[0] === 'c' && from[0] !== 'd' && from[0] !== 'f' && !same(+o.slice(1))) put(+o.slice(1), true); if (o[0] === 'd' && (from[0] === 'd' || from[0] === 'f')) setDay(+o.slice(1), false); } }
      else if (!p.down) from = '';
      for (let i = 0; i < FIRES.length; i++) if (ctx.input.pressed('n' + (i + 1))) { brush = FIRES[i]; fireUp(); const at = s.scope.at?.id; if (at?.[0] === 'd') setDay(+at.slice(1), false); }
      if (hand) { hand.x = aim[0] + 26; hand.y = aim[1] - 58 + Math.sin(s.now * 5) * 9; } if (halo) { halo.x = aim[0]; halo.y = aim[1]; halo.alpha = 0.55 + 0.3 * Math.sin(s.now * 5); }
    });
    const same = (p: number): boolean => { const q = saved.load[p]; return !!q && q.shape === shape && q.glaze === glaze; };
    // The first firing shows one thing after the other: a place, a day, the door.
    let hand: Actor | null = null, halo: Actor | null = null, aim: [number, number] = [0, 0], said = '';
    const guide = (): void => {
      if (!first) return; const free = cs.find((c) => !saved.load[c.place]), day0 = saved.days.indexOf(null), key = free ? 'firstPut' : day0 >= 0 ? 'firstDay' : 'firstSeal';
      aim = free ? [free.x, free.y] : day0 >= 0 ? [DX(day0), DY] : [0, -521]; if (!hand) { halo = s.pic('shine', 0, 0, 4, { w: 210 }); hand = s.pic('hand', 0, 0, 58, { w: 92 }); } halo!.layer = free ? 3.5 : 6; if (said !== key) { said = key; note(s.say(key), 99); }
    };
    if (!first && saved.n === 1 && !saved.told.includes('hot')) { saved.told.push('hot'); note(s.say('hotCool'), 6); }
    if (!first && saved.n === 2 && !saved.told.includes('shut')) { saved.told.push('shut'); note(s.say('shutNew'), 6); }
    if (gift && !hasGift(saved.load) && !saved.told.includes('mo' + saved.gifts.length)) { saved.told.push('mo' + saved.gifts.length); note(s.say('moComes'), 8); shape = 'gift'; benchUp(); }
    refresh(); s.focus(first ? '' : 'seal');
    function seal(): void {
      sealUp(saved); store(ctx, saved); hear(ctx, 'seal'); ctx.platform.event('level_start', { level: saved.n + 1 }); hand?.kill(); hand = null; halo?.kill(); halo = null;
      const o = s.open({ dim: 0 }), a = s.pic('outside', 0, KY, 1, { alpha: 0 }); void s.run(0.9, (q) => { a.alpha = q; a.y = KY + 40 * (1 - q); }).then(() => { o.close(); again(); });
    }
  }

  // ───────── Burning ─────────
  function burning(): void {
    const b = saved.burn!; s.pic('chimney', 262, KY + 236, -2, { w: 92 }); s.pic('outside', 0, KY, 0); const e = s.pic('ember', -262, KY - 150, 2, { w: 320 }), fl = [0, 1, 2].map((i) => s.pic('flame', -290 + i * 28, KY - 158, 3, { w: 60 }));
    let smokeT = 0, ready = false; const days = b.days.map((d, i) => { const x = (i - 4) * 78; s.face('slot', x, -110, 72, 88, 5); return s.pic('fire-' + d, x, -108, 7, { w: 66, alpha: 0.4 }); }), lamp = s.pic('shine', 0, -108, 6, { w: 150 });
    s.face('tag', 0, -206, 640, 64, 5); const line = s.text('　'.repeat(18), 0, -206, 30, { layer: 6, color: '#fbeed7', width: 640, align: 'center' });
    speak((saved.n + 1) % 3, Math.floor(saved.n / 3) % 3);
    const more: Btn[] = [];
    if (!first) more.push(s.button({ x: 0, y: -520, w: 480, h: 108, label: s.say('trial'), icon: 'i-trial', kind: 'quiet', id: 'trial', size: 34, go: () => trialSheet(s, saved, again) })); else s.text(fold(s.say('away'), 28, 600), 0, -500, 28, { layer: 6, color: '#fbeed7' });
    s.focus('trial');
    s.each((dt) => {
      const t = now(), k = Math.min(1, (t - b.start) / (b.end - b.start)), day = Math.min(8, Math.floor(k * 9));
      smokeT -= dt; if (smokeT <= 0 && (!ready || smokeT < -2)) { smokeT = ready ? 1.6 : b.days[day] === 'shut' ? 0.22 : 0.5; const a = s.pic('smoke', 262, KY + 330, -3, { w: 60 }); const dx = 40 + Math.sin(s.now) * 30; void s.run(3.2, (q) => { if (!a.alive) return; a.x = 262 + dx * q; a.y = KY + 330 + 190 * q; a.scaleX = a.scaleY = 0.6 + q * 1.3; a.alpha = 0.75 * (1 - q); }).then(() => a.kill()); }
      const power = ready ? 0.12 : b.days[day] === 'hard' ? 1.15 : b.days[day] === 'pine' ? 0.9 : b.days[day] === 'shut' ? 0.5 : 0.3;
      fl.forEach((a, i) => { a.scaleY = power * (0.86 + 0.16 * Math.sin(s.now * 5 + i * 2)); a.scaleX = 0.8 + 0.2 * power; a.y = KY - 186 + 40 * a.scaleY; }); e.alpha = Math.min(1, power) * (0.8 + 0.1 * Math.sin(s.now * 3));
      if (ready) return; days.forEach((a, i) => { a.alpha = i <= day ? 1 : 0.4; }); lamp.x = (day - 4) * 78;
      if (t >= b.end) { ready = true; lamp.visible = false; line.setText(s.say('ready')); hear(ctx, 'ready'); for (const m of more) m.remove(); const h = s.pic('shine', 0, -520, 41, { w: 620 }); s.each(() => { h.alpha = 0.5 + 0.25 * Math.sin(s.now * 3); }); s.button({ x: 0, y: -520, w: 470, h: 124, label: s.say('open'), id: 'open', size: 38, go: () => { takeOut(saved); store(ctx, saved); again(); } }); s.focus('open'); }
      else line.setText(s.say('burning', day + 1, span(s, b.end - t)));
    });
  }

  /** Somebody from the village with a word to say. */
  function speak(who: number, k: number): Actor[] { const t = TALK[who][k][s.lang]; return [s.pic('who-' + who, -262, -350, 6, { w: 150 }), s.face('slip2', 84, -344, 500, 178, 5), s.text(NAMES[who][s.lang], -140, -286, 26, { align: 'left', layer: 6, color: '#a03c24', font: 'sign' }), s.text(fold(t, 28, 385), -140, -352, 28, { align: 'left', layer: 6 })]; }

  // ───────── Opening ─────────
  function opened(): void {
    const o = saved.out!, k = o.kiln, cs = cells(k); s.pic('chimney', 262, KY + 236, -2, { w: 92 }); s.pic('inside', 0, KY, 0); for (const c of cs) if (rowOf(c.place) > 0) s.pic('shelf', c.x, c.foot - 10, 1, { w: c.w * 1.03, h: 20 });
    const load0: Load = {}; for (const b of o.baked) load0[b.place] = b;
    const W = 608 / k.cols, per = W > 140 ? 2 : 1, rows = 4, bh = 344 / rows; interface Brick { a: Actor; x: number; y: number; w: number; col: number; gone: boolean }
    const wall: Brick[] = [];
    for (let c = o.cleared; c < k.cols; c++) for (let r = 0; r < rows; r++) for (let i = 0; i < per; i++) { const w = W / per, x = 8 - 304 + W * c + w * (i + 0.5), y = KY - 166 + bh * (r + 0.5); wall.push({ a: s.pic('brick', x, y, 20 + r * 0.01, { w: w + 2, h: bh + 4 }), x, y, w, col: c, gone: false }); }
    const guest = wall.length ? speak(1, (saved.n + 1) % 3) : []; let line = Promise.resolve(), done = false; const loose = (): number => wall.find((b) => !b.gone)?.col ?? 99;
    const tip = wall.length ? s.face('tag', 0, -90, 660, 66, 5) : null, tipT = wall.length ? s.text(s.say('swipe'), 0, -90, 29, { layer: 6, color: '#fbeed7', fit: 640 }) : null; let hand: Actor | null = wall.length && saved.n < 3 ? s.pic('hand', 0, 0, 58, { w: 96 }) : null;
    const fall = (b: Brick): void => { b.gone = true; hand?.kill(); hand = null; hear(ctx, 'brick', { rate: 0.92 + (b.y - KY) / 1400 + b.col * 0.03 }); const vx = -60 - Math.random() * 120, a = b.a; a.layer = 50; void s.run(0.75, (t) => { if (!a.alive) return; a.x = b.x + vx * t; a.y = b.y + 60 * t - 900 * t * t; a.angle = -90 * t; a.alpha = t > 0.7 ? (1 - t) / 0.3 : 1; }, (t) => t).then(() => a.kill()); s.fx.burst({ look: 'smoke', count: 3, life: 0.5, speed: [20, 70], size: [18, 34], color: '#e0b090', alpha: [0.5, 0] }, b.x, b.y); if (!wall.some((q) => !q.gone && q.col === b.col)) line = line.then(() => reveal(b.col)); };
    const strike = (x: number, y: number): void => { const c = loose(), b = wall.find((q) => !q.gone && q.col === c && Math.abs(q.x - x) < q.w / 2 + 14 && Math.abs(q.y - y) < bh / 2 + 10); if (b) fall(b); };
    const tagOf = (b: Baked, c: Cell): void => { const t = b.tone === 'nameless' || b.tone === 'raw' ? '?' : TONES[b.tone][s.lang], size = 24, w = Math.min(c.w - 4, wide(t) * size + 22), rows2 = wide(t) * size + 14 > c.w ? 2 : 1; s.face('tag', c.x, c.foot - 4, Math.round(w), rows2 > 1 ? 58 : 34, 8); s.text(rows2 > 1 ? fold(t, size, c.w - 16) : t, c.x, c.foot - 3, size, { layer: 9, color: TONE[b.tone] ? '#fff3d6' : '#d9b8b0' }); };
    const placeOf = (b: Baked): Cell => cs.find((c) => c.place === b.place)!;
    const stand = (b: Baked): Actor => potAt(s, placeOf(b), b.shape, b.tone, 4);
    const newer = (b: Baked): boolean => !!TONE[b.tone] && !saved.seen.includes(b.tone);
    const told = new Set<string>();
    async function reveal(col: number): Promise<void> {
      const l = o.baked.filter((b) => colOf(b.place) === col).sort((a, b) => a.place - b.place);
      const pics = l.map((b) => { const a = stand(b); a.alpha = 0; return a; });
      for (let i = 0; i < l.length; i++) {
        const b = l[i], a = pics[i], c = placeOf(b), fresh = newer(b) && !told.has(b.tone); if (fresh) told.add(b.tone);
        if (fresh) { await s.wait(0.45); const h = s.pic('shine', c.x, c.y, 3, { w: 10 }); void s.run(1.2, (t) => { if (h.alive) { h.scaleX = h.scaleY = 26 * Math.min(1, t * 1.6); h.alpha = 1 - t * 0.65; } }); hear(ctx, 'fresh'); note(`${TONES[b.tone][s.lang]}　${s.say('newSeen')}`, 2.6); } else hear(ctx, b.tone === 'crack' ? 'crack' : TONE[b.tone] ? 'show' : 'dull', { rate: 0.95 + i * 0.05 });
        void s.run(0.35, (t) => { if (a.alive) { a.alpha = Math.min(1, t * 1.5); a.scaleX = a.scaleY = 0.8 + 0.2 * t; } }, back); await s.wait(fresh ? 1.1 : 0.32); tagOf(b, c);
      }
      saved.out!.cleared = col + 1; store(ctx, saved); if (col + 1 >= k.cols) finish();
    }
    o.baked.filter((b) => colOf(b.place) < o.cleared).forEach((b) => { stand(b); tagOf(b, placeOf(b)); });
    const finish = (): void => {
      if (done) return; done = true; tip?.kill(); tipT?.kill(); guest.forEach((a) => a.kill());
      o.baked.forEach((b) => { const c = placeOf(b); s.hot({ x: c.x, y: c.y, w: c.w - 6, h: c.h - 4, id: 'p' + b.place, go: () => potSheet(s, b, saved) }); });
      const near = o.baked.find((b) => b.hint) ?? o.baked[0]; if (near) { const c = near; s.button({ x: 0, y: -230, w: 640, h: 190, kind: 'slip', id: 'look', go: () => potSheet(s, c, saved) }); s.pic(`${c.shape}-${c.tone}`, -226, -226, 44, { w: 130, h: c.shape === 'jar' ? 193 : 130 }); s.sign(TONES[c.tone][s.lang], -138, -188, 34, { align: 'left', layer: 44 }); s.text(fold(hintText(s, c), 28, 400), -138, -252, 28, { align: 'left', layer: 44, color: '#a03c24' }); }
      s.button({ x: 0, y: -470, w: 440, h: 124, label: s.say('carry'), id: 'carry', size: 50, go: () => settleSheet(s, saved, again) }); s.focus('carry');
    };
    s.scope.free = (kind, x, y) => { if (kind === 'down' || (kind === 'move' && ctx.input.pointer.down)) strike(x, y); };
    s.scope.keys = (_, __, ok) => { if (done) return false; if (ok) { const c = loose(), b = wall.filter((q) => !q.gone && q.col === c).sort((p, q) => q.y - p.y)[0]; if (b) fall(b); } return true; };
    if (hand) s.each(() => { if (hand) { hand.x = 8 - 304 + W / 2 + 20; hand.y = KY + 20 + Math.sin(s.now * 3.4) * 120; } });
    if (o.cleared >= k.cols) finish();
  }

  // ── One line, on its own plate
  function note(t: string, seconds = 4): void { for (const a of plate) a.kill(); const f = fold(t, 30, 600), rows = f.split('\n').length, w = Math.min(690, Math.ceil((wide(f) * 30 + 64) / 20) * 20), y = 402 - (30 + rows * 40) / 2; plate = [s.face('tag', 0, y, w, 30 + rows * 40, 55), s.text(f, 0, y, 30, { layer: 56, color: '#ffe3a8' })]; const mine = ++count, all = plate; void s.wait(seconds).then(() => { if (mine === count) all.forEach((a) => a.kill()); }); }
  s.scope.back = () => ctx.goto('title');
  void helpSheet; void TRIAL;
}
export const hintText = (s: Stage, b: Baked): string => (b.tone === 'crack' ? s.say('crackWhy') : b.hint ? s.say(b.hint.what, b.hint.by, TONES[b.hint.tone][s.lang]) : s.say('sure'));
export type { Saved };
