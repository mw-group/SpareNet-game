// Around the nights: the title, the card at the door, what came of it, the quilt, the end.
import type { Actor, Ctx } from '../../../engine/api/core';
import { LAMP, PAL, WINDOW, pic } from './art';
import { NIGHTS, PATCH } from './rules';
import { load, store } from './state';
import { Page, W, even } from './ui';
import { NIGHT, PLACE, T, WHO, langOf, say, type Line } from './words';

const TOTAL = 20 * PATCH + 4 * PATCH, S = 148;
const point = (ctx: Ctx, p: Page): Page => { if (ctx.input.device !== 'touch') p.point(); return p; };
/** The empty room behind a page. */
export function behind(ctx: Ctx, place: number, dim = 0.45, dawn = 0): void {
  const [wx, wy, , wh] = WINDOW[place], put = (n: string, x: number, y: number, layer: number, a = 1): Actor => { const q = ctx.world.spawn({ x, y, image: pic(ctx, n), layer }); q.alpha = a; return q; };
  put('sky.0', wx, -wy, 0); put('moon', wx + 70, -wy + 60, 1); if (dawn) put('sky.1', wx, -wy, 2, dawn); put('land.' + [0, 1, 0, 2, 0][place], wx, -wy - wh / 2 + 78, 3); put('room.' + place, 0, 0, 4); put('lamp.' + place, LAMP[place][0], -LAMP[place][1], 5); put('light', LAMP[place][0], -LAMP[place][1], 7, 0.5); put('dark', 0, 0, 9, 0.9); if (dim) { const a = ctx.world.spawn({ x: 0, y: 0, layer: 10, shape: { kind: 'rect', width: 720, height: 1280, color: PAL.night } }); a.alpha = dim; }
}

export function how(ctx: Ctx, done: () => void): Page {
  const p = new Page(ctx, 220), lang = langOf(ctx), d = ctx.input.device; p.shade(0.6); p.panel(0, 10, 680, 1120); p.text(0, 500, say(T.how, lang), 48, PAL.lamp, { font: 'title' }); p.image(-90, 370, pic(ctx, 'fist.0'), 0.62); p.image(90, 370, pic(ctx, 'fist.5'), 0.62); let y = 280;
  ([T.how1, T.how2, T.how3, T.how4, d === 'touch' ? T.keysT : d === 'pad' ? T.keysP : T.keysK] as Line[]).forEach((l, i) => { const a = p.text(0, 0, say(l, lang), 28, i === 4 ? PAL.lamp : PAL.cream, { align: 'left', wrap: 590 }); a.y = y - a.height / 2; y -= a.height + 24; }); p.button(0, -480, 300, 88, say(T.back, lang), done, 'main', 32); p.back = done; return point(ctx, p);
}

/** At the door: who sits there, what is new tonight. Any tap goes in. */
export function door(ctx: Ctx, no: number, go: () => void, back: () => void): Page {
  const p = new Page(ctx, 60), lang = langOf(ctx), n = NIGHTS[no], [news, line] = NIGHT[no], who = n.who === 5 ? [0, 1, 3, 4, 2][no % 5] : n.who; const all = p.keep(ctx.world.spawn({ x: 0, y: 0, layer: 58, shape: { kind: 'rect', width: W * 2, height: 2560, color: PAL.night } })); all.alpha = 0.35;
  p.panel(0, -300, 690, 620); p.image(-232, -120, pic(ctx, 'who.' + who), 0.92); p.text(-110, -56, say(T.night, lang, no + 1), 50, PAL.lamp, { font: 'title', align: 'left' }); p.text(-110, -114, say(WHO[n.who], lang) + '　' + say(PLACE[n.place], lang), 27, PAL.cream, { align: 'left', room: 420 });
  const a = p.text(0, 0, even(say(news, lang), 36, 440), 36, PAL.lamp, { align: 'left' }); a.x = -110 + (a.width * a.scaleX) / 2; a.y = -184; if (a.width > 430) { a.scaleX = a.scaleY = 430 / a.width; a.x = -110 + 215; }
  p.panel(0, -320, 620, 126, 'hint', 1); p.text(0, -320, even(say(line, lang), 28, 560), 28, PAL.cream, { room: 580 });
  p.button(90, -500, 440, 104, say(T.enter, lang), go, 'main', 36); p.button(-236, -500, 170, 88, say(T.back, lang), back, 'side', 28); p.back = back; p.first(0); return point(ctx, p);
}

