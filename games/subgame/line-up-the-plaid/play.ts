// The cutting table: pull the pattern onto the cloth, slide it until the lines join, hold the scissors.
// The cloth lies on its side: threads along the bolt (y in rules.ts) go to the right, threads across it (x) go down.
import type { Actor, Ctx } from '../../../engine/api/core';
import { clamp, H, keep, L, load, Menu, PAPER, pic, rise, text, W } from './kit';
import * as R from './rules';
import { hear } from './sounds';
import { fill, MASTER, ORDER_TEXT, PIECES, TEXT, type T } from './words';

/** n: the order. k: the plaid. p, q, best: cloth a customer brought. own: which of the six cloths to keep. */
export interface PlayData { n: number; k?: number; p?: number; q?: number; best?: number; own?: number }
export interface Cut extends PlayData { at: R.Spot[] }
export const orderOf = (d: PlayData): R.Order => (d.best ? R.brought(d.n, d.p!, d.q!, d.best) : R.ORDERS[d.n]);
const WIDE = 984, HIGH = 520, TRAY = 508;

export function enterPlay(ctx: Ctx, raw?: unknown): void {
  const d = raw as PlayData, o = orderOf(d), k = d.k ?? d.n, lang = L(ctx), s = load(ctx), normal = !d.best, deep = o.ruler + 5, u = Math.min(HIGH / o.wide, WIDE / deep, 30), LEFT = -130 - (deep * u) / 2, TOP = 8 + (o.wide * u) / 2, lesson = normal && d.n === 0 && !s.seen.includes('lesson'); ctx.platform.mayLeave(false); ctx.audio.music('song', { volume: 0.24 });
  if (normal) { s.tries[d.n]++; keep(ctx, s); } ctx.platform.event('start', { order: d.n + 1, plaid: `${o.p}x${o.q}` });
  const at: R.Spot[] = o.pieces.map(() => null), old: R.Spot[][] = []; if (normal && s.last[d.n]) s.last[d.n]!.forEach((q, i) => { at[i] = q; });
  const X = (y: number): number => LEFT + y * u, Y = (x: number): number => TOP - x * u, mid = (i: number, q: [number, number]): [number, number] => [X(q[1] + o.pieces[i][2] / 2), Y(q[0] + o.pieces[i][1] / 2)];

  // ── The table ──
  pic(ctx, 'mat', 0, 0, 0); const shade = ctx.world.spawn({ x: X(deep / 2) + 6, y: Y(o.wide / 2) - 8, layer: 1, shape: { kind: 'rect', width: deep * u, height: o.wide * u, color: '#0a103066' } }); void shade; pic(ctx, `b-${k}-${o.wide}-${o.p}-${o.q}-${deep}`, X(deep / 2), Y(o.wide / 2), 2, { width: deep * u, height: o.wide * u });
  pic(ctx, 'tray', TRAY, 10, 3, { width: 252, height: 524 }); pic(ctx, 'bar', 0, 325, 50); if (normal) text(ctx, -622, 329, String(d.n + 1), 40, 51, { font: 'num', align: 'left', color: '#ffd23f' }); text(ctx, normal ? -566 : -620, 328, ORDER_TEXT[d.n].name[lang], [...ORDER_TEXT[d.n].name[lang]].length > 9 ? 27 : 32, 51, { align: 'left', width: 360 });
  // How long the cloth house allows, how long it is now.
  for (let i = 5; i < deep; i += 5) { ctx.world.spawn({ x: X(i), y: Y(0) + 4, layer: 3, shape: { kind: 'rect', width: 3, height: 10, color: '#ffd23f' } }); } const rule = ctx.world.spawn({ x: X(o.ruler), y: Y(o.wide / 2), layer: 6, shape: { kind: 'rect', width: 4, height: o.wide * u, color: '#ffd23f' } }); void rule; const under = Y(o.wide) - 4, edge = ctx.world.spawn({ x: X(0), y: Y(o.wide / 2), layer: 7, shape: { kind: 'rect', width: 5, height: o.wide * u + 8, color: '#f2694a' } });
  const flag = pic(ctx, 'flag', 0, under - 22, 8, { width: 74, height: 50 }); let flagText: Actor | null = null; const cap = pic(ctx, 'plate', X(o.ruler), under - 22, 7, { width: 66, height: 40 }), capText = text(ctx, X(o.ruler), under - 21, String(o.ruler), 24, 7.5, { font: 'num', color: '#ffd23f' });

  // ── Pieces: paper on the cloth or in the tray ──
  interface Sheet { a: Actor; name: Actor; x: number; y: number; k: number; thick: boolean; wide: number }
  const n = o.pieces.length, rows = Math.ceil(n / 2), slotH = 492 / rows, slot = (i: number): [number, number] => [TRAY - 58 + (i % 2) * 116, 10 + 246 - slotH * (Math.floor(i / 2) + 0.5)], small = (i: number): number => { const [, w, h] = o.pieces[i]; return Math.min(1, 108 / (h * u), (slotH - 14) / (w * u)); };
  const sheets: Sheet[] = o.pieces.map(([kind, w, h], i) => { const [x, y] = slot(i), a = pic(ctx, `q-${d.n}-${i}`, x, y, 10, { width: h * u + 4, height: w * u + 4 }), word = PIECES[kind][lang], name = text(ctx, x, y, word, 26, 21, PAPER); return { a, name, x, y, k: small(i), thick: true, wide: [...word].reduce((q, c) => q + (c.charCodeAt(0) > 255 ? 26 : 14), 0) }; }); o.pieces.forEach((_, i) => pic(ctx, `p-${d.n}-${i}`, 0, 900, 0).kill());
  const glow = pic(ctx, 'ring', 0, 0, 9.5), bad = pic(ctx, 'bad', 0, 0, 13), ghost = pic(ctx, 'ring', 0, 0, 9); bad.visible = ghost.visible = false; ghost.alpha = 0.8;

  // ── Lines at the seams: whole, dashed, broken ──
  interface Bar { a: Actor; img: string }
  const bars: Bar[] = Array.from({ length: o.seams.length * 5 }, () => ({ a: pic(ctx, 'join_ok', 0, 0, 20, { width: 200, height: 14 }), img: 'join_ok' })); for (const b of ['join_one', 'join_no']) pic(ctx, b, 0, 900, 0).kill();
  const strip = (b: Bar, x1: number, y1: number, x2: number, y2: number, img: string, fat = 1): void => { b.a.visible = true; if (b.img !== img) { b.img = img; b.a.setImage(img); } b.a.x = (x1 + x2) / 2; b.a.y = (y1 + y2) / 2; b.a.scaleX = Math.hypot(x2 - x1, y2 - y1) / 200; b.a.scaleY = fat; b.a.angle = (Math.atan2(y2 - y1, x2 - x1) * 180) / Math.PI; };
  const drawSeams = (now: R.Spot[], focus: number): void => o.seams.forEach((q, j) => {
    const five = bars.slice(j * 5, j * 5 + 5); for (const b of five) b.a.visible = false; const [a, b, how, dd, e] = q, A = now[a], B = now[b], hot = focus < 0 || a === focus || b === focus; for (const z of five) z.a.alpha = hot ? 1 : 0.35; if (!A || !B) return;
    const off = R.miss(o, q, now), img = off === 0 ? 'join_ok' : off === 1 ? 'join_one' : 'join_no', [, aw, ah] = o.pieces[a], [, bw, bh] = o.pieces[b];
    if (how === 'side') { const y1 = Math.max(0, dd), y2 = Math.min(ah, dd + bh); strip(five[0], X(A[1] + y1), Y(A[0] + aw), X(A[1] + y2), Y(A[0] + aw), img); strip(five[1], X(B[1] + y1 - dd), Y(B[0]), X(B[1] + y2 - dd), Y(B[0]), img); }
    else if (how === 'down') { const x1 = Math.max(0, dd), x2 = Math.min(aw, dd + bw); strip(five[0], X(A[1] + ah), Y(A[0] + x1), X(A[1] + ah), Y(A[0] + x2), img); strip(five[1], X(B[1]), Y(B[0] + x1 - dd), X(B[1]), Y(B[0] + x2 - dd), img); }
    else if (how === 'sleeve') { const x = b % 2 ? 0 : aw; strip(five[0], X(A[1] + dd), Y(A[0] + aw * 0.15), X(A[1] + dd), Y(A[0] + aw * 0.85), img, 0.7); strip(five[1], X(B[1]), Y(B[0] + bw * 0.15), X(B[1]), Y(B[0] + bw * 0.85), img); void x; }
    else { strip(five[0], X(A[1] + e), Y(A[0] + dd), X(A[1] + e + bh), Y(A[0] + dd), img, 0.6); strip(five[1], X(A[1] + e), Y(A[0] + dd), X(A[1] + e), Y(A[0] + dd + bw), img, 0.6); strip(five[2], X(B[1]), Y(B[0]), X(B[1] + bh), Y(B[0]), img); strip(five[3], X(B[1]), Y(B[0]), X(B[1]), Y(B[0] + bw), img); }
    if (hot && focus >= 0) { const [x1, y1] = how === 'patch' ? [X(A[1] + e + bh / 2), Y(A[0] + dd + bw / 2)] : mid(a, A), [x2, y2] = mid(b, B); strip(five[4], x1, y1, x2, y2, img, 0.35); }
  });
  /** Little knots where the chosen piece would meet all its friends. */
  let dots: Actor[] = []; const showDots = (i: number): void => { for (const a of dots) a.kill(); dots = []; if (i < 0 || !o.seams.some((q) => (q[0] === i && at[q[1]]) || (q[1] === i && at[q[0]]))) return; const rest = at.slice(); rest[i] = null; const list = R.places(o, i, rest, deep), step = Math.ceil(list.length / 40), faint = at.filter(Boolean).length > 3 ? 0.55 : 0.9; list.forEach((q, j) => { if (j % step) return; const [x, y] = mid(i, q), a = pic(ctx, 'knot', x, y, 12, { width: 26, height: 26 }); a.alpha = faint; dots.push(a); }); };

  // ── The strip of words, numbers, buttons ──
  let talk: Actor[] = [], talkEnd = 0, t = 0; const say = (w: T, time = 6, who = 'h15'): void => { for (const a of talk) a.kill(); const size = lang === 'en' ? 26 : 28, s1 = w[lang], len = [...s1].reduce((q, c) => q + (c.charCodeAt(0) > 255 ? 1 : 0.55), 0) * size, wide = Math.min(850, len + 120); talk = [pic(ctx, 'plate', LEFT + 36 + wide / 2, -326, 40, { width: wide, height: 58 }), text(ctx, LEFT + 66 + wide / 2, -324, s1, size, 41, { width: wide - 80 }), pic(ctx, who, LEFT + 52, -312, 42, { width: 84, height: 91 })]; talkEnd = t + time; hear(ctx, 'say', 0.35); };
  let nums: Actor[] = [], was = ''; const count = (now: R.Spot[]): void => { const put = now.filter(Boolean).length, hits = R.matched(o, now), len = R.used(o, now), v = put === n ? R.score(o, now) : null, key = `${hits}/${len}/${v}`; edge.x = X(len); flag.x = X(len) + 34; edge.visible = flag.visible = len > 0; cap.visible = capText.visible = !(len > 0 && Math.abs(X(len) + 34 - X(o.ruler)) < 66); if (key === was) return; was = key; for (const a of nums) a.kill(); flagText?.kill(); flagText = len ? text(ctx, X(len) + 32, under - 20, String(len), 26, 8.5, { font: 'num', color: '#ffffff' }) : null; const done = v !== null && v >= o.pass; nums = [text(ctx, -96, 328, `${TEXT.seams[lang]} ${hits}/${o.seams.length}`, 28, 51), text(ctx, 84, 328, `${TEXT.cloth[lang]} ${len}/${o.ruler}`, 28, 51), text(ctx, 312, 328, `${v === null ? '…' : v} / ${o.pass}`, 36, 51, { font: 'num', color: done ? '#5ff0a0' : '#ffd23f' })]; };
  pic(ctx, 'btn_side', 484, 325, 51, { width: 110, height: 70 }); pic(ctx, 'undo', 484, 329, 52, { width: 52, height: 44 }); pic(ctx, 'pause', 592, 325, 52, { width: 64, height: 64 });
  const cutBack = pic(ctx, 'btn_main', TRAY, -304, 51, { width: 262, height: 100 }), cutLit = pic(ctx, 'btn_main_on', TRAY, -304, 51.1, { width: 262, height: 100 }); const cutSign = pic(ctx, 'shears', TRAY - 76, -300, 52, { width: 88, height: 53 }); const cutWord = text(ctx, TRAY + 36, -300, TEXT.cutIt[lang], lang === 'zh' ? 28 : 25, 52, { outline: { color: '#2a1c1a', width: 6 }, width: 160 }); const shears = pic(ctx, 'shears', 0, 0, 45, { width: 190, height: 114 }), slit = ctx.world.spawn({ x: 0, y: 0, layer: 44, shape: { kind: 'rect', width: 10, height: 6, color: '#2a1c1a' } }), hand = pic(ctx, 'hand', 0, 0, 60, { width: 92, height: 106 }); shears.visible = slit.visible = hand.visible = false;

  // ── Moving ──
  let sel = -1, drag: { i: number; dx: number; dy: number; sx: number; sy: number; far: boolean; from: R.Spot; key: boolean } | null = null, hover: R.Spot = null, px = 0, py = 0, cutting = 0, over = false, paused: Menu | null = null, veil: Actor[] = [], quiet = 0.2, held = '', wait = 0, step = lesson ? 0 : 99;
  const remember = (): void => { old.push(at.slice()); if (old.length > 200) old.shift(); }, store = (): void => { if (normal) { const q = load(ctx); q.last[d.n] = at.slice(); keep(ctx, q); } };
  const lift = (i: number, key: boolean): void => { drag = { i, dx: 0, dy: 0, sx: 0, sy: 0, far: key, from: at[i], key }; sel = i; hover = at[i]; at[i] = null; hear(ctx, 'lift', 0.7); showDots(i); if (key) { hover = drag.from ?? [0, Math.min(deep - o.pieces[i][2], R.used(o, at))]; } };
  const put = (): void => {
    if (!drag) return; const { i, from, key } = drag, now = hover; drag = null; at[i] = from; if (now && R.free(o, i, now[0], now[1], at) && now[1] + o.pieces[i][2] <= deep) { if (!from || from[0] !== now[0] || from[1] !== now[1]) { remember(); at[i] = now; store(); } hear(ctx, 'put'); const hits = o.seams.filter((q) => (q[0] === i || q[1] === i) && at[q[0]] && at[q[1]]), good = hits.filter((q) => R.miss(o, q, at) === 0).length; if (good) { hear(ctx, 'join', 0.9, 1 + good * 0.1); for (let j = 0; j < 6; j++) { const [x, y] = mid(i, now), f = pic(ctx, 'spark', x + (Math.random() - 0.5) * 120, y + (Math.random() - 0.5) * 80, 30); void f.tween({ y: f.y + 50, alpha: 0, angle: 120 }, 0.6, 'out').then(() => f.kill()); } }
      if (step === 0 && at[0]) { step = 1; say(TEXT.slide, 99); } if (step === 1 && at[0] && at[1] && R.matched(o, at)) { step = 2; say(TEXT.rest, 99); } else if (step === 2 && at.every(Boolean)) { step = 3; say(TEXT.cutTip, 99); } }
    else if (now) { hear(ctx, 'nope'); say(TEXT.taken, 3); } else { if (from) { remember(); at[i] = null; store(); } hear(ctx, 'drop', 0.6); } if (at.every(Boolean) && !key) sel = -1; showDots(sel);
  };
  /** The nearest whole thread; close to a place where everything meets it is pulled there. */
  const settle = (i: number, x: number, y: number, pull: number): R.Spot => { const [, w, h] = o.pieces[i], a = clamp(Math.round(x), 0, o.wide - w), b = clamp(Math.round(y), 0, deep - h); let best: R.Spot = [a, b], least = pull; if (!o.seams.some((q) => (q[0] === i && at[q[1]]) || (q[1] === i && at[q[0]]))) return best; for (let q = -2; q <= 2; q++) for (let r = -2; r <= 2; r++) { const m = a + q, g = b + r, e = Math.hypot(m - x, g - y); if (m < 0 || g < 0 || m + w > o.wide || g + h > deep || e >= least) continue; if (R.aligned(o, i, m, g, at) && R.free(o, i, m, g, at)) { least = e; best = [m, g]; } } return best; };
  const undo = (): void => { const q = old.pop(); if (!q) { hear(ctx, 'nope', 0.5); return; } q.forEach((v, i) => { at[i] = v; }); sel = -1; showDots(-1); store(); hear(ctx, 'drop'); };
  const under2 = (x: number, y: number): number => { let best = -1, size = 1e9; o.pieces.forEach(([, w, h], i) => { if (step < i) return; const q = at[i]; let hit: boolean; if (q) hit = x >= X(q[1]) && x <= X(q[1] + h) && y <= Y(q[0]) && y >= Y(q[0] + w); else { const [a, b] = slot(i); hit = Math.abs(x - a) < 58 && Math.abs(y - b) < slotH / 2; } if (hit && w * h < size) { best = i; size = w * h; } }); return best; };

  const stop = (): void => { if (paused || over) return; hear(ctx, 'tap'); if (drag) { at[drag.i] = drag.from; drag = null; } cutting = 0; const go = (): void => { paused?.remove(); paused = null; for (const a of veil) a.kill(); quiet = t + 0.25; }; veil = [ctx.world.spawn({ x: 0, y: 0, layer: 80, shape: { kind: 'rect', width: W + 200, height: H + 200, color: '#101a3ccc' } }), text(ctx, 0, 210, TEXT.pause[lang], 64, 81, { font: 'sign' })]; paused = new Menu(ctx, [{ x: 0, y: 80, w: 420, h: 124, size: 40, image: 'btn_main', label: TEXT.on[lang], pick: go }, { x: 0, y: -60, w: 420, h: 124, size: 34, image: 'btn_good', label: TEXT.clear[lang], pick: () => { remember(); at.fill(null); store(); sel = -1; showDots(-1); go(); } }, { x: 0, y: -200, w: 420, h: 124, size: 34, image: 'btn_side', label: TEXT.leave[lang], pick: () => ctx.goto(d.own !== undefined ? 'mine' : d.best ? 'free' : 'orders', { at: d.n }) }], 0, go, 85); };

  const third = normal && s.tries[d.n] >= 3 && !at.some(Boolean); if (third) sel = R.first(o); count(at);
  ctx.time.after(0.6, () => { if (lesson) say(TEXT.drag, 99); else if (third) say(TEXT.begin, 9); else if (at.some(Boolean)) say(TEXT.again3, 6); else if (normal) { say(ORDER_TEXT[d.n].hello, 4.5, 'h' + d.n); ctx.time.after(4.6, () => { if (!over && !paused) say(ORDER_TEXT[d.n].tip, 9); }); } else say(MASTER[d.n % 3], 5); });

  ctx.world.spawn({ x: 0, y: 0, update: (_a: Actor, dt: number) => {
    if (paused) { paused.step(dt); return; } t += dt; if (over) return; const p = ctx.input.pointer, I = ctx.input, full = at.every(Boolean) && !drag;
    if (t > talkEnd && talk.length) { for (const a of talk) a.kill(); talk = []; }
    // ── Finger and mouse ──
    const onCut = Math.abs(p.x - TRAY) < 134 && p.y < -252;
    if (p.pressed && t > quiet) {
      if (Math.abs(p.x - 592) < 46 && p.y > 284) { stop(); return; } if (Math.abs(p.x - 484) < 60 && p.y > 284) undo(); else if (onCut) { if (!full) { hear(ctx, 'nope'); say(TEXT.all, 4); } } else if (!drag || drag.key) { if (drag) put(); const i = under2(p.x, p.y); if (i >= 0) { const q = at[i], [cx, cy] = q ? mid(i, q) : [p.x, p.y]; lift(i, false); drag!.dx = cx - p.x; drag!.dy = cy - p.y; drag!.sx = p.x; drag!.sy = p.y; } else { sel = -1; showDots(-1); } }
    }
    if (drag && !drag.key) {
      const i = drag.i, [, w, h] = o.pieces[i]; if (!drag.far && Math.hypot(p.x - drag.sx, p.y - drag.sy) > 10) drag.far = true;
      if (drag.far) { px = p.x + drag.dx; py = p.y + drag.dy; hover = px > TRAY - 122 ? null : settle(i, (TOP - py) / u - w / 2, (px - LEFT) / u - h / 2, I.device === 'touch' ? 1.9 : 1.5); } else hover = drag.from;
      if (!p.down) { if (drag.far) put(); else { at[i] = drag.from; drag = null; sel = i; hear(ctx, 'drop', 0.4); if (step > 3) { const friends = o.seams.filter((q) => q[0] === i || q[1] === i).map((q) => PIECES[o.pieces[q[0] === i ? q[1] : q[0]][0]]); const one = PIECES[o.pieces[i][0]]; say(friends.length ? { en: `${one.en}: ${TEXT.piece.en.toLowerCase()} ${[...new Set(friends.map((f) => f.en))].join(', ')}`, ja: `${one.ja}：${TEXT.piece.ja}は ${[...new Set(friends.map((f) => f.ja))].join('、')}`, zh: `${one.zh}：${TEXT.piece.zh}的是${[...new Set(friends.map((f) => f.zh))].join('、')}` } : { en: `${one.en} ${TEXT.alone.en}`, ja: `${one.ja}：${TEXT.alone.ja}`, zh: `${one.zh}：${TEXT.alone.zh}` }, 5); } } }
    }
    // ── Keys and pad: choose a piece, take it, walk thread by thread or jump to the next place where all lines meet ──
    const st = I.stick('move'), dx = st.x > 0.5 ? 1 : st.x < -0.5 ? -1 : 0, dy = st.y > 0.5 ? 1 : st.y < -0.5 ? -1 : 0, now = `${dx},${dy}`; wait -= dt; const fire = (dx || dy) && (now !== held || wait < 0); if (fire) wait = now !== held ? 0.32 : 0.07; held = now;
    if (fire && !(drag && !drag.key)) { if (drag && hover) { const [, w, h] = o.pieces[drag.i]; hover = [clamp(hover[0] - dy, 0, o.wide - w), clamp(hover[1] + dx, 0, deep - h)]; } else if (wait > 0.1) { const spot = (i: number): [number, number] => { const q = at[i]; return q ? mid(i, q) : slot(i); }; if (sel < 0) sel = Math.max(0, at.findIndex((q) => !q)); else { const [x, y] = spot(sel); let best = -1, least = 1e9; o.pieces.forEach((_, i) => { if (i === sel || step < i) return; const [a, b] = spot(i), along = (a - x) * dx + (b - y) * dy, e = along + (Math.abs((a - x) * dy) + Math.abs((b - y) * dx)) * 2; if (along > 6 && e < least) { least = e; best = i; } }); if (best >= 0) sel = best; } showDots(sel); hear(ctx, 'tap', 0.35, 1.2); } }
    if (t > quiet && (I.pressed('a1') || I.pressed('ok'))) { if (drag?.key) put(); else if (!drag) { if (sel < 0) { sel = Math.max(0, at.findIndex((q) => !q)); showDots(sel); } lift(sel, true); } }
    if (I.pressed('jump') && drag?.key && hover) { const list = R.places(o, drag.i, at, deep), v = hover[1] * 100 + hover[0], next = list.find((q) => q[1] * 100 + q[0] > v) ?? list[0]; if (next) { hover = next; hear(ctx, 'join', 0.5); } else hear(ctx, 'nope'); }
    if (I.pressed('back') && drag?.key) { hover = null; put(); } else if (I.pressed('undo') && !drag) undo(); if (I.pressed('pause')) { stop(); return; }
    // ── The scissors ──
    const want = (p.down && onCut) || I.down('cut'); if (I.pressed('cut') && !full) { hear(ctx, 'nope'); say(TEXT.all, 4); } if (want && full) { if (!cutting) hear(ctx, 'cut'); cutting += dt; } else if (cutting) cutting = 0; const len = R.used(o, at), f = clamp(cutting / 1.1, 0, 1); shears.visible = slit.visible = cutting > 0; if (cutting) { shears.x = X(len) - 6; shears.y = Y(0) - f * o.wide * u + 40; shears.angle = -90 + Math.sin(t * 20) * 3; slit.x = X(len); slit.height; slit.scaleX = 0.8; slit.scaleY = Math.max(0.01, (f * o.wide * u) / 6); slit.y = Y(0) - (f * o.wide * u) / 2; } cutBack.visible = cutSign.visible = cutWord.visible = step > 2; cutLit.visible = full && step > 2; for (const a of nums) a.visible = step > 1; cutBack.alpha = full ? 1 : 0.55;
    if (f >= 1) { over = true; store(); if (lesson) { const q = load(ctx); q.seen.push('lesson'); keep(ctx, q); } ctx.goto('sew', { ...d, at: at.slice() } satisfies Cut); return; }

    // ── What is shown ──
    const live = at.slice(); if (drag && hover) live[drag.i] = hover; const clash = !!drag && !!hover && !R.free(o, drag.i, hover[0], hover[1], at);
    sheets.forEach((q, i) => { const [, w, h] = o.pieces[i], mine = drag?.i === i; let tx: number, ty: number, tk = 1; if (mine && hover) { [tx, ty] = mid(i, hover); if (!drag!.key) { tx += (px - tx) * 0.12; ty += (py - ty) * 0.12; } } else if (mine && drag!.far) { tx = px; ty = py; tk = 0.8; } else if (at[i]) [tx, ty] = mid(i, at[i]!); else { [tx, ty] = slot(i); tk = small(i); } const e = Math.min(1, dt * (mine ? 24 : 13)); q.x += (tx - q.x) * e; q.y += (ty - q.y) * e; q.k += (tk - q.k) * e; q.a.x = q.x; q.a.y = q.y; q.a.scaleX = q.a.scaleY = q.k; q.a.layer = mine ? 14 : 10; q.name.x = q.x; q.name.y = q.y + 2; const thick = !at[i] && !(mine && hover); if (thick !== q.thick) { q.thick = thick; q.a.setImage(`${thick ? 'q' : 'p'}-${d.n}-${i}`); } q.a.visible = step >= i; q.name.visible = step >= i && h * u * q.k > q.wide - 6 && w * u * q.k > 30; });
    const g = drag ? -1 : sel; glow.visible = g >= 0; if (g >= 0) { const [, w, h] = o.pieces[g], q = sheets[g]; glow.x = q.x; glow.y = q.y; glow.scaleX = (h * u * q.k + 18) / 200; glow.scaleY = (w * u * q.k + 18) / 200; } bad.visible = clash; if (clash && drag && hover) { const [, w, h] = o.pieces[drag.i], [x, y] = mid(drag.i, hover); bad.x = x; bad.y = y; bad.scaleX = (h * u) / 200; bad.scaleY = (w * u) / 200; }
    drawSeams(live, drag ? drag.i : sel); count(live);
    // The hand shows the first two moves.
    hand.visible = step < 2 && !drag && t > 1; if (hand.visible) { const c = (t % 2.4) / 2.4, m = clamp((c - 0.12) / 0.6, 0, 1), e = m * m * (3 - 2 * m), i = at[0] ? 1 : 0, [x, y] = slot(i), [a, b] = mid(i, i ? [9, 0] : [0, 0]); hand.alpha = clamp(c < 0.1 ? c * 10 : c > 0.85 ? (1 - c) / 0.15 : 1, 0, 1); hand.x = x + (a - x) * e + 24; hand.y = y + (b - y) * e - 34; }
  } });
  rise(ctx);
}
export { fill };
