// The Moon for a Clock: the moon of this very night over the sea, the island with its eighteen houses, envelopes, letters
// to the clock maker and the two evenings side by side.
import { defineGame, type Actor, type Ctx } from '../../../engine/api/core';
import { C, HOUSES, PICTURES, moonName, need } from './art';
import { Play, hhmm, type End, type Mode } from './play';
import { BARE, BEFORE, LETTERS, NEWS, PRICES, TOOLS, hour, lightOn, lit, pay, place, type Tool } from './sky';
import { LAYER, Sheet, dress, load, store, write, type Store } from './ui';
import { DOOR, FAIL, LESSON, NAME, NEWSLINE, T, TITLE, TOOL, langOf, phase, say, turnSky, type Lang } from './words';

let sheet: Sheet | null = null, play: Play | null = null, s: Store;
const open = (ctx: Ctx): Sheet => { sheet?.kill(); return (sheet = new Sheet(ctx)); };
const enter = (ctx: Ctx): void => { s = load(ctx); turnSky(s.down); dress(ctx); play = null; sheet?.kill(); sheet = null; };
const spawn = (ctx: Ctx, image: string, x: number, y: number, w: number, h: number, layer: number = LAYER.back): Actor => { need(ctx, [image]); return ctx.world.spawn({ x, y, image, size: { width: w, height: h }, layer }); };
const disc = (a: Actor): Actor => { if (s.down) a.scaleX = -a.scaleX; return a; };

