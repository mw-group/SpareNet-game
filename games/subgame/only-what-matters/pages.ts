// The inn between the nights: tonight's sign, ten dark rooms, what came of it, a sign of one's own.
import type { Actor, Ctx } from '../../../engine/api/core';
import { ICONS, PAL, pic } from './art';
import { drawSign, type Queue } from './play';
import { NIGHTS, ROOM, seeded, type Kind, type Sign } from './rules';
import { load, store, type Kept } from './state';
import { Page, W, even, fill } from './ui';
import { FORM, NAMES, SIGNS, T, TALK, langOf, say, type Lang } from './words';

const point = (ctx: Ctx, p: Page): Page => { if (ctx.input.device !== 'touch') p.point(); return p; };
/** Words of night `no`; the nineteenth sign hangs only for the second half of night eighteen. */
export const words = (no: number, half = 0): (typeof SIGNS)[number] => SIGNS[no < 17 ? no : no === 17 ? 17 + half : no + 1];
export const today = (): number => { const d = new Date(); return Math.floor((d.getTime() - d.getTimezoneOffset() * 60000) / 86400000); };
const KINDS: Kind[] = ['if', 'only', 'unless', 'nand', 'iff', 'and', 'or', 'both', 'chain'];
export const many = (k: Kind): number => (KINDS.indexOf(k) > 4 ? 3 : 2);
export const phrase = (s: Sign, lang: Lang): string => say(FORM[s.kind], lang, ...s.on.map((o) => say(NAMES[o], lang)));
export function daily(): Sign { const r = seeded(today()), l = Object.keys(NAMES), kind = KINDS[Math.floor(r() * 9)], on: string[] = []; while (on.length < many(kind)) { const n = l[Math.floor(r() * l.length)]; if (!on.includes(n)) on.push(n); } return { kind, on }; }

export function how(ctx: Ctx, done: () => void): Page {
  const p = new Page(ctx, 220), lang = langOf(ctx), d = ctx.input.device; p.shade(0.6); p.panel(0, 0, 1080, 670, 'board'); p.text(0, 280, say(T.how, lang), 46, PAL.red, { font: 'title' }); let y = 220;
  [T.how1, T.how2, T.how3, d === 'touch' ? T.keysT : d === 'pad' ? T.keysP : T.keysK].forEach((l, i) => { const a = p.text(0, 0, say(l, lang), 28, i === 3 ? '#2f4a9a' : PAL.ink, { align: 'left', wrap: 980 }); a.y = y - a.height / 2; y -= a.height + 22; }); p.button(0, -276, 300, 84, say(T.back, lang), done, 'main', 32); p.back = done; return point(ctx, p);
}

