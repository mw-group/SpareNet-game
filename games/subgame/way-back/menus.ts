// The title, the ten roads, what lies beyond them, and the house at the foot of the mountain.
import type { Actor, Ctx } from '../../../engine/api/core';
import { C, terrace } from './art';
import { Heap, L, LATER, roadOf, Scene, X, Y } from './common';
import { later as find } from './later';
import { begin } from './road';
import { GOODS, PRICE } from './roads';
import { Rules, type Good } from './rules';
import { hear } from './sounds';
import { ASKS, GOODS as TOLD, PLACES, ROOM } from './words';

const ROOM_PRICE = 2;
function sky(s: Scene, hour: number, dark = 0): void { s.pic(s.art.get('sky-' + hour), 0, 0, L.sky); if (dark) s.box(0, 0, 1290, 730, '#1d1450', L.sky + 1).alpha = dark; }

export function title(ctx: Ctx): void {
  const s = new Scene(ctx, 'hut'), { art, kept } = s; sky(s, 2); s.pic(art.get('hill'), 0, -160, L.ground); s.pic(art.get('camp'), -470, -200, L.house); s.pic(art.get('house-0'), 480, 28, L.house);
  // Somebody walks up the slope, and after a while comes down again.
  const me = s.pic(art.get('walker-0'), 0, 0, L.walker), bag = s.pic(art.load(5, true), 0, 0, L.walker - 1), y = (x: number): number => -160 + 200 - (78 - (x / 4 + 160) * 0.16 + Math.sin((x / 4 + 160) * 0.045) * 4) * 4; let foot = 0;
  s.each((dt) => { foot += dt; const k = ctx.time.now / 26 % 2, up = k < 1, x = -340 + 700 * (up ? k : 2 - k); me.x = x; me.y = y(x) + 44; me.scaleX = up ? 1 : -1; bag.x = x + (up ? -34 : 34); bag.y = me.y + 36; bag.scaleX = me.scaleX; bag.visible = up; const f = 1 + Math.floor(foot * 3.2) % 2; me.setImage(art.get('walker-' + f)); });
  const name = s.word('title'), rows = s.wrapped(name, s.lang === 'en' ? 78 : 104, 1200), size = s.lang === 'en' ? 78 : Math.min(112, 1080 / name.length); s.sign(0, s.lang === 'en' ? 244 : 226, s.lang === 'en' ? rows : name, size, C.cream, L.hud, { line: C.ink, width: 14 });
  s.tag(-270, s.lang === 'en' ? 40 : 64, s.word('sub'), 27, L.hud, 'dark', 640);
  const been = kept.done.length > 0; s.button({ x: 0, y: -262, w: 380, h: 108, label: s.word(kept.walk ? 'on' : 'start'), size: 42, kind: 'main', layer: L.hud, tag: 'start', go: () => { if (kept.walk) ctx.goto('road'); else if (been) ctx.goto('roads'); else { kept.walk = begin(0, null, new Rules(roadOf(kept, 0))); s.save(); ctx.goto('road'); } } });
  if (been || kept.walk) { s.button({ x: -390, y: -266, w: 320, h: 92, label: s.word('roads'), size: 30, layer: L.hud, tag: 'roads', go: () => ctx.goto('roads') }); s.button({ x: 390, y: -266, w: 320, h: 92, label: s.word('house'), size: 30, layer: L.hud, tag: 'house', go: () => ctx.goto('house') }); }
  s.lead('start'); s.warm(['sky-0', 'sky-1', 'sky-3', 'walker-1', 'walker-2', 'sack', 'slot', 'i-put', 'i-take', 'i-rest', 'i-undo', 'thing-0']);
}

