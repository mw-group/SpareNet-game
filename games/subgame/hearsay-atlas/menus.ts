// The title, the two books of the atlas, and the sewing box.

import type { Ctx } from '../../../engine/api/core';
import { C, CLOTHS } from './art';
import { isleOf, L, Scene } from './common';
import { freshTrip } from './isle';
import { ISLES } from './isles';
import { BOOK2, endless, FRILL, FRILLS, THINGS, wrong, type Thing } from './rules';
import { hear } from './sounds';
import { Heap } from './stage';
import { ITEM } from './words';

const CARRY: Thing[] = ['shoes', 'snack', 'glass', 'boat'];

export function title(ctx: Ctx): void {
  const s = new Scene(ctx, 'quay'), { art, kept } = s, been = kept.done.length > 0 || !!kept.trip;
  const h = s.pic(art.get('title'), 0, -20, L.land); s.each(() => { h.angle = Math.sin(ctx.time.now * 0.5) * 0.7; });
  const name = s.word('title'), rows = s.wrapped(name, s.lang === 'en' ? 78 : 92, 700).split('\n'), size2 = s.lang === 'en' ? 78 : Math.min(100, 640 / name.length); s.sign(0, 480, s.lang === 'en' ? rows.join('\n') : name, size2, C.cream, L.hud, { line: '#0d1233', width: 18 }); s.sign(0, 480, s.lang === 'en' ? rows.join('\n') : name, size2, C.cream, L.hud + 1, { line: C.cream, width: s.lang === 'zh' ? 5 : 1 });
  const needle = s.pic(art.get('needle'), 210, 396, L.hud); needle.angle = -14;
  s.tag(0, -398, s.word('sub'), 27, L.hud, 'dark', 640);
  if (kept.trip) { s.button({ x: 0, y: -506, w: 460, h: 112, label: s.word('on'), kind: 'main', size: 42, layer: L.hud, tag: 'start', go: () => ctx.goto('isle') }); s.button({ x: 0, y: -598, w: 300, h: 68, label: s.word('atlas'), size: 27, layer: L.hud, tag: 'atlas', go: () => ctx.goto('atlas') }); }
  else s.button({ x: 0, y: -520, w: 460, h: 124, label: s.word('start'), kind: 'main', size: 42, layer: L.hud, tag: 'start', go: () => { if (been) ctx.goto('atlas'); else { kept.trip = { isle: 0, t: freshTrip(ISLES[0]) }; s.save(); ctx.goto('isle'); } } });
  s.lead('start'); s.warm(['land-p-0', 'land-h-0', 'land-w-0', 'land-s-0', 'who-boatman', 'who-tea', 'who-school', 'mark-bridge', 'mark-bell', 'mark-inn', 'mark-pier', 'walker']);
}

