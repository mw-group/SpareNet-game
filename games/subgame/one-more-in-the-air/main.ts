// One More in the Air: the wall with the arc, the street of fourteen signs, the show, the people who stay.
import { defineGame, type Actor, type Ctx } from '../../../engine/api/core';
import { C, FANS, PICTURES, need } from './art';
import { BEAT, MOST, NAMES, PLACES as DATA, regulars, stay, tenths, type Kind } from './juggle';
import { Play, type End, type Mode } from './play';
import { LAYER, Sheet, dress, load, store, write, type Store } from './ui';
import { GIFTS, KID, PEER, PLACES, T, THINGS, TITLE, langOf, say } from './words';

let sheet: Sheet | null = null, play: Play | null = null, s: Store, flying: { a: Actor; u: number }[] = [];
const open = (ctx: Ctx): Sheet => { sheet?.kill(); return (sheet = new Sheet(ctx)); };
const enter = (ctx: Ctx): void => { s = load(ctx); dress(ctx); play = null; flying = []; sheet?.kill(); sheet = null; };
const lamps = (): number => s.best.filter((b) => b >= 10).length;

// ───────── Title ─────────
function title(ctx: Ctx): void {
  enter(ctx); const l = langOf(ctx); need(ctx, ['front', 'arc', 'me-hold', ...NAMES]); ctx.world.spawn({ x: 0, y: 0, image: 'front', size: { width: 700, height: 1000 }, layer: LAYER.back }); ctx.world.spawn({ x: 0, y: -14, image: 'arc', size: { width: 520, height: 420 }, layer: LAYER.rows }); ctx.world.spawn({ x: -20, y: -92, image: 'me-hold', size: { width: 250, height: 250 }, layer: LAYER.me });
  NAMES.forEach((n, i) => flying.push({ a: ctx.world.spawn({ x: 0, y: 0, image: n, size: { width: 82, height: 82 }, layer: LAYER.thing }), u: i / NAMES.length })); glide(0);
  const big = l === 'en' ? [92, 74] : l === 'ja' ? [98, 98] : [118, 118]; TITLE.forEach((w, i) => { const t = write(ctx, i ? 26 : -26, i ? 262 : 376, say(w, l), big[i], i ? C.sky : C.pink, LAYER.hud, { font: 'title', outline: { color: '#120b24', width: 10 } }); if (t.width > 480) t.scaleX = t.scaleY = 480 / t.width; });
  menu(ctx); ctx.audio.music('street', { volume: 0.4 });
}
/** The seven things travel slowly along the arc. */
function glide(dt: number): void { for (const f of flying) { f.u = (f.u + dt * 0.035) % 1; const a = Math.PI * (1.22 - 1.44 * f.u); f.a.x = Math.cos(a) * 208; f.a.y = Math.sin(a) * 168 - 18; const e = Math.min(1, f.u * 9, (1 - f.u) * 9); f.a.alpha = e; } }
function menu(ctx: Ctx): void { const p = open(ctx), l = langOf(ctx); p.text(0, -240, say(T.under, l), 24, C.white, { room: 480 }); p.button(0, -314, 400, 96, say(T.start, l), () => (s.taught ? ctx.goto('street') : ctx.goto('play', { kind: 'place', n: 0 })), 'main', 30); p.button(0, -412, 260, 66, say(T.help, l), () => help(ctx, () => menu(ctx)), 'side', 24); }
function help(ctx: Ctx, close: () => void): void {
  const p = open(ctx), l = langOf(ctx), d = ctx.input.device; p.shade(0.86); p.panel(0, 0, 500, 860, 'page'); p.text(0, 376, say(T.help, l), 38, C.gold, { room: 440 }); p.image(-120, 292, 'rung-on', 190, 41); p.image(-120, 292, 'apple', 74); p.image(120, 292, 'rung', 190, 41); p.image(120, 292, 'hat', 90, 70);
  [T.h1, T.h2, T.h3, T.h4, d === 'touch' ? T.touch : d === 'pad' ? T.pad : T.keys].forEach((t, i) => p.text(0, 190 - i * 112, say(t, l), 23, i === 4 ? C.sky : C.white, { width: 430 })); p.button(0, -366, 280, 78, say(T.yes, l), close, 'main', 30); p.back = close;
}

