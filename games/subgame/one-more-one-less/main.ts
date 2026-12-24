// One Longer, One Shorter: the title whose letters step up and down, the board with twenty-four rivers as strips, the river
// of the day and the poster at the end of a walk.
import { defineGame, type Actor, type Ctx } from '../../../engine/api/core';
import { C, PICTURES, need, onStrip, strip } from './art';
import { Play, type End, type Mode } from './play';
import { DAILY, PRICE, RIVERS, START, daily, ways } from './river';
import { LAYER, Sheet, dress, load, store, write, type Store } from './ui';
import { DU, PO, RIVER, T, TITLE, langOf, say } from './words';

let sheet: Sheet | null = null, play: Play | null = null, s: Store, hops: { boy: Actor; at: [number, number][]; t: number; n: number } | null = null;
const open = (ctx: Ctx): Sheet => { sheet?.kill(); return (sheet = new Sheet(ctx)); };
const enter = (ctx: Ctx): void => { s = load(ctx); dress(ctx); play = null; hops = null; sheet?.kill(); sheet = null; };
const spawn = (ctx: Ctx, image: string, x: number, y: number, w: number, h: number, layer: number = LAYER.sky): Actor => { need(ctx, [image]); return ctx.world.spawn({ x, y, image, size: { width: w, height: h }, layer }); };
const today = (back = 0): number => { const d = new Date(); d.setDate(d.getDate() - back); return d.getFullYear() * 10000 + (d.getMonth() + 1) * 100 + d.getDate(); };
const least = new Map<number, number>(); const shortest = (n: number): number => { let v = least.get(n); if (v === undefined) least.set(n, (v = ways(RIVERS[n])(START))); return v; };