function head(s: Scene, name: string, back: string): void {
  const { ctx, art, kept } = s; s.sign(0, 308, name, 50, C.cream, L.hud, { line: C.ink, width: 10 }); const go = (): void => ctx.goto(back); s.button({ x: -586, y: 308, w: 92, h: 80, icon: art.get('left'), iconSize: 48, layer: L.hud, tag: 'back', go: go }); s.onBack = go;
  s.plate('dark', 556, 308, 150, 76, L.hud); s.pic(art.get('thanks'), 520, 308, L.hud + 1, { width: 56, height: 48 }); s.text(562, 308, String(kept.thanks), 36, C.cream, L.hud + 1, { align: 'left' });
}

/** A road from near: what it looks like, what one takes along, and off. */
function sheet(s: Scene, n: number): void {
  const { ctx, art, kept } = s, o = roadOf(kept, n), late = n >= LATER, h = new Heap(), picks = new Heap(), done = late ? undefined : kept.done[n]; let good: Good | null = late || !done ? null : kept.last && kept.own.includes(kept.last) ? kept.last : null; const under = s.onBack; s.deep++;
  h.add(s.box(0, 0, 1700, 1300, '#140f30', L.shade)).alpha = 0.6; h.add(s.plate('sheet', 0, 6, 1080, 660, L.sheet)); h.add(s.sign(0, 280, s.nameOf(n), 52, C.gold, L.sheet + 1, { line: C.ink, width: 6 }));
  const close = (): void => { h.clear(); picks.clear(); s.deep--; s.onBack = under; }; h.add(s.button({ x: -478, y: 280, w: 84, h: 72, icon: art.get('left'), iconSize: 44, layer: L.sheet + 1, tag: 'close', go: close })); s.onBack = close;
  if (!late) h.add(s.text(0, 226, `${s.line(PLACES[n].who)} · ${s.line(PLACES[n].thing)}`, 28, C.cream, L.sheet + 1));
  // The way, one box a day.
  const len = o.way.length, step = Math.min(112, 960 / len); [...o.way].forEach((p, i) => { const x = (i - (len - 1) / 2) * step; h.add(s.box(x, 116, step - 6, 12, '#7ee081', L.sheet + 1)); const pic = p === 'c' ? 'camp' : p === 'e' ? late ? 'house-' + (kept.later!.n * 3 + 1) % 10 : 'house-' + n : ''; if (pic) h.add(s.pic(art.get(pic), x, 116 + 38, L.sheet + 2, { width: p === 'c' ? 100 : 94, height: p === 'c' ? 70 : 77 })); else if (p === 'h') h.add(s.plate('dark', x, 86, Math.min(80, step - 12), 48, L.sheet + 1)); else if (p === 'l') { h.add(s.plate('paper', x, 88, Math.min(80, step - 12), 40, L.sheet + 1)); h.add(s.pic(art.get('crow'), x, 100, L.sheet + 2, { width: 50, height: 40 })); } });
  if (o.start) o.start.forEach((v, i) => { if (v) h.add(s.text((i - (len - 1) / 2) * step, 86, String(v), 28, C.gold, L.sheet + 3)); });
  const room = s.lang === 'en' && o.size === 1 ? '1 place' : s.word('sizeIs', o.size);
  h.add(s.text(0, 30, `${s.word('bagIs', o.cap)} · ${late ? room : `${s.line(PLACES[n].thing)}${s.lang === 'en' ? ': ' : ' '}${room}`}`, 27, C.cream, L.sheet + 1)); h.add(s.text(0, -10, `${o.wind.length ? s.word('windIs', o.wind.join(s.lang === 'en' ? ', ' : '、')) : s.word('calm')}   ${s.word('few', o.few)}`, 27, '#cfe9ff', L.sheet + 1));
  const own = late ? [] : GOODS.filter((g) => kept.own.includes(g)); const show = (): void => {
    picks.clear(); if (!own.length) return; const all: (Good | null)[] = [null, ...own], wide = 170; all.forEach((g, i) => { const x = (i - (all.length - 1) / 2) * (wide + 14); picks.add(s.button({ x: x, y: -96, w: wide, h: 96, icon: g ? art.get('good-' + g) : undefined, iconSize: 72, label: g ? undefined : s.word('none'), size: 28, kind: good === g ? 'gold' : 'none', color: good === g ? C.ink : C.cream, layer: L.sheet + 1, tag: 'with-' + (g ?? 'none'), go: () => { good = g; kept.last = g; s.save(); show(); } })); });
    picks.add(s.text(0, -174, good ? s.wrapped(`${s.line(TOLD[good].name)} · ${s.line(TOLD[good].text)}`, 26, 960) : s.word('with'), 26, C.cream, L.sheet + 1));
  }; show(); if (late) h.add(s.text(0, -100, s.wrapped(s.line(ASKS[kept.later!.n % 3].note), 28, 900), 28, C.cream, L.sheet + 1));
  const off = (): void => { const r = new Rules(o, good, 0); if (good === 'box') { kept.walk = null; s.save(); ctx.goto('box', { road: n }); return; } kept.walk = begin(n, good, r); s.save(); ctx.goto('road'); }, mine = kept.walk?.road === n ? kept.walk : null;
  if (mine) { h.add(s.button({ x: -190, y: -262, w: 350, h: 96, label: s.word('left', mine.t.day + 1), size: 32, kind: 'main', layer: L.sheet + 1, tag: 'on', go: () => ctx.goto('road') })); h.add(s.button({ x: 190, y: -262, w: 350, h: 96, label: s.word('fresh'), size: 32, layer: L.sheet + 1, tag: 'go', go: off })); s.lead('on'); } else { h.add(s.button({ x: 0, y: -262, w: 380, h: 100, label: s.word('go'), size: 40, kind: 'main', layer: L.sheet + 1, tag: 'go', go: off })); s.lead('go'); }
}