export function result(ctx: Ctx, no: number, how: 'asleep' | 'awake' | 'dawn', patches: number, act: (what: 'sew' | 'again' | 'leave') => void): Page {
  const p = new Page(ctx, 60), lang = langOf(ctx), good = how === 'asleep'; p.panel(0, -350, 690, 520); 
  p.text(0, -150, say(good ? T.asleep : how === 'awake' ? T.wake : T.dawn, lang), good ? 56 : 42, PAL.lamp, { font: 'title', room: 640 });
  if (good) { p.image(-200, -300, pic(ctx, 'sq.' + no), 1.15); p.text(60, -268, say(T.patches, lang, patches), 38, PAL.cream, { room: 380 }); p.text(60, -326, patches > 12 ? say(T.early, lang) : say(T.need, lang, PATCH), 26, '#b9c6ee', { room: 380 }); p.button(0, -500, 440, 104, say(T.sew, lang), () => act('sew'), 'main', 38); p.back = () => act('sew'); }
  else { p.text(0, -238, even(say(how === 'awake' ? T.wakeLine : T.dawnLine, lang), 29, 600), 29, PAL.cream, { room: 640 }); p.text(0, -330, say(T.patches, lang, patches), 28, '#b9c6ee'); p.button(100, -500, 420, 104, say(T.again, lang), () => act('again'), 'main', 38); p.button(-228, -500, 190, 88, say(T.leave, lang), () => act('leave'), 'side', 26); p.back = () => act('leave'); }
  return point(ctx, p);
}

const slot = (i: number, top = 50): [number, number] => [((i % 4) - 1.5) * S, top + (2 - Math.floor(i / 4)) * S];
/** The quilt as far as it is sewn; `fly` is the square that is just coming. */
function cloth(ctx: Ctx, p: Page, top: number, fly = -1): void {
  const k = load(ctx); for (let i = 0; i < 20; i++) { const [x, y] = slot(i, top); if (i < k.done && i !== fly) p.image(x, y, pic(ctx, 'sq.' + i), 1.07); }
  const at: [number, number, number, number][] = [[0, top + S * 2.5 + 10, 0, 2.08], [S * 2 + 10, top, 90, 2.56], [0, top - S * 2.5 - 10, 0, 2.08], [-S * 2 - 10, top, 90, 2.56]]; at.forEach(([x, y, a, s], i) => { if (k.done >= (i + 1) * 5) { const h = p.image(x, y, pic(ctx, 'hem'), 1, 4); h.angle = a; h.scaleX = s; } });
  if (k.done >= 20) { const n = Math.min(22, Math.max(0, k.patches - TOTAL)); for (let i = 0; i < n; i++) { const t = p.image((i - (n - 1) / 2) * 25, top - S * 2.5 - 24 - 13 * k.tassel, pic(ctx, 'tassel'), 1, 3); t.scaleY = 0.5 + 0.28 * k.tassel; } }
}
export interface Go { night(no: number): void; free(): void; title(): void; again(): void }
export function quilt(ctx: Ctx, go: Go, fly = -1): Page & { tick?: (dt: number) => void } {
  const lang = langOf(ctx), k = load(ctx), p = new Page(ctx, 20).awake() as Page & { tick?: (dt: number) => void }, top = 88, now = Math.min(19, k.done); behind(ctx, NIGHTS[now].place, 0.62); p.text(0, 562, say(T.quilt, lang), 52, PAL.lamp, { font: 'title', room: 600 }); cloth(ctx, p, top, fly);
  for (let i = 0; i < 20; i++) { const [x, y] = slot(i, top); if (i < k.done && fly < 0) { const a = p.keep(ctx.world.spawn({ x, y, layer: 26, shape: { kind: 'rect', width: S - 6, height: S - 6, color: PAL.cream } })); a.alpha = 0.004; p.spot(x, y, S - 6, S - 6, () => go.night(i), a); } else if (i >= k.done) { const a = p.panel(x, y, S - 12, S - 12, i === k.done ? 'on' : 'tag', 1); if (i !== k.done) a.alpha = 0.55; else p.text(x, y, String(i + 1), 46, PAL.lamp, { font: 'title' }); if (i === k.done) p.spot(x, y, S - 12, S - 12, () => go.night(i), a); } }
  const main = p.size; if (fly < 0) {
    if (k.done < 20) p.button(100, -446, 440, 108, say(T.night, lang, k.done + 1), () => go.night(k.done), 'main', 40); else p.button(100, -446, 440, 108, say(T.free, lang), () => go.free(), 'main', 36); p.button(-236, -446, 170, 92, say(T.back, lang), () => go.title(), 'side', 28); p.back = () => go.title();
    if (k.done >= 20) { p.button(-170, -556, 310, 80, say(T.tassel, lang), () => { const q = load(ctx); q.tassel = (q.tassel % 3) + 1; store(ctx, q); go.again(); }, 'side', 28); p.button(170, -556, 310, 80, say(T.photo, lang), () => { void ctx.platform.photo({ rect: { x: -W / 2 + 40, y: top - S * 2.5 - 130, width: W - 80, height: S * 5 + 190 }, name: 'quilt' }); }, 'side', 28); }
    p.first(main); return point(ctx, p) as typeof p;
  }
  // A new square comes down and is sewn on, side by side.
  const [x, y] = slot(fly, top), a = p.image(0, -360, pic(ctx, 'sq.' + fly), 1.9, 12), nd = p.image(x, y, pic(ctx, 'needle'), 1, 14); nd.visible = false; let t = 0, side = -1;
  const end = (): void => { if (t < 90) { t = 99; go.again(); } }; p.spot(0, 0, 4, 4, end, p.keep(ctx.world.spawn({ x: 0, y: 0, layer: 40, shape: { kind: 'rect', width: 4, height: 4, color: PAL.night } }))); p.back = end; p.unpoint();
  p.tick = (dt): void => { t += dt; if (t > 90) return; const f = Math.min(1, t / 0.8), e = f * f * (3 - 2 * f); a.x = x * e; a.y = -360 + (y + 360) * e; a.scaleX = a.scaleY = 1.9 - 0.83 * e; if (t > 0.9) { const u = (t - 0.9) / 0.34, s = Math.floor(u), v = u - s, h = S / 2 - 8; if (s !== side && s < 4) { side = s; ctx.audio.play('stitch', { volume: 0.7 }); } nd.visible = s < 4; const c: [number, number][] = [[-h, h], [h, h], [h, -h], [-h, -h], [-h, h]], m = Math.min(3, s); nd.x = x + c[m][0] + (c[m + 1][0] - c[m][0]) * v; nd.y = y + c[m][1] + (c[m + 1][1] - c[m][1]) * v + Math.abs(Math.sin(v * 12)) * 10; nd.angle = [0, -90, 180, 90][m]; if (s >= 4 && side < 9) { side = 9; ctx.audio.play('done', { volume: 0.6 }); } if (u > 6) end(); } if (ctx.input.pointer.pressed && t > 0.3) end(); };
  return p;
}