// ───────── Title: tonight's moon ─────────
function title(ctx: Ctx): void {
  enter(ctx); const l = langOf(ctx), light = lightOn(Date.now()), k = Math.max(0.12, lit(light)); spawn(ctx, 'night', 0, 0, 760, 1000); const m = disc(spawn(ctx, moonName(light), 40, 236, 470, 470, LAYER.back + 1)); m.alpha = 0; void m.tween({ alpha: 1 }, 1.2); void k;
  spawn(ctx, 'land', 0, -112, 760, 130, LAYER.back + 4); spawn(ctx, 'tower', -196, -34, 74, 138, LAYER.back + 3); spawn(ctx, 'boat', 204, -136, 104, 76, LAYER.back + 5); spawn(ctx, 'walk-0', 20, -112, 62, 85, LAYER.back + 5);
  const t = write(ctx, 0, 236, say(TITLE, l), l === 'zh' ? 124 : l === 'ja' ? 116 : 78, C.pale, LAYER.back + 8, { font: 'title', outline: { color: C.ink, width: 16 } }); if (t.width > 500) t.scaleX = t.scaleY = 500 / t.width; menu(ctx); ctx.audio.music('night', { volume: 0.32 });
}
function menu(ctx: Ctx): void {
  const p = open(ctx), l = langOf(ctx); p.text(0, -208, say(T.under, l), 24, C.pale, { room: 480, outline: { color: C.ink, width: 6 } }); p.button(0, -284, 360, 86, say(s.at < 18 ? T.take : T.map, l), () => ctx.goto('map'), 'main', 32);
  p.button(-126, -368, 240, 58, say(T.tonight, l), () => tonight(ctx), 'side', 22); p.button(126, -368, 240, 58, say(T.sit, l), () => ctx.goto('play', { kind: 'sit' }), 'side', 22); p.button(-126, -436, 240, 58, say(T.notes, l), () => notes(ctx, () => menu(ctx)), 'side', 22); p.button(126, -436, 240, 58, say(T.help, l), () => help(ctx, () => menu(ctx)), 'side', 22);
}
function tonight(ctx: Ctx): void {
  const p = open(ctx), l = langOf(ctx), at = new Date(); at.setHours(21, 0, 0, 0); const light = lightOn(at.getTime()), off = place(light, 21), h = '21:00'; p.shade(0.8); p.panel(0, 0, 510, 880, 'page'); p.text(0, 392, say(T.tonight, l), 36, C.moon, { font: 'title', room: 450 }); disc(p.image(0, 206, moonName(light), 340)); p.text(0, 36, `${say(phase(light), l)} · ${say(T.quarter, l, Math.round(lit(light) * 100))}`, 22, C.pale, { room: 460 });
  const f = Math.round(Math.abs(off) / 5) / 2, fists = f === 1 ? say(T.fist1, l) : say(T.fist, l, f), line = lit(light) < 0.015 ? say(T.none, l) : off < -84 ? say(T.notUp, l, h, hhmm(hour(light, -90))) : off > 84 ? say(T.gone, l, h, hhmm(hour(light, 90))) : say(T.up, l, h, Math.abs(off) < 3 ? say(T.up0, l) : say(off < 0 ? T.upL : T.upR, l, fists));
  p.text(0, -50, line, 28, C.moon, { width: 450 }); p.text(0, -152, say(T.real, l), 19, C.soft, { width: 450 }); if (s.seen) p.text(0, -222, say(T.seenN, l, s.seen), 20, C.soft); p.button(-116, -292, 210, 64, say(T.clouds, l), () => menu(ctx), 'side'); p.button(116, -292, 210, 64, say(T.seen, l), () => { s.seen++; store(ctx, s); ctx.audio.play('yes', { volume: 0.5 }); menu(ctx); }, 'main'); p.button(0, -376, 220, 56, say(T.close, l), () => menu(ctx), 'side', 21); p.back = () => menu(ctx);
}
/** The notebook: everything the old man has said, the rule at the end, the other half of the world. */
function notes(ctx: Ctx, close: () => void, from = 0): void {
  const p = open(ctx), l = langOf(ctx), all = [...s.learnt].sort((a, b) => a - b), per = 4, last = from + per >= all.length; p.shade(0.8); p.panel(0, 0, 510, 900, 'page'); p.text(0, 400, say(T.notes, l), 36, C.moon, { font: 'title' }); if (!all.length) p.text(0, 120, say(T.empty, l), 24, C.soft);
  all.slice(from, from + per).forEach((k, i) => { const y = 296 - i * 128, light = [180, 180, 180, 170, 90, 270, 180, 45, 315, 135, 225, 0][k]; if (k < 11) disc(p.image(-194, y, moonName(light), 96)); else p.image(-194, y, 'cloud', 88, 39); p.text(50, y, say(LESSON[k].text, l), 20, C.pale, { width: 350, align: 'left' }); });
  if (last && all.length) { p.panel(0, -196, 450, 2, 'rule'); p.text(0, -232, say(T.rule, l), 18, C.soft, { width: 450 }); } if (all.length > per) { if (from) p.key(-190, -396, 70, 70, () => notes(ctx, close, from - per), p.image(-190, -396, 'b-back', 66)); if (!last) { const a = p.image(190, -396, 'b-back', 66); a.scaleX = -a.scaleX; p.key(190, -396, 70, 70, () => notes(ctx, close, from + per), a); } }
  const t = p.panel(-200, -306, 38, 38, 'side'); if (s.down) p.text(-200, -304, '✓', 26, C.moon); p.text(-168, -306, say(T.half2, l), 20, C.pale, { align: 'left', room: 380 }); p.key(-20, -306, 420, 54, () => { s.down = !s.down; turnSky(s.down); store(ctx, s); notes(ctx, close, from); }, t); const c = p.panel(20, -306, 410, 54, 'clear'); c.onTap(() => { s.down = !s.down; turnSky(s.down); store(ctx, s); notes(ctx, close, from); });
  p.button(0, -396, 220, 60, say(T.close, l), close, 'main'); p.back = close;
}
function help(ctx: Ctx, close: () => void): void {
  const p = open(ctx), l = langOf(ctx), d = ctx.input.device; p.shade(0.8); p.panel(0, 0, 510, 800, 'page'); p.text(0, 346, say(T.help, l), 36, C.moon, { font: 'title' }); disc(p.image(-150, 216, moonName(180), 150)); p.image(0, 216, 'fist', 84); p.image(150, 216, 'dial', 150); { const a = p.image(150, 216, 'needle', 22, 140, 1); a.angle = 20; }
  [LESSON[0].text, LESSON[1].text].forEach((t, i) => p.text(0, 76 - i * 106, say(t, l), 22, C.pale, { width: 450 })); p.text(0, -140, say(T.measure, l), 20, C.soft, { width: 450 }); p.text(0, -232, say(d === 'touch' ? T.touch : d === 'pad' ? T.pad : T.keys, l), 20, C.moon, { width: 450 }); p.button(0, -330, 240, 64, say(T.yes, l), close, 'main'); p.back = close;
}