export function roads(ctx: Ctx): void {
  const s = new Scene(ctx, 'hut'), { art, kept } = s; sky(s, 0, 0.12); head(s, s.word('roads'), 'title');
  const far = kept.done.filter(Boolean).length;
  for (let n = 0; n < 10; n++) {
    const x = -488 + n % 5 * 244, y = 138 - Math.floor(n / 5) * 252, open = n <= far, d = kept.done[n], all: Actor[] = [s.plate(open ? n === far ? 'main' : 'button' : 'none', x, y, 232, 236, L.house)];
    if (!open) { all.push(s.pic(art.get('lock'), x, y + 10, L.house + 1, { width: 66, height: 72 })); s.text(x, y - 84, String(n + 1), 30, C.dim, L.house + 1); continue; }
    s.pic(art.get('house-' + n), x, y + 44, L.house + 1, { width: 144, height: 118 }); const name = s.nameOf(n); s.text(x, y - 38, name, Math.min(29, 212 / Math.max(1, name.length * (s.lang === 'en' ? 0.56 : 1))), C.ink, L.house + 1);
    if (d) { ['copper', 'gold', 'silver'].forEach((p, i) => s.pic(art.get(d[p as 'copper'] ? 'pin-' + p : 'pin-none'), x - 74 + i * 44, y - 84, L.house + 1, { width: 42, height: 42 })); s.text(x + 72, y - 84, String(d.days), 30, '#a0482a', L.house + 1); } else s.text(x, y - 84, kept.walk?.road === n ? s.word('day', kept.walk.t.day + 1) : s.word('new'), 24, '#5a3020', L.house + 1);
    s.spot({ x: x, y: y, w: 232, h: 236, layer: L.house, tag: 'road' + n, alive: () => all[0].alive, big: (k) => { all[0].scaleX = all[0].scaleY = 1 + 0.03 * k; }, go: () => { hear(ctx, 'tap', { volume: 0.5 }); sheet(s, n); } });
  }
  s.button({ x: far >= 10 ? -230 : 0, y: -308, w: 400, h: 80, label: s.word('house'), size: 30, kind: 'gold', layer: L.hud, tag: 'house', go: () => ctx.goto('house') }); if (far >= 10) s.button({ x: 230, y: -308, w: 400, h: 80, label: s.word('later'), size: 30, kind: 'main', layer: L.hud, tag: 'later', go: () => ctx.goto('later') });
  s.lead('road' + Math.min(9, kept.walk && kept.walk.road < 10 ? kept.walk.road : far)); s.warm(Array.from({ length: Math.min(10, far + 1) }, (_, i) => 'house-' + i));
}

