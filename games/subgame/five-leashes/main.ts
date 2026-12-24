// Walked by Five Dogs: the morning, the board with sixteen hooks, the treats, Old Bai's notebook of knots.
import { defineGame, type Actor, type Ctx } from '../../../engine/api/core';
import { C, PICTURES, need } from './art';
import { KNOTS, MEALS, roads, type Cross } from './leash';
import { Play, type End, type Mode } from './play';
import { LAYERS, Tangle } from './tangle';
import { LAYER, Sheet, dress, load, store, write, type Store } from './ui';
import { Untie, type Task } from './untie';
import { BAD, DOGS, GOOD, HELP, LIKES, ROADS, T, TITLE, langOf, say } from './words';

let sheet: Sheet | null = null, play: Play | null = null, untie: Untie | null = null, s: Store;
const open = (ctx: Ctx): Sheet => { sheet?.kill(); return (sheet = new Sheet(ctx)); };
const enter = (ctx: Ctx): void => { s = load(ctx); dress(ctx); play = null; untie = null; sheet?.kill(); sheet = null; };
const spawn = (ctx: Ctx, image: string, x: number, y: number, w: number, h: number, layer: number = LAYER.back): Actor => { need(ctx, [image]); return ctx.world.spawn({ x, y, image, size: { width: w, height: h }, layer }); };
const straights = (): number => s.got.filter((v) => v === 0).length;

// ───────── Title: five dogs, one tangle ─────────
let front: Tangle | null = null;
function title(ctx: Ctx): void {
  enter(ctx); const l = langOf(ctx); spawn(ctx, 'morning', 0, 0, 700, 1000); const w: Cross[] = [{ i: 0, s: 1 }, { i: 2, s: -1 }, { i: 1, s: 1 }, { i: 3, s: 1 }, { i: 2, s: 1 }, { i: 0, s: -1 }]; front = new Tangle(ctx); front.set(w, true); front.stand(w, 0); front.sit(true, true); front.dogs.forEach((a) => { a.y -= 66; a.scaleX *= 1.12; a.scaleY *= 1.12; }); void LAYERS;
  const t = write(ctx, 0, l === 'zh' ? 348 : 366, say(TITLE, l), l === 'en' ? 72 : l === 'ja' ? 74 : 84, C.cream, LAYER.hud, { font: 'title', outline: { color: C.night, width: 14 } }); if (t.width > 500) t.scaleX = t.scaleY = 500 / t.width; menu(ctx); ctx.audio.music('sunday', { volume: 0.4 });
}
function menu(ctx: Ctx): void {
  const p = open(ctx), l = langOf(ctx); p.panel(0, -206, 520, 46, 'strip', -40); p.text(0, -205, say(T.under, l), 22, C.cream, { room: 490 }); p.button(0, -286, 380, 92, say(T.go, l), () => { if (!s.taught) ctx.goto('play', { kind: 'lesson' }); else if (!s.at) ctx.goto('play', { kind: 'road', n: 0 }); else ctx.goto('board'); }, 'main', 38);
  p.button(-130, -374, 246, 62, say(T.knots, l), () => ctx.goto('board', { knots: true }), 'side', 22); p.button(130, -374, 246, 62, say(T.stroll, l), () => walkAlone(ctx), 'side', 22); p.button(-130, -442, 246, 58, say(T.friends, l), () => five(ctx, () => menu(ctx)), 'side', 22); p.button(130, -442, 246, 58, say(T.help, l), () => help(ctx, () => menu(ctx)), 'side', 22);
}
function help(ctx: Ctx, close: () => void): void {
  const p = open(ctx), l = langOf(ctx), d = ctx.input.device; p.shade(); p.panel(0, 0, 510, 820, 'page'); p.text(0, 354, say(T.help, l), 38, C.night, { font: 'title' }); for (const [x, good] of [[-120, true], [120, false]] as const) { for (const [y, up] of [[250, good], [190, true]] as const) { p.image(x, y, (up ? 'under-' : 'over-') + 1, 104, 62, up ? 0 : 1); const b = p.image(x, y, (up ? 'over-' : 'under-') + 3, 104, 62, up ? 1 : 0); b.scaleX = -b.scaleX; } p.image(x + 84, 220, good ? 'heart' : 'ring', good ? 48 : 0.1); }
  [T.rule, T.rule8, d === 'touch' ? T.touch : d === 'pad' ? T.pad : T.keys].forEach((t, i) => p.text(0, [88, -10, -170][i], say(t, l), 22, i === 2 ? '#8a2a4a' : C.night, { width: 452 })); p.button(0, -340, 260, 72, say(T.yes, l), close, 'main', 28); p.back = close;
}
/** The five: what they like, what they do for a friend. */
function five(ctx: Ctx, close: () => void): void {
  const p = open(ctx), l = langOf(ctx); p.shade(); p.panel(0, 0, 520, 930, 'page'); p.text(0, 422, say(T.friends, l), 38, C.night, { font: 'title' });
  for (let d = 0; d < 5; d++) { const y = 324 - d * 142, f = s.friends.includes(d); if (d) p.panel(0, y + 72, 460, 3, 'rule'); p.image(-184, y, (f ? 'glad-' : 'sit-') + d, 118, 125); p.text(-108, y + 40, say(DOGS[d], l), 25, C.night, { align: 'left', room: 200 }); if (f) p.image(170, y + 40, 'heart', 34); p.text(62, y - 16, say(f ? HELP[d] : LIKES[d], l), 20, f ? '#8a2a4a' : C.night, { width: 340, align: 'left' }); }
  p.button(0, -408, 240, 66, say(T.close, l), close, 'main', 26); p.back = close;
}
function walkAlone(ctx: Ctx): void {
  const p = open(ctx), l = langOf(ctx), can = s.at >= 4; p.shade(); p.panel(0, 0, 480, 520, 'page'); p.image(0, 140, 'lu-0', 180); p.text(0, 20, say(T.stroll, l), 38, C.night, { font: 'title', room: 430 }); p.text(0, -58, can ? say(T.strollHow, l) : say(T.knotLock, l, 4), 23, C.night, { width: 420 }); if (s.best) p.text(0, -124, say(T.best, l, s.best), 22, '#8a2a4a');
  if (can) p.button(0, -182, 300, 74, say(T.start, l), () => ctx.goto('play', { kind: 'stroll', seed: Date.now() % 1e9 }), 'main', 28); p.button(0, -330, 220, 62, say(T.close, l), () => menu(ctx), 'side', 23); p.back = () => menu(ctx);
}