/** Goes to an isle, and asks first what comes along. */
async function goTo(s: Scene, n: number): Promise<void> {
  const { kept, ctx, art } = s;
  if (kept.trip?.isle === n) { ctx.goto('isle'); return; }
  if (n === 200 && !kept.moreIsle) { const wait = s.tag(0, 0, s.word('sewing'), 32, L.talk); s.deep++; kept.moreIsle = await endless(kept.more, () => s.wait(0.01)); s.save(); s.deep--; for (const a of wait) a.kill(); }
  const go = (items: Thing[]): void => { kept.carry = items; kept.trip = { isle: n, t: freshTrip(isleOf(kept, n), items) }; s.save(); ctx.goto('isle'); }, own = CARRY.filter((v) => kept.own.includes(v)); if (!own.length) { go([]); return; }
  const most = kept.own.includes('pocket') ? 2 : 1; let take = kept.carry.filter((v) => own.includes(v)).slice(0, most); const h = new Heap(), marks = new Heap(); s.deep++; h.add(s.box(0, 0, 1700, 1700, '#0b1030', L.shade)).alpha = 0.6; const high = 330 + own.length * 150; h.add(s.plate('button', 0, 20, 650, high, L.sheet)); const top = 20 + high / 2;
  h.add(s.sign(0, top - 62, s.nameOf(n), Math.min(44, 560 / Math.max(4, s.nameOf(n).length * (s.lang === 'en' ? 0.6 : 1))), '#c8452c', L.sheet + 1)); h.add(s.text(0, top - 114, s.word(most > 1 ? 'take2' : 'take'), 28, C.ink, L.sheet + 1));
  const show = (): void => { marks.clear(); own.forEach((v, i) => { const y = top - 210 - i * 150, on = take.includes(v); marks.add(s.button({ x: 0, y: y, w: 590, h: 142, kind: on ? 'gold' : 'dark', layer: L.sheet + 1, tag: 'take-' + v, go: () => { take = on ? take.filter((q) => q !== v) : [...take, v].slice(-most); hear(ctx, on ? 'back' : 'lay', { volume: 0.5 }); show(); } })); const ink = on ? C.ink : C.cream; marks.add(s.pic(art.get('thing-' + v), -224, y, L.sheet + 3, { width: 90, height: 90 })); marks.add(s.text(-160, y + 43, s.line(ITEM[v].name), 28, ink, L.sheet + 3, { align: 'left' })); marks.add(s.text(-160, y - 14, s.wrapped(s.line(ITEM[v].text), 23, 430), 23, ink, L.sheet + 3, { align: 'left' })); }); };
  show(); h.add(s.button({ x: 0, y: top - high + 66, w: 380, h: 96, label: s.word('go'), kind: 'main', size: 36, layer: L.sheet + 1, tag: 'ashore', go: () => go(take) })); s.lead('ashore'); const back = s.onBack; s.onBack = () => { h.clear(); marks.clear(); s.deep--; s.onBack = back; };
}
/** The head of a page, the borders, and the buttons at its foot. */
function frame(s: Scene, name: string): void {
  const { ctx, kept, art } = s; s.sign(0, 566, name, 50, C.cream, L.hud); s.button({ x: -306, y: 580, w: 82, h: 76, icon: art.get('left'), iconSize: 40, layer: L.hud, tag: 'title', go: () => ctx.goto('title') }); s.onBack = () => ctx.goto('title');
  s.pic(art.get('spool'), 250, 580, L.hud, { width: 58, height: 58 }); s.text(284, 580, String(kept.ink), 34, C.cream, L.hud, { align: 'left' }); if (kept.frills) { for (const y of [508, -500]) s.pic(art.frill((kept.frills - 1) % FRILLS), 0, y, L.land); }
}
const sealRow = (s: Scene, x: number, y: number, r: { quick: boolean; guess: boolean }, guess: boolean, k = 34): void => { const all = ['seal-whole', r.quick ? 'seal-quick' : 'seal-none', ...(guess ? [r.guess ? 'seal-guess' : 'seal-none'] : [])]; all.forEach((n, i) => s.pic(s.art.get(n), x + (i - (all.length - 1) / 2) * k, y, L.hud, { width: k, height: k })); };

export function atlas(ctx: Ctx): void {
  const s = new Scene(ctx, 'quay'), { art, kept } = s; frame(s, s.word('atlas'));
  const far = kept.done.length;
  for (let n = 0; n < 12; n++) {
    const x = -230 + n % 3 * 230, y = 392 - Math.floor(n / 3) * 238, done = kept.done[n], open = n <= far, here = kept.trip?.isle === n || !kept.trip && n === far; const ring = s.pic(art.get(open ? 'hoop' : 'hoop-shut'), x, y + 12, L.land, { width: 186, height: 190 });
    if (open) { s.pic(art.mini(String(n), ISLES[n].land, !!done), x, y + 12, L.land + 1, { width: 108, height: 108 }); if (done) sealRow(s, x, y - 60, done, wrong(ISLES[n]) > 0, 40); const name = s.nameOf(n); s.text(x, y - 102, s.wrapped(name, 23, 220), Math.min(25, 420 / Math.max(6, name.length * (s.lang === 'en' ? 0.55 : 1))), here ? C.gold : C.cream, L.hud);
      s.spot({ x: x, y: y + 14, w: 196, h: 190, layer: L.land, tag: 'isle' + n, alive: () => ring.alive, big: (k) => { ring.scaleX = ring.scaleY = 1 + 0.05 * k; }, go: () => { hear(ctx, 'tap', { volume: 0.5 }); void goTo(s, n); } }); if (here) s.each(() => { const k = 1.03 + Math.sin(ctx.time.now * 2.2) * 0.02; ring.scaleX = ring.scaleY = k; }); }
    else s.text(x, y + 12, String(n + 1), 40, C.dim, L.hud);
  }
  const two = far >= BOOK2; s.button({ x: -172, y: -566, w: 326, h: 100, label: s.word('second'), note: two ? undefined : s.word('shut2'), size: 32, off: !two, layer: L.hud, tag: 'second', go: () => ctx.goto('second') }); s.button({ x: 172, y: -566, w: 326, h: 100, label: s.word('basket'), kind: 'gold', size: 32, layer: L.hud, tag: 'basket', go: () => ctx.goto('basket') });
  s.lead('isle' + Math.min(11, kept.trip && kept.trip.isle < 12 ? kept.trip.isle : far)); s.warm(['who-shepherd', 'who-post', 'who-mender', 'who-keeper', 'who-watch', 'land-p-1', 'land-h-1', 'land-w-1', 'land-s-1']);
  if (far >= 12 && !kept.told.includes('end')) { kept.told.push('end'); s.save(); const h = new Heap(); s.deep++; h.add(s.box(0, 0, 1700, 1700, '#0b1030', L.shade)).alpha = 0.7; h.add(s.pic(art.get('who-master'), 0, 230, L.sheet, { width: 270, height: 270 })); for (const a of s.tag(0, -20, s.word('end1'), 32, L.sheet, 'button', 660)) h.add(a); h.add(s.button({ x: 0, y: -210, w: 360, h: 100, label: s.word('second'), kind: 'main', size: 36, layer: L.sheet, tag: 'on', go: () => ctx.goto('second') })); s.lead('on'); hear(ctx, 'whole', { volume: 0.6 }); }
}