// ───────── The street ─────────
const SPOT = (n: number): [number, number] => { const r = Math.floor(n / 2), side = (n % 2 ? 1 : -1) * (r % 2 ? -1 : 1); return [side * 122, s.at >= 14 ? 326 - r * 82 : 316 - r * 94]; };
function street(ctx: Ctx, data?: unknown): void {
  enter(ctx); ctx.platform.mayLeave(true); need(ctx, ['street']); ctx.world.spawn({ x: 0, y: 0, image: 'street', size: { width: 700, height: 1000 }, layer: LAYER.back }); ctx.audio.music('street', { volume: 0.32 }); const n = (data as { n?: number } | undefined)?.n ?? Math.min(s.at, 13), g = GIFTS.find((x) => x.place === n && n === s.at && !s.met.includes(x.thing)); if (g) gift(ctx, n, g); else signs(ctx, n);
}
function signs(ctx: Ctx, at: number): void {
  const p = open(ctx), l = langOf(ctx); p.key(-222, 428, 76, 76, () => ctx.goto('title'), p.image(-222, 428, 'b-back', 72)); p.back = () => ctx.goto('title'); p.text(30, 442, say(T.with2, l, s.with), 28, C.gold, { room: 380 }); p.text(30, 404, say(T.lamps, l, lamps()), 21, C.white, { room: 380 });
  for (let n = 0; n < 14; n++) { const [x, y] = SPOT(n), shut = n > s.at, b = s.best[n] ?? 0; if (n === at) p.panel(x, y, 226, s.at >= 14 ? 82 : 92, 'pick2'); p.image(x - 26, y + 2, (shut ? 'off-' : 'sign-') + n, s.at >= 14 ? 98 : 112, s.at >= 14 ? 80 : 91); if (b >= 10) p.image(x + 70, y + 4, 'lamp', 48, 80); else if (!shut && b) p.text(x + 72, y - 6, String(b), 34, C.gold, { font: 'num' }); if (n === s.at) p.image(x + 74, y + 26, 'here', 44); if (!shut) p.key(x, y, 226, 80, () => signs(ctx, n), p.panel(x, y, 226, 80, 'clear', 6)); }
  p.panel(0, -388, 510, 176, 'page'); p.text(0, -330, say(PLACES[at], l), 32, C.white, { room: 460 }); const kinds = [...new Set(DATA[at].bag)], b = s.best[at] ?? 0; kinds.forEach((k, i) => { const n = DATA[at].bag.filter((x) => x === k).length, x = -200 + i * 84; p.image(x, -390, NAMES[k], 60); p.text(x + 36, -404, String(n), 22, C.gold, { font: 'num' }); }); if (b) p.text(-116, -442, say(T.best, l, b), 20, C.sky, { room: 240 }); p.button(136, -404, 210, 100, say(T.show, l), () => ctx.goto('play', { kind: 'place', n: at }), 'main', 30); p.first(p.count - 1);
  if (s.at >= 14) { p.button(-130, -256, 244, 58, say(T.own, l), () => bag(ctx), 'side', 21); p.button(130, -256, 244, 58, say(T.all, l), () => hall(ctx), 'side', 21); }
}
/** Someone hands over a new thing. */
function gift(ctx: Ctx, n: number, g: (typeof GIFTS)[number]): void {
  const p = open(ctx), l = langOf(ctx), done = (): void => { s.met.push(g.thing); store(ctx, s); signs(ctx, n); }; p.panel(0, 20, 490, 780, 'page'); p.image(-216, 384, 'sign-' + n, 1, 1); p.image(0, 300, 'sign-' + n, 160, 130); p.text(0, 214, say(PLACES[n], l), 28, C.white, { room: 420 }); p.image(-90, 66, 'glad-' + g.fan, 200, 262); p.image(110, 80, NAMES[g.thing], 170); p.text(0, -92, say(g.who, l), 24, C.gold, { room: 430 }); p.text(0, -138, say(g.line, l), 23, C.white, { width: 420 }); p.text(0, -204, say(THINGS[g.thing][0], l), 32, C.mint, { room: 400 }); p.text(0, -246, say(THINGS[g.thing][1], l), 24, C.white, { room: 430 }); p.button(0, -316, 280, 80, say(T.yes, l), done, 'main', 30); p.back = done; ctx.audio.play('ooh', { volume: 0.4 });
}
/** Everyone who ever stayed, on the big square. */
function hall(ctx: Ctx): void {
  const p = open(ctx), l = langOf(ctx), all = s.people, cols = 6, show = all.slice(-36); p.panel(0, 30, 530, 860, 'page'); p.text(0, 424, `${say(T.all, l)}  ${all.length}`, 28, C.gold, { room: 470 }); let line = p.text(0, -268, say(T.hall, l), 24, C.white, { width: 470 });
  show.forEach((e, i) => { const x = (i % cols - 2.5) * 82, y = 350 - Math.floor(i / cols) * 96, f = e % 100, at = Math.floor(e / 100), a = p.image(x, y, 'fan-' + f, 72, 94, -Math.floor(i / cols) * 0); p.key(x, y, 80, 92, () => { line.kill(); line = p.text(0, -268, say(T.from, l, say(PLACES[at], l)), 24, C.gold, { width: 470 }); need(ctx, ['glad-' + f]); a.setImage('glad-' + f); }, a); }); p.button(0, -346, 260, 66, say(T.back, l), () => signs(ctx, 13), 'main', 26); p.first(p.count - 1); p.back = () => signs(ctx, 13);
}
function bag(ctx: Ctx): void {
  const p = open(ctx), l = langOf(ctx), o = s.own; p.panel(0, 20, 510, 860, 'page'); p.text(0, 398, say(T.own, l), 34, C.gold, { room: 450 }); p.text(0, 350, say(T.ownHow, l), 23, C.white, { room: 460 }); for (let i = 0; i < MOST; i++) { const x = (i - 2.5) * 78; p.panel(x, 276, 72, 80, 'tray'); if (o[i] !== undefined) p.key(x, 276, 72, 80, () => { o.splice(i, 1); store(ctx, s); bag(ctx); }, p.image(x, 276, NAMES[o[i]], 66)); }
  NAMES.forEach((n, i) => { const x = i < 6 ? (i % 2 ? 122 : -122) : 0, y = 164 - Math.floor(i / 2) * 104; p.panel(x, y, 232, 94, 'tray'); p.image(x - 72, y, n, 78); p.text(x + 38, y + 22, say(THINGS[i][0], l), 22, C.white, { room: 140 }); p.text(x + 38, y - 14, say(THINGS[i][1], l), 18, C.sky, { width: 148 }); p.key(x, y, 232, 94, () => { if (o.length < MOST) { o.push(i as Kind); store(ctx, s); bag(ctx); } }, p.panel(x, y, 232, 94, 'clear', 6)); });
  p.text(0, -252, s.row[0] ? say(T.rec, l, s.row[0], s.row[1].toFixed(1)) : say(T.recNone, l), 23, C.gold, { room: 460 }); p.button(-130, -338, 220, 76, say(T.back, l), () => signs(ctx, 13), 'side', 25); if (o.length) { p.button(122, -338, 240, 84, say(T.show, l), () => ctx.goto('play', { kind: 'own', bag: [...o] }), 'main', 30); p.first(p.count - 1); } p.back = () => signs(ctx, 13);
}