export function ending(ctx: Ctx, done: () => void): Page {
  const lang = langOf(ctx), k = load(ctx), p = new Page(ctx, 30).awake(), who = say(WHO[k.last], lang); behind(ctx, 4, 0.12, 0.35); p.image(96, 0, pic(ctx, 'body.0'), 1, 3); p.image(-192, 40, pic(ctx, 'head.0'), 1.06, 2); [0, 1, 3, 4, 2].forEach((w, i) => p.image(-264 + i * 132, -178 - (i % 2) * 14, pic(ctx, 'who.' + w), 0.62, 4));
  p.panel(0, -412, 690, 360, 'card', 5); p.text(0, -286, say(T.endT, lang), 44, PAL.lamp, { font: 'title', room: 640 }).layer = 40; p.text(0, -352, even(say(T.endL, lang, who), 27, 600), 27, PAL.cream, { room: 640 }).layer = 40; p.text(0, -436, even(say(T.endM, lang), 27, 620), 27, '#c6d0f2', { room: 640 }).layer = 40; p.button(0, -538, 340, 84, say(T.quilt, lang), done, 'main', 34); p.back = done; return point(ctx, p);
}

export function choose(ctx: Ctx, go: (place: number, beat: number) => void, back: () => void, again: () => void): Page {
  const lang = langOf(ctx), k = load(ctx), p = new Page(ctx, 30).awake(), set = (f: (q: typeof k) => void): void => { const q = load(ctx); f(q); store(ctx, q); again(); }; behind(ctx, k.place, 0.1); p.panel(0, -230, 690, 780); p.text(0, 94, say(T.free, lang), 50, PAL.lamp, { font: 'title', room: 640 });
  for (let i = 0; i < 5; i++) { const x = i < 3 ? (i - 1) * 216 : (i - 3.5) * 324, w = i < 3 ? 204 : 310; p.button(x, 2 - (i < 3 ? 0 : 92), w, 80, say(PLACE[i], lang), () => set((q) => { q.place = i; }), i === k.place ? 'on' : 'side', 26); }
  p.text(0, -172, say(T.end1, lang), 28, PAL.cream); [60, 55, 50, 45].forEach((b, i) => p.button((i - 1.5) * 158, -240, 146, 84, String(b), () => set((q) => { q.beat = b; }), b === k.beat ? 'on' : 'side', 36)); p.text(0, -308, say(T.perMin, lang, k.beat), 26, '#c6d0f2');
  p.text(0, -378, even(say(T.freeLine, lang), 26, 600), 26, PAL.cream, { room: 640 }); p.button(100, -510, 420, 104, say(T.start, lang), () => go(k.place, k.beat), 'main', 34); p.button(-228, -510, 190, 88, say(T.back, lang), back, 'side', 28); p.back = back; p.first(9); return point(ctx, p);
}