// ───────── The island ─────────
function map(ctx: Ctx, data?: unknown): void {
  enter(ctx); ctx.platform.mayLeave(true); spawn(ctx, 'island', 0, 0, 760, 1000); ctx.audio.music('night', { volume: 0.3 }); const o = data as { letter?: number; box?: boolean; two?: boolean } | undefined; if (o?.two) two(ctx); else if (o?.box) box(ctx, () => island(ctx)); else if (o?.letter !== undefined && o.letter < 18) letter(ctx, o.letter); else if (!s.before.length && !s.skip && !s.at) first(ctx); else island(ctx);
}
function island(ctx: Ctx): void {
  const p = open(ctx), l = langOf(ctx); HOUSES.forEach(([x, y], n) => { const done = n < s.at, now = n === s.at, a = p.image(x, -y, done || now ? 'house-lit' : 'house', now ? 82 : 62); if (n > s.at) a.alpha = 0.75; if (now) p.image(x, -y, 'here', 98); if (s.gold.includes(n)) p.image(x + 24, 20 - y, 'mark-gold', 34, 34, 1); if (s.bare.includes(n)) p.image(x - 24, 20 - y, 'mark-bare', 34, 34, 1); if (done || now) { p.key(x, -y, 72, 72, () => letter(ctx, n), a); if (now) p.first(p.count - 1); } });
  p.panel(150, 440, 200, 54, 'dark'); p.image(88, 440, 'stamp', 34, 40); p.text(114, 440, String(s.coins), 28, C.moon, { font: 'num', align: 'left', room: 100 }); p.key(-226, 440, 70, 70, () => ctx.goto('title'), p.image(-226, 440, 'b-back', 66)); p.back = () => ctx.goto('title');
  if (s.at >= 18) p.button(-130, -438, 240, 64, say(s.after.length ? T.two : T.check, l), () => (s.after.length ? two(ctx) : lastAsk(ctx)), 'main', 22); else p.button(-130, -438, 240, 64, say(T.letter, l, s.at + 1), () => letter(ctx, s.at), 'main'); p.button(130, -438, 240, 64, say(T.box, l), () => box(ctx, () => island(ctx)), 'side'); if (s.at >= 18) { p.button(-20, 440, 130, 54, say(T.night, l), () => night(ctx), 'side', 21); }
}
function first(ctx: Ctx): void { const p = open(ctx), l = langOf(ctx); p.shade(0.6); p.panel(0, 0, 480, 520, 'page'); p.image(0, 136, 'who-old-glad', 170, 214); p.text(0, -36, say(T.before, l), 26, C.pale, { width: 420 }); p.button(0, -140, 300, 76, say(T.beforeGo, l), () => ctx.goto('play', { kind: 'first' }), 'main', 28); p.button(0, -214, 200, 50, say(T.skip, l), () => { s.skip = true; store(ctx, s); letter(ctx, 0); }, 'side', 20); p.back = () => ctx.goto('title'); }
function lastAsk(ctx: Ctx): void { const p = open(ctx), l = langOf(ctx); p.shade(0.6); p.panel(0, 0, 480, 520, 'page'); p.image(0, 136, 'who-old', 170, 214); p.text(0, -36, say(T.after, l), 26, C.pale, { width: 420 }); p.button(0, -140, 300, 76, say(T.beforeGo, l), () => ctx.goto('play', { kind: 'last' }), 'main', 28); p.button(0, -214, 200, 50, say(T.close, l), () => island(ctx), 'side', 20); p.back = () => island(ctx); }
const long = (m: number, l: Lang): string => { m = Math.round(m); return m < 60 ? say(T.min, l, m) : say(T.hrs, l, Math.floor(m / 60), m % 60); };
const mean = (a: number[]): number => a.reduce((x, y) => x + Math.abs(y), 0) / (a.length || 1);
/** What was said on the first evening, what is said now, and how it is. */
function two(ctx: Ctx): void {
  const p = open(ctx), l = langOf(ctx), had = s.before.length === 3; p.shade(0.7); p.panel(0, 0, 510, 900, 'page'); p.text(0, 398, say(T.two, l), 36, C.moon, { font: 'title' }); if (had) p.text(40, 344, say(T.then, l), 21, C.soft); p.text(170, 344, say(T.now, l), 21, C.moon);
  BEFORE.forEach((b, i) => { const y = 246 - i * 160, t = hour(b.light, b.off); disc(p.image(-160, y, moonName(b.light), 170)).angle = -b.off * 0.62 * (s.down ? -1 : 1); p.text(-52, y, hhmm(t), 28, C.pale, { font: 'num' }); const col = (x: number, e: number, c: string): void => { p.text(x, y + 14, hhmm(t + e / 60), 28, c, { font: 'num' }); p.text(x, y - 20, (e > 0 ? '+' : '') + say(T.min, l, e), 18, C.soft, { room: 120 }); }; if (had) col(46, s.before[i], C.pale); col(170, s.after[i], C.moon); });
  p.text(0, -240, had ? say(T.both, l, long(mean(s.before), l), long(mean(s.after), l)) : say(T.only, l, long(mean(s.after), l)), 26, C.moon, { width: 460 }); p.button(-120, -372, 220, 64, say(T.close, l), () => island(ctx), 'side'); p.button(120, -372, 220, 64, say(T.beforeGo, l), () => lastAsk(ctx), 'main'); p.back = () => island(ctx);
}
function letter(ctx: Ctx, n: number, bare = false): void {
  const p = open(ctx), l = langOf(ctx), t = LETTERS[n]; p.shade(0.6); p.image(0, 120, 'envelope', 520, 328, -3); need(ctx, ['who-' + t.who]); p.image(-150, 82, 'who-' + t.who, 142, 179); p.image(196, 214, 'stamp', 56, 65); p.text(70, 132, say(NAME[t.who], l), 30, C.ink, { font: 'title', width: 270 }); p.text(70, 58, say(T.slack, l, bare ? BARE.slack : t.slack), 20, C.blue, { width: 270 }); p.text(0, 330, say(T.letter, l, n + 1), 34, C.moon, { font: 'title' });
  p.button(0, -120, 340, 84, say(T.take, l), () => ctx.goto('play', { kind: 'letter', n, bare }), 'main', 30); if (n < s.at && s.own.length) { const a = p.panel(0, -210, 420, 58, bare ? 'main' : 'side', 1); p.text(0, -209, say(T.bare, l), 22, bare ? C.ink : C.pale, { room: 390 }); p.key(0, -210, 420, 58, () => letter(ctx, n, !bare), a); p.text(0, -262, say(T.bareHow, l, BARE.slack), 19, C.soft, { room: 480 }); }
  if (!bare && s.own.length) s.own.forEach((o, i) => p.image((i - (s.own.length - 1) / 2) * 82, -330, 't-' + o, 74)); p.button(0, -430, 220, 58, say(T.map, l), () => island(ctx), 'side'); p.back = () => island(ctx);
}
/** Letters that Xi writes herself. */
function box(ctx: Ctx, close: () => void): void {
  const p = open(ctx), l = langOf(ctx), t: Tool | undefined = TOOLS[s.own.length]; p.shade(0.75); p.panel(0, 0, 510, 910, 'page'); p.text(-220, 408, say(T.box, l), 34, C.moon, { font: 'title', align: 'left', room: 260 }); p.image(128, 408, 'stamp', 34, 40); p.text(154, 408, String(s.coins), 28, C.moon, { font: 'num', align: 'left', room: 80 });
  p.image(-170, 286, 'who-maker', 116, 146); if (t) { p.text(66, 330, say(T.ding, l), 25, C.pale, { font: 'title', room: 330 }); p.text(66, 272, `“${say(TOOL[t][1], l)}”`, 22, C.moon, { width: 330 }); if (s.coins >= PRICES[t]) p.button(66, 206, 250, 62, `${say(T.post, l)}  ${PRICES[t]}`, () => { s.coins -= PRICES[t]; s.own.push(t); store(ctx, s); ctx.platform.event('buy', { what: t }); ctx.audio.play('page', { volume: 0.6 }); answer(ctx, t, close); }, 'main', 24); else p.text(66, 208, say(T.short, l, PRICES[t] - s.coins), 22, C.soft, { room: 330 }); if (!s.own.length) p.text(0, 142, say(T.dingHow, l), 19, C.soft, { width: 460 }); } else p.text(66, 286, say(T.all, l), 23, C.pale, { width: 330 });
  if (s.own.length) s.own.forEach((o, i) => { const x = -168 + i * 112; const a = p.image(x, 128, 't-' + o, 82); p.key(x, 128, 90, 90, () => answer(ctx, o, close), a); }); p.panel(0, 72, 450, 2, 'rule'); p.text(0, 38, say(T.news, l), 24, C.pale, { font: 'title', room: 450 });
  for (let k = 0; k < 8; k++) { const x = -168 + (k % 4) * 112, y = -56 - Math.floor(k / 4) * 140, who = LETTERS[k * 2].who, had = s.news.includes(k), can = s.at > k * 2 + 1; if (!can) { const a = p.image(x, y, 'news', 80, 64); a.alpha = 0.25; continue; } const a = p.image(x, y + 8, had ? 'who-' + who + '-glad' : 'who-' + who, 84, 106); p.key(x, y, 100, 126, () => { if (!had) { if (s.coins < NEWS) { ctx.audio.play('no', { volume: 0.4 }); return; } s.coins -= NEWS; s.news.push(k); store(ctx, s); } ctx.audio.play('page', { volume: 0.5 }); told(ctx, k, close); }, a); if (!had) { p.image(x - 18, y - 58, 'stamp', 22, 26); p.text(x + 14, y - 58, String(NEWS), 20, s.coins >= NEWS ? C.moon : C.soft, { font: 'num' }); } }
  p.button(0, -400, 240, 64, say(T.close, l), close, 'main'); p.back = close;
}
function answer(ctx: Ctx, t: Tool, close: () => void): void { const p = open(ctx), l = langOf(ctx), b = (): void => box(ctx, close); p.shade(0.75); p.panel(0, 0, 480, 640, 'page'); p.image(-120, 190, 'who-maker-glad', 150, 189); p.image(96, 190, 't-' + t, 150); p.text(0, 56, say(TOOL[t][0], l), 28, C.moon, { font: 'title', room: 430 }); p.text(0, -50, say(TOOL[t][2], l), 25, C.pale, { width: 420 }); p.button(0, -250, 240, 66, say(T.yes, l), b, 'main'); p.back = b; }
function told(ctx: Ctx, k: number, close: () => void): void { const p = open(ctx), l = langOf(ctx), b = (): void => box(ctx, close), who = LETTERS[k * 2].who; p.shade(0.75); p.panel(0, 0, 480, 600, 'page'); p.image(0, 156, 'who-' + who + '-glad', 170, 214); p.text(0, 22, say(NAME[who], l), 25, C.moon, { font: 'title', room: 430 }); p.text(0, -86, say(NEWSLINE[k], l), 25, C.pale, { width: 420 }); p.button(0, -234, 240, 66, say(T.close, l), b, 'main'); p.back = b; }
function night(ctx: Ctx): void { const p = open(ctx), l = langOf(ctx); p.shade(0.7); p.panel(0, 0, 480, 520, 'page'); disc(p.image(0, 150, moonName(225), 190)); p.text(0, 24, say(T.night, l), 34, C.moon, { font: 'title' }); p.text(0, -54, say(T.nightHow, l), 23, C.pale, { width: 420 }); if (s.night) p.text(0, -120, say(T.best, l, s.night), 20, C.soft); p.button(0, -174, 280, 70, say(T.start, l), () => ctx.goto('play', { kind: 'night' }), 'main', 27); p.button(0, -330, 200, 56, say(T.close, l), () => island(ctx), 'side'); p.back = () => island(ctx); }