// ───────── The show ─────────
function shut(ctx: Ctx): void { sheet?.kill(); sheet = null; ctx.platform.mayLeave(false); }
function pause(ctx: Ctx): void { const p = open(ctx), l = langOf(ctx); ctx.platform.mayLeave(true); p.shade(0.84); p.panel(0, 0, 440, 560, 'page'); p.text(0, 218, say(T.paused, l), 36, C.gold, { room: 390 }); p.button(0, 112, 350, 96, say(T.resume, l), () => shut(ctx), 'main', 30); p.button(0, 6, 350, 72, say(T.help, l), () => help(ctx, () => pause(ctx)), 'side', 25); p.button(0, -84, 350, 72, say(T.stop, l), () => ctx.goto(s.taught ? 'street' : 'title'), 'side', 25); p.button(0, -174, 350, 72, say(T.title, l), () => ctx.goto('title'), 'side', 25); p.back = () => shut(ctx); }
function result(ctx: Ctx, e: End): void {
  const m = play!.mode, l = langOf(ctx), v = e.show; ctx.platform.mayLeave(true); s.taught = true; const p = open(ctx); p.shade(0.86);
  if (m.kind === 'own') { let n = 0; for (let i = 7; i > 0; i--) if (e.hold[i] >= 2) { n = i; break; } const sec = +(e.hold.slice(n).reduce((a, b) => a + b, 0) * BEAT).toFixed(1), better = n > s.row[0] || (n === s.row[0] && sec > s.row[1]); if (better && n) s.row = [n, sec]; store(ctx, s); ctx.platform.event('level_pass', { kind: 'own', most: n }); p.panel(0, 0, 480, 640, 'page'); p.image(0, 170, 'me-bow', 230, 230); p.text(0, 14, say(T.rec, l, n, sec), 32, C.gold, { room: 430 }); if (s.row[0]) p.text(0, -44, say(T.best, l, '').replace(/[^\p{L}]+.*$/u, '') + '  ' + say(T.rec, l, s.row[0], s.row[1].toFixed(1)), 21, C.sky, { room: 430 }); p.button(0, -136, 340, 92, say(T.again, l), () => ctx.goto('play', m), 'main', 30); p.button(0, -238, 260, 66, say(T.street, l), () => ctx.goto('street', { n: 13 }), 'side', 24); p.back = () => ctx.goto('street', { n: 13 }); return; }
  const n = m.n, ten = tenths(n, v.score), shows = (s.shows[n] = (s.shows[n] ?? 0) + 1), extra = regulars(shows), came = stay(ten) + extra, first = n === s.at, was = s.best[n] ?? 0; s.best[n] = Math.max(was, ten); const need0 = DATA[n].need; let moved = false; for (let i = 0; i < came; i++) s.people.push(n * 100 + ((n * 5 + shows * 7 + i * 3) % FANS.length)); if (s.people.length > 160) s.people = s.people.slice(-160); s.with += came; if (first && (n === 13 || s.with >= need0)) { s.with -= n === 13 ? 0 : need0; s.at++; moved = true; } store(ctx, s); ctx.platform.event('level_pass', { place: n + 1, tenths: ten, most: v.most, stayed: came }); void ctx.platform.rank.submit(s.best.reduce((a, b) => a + (b || 0), 0), 'tenths');
  need(ctx, ['bulb', 'bulb-on', 'star', 'fan-1', 'fan-4']); p.panel(0, 6, 500, 880, 'page'); p.text(0, 402, say(PLACES[n], l), 30, C.white, { room: 440 }); p.image(0, 310, 'sign-' + n, 160, 130); p.text(0, 212, say(T.ten, l, ten), 58, C.gold, { font: 'num2', room: 420 }); for (let i = 0; i < 10; i++) p.image((i - 4.5) * 42, 152, i < ten ? 'bulb-on' : 'bulb', 46); p.text(0, 112, ten >= 10 ? say(T.full, l) : `${say(T.score, l, Math.round(v.score))}   ${say(T.most, l, v.most)}`, 22, ten >= 10 ? C.mint : C.sky, { room: 450 });
  const row = Math.min(came, 16), k = row > 8 ? 8 : row; for (let i = 0; i < row; i++) { const f = s.people[s.people.length - 1 - i] % 100; p.image((i % 8 - (Math.min(k, row - Math.floor(i / 8) * 8) - 1) / 2) * 55, 44 - Math.floor(i / 8) * 62, 'fan-' + f, 52, 68); } p.text(0, -78, say(T.stay, l, came), 30, C.gold, { room: 430 }); if (extra) p.text(0, -112, say(T.with, l, extra), 19, C.sky, { room: 440 });
  p.text(0, -152, moved ? (n === 13 ? say(T.won, l) : say(T.ready, l, need0)) : first ? say(T.need, l, need0 - s.with) : say(T.with2, l, s.with), 22, moved ? C.mint : C.white, { room: 450 }); const kid = shows % 2 === 1, a = kid ? (n === 7 ? KID[1] : v.most >= 3 && v.most < 6 && v.drops < 2 ? KID[0] : v.drops > 1 ? KID[2] : KID[3]) : v.drops > 2 ? PEER[3] : DATA[n].bag.includes(6) && v.most >= 5 ? PEER[2] : DATA[n].bag.includes(1) ? PEER[1] : PEER[0]; p.image(-196, -214, kid ? 'fan-1' : 'fan-4', 66, 86); p.text(30, -214, say(a, l, v.most, v.most + 1), 21, C.white, { width: 370 });
  const on = (): void => { void ctx.platform.ads.break().then(() => (moved && n < 13 ? ctx.goto('street', { n: n + 1 }) : moved ? ctx.goto('street', { n: 13 }) : ctx.goto('play', m))); }; p.button(0, -308, 380, 88, say(moved ? (n === 13 ? T.street : T.go) : T.again, l), on, 'main', 30); p.first(0); p.button(0, -392, 280, 58, say(moved ? T.again : T.street, l), () => (moved ? ctx.goto('play', m) : ctx.goto('street', { n })), 'side', 23); p.back = () => ctx.goto('street', { n: Math.min(13, n) }); ctx.audio.play(ten >= 7 ? 'won' : 'end', { volume: 0.5 });
}