// ───────── Title: letters that step up, then down ─────────
function title(ctx: Ctx): void {
  enter(ctx); const l = langOf(ctx); spawn(ctx, 'sky-0', 0, 0, 1000, 560); spawn(ctx, 'far-0', 0, -4, 962, 220, LAYER.far); spawn(ctx, 'near-0', 0, -44, 962, 130, LAYER.near); spawn(ctx, 'water-0', 0, -186, 962, 210, LAYER.water);
  const tops: [number, number][] = []; const row = (text: string, from: number, to: number, y: number, room: number, color: string, first: boolean): void => { const l1 = [...text], a = l1.map((c, i) => write(ctx, 0, 0, c, from + ((to - from) * i) / (l1.length - 1), color, LAYER.front, { font: 'title', outline: { color: C.ink, width: 12 } })), w = a.map((v, i) => (l1[i] === ' ' ? (from + to) * 0.14 : '，、,'.includes(l1[i]) ? v.width * 0.6 : v.width - 12) + 2), all = w.reduce((x, v) => x + v, 0), k = Math.min(1, room / all); let x = (-all * k) / 2; a.forEach((v, i) => { v.scaleX = v.scaleY = k; const size = (from + ((to - from) * i) / (l1.length - 1)) * k; v.x = x + (w[i] * k) / 2; v.y = y + size * 0.5; if (first && l1[i] !== ' ' && !'，、,'.includes(l1[i])) tops.push([v.x, y + size * (l === 'en' ? 0.86 : 0.96)]); x += w[i] * k; }); };
  row(TITLE[l][0], l === 'en' ? 70 : l === 'ja' ? 78 : 104, l === 'en' ? 124 : l === 'ja' ? 126 : 168, l === 'zh' ? 26 : 62, 740, C.cream, true); row(TITLE[l][1], l === 'en' ? 92 : l === 'ja' ? 88 : 136, l === 'en' ? 54 : l === 'ja' ? 58 : 80, l === 'zh' ? -72 : -46, 620, C.tomato, false);
  const last = tops[tops.length - 1], at: [number, number][] = [tops[Math.max(0, tops.length - 4)], tops[Math.max(0, tops.length - 3)], tops[Math.max(0, tops.length - 2)], last]; const boy = spawn(ctx, 'boy-stand', at[0][0], at[0][1] + 40, 84, 105, LAYER.front + 1); need(ctx, ['boy-0', 'boy-1', 'boy-stand', 'boy-cheer']); hops = { boy, at, t: -0.5, n: 0 }; menu(ctx); ctx.audio.music('river', { volume: 0.5 });
}
function hop(dt: number): void {
  if (!hops) return; const h = hops, D = 0.5; h.t += dt; if (h.t < 0) return; const i = Math.min(3, Math.floor(h.t / D)), k = (h.t % D) / D; if (i >= 3) { h.boy.x = h.at[3][0]; h.boy.y = h.at[3][1] + 40; h.boy.setImage('boy-stand'); hops = null; return; } const a = h.at[i], b = h.at[i + 1]; h.boy.x = a[0] + (b[0] - a[0]) * k; h.boy.y = 40 + a[1] + (b[1] - a[1]) * k + 4 * 34 * k * (1 - k); h.boy.setImage(i % 2 ? 'boy-1' : 'boy-0');
}
function menu(ctx: Ctx): void {
  const p = open(ctx), l = langOf(ctx); p.text(0, -104, say(T.under, l), 23, C.cream, { room: 820, outline: { color: C.ink, width: 7 } }); p.button(0, -158, 320, 70, say(T.go, l), () => start(ctx), 'main', 32);
  p.button(-270, -232, 250, 54, say(T.rivers, l), () => ctx.goto('board'), 'side'); p.button(0, -232, 250, 54, say(T.today, l), () => (s.at >= 6 ? ctx.goto('board', { today: true }) : note(ctx, say(T.locked, l))), 'side'); p.button(270, -232, 250, 54, say(T.help, l), () => help(ctx, () => menu(ctx)), 'side');
}
function start(ctx: Ctx): void { if (!s.seen.ditch) ctx.goto('play', { kind: 'ditch' }); else if (s.at >= 24) ctx.goto('board'); else ctx.goto('play', { kind: 'river', n: s.at }); }
function note(ctx: Ctx, text: string): void { const p = open(ctx), l = langOf(ctx); p.shade(0.5); p.panel(0, 0, 560, 240, 'paper'); p.text(0, 40, text, 28, C.ink, { width: 480 }); p.button(0, -64, 220, 60, say(T.yes, l), () => menu(ctx), 'main'); p.back = () => menu(ctx); }
function help(ctx: Ctx, close: () => void): void {
  const p = open(ctx), l = langOf(ctx), d = ctx.input.device; p.shade(0.6); p.panel(0, 0, 900, 490, 'paper'); p.text(0, 206, say(T.rule, l), 32, C.tomato, { font: 'title', room: 820 });
  const x0 = -330; p.panel(-210, 72, 420, 190, 'side'); p.image(x0 - 20, 36, 'stone-0', 74, 70); p.image(x0 - 20, 110, 'boy-stand', 96, 120); [[1, 'ring-no'], [2, 'ring'], [3, 'ring']].forEach(([x, n]) => { const at = x0 - 20 + Number(x) * 78; if (n === 'ring') p.image(at, 36, 'stone-' + (Number(x) % 3), 74, 70); p.image(at, 56, String(n), 60, 34); p.text(at, 112, String(x), 34, C.ink, { font: 'num' }); });
  p.image(110, 122, 'lily', 74, 70); p.text(300, 122, say(T.lily, l), 21, C.ink, { width: 290 }); p.image(110, 34, 'moss', 74, 70); p.text(300, 34, say(T.moss, l), 21, C.ink, { width: 290 }); p.image(-390, -72, 'sock', 40, 48); p.text(20, -72, say(T.banks, l), 21, C.ink, { room: 760 }); p.image(-390, -120, 'pebble', 40, 36); p.text(20, -120, say(T.pay, l), 21, C.ink, { room: 760 }); p.text(0, -166, say(d === 'touch' ? T.touch : d === 'pad' ? T.pad : T.keys, l), 21, C.teal, { room: 820 }); p.button(0, -212, 240, 54, say(T.yes, l), close, 'main'); p.back = close;
}