export interface Go { night(no: number): void; own(s: Sign): void; daily(): void; title(): void; again(): void; more(): void }
const wx = (i: number): number => -520 + (i % 5) * 148, wy = (i: number): number => (i < 5 ? 176 : 44);
export function inn(ctx: Ctx, go: Go): Page {
  const lang = langOf(ctx), k = load(ctx), p = new Page(ctx, 40).awake(); ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, 'front'), layer: -20 });
  for (let i = 0; i < 10; i++) { const x = wx(i), y = wy(i), at = k.rooms.indexOf(i), a = p.image(x, y, pic(ctx, at >= 0 ? 'winon' : 'win'), 0.92, 1); if (at >= 0) { p.image(x, y, pic(ctx, 'r.' + i), 0.88, 2); const g = p.image(x, y - 14, pic(ctx, 'g.' + (14 + i)), 0.44, 3); void g; } else { if (k.coins >= ROOM) p.image(x + 38, y - 34, pic(ctx, 'coin'), 1, 3); p.spot(x, y, 140, 122, () => ask(i), a); } }
  const rooms = p.size; let dlg: Page | null = null;
  const ask = (i: number): void => { if (dlg) return; const q = (dlg = new Page(ctx, 160)), shut = (): void => { q.kill(); dlg = null; }, rich = k.coins >= ROOM; q.shade(0.6); q.panel(0, 0, 680, 440, 'board'); q.image(-180, 60, pic(ctx, 'r.' + i), 1.6, 3); q.image(-180, 40, pic(ctx, 'g.' + (14 + i)), 0.9, 4); q.text(150, 110, even(say(T.room, lang, ROOM), 32, 340), 32, PAL.ink, { room: 350 }); q.text(150, 10, rich ? even(say(T.newguest, lang), 24, 330) : say(T.poor, lang, ROOM - k.coins), 24, rich ? '#74402f' : PAL.red, { room: 350 }); if (rich) q.button(150, -140, 280, 92, say(T.yes, lang), () => { const s = load(ctx); s.coins -= ROOM; s.rooms.push(i); store(ctx, s); ctx.audio.play('room'); go.again(); }, 'main', 34); q.button(-180, -140, 240, 84, say(T.back, lang), shut, 'side', 28); q.first(0); q.back = shut; point(ctx, q); };
  if (k.rooms.length < 10) { p.panel(520, 308, 200, 62, 'board'); p.image(456, 308, pic(ctx, 'coin'), 1.1); p.text(540, 308, String(k.coins), 34, PAL.ink, { font: 'title' }); }
  // Tonight's sign, and somebody with an opinion.
  const no = Math.min(39, k.day), t = TALK[k.day % TALK.length]; p.image(-548, -222, pic(ctx, t.who), t.who === 'host' ? 1 : 0.9, 5); const w = fill(say(t.line, lang), 28, 500, 110); p.panel(-170, -222, 580, 150, 'say'); p.text(-170, -222, w.text, w.size, PAL.ink, { room: 540 });
  if (k.rooms.length < 10 && k.coins >= ROOM) { p.panel(-228, -70, 660, 56, 'hint'); p.text(-228, -70, say(T.pick, lang), 25, PAL.ink, { room: 630 }); }
  const s = NIGHTS[no].sign, f = fill(say(words(no)[0], lang), 25, 340, 88); p.panel(446, 72, 370, 330, 'board'); p.text(446, 200, say(T.night, lang, no + 1), 36, PAL.red, { font: 'title' }); drawSign(ctx, s, 446, 110, many(s.kind) === 3 ? (s.kind === 'both' ? 0.6 : 0.74) : 1, 45, (a) => p.keep(a)); p.text(446, 12, f.text, f.size, PAL.ink, { room: 350 });
  p.button(446, -160, 370, 108, say(T.start, lang), () => go.night(no), 'main', 40); const main = p.size - 1; if (k.ended) p.button(446, -262, 370, 76, say(T.write, lang), go.more, 'red', 30); p.button(k.ended ? 540 : 446, -326 + (k.ended ? 0 : 60), k.ended ? 180 : 370, k.ended ? 54 : 76, say(T.back, lang), go.title, 'side', 26); p.first(main); p.back = () => { if (dlg) return; go.title(); }; void rooms;
  const up = p.update.bind(p); p.update = (dt) => { if (dlg) dlg.update(dt); else up(dt); }; return point(ctx, p);
}

export interface After { won: boolean; coins: number; frownless: boolean; sure: boolean; text: string; note: string }
export function after(ctx: Ctx, q: Queue, r: After, act: (w: 'next' | 'again' | 'inn') => void): Page {
  const lang = langOf(ctx), p = new Page(ctx, 60), x = r.won ? 0 : -210, y = r.won ? -40 : -130, h = r.won ? 440 : 390; if (r.won) p.shade(0.35); p.panel(x, y, 800, h, 'board'); const top = y + h / 2; p.text(x, top - 58, r.text, 40, r.won ? PAL.red : PAL.ink, { font: 'title', room: 740 });
  if (r.won) { [[T.clean, r.frownless && r.sure], [T.frownless, r.frownless && !r.sure], [T.sure, r.sure && !r.frownless]].filter((l) => l[1]).forEach(([l], i) => { p.image(x - 250, top - 126 - i * 50, pic(ctx, 'tick'), 1); p.text(x + 20, top - 126 - i * 50, say(l as [string, string, string], lang), 30, PAL.ink, { room: 480 }); }); if (r.coins) { p.image(x - 60, top - 200, pic(ctx, 'coin'), 1.3); p.text(x + 30, top - 200, '+' + r.coins, 42, PAL.ink, { font: 'title' }); } if (r.note) p.text(x, top - 264, r.note, 26, '#74402f', { room: 740 }); }
  else { const f = fill(r.note, 30, 700, 80); p.text(x, top - 140, f.text, f.size, PAL.ink, { room: 740 }); if (r.coins) { p.image(x - 40, top - 212, pic(ctx, 'coin'), 1); p.text(x + 30, top - 212, '+' + r.coins, 30, PAL.ink, { font: 'title' }); } }
  const b = y - h / 2 + 74; p.button(x + 130, b, 420, 100, say(r.won ? T.next : T.again, lang), () => act(r.won ? 'next' : 'again'), 'main', 38); p.button(x - 240, b, 260, 84, say(T.inn, lang), () => act('inn'), 'side', 30); p.first(0); p.back = () => act('inn'); void q; return point(ctx, p);
}