// ───────── The board with the hooks ─────────
function board(ctx: Ctx, data?: unknown): void { enter(ctx); ctx.platform.mayLeave(true); spawn(ctx, 'board', 0, 0, 700, 1000); ctx.audio.music('sunday', { volume: 0.35 }); const o = data as { knots?: boolean; n?: number } | undefined; if (o?.knots) notebook(ctx); else hooks(ctx, o?.n ?? Math.min(s.at, 15)); }
function hooks(ctx: Ctx, at: number): void {
  const p = open(ctx), l = langOf(ctx), r = roads[at]; p.key(-222, 436, 70, 70, () => ctx.goto('title'), p.image(-222, 436, 'b-back', 68)); p.back = () => ctx.goto('title'); p.panel(46, 436, 400, 58, 'strip'); p.image(-120, 437, 'clip', 30, 45); p.text(66, 437, say(T.board, l, straights()), 24, C.cream, { room: 310 });
  for (let n = 0; n < 16; n++) { const x = -195 + (n % 4) * 130, y = 320 - Math.floor(n / 4) * 142, shut = n > s.at, got = s.got[n] ?? -1; if (n === at) p.panel(x, y - 8, 122, 136, 'pin'); const a = p.image(x, y + 40, 'hook', 48, 40); if (shut) { a.alpha = 0.45; continue; } if (got === 0) p.image(x - 14, y - 6, 'clip', 60, 90); else if (got > 0) p.image(x - 14, y - 6, 'hang-' + Math.min(5, got), 62, 98); else p.image(x - 14, y - 4, 'e-ball', 50); p.text(x + 38, y - 36, String(n + 1), 30, C.cream, { font: 'num', outline: { color: '#5a1530', width: 7 } }); const b = p.panel(x, y - 8, 122, 136, 'clear', 5); p.key(x, y - 8, 122, 136, () => hooks(ctx, n), b); }
  p.panel(0, -336, 520, 262, 'page'); p.text(0, -240, say(ROADS[at], l), 36, C.night, { font: 'title', room: 480 }); p.text(0, -286, say(T.things, l, r.events.length, r.leave), 21, C.night, { room: 480 }); const got = s.got[at] ?? -1; if (got >= 0) p.text(0, -318, got ? say(T.bestLeft, l, got) : say(T.straight, l), 21, '#8a2a4a', { room: 480 }); p.button(-60, -398, 350, 90, say(T.start, l), () => ctx.goto('play', { kind: 'road', n: at }), 'main', 34); p.first(p.count - 1); p.key(188, -398, 100, 90, () => five(ctx, () => hooks(ctx, at)), p.image(188, -398, s.friends.length ? 'glad-' + s.friends[s.friends.length - 1] : 'sit-0', 96, 102));
}
function notebook(ctx: Ctx, from = 0): void {
  const p = open(ctx), l = langOf(ctx), can = s.at >= 2; p.key(-222, 436, 70, 70, () => ctx.goto('title'), p.image(-222, 436, 'b-back', 68)); p.back = () => ctx.goto('title'); p.panel(0, -20, 520, 800, 'page'); p.image(-168, 300, 'who-bai', 120, 160); p.text(66, 336, say(T.knots, l), 36, C.night, { font: 'title', room: 340 }); p.text(66, 272, can ? say(T.knotsHow, l) : say(T.knotLock, l, 2), 21, C.night, { width: 330 }); if (!can) return;
  const next = [...Array(KNOTS).keys()].find((n) => !s.knots.includes(n)) ?? 0; if (!from) from = Math.floor(next / 20) * 20 + 1; const start = from - 1; for (let i = 0; i < 20; i++) { const n = start + i, x = -192 + (i % 4) * 128, y = 158 - Math.floor(i / 4) * 92, had = s.knots.includes(n), ok = had || n < 4 + s.knots.length + 3; const a = p.panel(x, y, 116, 78, had ? 'side' : ok ? (n === next ? 'main' : 'side') : 'off', 1); if (!ok) { p.text(x, y, String(n + 1), 26, '#a8987c', { font: 'num' }); continue; } p.text(x - (had ? 18 : 0), y, String(n + 1), 32, C.night, { font: 'num' }); if (had) p.image(x + 32, y, 'heart', 34); p.key(x, y, 116, 78, () => ctx.goto('untie', { kind: 'knot', n }), a); if (n === next) p.first(p.count - 1); }
  p.button(-110, -334, 200, 58, '1–20', () => notebook(ctx, 1), start ? 'side' : 'main', 24); p.button(110, -334, 200, 58, '21–40', () => notebook(ctx, 21), start ? 'main' : 'side', 24);
}