/** Where the stone chest is to stand. */
export function box(ctx: Ctx, data?: unknown): void {
  const s = new Scene(ctx, 'road'), { art, kept } = s, n = (data as { road?: number } | undefined)?.road ?? 0, o = roadOf(kept, n), last = o.way.length - 1; sky(s, 0); s.pic(art.road(o.way, n), 0, 0, L.ground); s.onBack = () => ctx.goto('roads');
  s.button({ x: -586, y: 308, w: 92, h: 80, icon: art.get('left'), iconSize: 48, layer: L.hud, tag: 'back', go: () => ctx.goto('roads') }); s.tag(0, 308, s.word('boxWhere'), 32, L.hud, 'paper', 1000);
  {
    const a = terrace(o.way, 0), e = terrace(o.way, last); s.pic(art.get('camp'), Math.max(X(a.x), -540), Y(a.y) + 62, L.house); s.pic(art.get('house-' + n), Math.min(X(e.x), 536), Y(e.y) + 76, L.house);
    for (let i = 1; i < last; i++) { const t = terrace(o.way, i), x = X(t.x), y = Y(t.y), c = s.pic(art.get('chest'), x, y + 50, L.sack); c.alpha = 0.55; s.spot({ x: x, y: y, w: t.w * 4 - 8, h: 260, layer: L.ground, tag: 'put' + i, alive: () => c.alive, big: (k) => { c.alpha = 0.55 + 0.45 * k; c.y = y + 50 + 14 * k; }, go: () => { hear(ctx, 'put', { volume: 0.9 }); kept.walk = begin(n, 'box', new Rules(o, 'box', i)); s.save(); ctx.goto('road'); } }); }
    s.lead('put' + Math.max(1, last - 2));
  }
}

export function later(ctx: Ctx): void {
  const s = new Scene(ctx, 'hut'), { art, kept } = s; sky(s, 3); s.pic(art.get('hill'), 0, -160, L.ground); s.box(0, -160, 1290, 420, '#1d1450', L.ground + 1).alpha = 0.4; s.pic(art.get('camp'), -470, -200, L.house); head(s, s.word('later'), 'roads'); const wait = s.tag(0, 120, s.word('writing'), 32);
  void (async () => {
    if (!kept.later) { const n = kept.walked, got = await find(n, () => s.wait(0.01)); kept.later = { n: n, ...got }; s.save(); } for (const a of wait) a.kill(); const k = kept.later.n;
    s.tag(0, 150, s.line(ASKS[k % 3].name), 40, L.hud, 'paper'); s.pic(art.get('paper'), 0, 10, L.hud, { width: 132, height: 144 }); s.text(0, -8, String(k + 1), 44, C.ink, L.hud + 1); s.button({ x: 0, y: -160, w: 380, h: 104, label: s.word(kept.walk?.road === LATER ? 'on' : 'go'), size: 38, kind: 'main', layer: L.hud, tag: 'go', go: () => sheet(s, LATER) }); s.lead('go');
  })();
}

// ───────── the house ─────────