// ───────── The board ─────────
function board(ctx: Ctx, data?: unknown): void { enter(ctx); ctx.platform.mayLeave(true); spawn(ctx, 'board', 0, 0, 1000, 560); ctx.audio.music('river', { volume: 0.5 }); const o = data as { today?: boolean; n?: number } | undefined; if (o?.today) daypage(ctx); else rivers(ctx, Math.floor((o?.n ?? Math.min(s.at, 23)) / 8)); }
function bag(p: Sheet): void { p.panel(384, 234, 130, 50, 'paper'); p.image(348, 234, 'pebble', 38, 35); p.text(396, 235, String(s.pebbles), 30, C.ink, { font: 'num', room: 70 }); }
function rivers(ctx: Ctx, page: number): void {
  const p = open(ctx), l = langOf(ctx); p.key(-440, 234, 66, 66, () => ctx.goto('title'), p.image(-440, 234, 'b-back', 62)); p.back = () => ctx.goto('title'); bag(p);
  for (const i of [0, 1, 2]) p.button(-160 + i * 160, 234, 146, 48, `${i * 8 + 1}–${i * 8 + 8}`, () => rivers(ctx, i), i === page ? 'main' : 'side', 24);
  for (let i = 0; i < 8; i++) { const n = page * 8 + i, x = i < 4 ? -238 : 238, y = 144 - (i % 4) * 102, on = n <= s.at, r = RIVERS[n]; const a = p.panel(x, y, 460, 92, n === s.at ? 'now' : on ? 'paper' : 'off'); if (!on) { p.text(x, y, String(n + 1), 34, C.cream, { font: 'num' }); continue; } p.text(x - 214, y + 20, String(n + 1), 32, n === s.at ? C.ink : C.tomato, { font: 'num', align: 'left' }); p.text(x - 164, y + 20, say(RIVER[n], l), 25, C.ink, { align: 'left', room: 220 }); p.image(x, y - 22, strip(ctx, String(n), r, s.own[n] ?? []), 432, 20); if (s.dry.includes(n)) p.image(x + 198, y + 20, 'dry', 52, 52, 1); if (s.short.includes(n)) p.image(x + 148, y + 20, 'short', 52, 52, 1); else if (s.best[n] && !s.short.includes(n)) p.text(x + 140, y + 20, say(T.steps, l, s.best[n]), 20, C.ink, { room: 80 }); p.key(x, y, 460, 92, () => river(ctx, n), a); if (n === s.at || (s.at >= 24 && !i)) p.first(p.count - 1); }
}
function river(ctx: Ctx, n: number): void {
  const p = open(ctx), l = langOf(ctx), r = RIVERS[n], own = s.own[n] ?? []; p.shade(0.5); p.panel(0, 0, 880, 440, 'paper'); p.text(0, 172, `${n + 1}  ${say(RIVER[n], l)}`, 42, C.tomato, { font: 'title', room: 780 }); p.image(0, 104, strip(ctx, String(n), r, own), 820, 34); p.text(0, 58, `${s.best[n] ? say(T.steps, l, s.best[n]) + '  ·  ' : ''}${say(T.least, l, shortest(n))}`, 26, C.ink);
  const mark = (x: number, im: string, had: boolean, a: string, b: string): void => { const i = p.image(x - 150, -22, im, 84); if (!had) i.alpha = 0.28; p.text(x + 40, b ? -8 : -22, a, 25, C.ink, { room: 270 }); if (b) p.text(x + 40, -42, b, 18, C.ink, { room: 280 }); }; mark(-210, 'dry', s.dry.includes(n), say(T.dry, l), say(T.dryHow, l)); mark(210, 'short', s.short.includes(n), say(T.short, l), '');
  if (own.length) { p.button(-196, -130, 370, 62, say(T.out, l, own.length), () => { s.pebbles += own.length; s.own[n] = []; store(ctx, s); ctx.audio.play('put', { volume: 0.5 }); river(ctx, n); }, 'side', 23); p.button(204, -130, 330, 72, say(T.go, l), () => ctx.goto('play', { kind: 'river', n }), 'main', 30); } else p.button(0, -130, 340, 74, say(T.go, l), () => ctx.goto('play', { kind: 'river', n }), 'main', 30); p.first(p.count - 1); const back = (): void => rivers(ctx, Math.floor(n / 8)); p.key(-396, 176, 62, 62, back, p.image(-396, 176, 'b-back', 58)); p.back = back;
}
function daypage(ctx: Ctx, back = 0): void {
  const p = open(ctx), l = langOf(ctx), day = today(back), d = s.days[day] ?? { walks: 0, own: [], steps: 0 }, r = daily(day), left = DAILY.walks - d.walks; p.key(-440, 234, 66, 66, () => ctx.goto('title'), p.image(-440, 234, 'b-back', 62)); p.back = () => ctx.goto('title'); p.panel(0, 48, 900, 286, 'paper'); p.text(0, 150, say(T.today, l), 40, C.tomato, { font: 'title' }); p.text(0, 104, `${Math.floor(day / 100) % 100} / ${day % 100}`, 28, C.ink, { font: 'num' }); p.image(0, 56, strip(ctx, 'd' + day, r, d.own), 840, 34);
  if (d.steps) p.text(0, 12, say(T.had, l, d.steps), 26, C.teal, { room: 800 }); else p.text(0, 12, left > 0 ? say(T.left, l, left, DAILY.stones - d.own.length) : say(T.none, l), 24, C.ink, { room: 800 }); if (left > 0 && !d.steps) { p.button(0, -40, 300, 64, say(T.go, l), () => ctx.goto('play', { kind: 'daily', day }), 'main', 29); p.first(p.count - 1); }
  p.text(0, -120, say(T.days, l), 24, C.ink); for (let i = 0; i < 7; i++) { const x = -390 + i * 130, k = today(6 - i), e = s.days[k], a = p.panel(x, -186, 118, 92, 6 - i === back ? 'now' : 'paper'); p.text(x, -166, String(k % 100), 32, C.ink, { font: 'num' }); if (e?.steps) p.image(x, -204, 'sock', 32, 38); else p.text(x, -204, e ? `${e.walks}/${DAILY.walks}` : '·', 20, C.teal, { font: 'num' }); p.key(x, -186, 118, 92, () => daypage(ctx, 6 - i), a); }
}