export function second(ctx: Ctx): void {
  const s = new Scene(ctx, 'quay'), { art, kept } = s; frame(s, s.word('second')); s.onBack = () => ctx.goto('atlas');
  // The great picture, twenty scraps lie on it; pages of a kind open one after the other.
  const K = 136, x0 = -2 * K, y0 = 330; s.pic(art.get('bay'), 0, y0 - 1.5 * K, L.land, { width: K * 5, height: K * 4 }); let left = 0; const name = new Heap();
  const say = (n: number): void => { name.clear(); for (const a of s.tag(0, -300, n === 200 ? s.word('more', kept.more + 1) : `${s.nameOf(n)}${s.way(n) ? '\n' + s.way(n) : ''}`, 28, L.hud)) name.add(a); };
  let first = '';
  for (let i = 0; i < 20; i++) { const x = x0 + i % 5 * K, y = y0 - Math.floor(i / 5) * K, r = kept.pages[i], n = 100 + i, open = i < 5 || !!kept.pages[i - 5]; if (r) { const f = s.box(x, y, K, K, C.cream, L.hud - 1); f.alpha = 0; sealRow(s, x, y - 46, r, true, 34); s.spot({ x: x, y: y, w: K - 6, h: K - 6, layer: L.hud + 1, tag: 'page' + i, alive: () => f.alive, big: (k) => { f.alpha = 0.25 * k; }, focus: () => say(n), go: () => { say(n); void goTo(s, n); } }); continue; }
    left++; const c = s.pic(art.get('scrap'), x, y, L.land + 1, { width: K, height: K }); if (!open) { c.alpha = 0.92; continue; } first ||= 'page' + i; const num = s.sign(x, y + 14, String(i + 1), 44, kept.trip?.isle === n ? C.gold : C.cream, L.hud); s.text(x, y - 34, s.wrapped(s.way(n), 22, 118), s.lang === 'en' ? 19 : 22, C.cream, L.hud); s.spot({ x: x, y: y, w: K - 6, h: K - 6, layer: L.hud + 1, tag: 'page' + i, alive: () => num.alive, big: (k) => { c.scaleX = c.scaleY = 1 - 0.05 * k; }, focus: () => say(n), go: () => { hear(ctx, 'tap', { volume: 0.5 }); void goTo(s, n); } }); }
  if (left) for (const a of s.tag(0, -300, s.word('scraps'), 27, L.hud)) name.add(a);
  if (!left) { s.button({ x: 0, y: -300, w: 560, h: 104, label: s.word('middle'), kind: 'main', size: 34, layer: L.hud, tag: 'middle', go: () => void goTo(s, 120) }); if (kept.last) s.button({ x: 0, y: -416, w: 560, h: 104, label: s.word('more', kept.more + 1), kind: 'gold', size: 34, layer: L.hud, tag: 'more', go: () => void goTo(s, 200) }); first = kept.last ? 'more' : 'middle'; }
  s.button({ x: -172, y: -566, w: 326, h: 100, label: s.word('first'), size: 32, layer: L.hud, tag: 'first', go: () => ctx.goto('atlas') }); s.button({ x: 172, y: -566, w: 326, h: 100, label: s.word('basket'), kind: 'gold', size: 32, layer: L.hud, tag: 'basket', go: () => ctx.goto('basket') }); s.lead(first);
}