/** Where the eight things of the house, the ten that are sent and the four for the road stand, in pixels of the room. */
const DECOR: [number, number, number][] = [[214, 116, 1], [284, 92, 1], [160, 58, 4.2], [92, 62, 1.6], [160, 137, 2.6], [226, 126, 2.2], [92, 26, 1.7], [108, 122, 1.3]];
const GIFTS: [number, number][] = [[70, 46], [84, 46], [98, 46], [112, 46], [212, 46], [228, 46], [244, 46], [260, 46], [276, 46], [292, 46]], WITH: [number, number][] = [[66, 122], [82, 122], [250, 122], [308, 122]];
export function house(ctx: Ctx): void {
  const s = new Scene(ctx, 'hut'), { art, kept } = s; s.pic(art.get('room'), 0, 0, L.sky); head(s, s.word('house'), 'roads'); s.box(0, Y(56), 4 * 256, 10, '#5a3a34', L.ground); const talk = new Heap(), far = kept.done.filter(Boolean).length;
  const say = (text: string): void => { talk.clear(); for (const a of s.tag(0, -176, text, 28, L.tip, 'paper', 1000)) talk.add(a); };
  const thing = (pic: string, x: number, y: number, k: number, tag: string, text: string, layer: number): void => { const a = s.pic(art.get(pic), X(x), Y(y), layer, { width: 76 * k, height: 72 * k }); s.spot({ x: X(x), y: Y(y), w: Math.max(60, 68 * k), h: Math.max(60, 64 * k), layer: layer, tag: tag, alive: () => a.alive, big: (v) => { a.scaleX = a.scaleY = 1 + 0.1 * v; }, go: () => { hear(ctx, 'tap', { volume: 0.5 }); say(text); } }); };
  // The curtain hangs beside the window, not over it.
  for (const v of kept.room) { const [x, y, k] = DECOR[v], text = `${s.line(ROOM[v].name)} · ${s.line(ROOM[v].text)}`; if (v === 2) { thing('decor-2', 114, 60, 1.7, 'decor2', text, L.house); thing('decor-2', 206, 60, 1.7, 'decor2b', text, L.house); } else thing('decor-' + v, x, y, k, 'decor' + v, text, v === 4 ? L.house - 1 : L.house); }
  if (far >= 10) PLACES.forEach((p, i) => thing('gift-' + i, GIFTS[i][0], GIFTS[i][1], 0.86, 'gift' + i, `${s.line(p.gift)} · ${s.line(p.about)}`, L.house)); GOODS.forEach((g, i) => { if (kept.own.includes(g)) thing('good-' + g, WITH[i][0], WITH[i][1], 1, 'good-' + g, `${s.line(TOLD[g].name)} · ${s.line(TOLD[g].text)}`, L.house); });
  // What can still be had: one small card each; the first press tells, the second takes.
  const open: { pic: string; price: number; tag: string; text: string; take: () => void }[] = [...GOODS.filter((g) => !kept.own.includes(g)).map((g) => ({ pic: 'good-' + g, price: PRICE[g], tag: 'buy-' + g, text: `${s.line(TOLD[g].name)} · ${s.line(TOLD[g].text)}`, take: () => { kept.own.push(g); kept.last = g; } })), ...ROOM.map((_, i) => i).filter((i) => !kept.room.includes(i)).map((i) => ({ pic: 'decor-' + i, price: ROOM_PRICE, tag: 'buy-' + i, text: s.line(ROOM[i].name), take: () => { kept.room.push(i); } }))];
  if (!open.length) say(s.word('tapRoom')); else s.plate('panel', 0, -294, 1284, 136, L.hud - 2); let chosen = ''; const step = Math.min(116, 1240 / Math.max(1, open.length));
  open.forEach((v, i) => { const x = (i - (open.length - 1) / 2) * step, can = kept.thanks >= v.price; s.button({ x: x, y: -294, w: step - 10, h: 116, kind: can ? 'button' : 'none', layer: L.hud, tag: v.tag, go: () => { if (chosen !== v.tag) { chosen = v.tag; say(`${v.text}   ${s.word('give', v.price)}`); return; } if (!can) { hear(ctx, 'nope', { volume: 0.5 }); return; } kept.thanks -= v.price; v.take(); s.save(); hear(ctx, 'buy', { volume: 0.7 }); ctx.goto('house'); } }); s.pic(art.get(v.pic), x, -276, L.hud + 1, { width: 72, height: 68 }); s.pic(art.get('thanks'), x - 18, -332, L.hud + 1, { width: 32, height: 28 }); s.text(x + 14, -332, String(v.price), 28, can ? C.ink : C.cream, L.hud + 1); });
  s.lead(open[0]?.tag ?? 'back');
}