// ───────── Over the river ─────────
function shut(ctx: Ctx): void { sheet?.kill(); sheet = null; ctx.platform.mayLeave(false); }
function pause(ctx: Ctx): void {
  const p = open(ctx), l = langOf(ctx), m = play!.mode; ctx.platform.mayLeave(true); p.shade(0.6); p.image(-300, -20, 'po', 300, 300); p.text(-300, 184, say(PO[2], l), 24, C.cream, { width: 330 }); p.panel(190, 0, 460, 470, 'paper'); p.text(190, 188, say(T.paused, l), 38, C.tomato, { font: 'title', room: 400 }); p.button(190, 112, 380, 70, say(T.resume, l), () => shut(ctx), 'main', 28); p.back = () => shut(ctx);
  p.button(190, 34, 380, 58, say(T.redo, l), () => ctx.goto('play', m), 'side'); p.button(190, -34, 380, 58, say(T.help, l), () => help(ctx, () => pause(ctx)), 'side'); p.button(190, -102, 380, 58, (s.two ? '✓  ' : '') + say(T.two, l), () => { s.two = !s.two; store(ctx, s); play!.buttons(); pause(ctx); }, 'side'); p.button(190, -178, 380, 58, say(T.title, l), () => ctx.goto('title'), 'side');
}
function coins(): number { const m = play!.mode; return m.kind === 'river' ? s.pebbles : m.kind === 'daily' ? DAILY.stones - play!.own.length : 0; }
function result(ctx: Ctx, e: End): void {
  const m = play!.mode, w = e.walk, l = langOf(ctx), cells = w.river.cells.length; ctx.platform.mayLeave(true);
  if (m.kind === 'ditch') { s.seen.ditch = true; store(ctx, s); ctx.goto('play', { kind: 'river', n: s.at % 24 }); return; }
  let fresh = false, dry = false, short = false; const own = play!.own, n = m.kind === 'river' ? m.n : -1; if (m.kind === 'river') { s.pebbles++; s.walks++; if (e.ok) { if (n === s.at) { s.at++; fresh = true; } if (!s.best[n] || w.steps < s.best[n]) s.best[n] = w.steps; if (!w.falls && !own.length && !s.dry.includes(n)) { s.dry.push(n); dry = true; } if (w.steps <= shortest(n) && !s.short.includes(n)) { s.short.push(n); short = true; } if (dry || short) void ctx.platform.rank.submit(s.dry.length + s.short.length, 'signs'); } } else { const d = (s.days[m.day] ??= { walks: 0, own: [], steps: 0 }); d.walks++; d.own = own; if (e.ok) d.steps = w.steps; }
  store(ctx, s); ctx.platform.event(e.ok ? 'level_pass' : 'level_fail', { river: n + 1, steps: w.steps, falls: w.falls, own: own.length });
  const p = open(ctx); p.image(0, 0, e.ok ? 'end-dry' : 'end-wet', 1000, 560, -6); p.image(-330, 6, e.ok ? 'boy-cheer' : 'boy-wet', 230, 288); const ink = e.ok ? C.ink : C.cream; p.text(150, 196, say(e.ok ? T.across : T.wet, l), l === 'en' && !e.ok ? 62 : 82, e.ok ? C.tomato : C.lemon, { font: 'title', room: 600, outline: { color: C.ink, width: 12 } }); const line = e.ok ? (s.at >= 24 && fresh ? T.end : own.length && s.walks % 2 ? DU[2] : DU[[0, 3, 4, 5][s.walks % 4]]) : s.walks % 3 ? PO[(s.walks * 3) % PO.length] : DU[1]; p.text(150, 122, say(line, l), 27, ink, { room: 600 });
  p.image(110, 60, strip(ctx, play!.key, m.kind === 'river' ? RIVERS[n] : daily(m.day), own), 680, 30); for (const q of w.prints) if (q.at < cells) p.image(110 + onStrip(q.at, cells, 680), 88, 'print', 14, 18).angle = -80; for (const q of w.spots) if (q.at < cells && !own.includes(q.at)) p.image(110 + onStrip(q.at, cells, 680), 60, 'dot-red', 20);
  if (e.ok) p.text(110, 14, `${say(T.steps, l, w.steps)}  ·  ${say(T.least, l, m.kind === 'river' ? shortest(n) : w.shortest())}`, 27, ink); else if (m.kind === 'river') p.text(110, 14, say(T.got, l), 24, ink);
  const news: ['dry' | 'short', typeof T.dry][] = []; if (dry) news.push(['dry', T.dry]); if (short) news.push(['short', T.short]); news.forEach(([im, t], i) => { const x = 110 + (i - (news.length - 1) / 2) * 320; const a = p.image(x - 90, -58, im, 90); a.scaleX = a.scaleY = 0; ctx.time.after(0.4 + i * 0.35, () => { if (a.alive) { void a.tween({ scaleX: 1, scaleY: 1 }, 0.3, 'out'); ctx.audio.play('stamp', { volume: 0.6 }); } }); p.text(x + 50, -58, say(t, l), 25, ink, { room: 180 }); });
  const useful = w.spots.find((q) => !own.includes(q.at) && w.helps(q)), price = m.kind === 'daily' ? 1 : PRICE; if (!e.ok && useful && coins() >= price) { p.button(110, -56, 430, 60, `${say(T.put, l)}   −${price}`, () => { if (m.kind === 'river') s.pebbles -= price; own.push(useful.at); if (m.kind === 'river') s.own[n] = own; else s.days[m.day].own = own; w.pave(useful.at); store(ctx, s); ctx.audio.play('put', { volume: 0.6 }); after(ctx, m, e, false); }, 'side', 24); }
  after2(ctx, p, m, e, fresh); ctx.audio.play(e.ok ? 'done' : 'lost', { volume: 0.5 });
}
/** After a stone has been set on the last page: straight back into the river. */
function after(ctx: Ctx, m: Mode, _e: End, _f: boolean): void { ctx.goto('play', m); }
function after2(ctx: Ctx, p: Sheet, m: Mode, e: End, _fresh: boolean): void {
  const l = langOf(ctx); if (m.kind === 'daily') { const d = s.days[m.day], more = !d.steps && d.walks < DAILY.walks; if (more) { p.button(240, -150, 320, 76, say(T.again, l), () => ctx.goto('play', m), 'main', 30); p.button(-40, -150, 200, 60, say(T.close, l), () => ctx.goto('board', { today: true }), 'side'); } else p.button(110, -150, 320, 76, say(T.close, l), () => ctx.goto('board', { today: true }), 'main', 30); p.first(p.count - (more ? 2 : 1)); p.back = () => ctx.goto('board', { today: true }); return; }
  if (m.kind !== 'river') return; const go = (to: Mode): (() => void) => () => { void ctx.platform.ads.break().then(() => ctx.goto('play', to)); }, i = p.count; p.back = () => ctx.goto('board', { n: m.n }); if (e.ok && m.n < 23) { p.button(250, -150, 340, 78, say(T.next, l), go({ kind: 'river', n: m.n + 1 }), 'main', 30); p.button(-30, -150, 190, 60, say(T.again, l), go(m), 'side'); } else p.button(250, -150, 340, 78, say(T.again, l), go(m), 'main', 30); p.button(110, -228, 240, 54, say(T.rivers, l), () => ctx.goto('board', { n: m.n }), 'side'); p.first(i);
}