const SFX = ['tap', 'no', 'beat', 'bass', 'catch', 'drop', 'aww', 'ooh', 'wave', 'clap', 'won', 'end', 'high4', 'high5', 'high6', ...NAMES];
export default defineGame({
  screen: { width: 540, height: 960, orientation: 'portrait' },
  assets: {
    images: PICTURES, sounds: Object.fromEntries(SFX.map((n) => [n, `sfx/${n}.wav`])), music: { street: 'sfx/street.wav', night: 'sfx/night.wav' },
    fonts: { num: 'fonts/num.ttf', num2: { ja: 'fonts/text.ttf', en: 'fonts/num.ttf', zh: 'fonts/text-zh.ttf' }, title: { ja: 'fonts/title.ttf', en: 'fonts/title-en.ttf', zh: 'fonts/title-zh.ttf' }, text: { ja: 'fonts/text.ttf', en: 'fonts/text.ttf', zh: 'fonts/text-zh.ttf' } },
  },
  // In this order a gamepad has them on A, X, B.
  actions: {
    move: { kind: 'stick', label: 'Move', keys: 'arrows' },
    ok: { kind: 'button', label: 'OK', keys: ['Space', 'Enter', 'NumpadEnter'] },
    swap: { kind: 'button', label: 'Next thing', keys: ['Tab', 'KeyX'] },
    undo: { kind: 'button', label: 'Back', keys: ['Backspace', 'KeyZ'] },
    pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
    ...Object.fromEntries([1, 2, 3, 4, 5, 6, 7].map((h) => ['r' + h, { kind: 'button' as const, label: String(h), keys: ['Digit' + h, 'Numpad' + h] }])),
  },
  start: 'title',
  scenes: {
    title: { controls: 'none', enter(ctx) { title(ctx); }, update(_ctx, dt) { glide(dt); sheet?.update(dt); } },
    street: { controls: 'none', enter(ctx, data) { street(ctx, data); }, update(_ctx, dt) { sheet?.update(dt); } },
    play: {
      controls: 'none',
      enter(ctx, data) { enter(ctx); ctx.platform.mayLeave(false); const m = (data ?? { kind: 'place', n: Math.min(s.at, 13) }) as Mode; ctx.platform.event('start', { kind: m.kind, place: m.kind === 'place' ? m.n + 1 : 0 }); play = new Play(ctx, s, m, { pause: () => pause(ctx), end: (e) => result(ctx, e) }); ctx.audio.music('night', { volume: 0.4 }); },
      update(_ctx, dt) { dt = Math.min(dt, 0.1); const was = !sheet; if (sheet) sheet.update(dt); play?.update(dt, was); },
    },
  },
});