// ───────── On the way ─────────
function shut(ctx: Ctx): void { sheet?.kill(); sheet = null; ctx.platform.mayLeave(false); }
function pause(ctx: Ctx): void {
  const p = open(ctx), l = langOf(ctx), m = play?.mode; ctx.platform.mayLeave(true); p.shade(); p.panel(0, 0, 440, 560, 'page'); p.image(0, 292, 'sit-4', 170, 180, 1); p.text(0, 176, say(T.paused, l), 36, C.night, { font: 'title', room: 390 }); p.button(0, 84, 340, 82, say(T.resume, l), () => shut(ctx), 'main', 30); p.button(0, -8, 340, 62, say(T.help, l), () => help(ctx, () => pause(ctx)), 'side'); let y = -82;
  if (m?.kind === 'road') { p.button(0, y, 340, 62, say(T.redo, l), () => ctx.goto('play', m), 'side', 22); y -= 74; } p.button(0, y, 340, 62, say(untie || m?.kind === 'road' ? T.rack : T.title, l), () => (untie ? ctx.goto('board', { knots: true }) : ctx.goto(m?.kind === 'road' && s.at ? 'board' : 'title')), 'side', 22); p.back = () => shut(ctx);
}
/** The end of a walk: who says what, what is left, and the treat. */
function result(ctx: Ctx, e: End): void {
  const m = play!.mode, l = langOf(ctx); ctx.platform.mayLeave(true); if (m.kind === 'lesson') { s.taught = true; store(ctx, s); ctx.platform.event('level_pass', { kind: 'lesson' }); ctx.goto('play', { kind: 'road', n: 0 }); return; }
  const p = open(ctx), w = e.walk; if (m.kind === 'stroll') { const n = w.at; if (n > s.best) s.best = n; store(ctx, s); void ctx.platform.rank.submit(n, 'stroll'); ctx.platform.event('level_pass', { kind: 'stroll', things: n }); p.image(0, 0, 'dusk', 700, 1000, -8); p.image(0, 190, 'who-lu-out', 190, 278); p.text(0, -10, String(n), 120, C.sun, { font: 'num', outline: { color: C.night, width: 12 } }); p.text(0, -96, say(T.strollGot, l), 28, C.cream, { outline: { color: C.night, width: 6 } }); p.text(0, -146, say(T.best, l, s.best), 23, C.cream); p.button(0, -250, 340, 86, say(T.again, l), () => ctx.goto('play', { kind: 'stroll', seed: Date.now() % 1e9 }), 'main', 32); p.button(0, -350, 260, 62, say(T.title, l), () => ctx.goto('title'), 'side'); p.back = () => ctx.goto('title'); ctx.audio.play('won', { volume: 0.5 }); return; }
  const n = m.n, left = w.w.length, fresh = e.ok && n === s.at; s.fails = e.ok ? 0 : s.fails + 1; if (e.ok) { if (fresh) s.at++; const o = s.got[n] ?? -1; if (o < 0 || left < o) s.got[n] = left; } const need5 = s.friends.length < 5; if (need5) s.treats += e.ok ? 2 : 1; store(ctx, s); if (e.ok) void ctx.platform.rank.submit(straights(), 'straight'); ctx.platform.event(e.ok ? 'level_pass' : 'level_fail', { road: n + 1, left, sits: w.sits, undone: w.undone });
  const [who, line] = e.ok ? GOOD[n] : BAD[(s.fails + n) % 3]; p.image(0, 0, e.ok ? 'morning' : 'dusk', 700, 1000, -8); p.text(0, 420, say(e.ok ? T.ok : T.lost, l), 50, C.cream, { font: 'title', room: 490, outline: { color: C.night, width: 12 } }); if (e.ok) for (let d = 0; d < 5; d++) p.image((d - 2) * 100, 306 + (d % 2 ? 16 : 0), 'glad-' + d, 128, 136); else { p.image(0, 292, 'who-lu-out', 146, 214, 1); [-196, -110, 110, 196].forEach((x, i) => p.image(x, 270, 'sit-' + [0, 1, 3, 4][i], 116, 123)); }
  p.panel(0, 156, 516, 118, 'page', 1); if (e.ok) p.image(-200, 162, 'who-' + who + '-glad', 88, 117, 2); p.text(e.ok ? 48 : 0, 156, say(line, l), e.ok ? 22 : 25, C.night, { width: e.ok ? 380 : 460 });
  p.panel(0, 30, 516, 104, 'strip', 1); ([[T.left, `${left}/${w.road.leave}`], [T.sits, String(w.sits)], [T.most, String(w.most)]] as const).forEach(([t, v], i) => { const x = -168 + i * 168; p.text(x, 46, v, 42, i || left <= w.road.leave ? C.sun : '#ff9a8a', { font: 'num' }); p.text(x, 2, say(t, l), 18, C.cream, { room: 156 }); }); if (e.ok && !left) { p.image(-190, -58, 'clip', 40, 60); p.text(24, -58, say(T.clipped, l), 23, C.cream, { room: 390, outline: { color: C.night, width: 6 } }); }
  treat(ctx, p, n, e.ok, fresh, e.ok && !left ? -44 : 0); ctx.audio.play(e.ok ? 'won' : 'lost', { volume: 0.5 });
}
/** Whose bowl? Everything already eaten stays eaten. */
function treat(ctx: Ctx, p: Sheet, n: number, ok: boolean, fresh: boolean, dy = 0): void {
  const l = langOf(ctx), lay: { kill(): void }[] = [], keep = <A extends Actor>(a: A): A => { lay.push(a); return a; }; const on = (): void => { void ctx.platform.ads.break().then(() => { if (ok && n < 15) ctx.goto('play', { kind: 'road', n: n + 1 }); else if (ok) ctx.goto('board', { n }); else ctx.goto('play', { kind: 'road', n }); }); }; void fresh; const buttons = (): void => { p.button(0, -352, 360, 84, say(!ok ? T.again : n < 15 ? T.next : T.rack, l), on, 'main', 32); p.first(p.count - 1); const bai = !ok && s.fails >= 2 && s.last.length > 0; p.button(bai ? -128 : 0, -438, 240, 58, say(T.rack, l), () => ctx.goto('board', { n }), 'side', 21); if (bai) p.button(128, -438, 240, 58, say(T.bai, l), () => ctx.goto('untie', { kind: 'bai', w: s.last }), 'side', 21); p.back = () => ctx.goto('board', { n }); };
  if (s.friends.length >= 5 || !s.treats) { buttons(); return; } let done = false;
  const draw = (): void => {
    for (const a of lay) a.kill(); lay.length = 0; const need5 = MEALS[Math.min(4, s.friends.length)]; keep(p.panel(0, -152 + dy, 516, 206, 'page', 1)); keep(p.text(0, -72 + dy, say(T.feed, l), 26, C.night, { room: 330 })); for (let i = 0; i < s.treats; i++) keep(p.image(212 - i * 34, -72 + dy, 'treat', 36));
    for (let d = 0; d < 5; d++) { const x = (d - 2) * 100, f = s.friends.includes(d), a = keep(p.image(x, -146 + dy, (f ? 'glad-' : 'sit-') + d, 92, 97)); if (f) { keep(p.image(x, -222 + dy, 'heart', 34)); continue; } keep(p.text(x, -226 + dy, `${s.fed[d]}/${need5}`, 23, '#8a2a4a', { font: 'num' })); if (!done && s.treats) { const h = keep(p.panel(x, -156 + dy, 98, 176, 'clear', 5)); p.key(x, -156 + dy, 98, 176, () => give(d), h); void a; } }
  };
  const give = (d: number): void => { if (!s.treats || s.friends.includes(d)) return; s.treats--; s.fed[d]++; ctx.audio.play('eat', { volume: 0.6 }); let made = -1; const top = MEALS[Math.min(4, s.friends.length)]; if (s.fed[d] >= top) { s.friends.push(d); made = d; ctx.platform.event('friend', { dog: d, road: n + 1 }); if (s.friends.length === 5) s.treats = 0; } store(ctx, s); if (made >= 0) { friend(ctx, made, () => { const q = open(ctx); q.image(0, 0, ok ? 'morning' : 'dusk', 700, 1000, -8); q.text(0, 420, say(ok ? T.ok : T.lost, l), 50, C.cream, { font: 'title', room: 490, outline: { color: C.night, width: 12 } }); q.image(0, 60, 'glad-' + made, 400, 424); treat(ctx, q, n, ok, fresh); }); return; } if (!s.treats) done = true; draw(); };
  draw(); buttons();
}
function friend(ctx: Ctx, d: number, close: () => void): void { const p = open(ctx), l = langOf(ctx); p.shade(); p.panel(0, 0, 490, 660, 'page'); p.image(0, 164, 'glad-' + d, 280, 296); p.image(150, 262, 'heart', 70); p.text(0, -30, say(T.friend, l, say(DOGS[d], l)), 34, C.night, { font: 'title', room: 440 }); p.text(0, -120, say(HELP[d], l), 25, '#8a2a4a', { width: 420 }); if (s.friends.length === 5) p.text(0, -190, say(T.done, l), 21, C.night, { room: 430 }); p.button(0, -258, 260, 76, say(T.yes, l), close, 'main', 28); p.back = close; ctx.audio.play('friend', { volume: 0.6 }); }
function solved(ctx: Ctx): void {
  const t = untie!.task, l = langOf(ctx); ctx.platform.mayLeave(true); if (t.kind === 'bai') { s.last = []; s.fails = 0; store(ctx, s); ctx.goto('board'); return; } if (!s.knots.includes(t.n)) s.knots.push(t.n); store(ctx, s); ctx.platform.event('level_pass', { kind: 'knot', knot: t.n + 1 }); const next = t.n + 1 < KNOTS ? t.n + 1 : -1, p = open(ctx); p.shade(); p.panel(0, 20, 460, 480, 'page'); p.image(0, 130, 'who-bai-glad', 160, 213); p.text(0, -14, say(T.untied, l), 40, C.night, { font: 'title' }); p.text(0, -60, `${s.knots.length}/${KNOTS}`, 26, '#8a2a4a', { font: 'num' });
  p.button(0, -140, 340, 82, next < 0 ? say(T.back, l) : say(T.knot, l, next + 1), () => (next < 0 ? ctx.goto('board', { knots: true }) : ctx.goto('untie', { kind: 'knot', n: next })), 'main', 30); p.button(0, -270, 260, 62, say(T.knots, l), () => ctx.goto('board', { knots: true }), 'side', 22); p.back = () => ctx.goto('board', { knots: true });
}