// ───────── Over the sky ─────────
function shut(ctx: Ctx): void { sheet?.kill(); sheet = null; ctx.platform.mayLeave(false); }
/** A cup of tea on the quay wall. */
function pause(ctx: Ctx): void {
  const p = open(ctx), l = langOf(ctx), m = play!.mode; ctx.platform.mayLeave(true); p.shade(0.7); p.image(0, 210, 'who-xi-glad', 200, 252); p.panel(0, -110, 420, 430, 'page', -1); p.text(0, 46, say(T.paused, l), 34, C.moon, { font: 'title', room: 380 }); p.button(0, -34, 330, 74, say(T.resume, l), () => shut(ctx), 'main', 27); p.back = () => shut(ctx);
  p.button(0, -112, 330, 58, say(T.notes, l), () => notes(ctx, () => pause(ctx)), 'side'); if (m.kind === 'letter') p.button(0, -180, 330, 58, say(T.redo, l), () => { s.tries[m.n] = (s.tries[m.n] ?? 0) + 1; store(ctx, s); ctx.goto('map', { letter: m.n }); }, 'side', 21); p.button(0, m.kind === 'letter' ? -248 : -180, 330, 58, say(T.title, l), () => ctx.goto('title'), 'side');
}
function card(ctx: Ctx): void {
  const p = open(ctx), l = langOf(ctx), fine = s.own.includes('fine'), n = fine ? 24 : 12, c = fine ? 4 : 3, W = 480 / c, H = fine ? 122 : 178; p.shade(0.75); p.panel(0, 0, 520, 900, 'page'); p.text(0, 408, say(T.cardHow, l), 28, C.moon, { font: 'title', room: 460 });
  for (let k = 0; k < n; k++) { const light = (k * 360) / n, x = -240 + W * ((k % c) + 0.5), y = 408 - H * 0.62 - Math.floor(k / c) * H; disc(p.image(x, y + 10, moonName(light), fine ? 112 : 160)); p.text(x, y - (fine ? 44 : 66), hhmm(hour(light, 0)), 21, C.pale, { font: 'num' }); } p.button(0, -406, 220, 58, say(T.close, l), () => shut(ctx), 'main'); p.back = () => shut(ctx);
}
function result(ctx: Ctx, e: End): void {
  const m = play!.mode, l = langOf(ctx); ctx.platform.mayLeave(true); if (m.kind === 'first') { s.before = e.errs; store(ctx, s); ctx.platform.event('before', { off: Math.round(mean(e.errs)) }); ctx.goto('map', { letter: 0 }); return; } if (m.kind === 'last') { s.after = e.errs; store(ctx, s); ctx.platform.event('after', { off: Math.round(mean(e.errs)) }); ctx.goto('map', { two: true }); return; }
  const p = open(ctx); p.shade(0.75); p.panel(0, 0, 510, 900, 'page');
  if (m.kind === 'night') { const n = e.hits; if (n > s.night) s.night = n; store(ctx, s); void ctx.platform.rank.submit(n, 'night'); ctx.platform.event('level_pass', { kind: 'night', skies: n }); p.image(0, 210, 'who-old-glad', 220, 277); p.text(0, 22, say(T.dayEnd, l), 34, C.moon, { font: 'title' }); p.text(0, -70, String(n), 100, C.moon, { font: 'num' }); p.text(0, -150, say(T.nightGot, l, n), 23, C.pale); p.text(0, -196, say(T.best, l, s.night), 20, C.soft); p.button(0, -300, 300, 74, say(T.start, l), () => ctx.goto('play', m), 'main', 27); p.button(0, -386, 220, 58, say(T.map, l), () => ctx.goto('map'), 'side'); p.back = () => ctx.goto('map'); ctx.audio.play('won', { volume: 0.5 }); return; }
  if (m.kind !== 'letter') return; const { n } = m, t = LETTERS[n], fresh = n === s.at, coins = fresh ? pay(n, e.ok) : 0; s.coins += coins; s.tries[n] = (s.tries[n] ?? 0) + 1; if (e.ok) { if (fresh) s.at++; if (e.gold && !s.gold.includes(n)) s.gold.push(n); if (m.bare && !s.bare.includes(n)) s.bare.push(n); } store(ctx, s); ctx.platform.event(e.ok ? 'level_pass' : 'level_fail', { letter: n + 1, bare: !!m.bare, hits: e.hits, off: Math.round(mean(e.errs)) });
  p.image(0, 292, e.ok ? 'door' : 'away', 498, 267); if (e.ok) { p.image(0, 246, 'who-' + t.who + '-glad', 146, 184, 1); p.panel(0, 156, 498, 6, 'rule'); } p.text(0, 116, say(e.ok ? T.ok : T.miss, l), 38, e.ok ? C.moon : C.coral, { font: 'title', room: 460 }); p.text(0, 38, say(e.ok ? DOOR[n] : FAIL[(s.tries[n] + n) % 3], l), 24, C.pale, { width: 450 });
  const slack = play!.slack; e.errs.forEach((v, i) => { const x = -150 + i * 150, ok = Math.abs(v) <= slack; p.panel(x, -72, 138, 86, ok ? 'side' : 'dark'); p.text(x, -56, Math.abs(v) <= 10 ? '✓' : String(Math.abs(v)), 34, ok ? C.moon : C.coral, { font: Math.abs(v) <= 10 ? 'text' : 'num' }); p.text(x, -94, say(T.min, l, Math.abs(v) <= 10 ? '0–10' : '').trim(), 18, C.soft, { room: 126 }); }); p.text(0, -140, say(T.hits, l, e.hits), 20, C.soft, { room: 450 });
  let y = -186; if (coins) { p.image(-34, y, 'stamp', 34, 40); p.text(-8, y, '+' + coins, 30, C.moon, { font: 'num', align: 'left' }); if (!e.ok) p.text(120, y, say(T.half, l), 18, C.soft, { room: 200 }); y -= 46; } if (e.ok && e.gold) { p.image(-176, y, 'mark-gold', 44); p.text(-146, y, say(T.gold, l), 21, C.moon, { align: 'left', room: 350 }); y -= 46; } else if (e.ok && m.bare) { p.image(-176, y, 'mark-bare', 44); p.text(-146, y, say(T.bareWon, l), 21, C.coral, { align: 'left', room: 350 }); }
  const won = e.ok, on = (): void => { void ctx.platform.ads.break().then(() => ctx.goto('map', won ? (fresh && s.at < 18 ? { letter: s.at } : undefined) : { letter: n })); }; p.button(0, -312, 320, 78, say(!won ? T.again : fresh && s.at < 18 ? T.next : T.map, l), on, 'main', 28); const isle = won && !(fresh && s.at < 18); p.button(-120, -400, 220, 58, say(isle ? T.again : T.map, l), () => ctx.goto('map', isle ? { letter: n } : undefined), 'side'); p.button(120, -400, 220, 58, say(T.box, l), () => ctx.goto('map', { box: true }), 'side'); p.back = () => ctx.goto('map'); ctx.audio.play(won ? 'won' : 'lost', { volume: 0.55 }); if (won && (e.gold || m.bare)) ctx.time.after(0.8, () => ctx.audio.play('stamp', { volume: 0.6 }));
}