export function ending(ctx: Ctx, done: () => void): Page {
  const lang = langOf(ctx), p = new Page(ctx, 40).awake(); ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, 'hall'), layer: -20 }); [0, 3, 6, 8, 2, 11, 7].forEach((g, i) => p.image(-560 + i * 126, 70, pic(ctx, 'g.' + g), 1, 1)); p.image(372, 66, pic(ctx, 'host'), 1.1, 2); p.image(250, -20, pic(ctx, 'cat'), 1, 2); p.image(446, 150, pic(ctx, 'pen'), 1.4, 3);
  p.panel(-60, 290, 900, 96, 'red'); p.text(-60, 292, say(T.end, lang), 44, PAL.cream, { font: 'title', room: 840 }); p.panel(0, -210, 1160, 250, 'board'); const a = fill(say(T.end1, lang), 32, 1060, 90), b = fill(say(T.end2, lang), 28, 760, 90); p.text(0, -140, a.text, a.size, PAL.red, { room: 1080 }); p.text(-160, -250, b.text, b.size, PAL.ink, { room: 780 }); p.button(410, -260, 280, 96, say(T.write, lang), done, 'main', 32); p.back = done; return point(ctx, p);
}

/** After night forty: today's sign, one of your own, any night again. */
export function more(ctx: Ctx, go: Go): Page {
  const lang = langOf(ctx), k = load(ctx), p = new Page(ctx, 40).awake(); ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, 'front'), layer: -20 }); p.shade(0.45); const own = k.own, again = (f: (q: Kept) => void): void => { const q = load(ctx); f(q); store(ctx, q); go.again(); };
  p.panel(-326, 176, 600, 330, 'board'); p.text(-326, 306, say(T.daily, lang), 36, PAL.red, { font: 'title', room: 560 }); const d = daily(), fd = fill(phrase(d, lang), 26, 540, 70); drawSign(ctx, d, -326, 226, d.kind === 'both' ? 0.85 : 1, 45, (a) => p.keep(a)); p.text(-326, 146, fd.text, fd.size, PAL.ink, { room: 560 }); p.text(-450, 58, even(k.daily[0] === today() ? say(T.dailyL, lang, k.daily[1]) : say(T.dailyN, lang), 24, 300), 24, '#74402f', { room: 320 }); p.button(-160, 60, 230, 80, say(T.start, lang), go.daily, 'main', 28);
  p.panel(312, 176, 630, 330, 'board'); p.text(312, 306, say(T.write, lang), 36, PAL.red, { font: 'title', room: 590 }); const slots = drawSign(ctx, own, 300, 226, own.kind === 'both' ? 0.85 : 1, 45, (a) => p.keep(a)), l = Object.keys(NAMES), twice = new Set(own.on).size < own.on.length, fo = fill(twice ? say(T.same, lang) : phrase(own, lang), 26, 580, 70); p.text(312, 146, fo.text, fo.size, twice ? PAL.red : PAL.ink, { room: 600 });
  slots.forEach((s, n) => { if (own.kind === 'both' && n === 3) return; const a = p.keep(ctx.world.spawn({ x: s.x, y: 226, layer: 50, shape: { kind: 'rect', width: 80, height: 84, color: PAL.cream } })) as Actor; a.alpha = 0.004; p.spot(s.x, 226, 84, 88, () => again((q) => { const c = q.own.on; let v = l.indexOf(c[s.i]); do v = (v + 1) % l.length; while (c.includes(l[v])); c[s.i] = l[v]; }), a); });
  p.text(200, 86, say(T.writeL, lang), 24, '#74402f', { room: 330 }); p.button(130, 44, 200, 56, '', () => again((q) => { const n = KINDS[(KINDS.indexOf(q.own.kind) + 1) % 9]; q.own.kind = n; while (q.own.on.length > many(n)) q.own.on.pop(); while (q.own.on.length < many(n)) q.own.on.push(l.find((o) => !q.own.on.includes(o))!); }), 'side'); p.image(94, 44, pic(ctx, 'arrow'), 0.7, 5); p.image(166, 44, pic(ctx, 'arrowb'), 0.7, 5); if (!twice) p.button(490, 60, 230, 80, say(T.hang, lang), () => go.own(own), 'main', 30);
  p.panel(0, -176, 1250, 322, 'board'); p.text(-470, -46, say(T.nights, lang), 28, PAL.red, { room: 280 }); for (let i = 0; i < 40; i++) p.button(-574 + (i % 14) * 88, -118 - Math.floor(i / 14) * 70, 80, 58, String(i + 1), () => go.night(i), 'side', 26); p.button(500, -46, 200, 60, say(T.back, lang), go.title, 'main', 28); p.back = go.title; return point(ctx, p);
}
export { ICONS, W };