const SFX = ['tap', 'up', 'down', 'want', 'cross', 'loose', 'whistle', 'sit', 'gate', 'won', 'lost', 'eat', 'friend', 'no'];
export default defineGame({
  screen: { width: 540, height: 960, orientation: 'portrait' },
  assets: {
    images: PICTURES, sounds: Object.fromEntries(SFX.map((n) => [n, `sfx/${n}.wav`])), music: { sunday: 'sfx/sunday.wav' },
    fonts: { num: 'fonts/num.ttf', title: { ja: 'fonts/title.ttf', en: 'fonts/title-en.ttf', zh: 'fonts/title-zh.ttf' }, text: { ja: 'fonts/text.ttf', en: 'fonts/text.ttf', zh: 'fonts/text-zh.ttf' } },
  },
  // In this order a gamepad has them on A, X, B, Y, RB, LB.
  actions: {
    move: { kind: 'stick', label: 'Move', keys: 'arrows' },
    ok: { kind: 'button', label: 'OK', keys: ['Space', 'Enter', 'NumpadEnter'] },
    sit: { kind: 'button', label: '1', keys: ['KeyZ', 'Backspace'] },
    dive: { kind: 'button', label: '2', keys: ['KeyX'] },
    slow: { kind: 'button', label: '3', keys: ['KeyC'] },
    p2: { kind: 'button', label: 'II', keys: ['Digit2'] },
    p1: { kind: 'button', label: 'I', keys: ['Digit1'] },
    p3: { kind: 'button', label: 'III', keys: ['Digit3'] },
    p4: { kind: 'button', label: 'IV', keys: ['Digit4'] },
    p5: { kind: 'button', label: 'V', keys: ['Digit5'] },
    pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
  },
  start: 'title',
  scenes: {
    title: { controls: 'none', enter(ctx) { title(ctx); }, update(_ctx, dt) { sheet?.update(dt); } },
    board: { controls: 'none', enter(ctx, data) { board(ctx, data); }, update(_ctx, dt) { sheet?.update(dt); } },
    play: {
      controls: 'none',
      enter(ctx, data) { enter(ctx); ctx.platform.mayLeave(false); const m = (data ?? { kind: 'road', n: Math.min(s.at, 15) }) as Mode; ctx.platform.event('start', { kind: m.kind, road: m.kind === 'road' ? m.n + 1 : 0 }); play = new Play(ctx, s, m, { pause: () => pause(ctx), end: (e) => result(ctx, e) }); ctx.audio.music('sunday', { volume: 0.4 }); },
      update(_ctx, dt) { dt = Math.min(dt, 0.1); const was = !sheet; if (sheet) sheet.update(dt); play?.update(dt, was); },
    },
    untie: {
      controls: 'none',
      enter(ctx, data) { enter(ctx); ctx.platform.mayLeave(false); const t = (data ?? { kind: 'knot', n: 0 }) as Task; ctx.platform.event('start', { kind: 'knot', knot: t.kind === 'knot' ? t.n + 1 : 0 }); untie = new Untie(ctx, t, { pause: () => pause(ctx), end: () => solved(ctx) }); ctx.audio.music('sunday', { volume: 0.25 }); },
      update(_ctx, dt) { dt = Math.min(dt, 0.1); const was = !sheet; if (sheet) sheet.update(dt); untie?.update(dt, was); },
    },
  },
});