const SFX = ['step1', 'step2', 'step3', 'step4', 'step5', 'step6', 'step7', 'hop', 'lily', 'moss', 'bank', 'splash', 'more', 'less', 'put', 'tap', 'stamp', 'won', 'done', 'lost'];
export default defineGame({
  screen: { width: 960, height: 540, orientation: 'landscape' },
  assets: {
    images: PICTURES, sounds: Object.fromEntries(SFX.map((n) => [n, `sfx/${n}.wav`])), music: { river: 'sfx/river.wav' },
    fonts: { num: 'fonts/num.ttf', title: { ja: 'fonts/title.ttf', en: 'fonts/title.ttf', zh: 'fonts/title-zh.ttf' }, text: { ja: 'fonts/text.ttf', en: 'fonts/text.ttf', zh: 'fonts/text-zh.ttf' } },
  },
  // In this order a gamepad has them on A, X, B, Y, RB, LB.
  actions: {
    move: { kind: 'stick', label: 'Move', keys: 'arrows' },
    ok: { kind: 'button', label: 'OK', keys: ['Space', 'Enter', 'NumpadEnter'] },
    spare: { kind: 'button', label: '-', keys: ['KeyO'] },
    undo: { kind: 'button', label: 'Back', keys: ['Backspace', 'KeyZ'] },
    spare2: { kind: 'button', label: '-', keys: ['KeyU'] },
    longer: { kind: 'button', label: '+1', keys: ['KeyE'] },
    shorter: { kind: 'button', label: '-1', keys: ['KeyQ'] },
    pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
  },
  start: 'title',
  scenes: {
    title: { controls: 'none', enter(ctx) { title(ctx); }, update(_ctx, dt) { hop(dt); sheet?.update(dt); } },
    board: { controls: 'none', enter(ctx, data) { board(ctx, data); }, update(_ctx, dt) { sheet?.update(dt); } },
    play: {
      controls: 'none',
      enter(ctx, data) { enter(ctx); ctx.platform.mayLeave(false); const m = (data ?? { kind: 'river', n: Math.min(s.at, 23) }) as Mode; ctx.platform.event('start', { kind: m.kind, river: m.kind === 'river' ? m.n + 1 : 0 }); play = new Play(ctx, s, m, { pause: () => pause(ctx), end: (e) => result(ctx, e), coins, pay: () => { if (m.kind === 'river') s.pebbles -= PRICE; } }); ctx.audio.music('river', { volume: 0.7 }); },
      update(_ctx, dt) { dt = Math.min(dt, 0.1); const was = !sheet; if (sheet) sheet.update(dt); play?.update(dt, was); },
    },
  },
});