export function basket(ctx: Ctx): void {
  const s = new Scene(ctx, 'quay'), { art, kept } = s, all = new Heap(); frame(s, s.word('basket')); s.onBack = () => ctx.goto('atlas');
  const show = (): void => {
    all.clear(); const list = Object.keys(THINGS) as Thing[];
    list.forEach((v, i) => { const y = 436 - i * 142, own = kept.own.includes(v), price = THINGS[v], can = kept.ink >= price; all.add(s.plate(own ? 'mint' : 'button', 0, y, 680, 134, L.land)); all.add(s.pic(art.get('thing-' + v), -270, y, L.hud, { width: 104, height: 104 })); all.add(s.text(-204, y + 40, s.line(ITEM[v].name), 28, C.ink, L.hud, { align: 'left' })); all.add(s.text(-204, y - 18, s.wrapped(s.line(ITEM[v].text), 23, own && v !== 'dyes' ? 500 : 350), 23, C.ink, L.hud, { align: 'left' }));
      if (own && v === 'dyes') CLOTHS.forEach((c, k) => { const x = 160 + (k % 2) * 84, yy = y + 28 - (k >> 1) * 56, a = all.add(s.box(x, yy, 74, 46, c, L.hud, 10)); if (kept.dye === k) all.add(s.pic(art.get('right'), x, yy, L.hud + 1, { width: 34, height: 34 })); s.spot({ x: x, y: yy, w: 80, h: 54, layer: L.hud + 1, tag: 'dye' + k, alive: () => a.alive, go: () => { kept.dye = k; s.save(); hear(ctx, 'lay', { volume: 0.6 }); ctx.goto('basket'); } }); });
      else if (own) all.add(s.pic(art.get('right'), 292, y + 32, L.hud, { width: 42, height: 42 })); else all.add(s.button({ x: 238, y: y, w: 168, h: 88, label: String(price), icon: art.get('spool'), iconSize: 54, kind: can ? 'main' : 'button', size: 38, off: !can, layer: L.hud, tag: 'buy-' + v, go: () => { kept.ink -= price; kept.own.push(v); if (CARRY.includes(v) && kept.carry.length < (kept.own.includes('pocket') ? 2 : 1)) kept.carry.push(v); s.save(); hear(ctx, 'thread', { volume: 0.6 }); hear(ctx, 'lay', { volume: 0.6 }); ctx.goto('basket'); } })); });
    if (kept.done.length >= BOOK2 && kept.frills < FRILLS) { const y = -418; all.add(s.plate('button', 0, y, 680, 96, L.land)); all.add(s.pic(art.frill(kept.frills), -90, y - 20, L.hud, { width: 420, height: 16 })); all.add(s.text(-300, y + 14, s.word('frill'), 26, C.ink, L.hud, { align: 'left' })); const can = kept.ink >= FRILL; all.add(s.button({ x: 238, y: y, w: 168, h: 76, label: String(FRILL), icon: art.get('spool'), iconSize: 46, kind: can ? 'main' : 'button', size: 34, off: !can, layer: L.hud, tag: 'buy-frill', go: () => { kept.ink -= FRILL; kept.frills++; s.save(); hear(ctx, 'thread', { volume: 0.6 }); ctx.goto('basket'); } })); }
    else for (const a of s.tag(0, -416, s.word('few'), 26, L.hud)) all.add(a);
  };
  show(); s.button({ x: 0, y: -566, w: 420, h: 100, label: s.word('toAtlas'), kind: 'gold', size: 34, layer: L.hud, tag: 'atlas', go: () => ctx.goto('atlas') }); const can = (Object.keys(THINGS) as Thing[]).find((v) => !kept.own.includes(v) && kept.ink >= THINGS[v]); s.lead(can ? 'buy-' + can : 'atlas');
}