const SFX = ['tick', 'step', 'tap', 'yes', 'spot', 'no', 'won', 'lost', 'page', 'stamp'];
export default defineGame({
  screen: { width: 540, height: 960, orientation: 'portrait' },
  assets: {
    images: PICTURES, sounds: Object.fromEntries(SFX.map((n) => [n, `sfx/${n}.wav`])), music: { night: 'sfx/night.wav', sea: 'sfx/sea.wav' },
    fonts: { num: 'fonts/num.ttf', title: { ja: 'fonts/title.ttf', en: 'fonts/title.ttf', zh: 'fonts/title-zh.ttf' }, text: { ja: 'fonts/text.ttf', en: 'fonts/text.ttf', zh: 'fonts/text-zh.ttf' } },
  },
  // In this order a gamepad has them on A, X, B, Y.
  actions: {
    move: { kind: 'stick', label: 'Move', keys: 'arrows' },
    ok: { kind: 'button', label: 'OK', keys: ['Space', 'Enter', 'NumpadEnter'] },
    card: { kind: 'button', label: 'Card', keys: ['KeyL', 'KeyX'] },
    undo: { kind: 'button', label: 'Back', keys: ['Backspace', 'KeyZ'] },
    fine: { kind: 'button', label: 'Fine', keys: ['ShiftLeft', 'ShiftRight'] },
    pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
  },
  start: 'title',
  scenes: {
    title: { controls: 'none', enter(ctx) { title(ctx); }, update(_ctx, dt) { sheet?.update(dt); } },
    map: { controls: 'none', enter(ctx, data) { map(ctx, data); }, update(_ctx, dt) { sheet?.update(dt); } },
    play: {
      controls: 'none',
      enter(ctx, data) { enter(ctx); ctx.platform.mayLeave(false); const m = (data ?? { kind: 'letter', n: Math.min(s.at, 17) }) as Mode; if (m.kind !== 'sit') ctx.platform.event('start', { kind: m.kind, letter: m.kind === 'letter' ? m.n + 1 : 0 }); play = new Play(ctx, s, m, { pause: () => pause(ctx), end: (e) => result(ctx, e), card: () => card(ctx) }); ctx.audio.music('sea', { volume: 0.4 }); },
      update(_ctx, dt) { dt = Math.min(dt, 0.1); const was = !sheet; if (sheet) sheet.update(dt); play?.update(dt, was); },
    },
  },
});
