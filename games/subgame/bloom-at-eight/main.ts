// Open at Eight: the garden at dusk, twenty evenings, the tool shed, the notes from the bench and a garden of one's own.
import { defineGame, type Actor, type Ctx, type UIInput } from '../../../engine/api/core';
import { LOOK, PICTURES, need, place } from './art';
import { KINDS, NIGHTS, PRICE, TOOLS, code, decode, fair, pay, type Night, type Spot } from './garden';
import { C, LAYER, load, store, type Store } from './look';
import { Play, type End, type Mode } from './play';
import { Sheet, dress, write } from './sheet';
import { FLOWER, GUEST, HABIT, PAGES, T, TALK, TITLE, TOOL, langOf, say } from './words';

let sheet: Sheet | null = null, play: Play | null = null, s: Store, field: UIInput | null = null;
const open = (ctx: Ctx): Sheet => { field?.remove(); field = null; sheet?.kill(); return (sheet = new Sheet(ctx)); };
const enter = (ctx: Ctx): void => { s = load(ctx); dress(ctx); play = null; sheet?.kill(); sheet = null; field = null; };
const pic = (ctx: Ctx, image: string, x: number, y: number, w: number, h: number, layer: number = LAYER.back): Actor => { need(ctx, [image]); return ctx.world.spawn({ x, y, image, size: { width: w, height: h }, layer }); };

// ───────── Title: one more patch of flowers for every full evening ─────────
const PATCH: [number, number, number][] = Array.from({ length: 20 }, (_, i) => [-452 + ((i * 137) % 900), -148 - (i % 5) * 26, 0.5 + (i % 5) * 0.09]);
function title(ctx: Ctx): void {
  enter(ctx); const l = langOf(ctx); pic(ctx, 'title', 0, 0, 1280, 760); const few = s.full.length ? s.full : [0]; for (const n of [...few].sort((a, b) => (a % 5) - (b % 5))) { const [x, y, k] = PATCH[n], id = KINDS[NIGHTS[n].spots[NIGHTS[n].spots.length - 1].k].id; pic(ctx, 'glow-' + id, x, y, 170 * k, 170 * k, LAYER.back + 1 + (n % 5) * 0.2); pic(ctx, 'open-' + id, x, y, 128 * k, 148 * k, LAYER.back + 2 + (n % 5) * 0.2); }
  pic(ctx, 'hero-0', 116, -100, 104, 120, LAYER.back + 5); const t = write(ctx, 0, 172, say(TITLE, l), l === 'en' ? 88 : 96, '#fff4d6', LAYER.hud, { font: 'title', outline: { color: C.ink, width: 12 } }); if (t.width > 860) t.scaleX = t.scaleY = 860 / t.width; write(ctx, 0, 96, say(T.under, l), 25, C.pale, LAYER.hud, { room: 800, outline: { color: C.ink, width: 6 } }); menu(ctx); ctx.audio.music('dusk', { volume: 0.4 });
}
function menu(ctx: Ctx): void {
  const p = open(ctx), l = langOf(ctx); p.button(-210, 8, 330, 74, say(T.begin, l), () => { if (!s.at && !s.best.length) ctx.goto('play', { kind: 'night', n: 0 }); else ctx.goto('map'); }, 'main', 31);
  p.button(-300, -76, 150, 54, say(T.shed, l), () => shed(ctx, () => menu(ctx)), 'side', 22); p.button(-120, -76, 150, 54, say(T.help, l), () => help(ctx, () => menu(ctx)), 'side', 22); if (s.pages.length) p.button(-300, -142, 150, 54, say(T.pages, l), () => pages(ctx, () => menu(ctx)), 'side', 20); if (s.at >= 20) p.button(-120, -142, 150, 54, say(T.own, l), () => ctx.goto('own'), 'side', 20);
}
function help(ctx: Ctx, close: () => void): void {
  const p = open(ctx), l = langOf(ctx), d = ctx.input.device; p.shade(); p.panel(0, 0, 820, 490); p.text(0, 208, say(T.help, l), 32, C.lamp, { font: 'title' }); p.image(-290, 110, 'open-moon', 96, 112); p.panel(80, 118, 470, 60, 'dark'); p.panel(-50, 118, 190, 5, 'line'); { const a = p.panel(160, 118, 226, 24, 'lampon', 1); void a; } p.image(150, 118, 'lamp', 54); p.text(-50, 142, '20', 22, C.pale, { font: 'num' }); p.text(240, 118, '30', 22, C.ink, { font: 'num' });
  p.text(0, 30, say(T.how1, l), 21, C.pale, { width: 740 }); p.text(0, -74, say(T.how2, l), 21, C.pale, { width: 740 }); p.text(0, -146, say(d === 'touch' ? T.touch : d === 'pad' ? T.pad : T.keys, l), 21, C.lamp, { room: 750 }); p.button(0, -204, 220, 58, say(T.close, l), close, 'main'); p.back = close;
}
function shed(ctx: Ctx, close: () => void): void {
  const p = open(ctx), l = langOf(ctx); p.shade(); p.panel(0, 0, 900, 500); p.text(-410, 212, say(T.shed, l), 32, C.lamp, { font: 'title', align: 'left' }); p.image(320, 212, 'coin', 40); p.text(350, 212, String(s.coins), 28, C.lamp, { font: 'num', align: 'left' });
  TOOLS.forEach((t, i) => { const x = i < 4 ? -324 + i * 216 : -216 + (i - 4) * 216, y = i < 4 ? 92 : -92, had = s.own.includes(t), can = s.coins >= PRICE[t]; p.panel(x, y, 204, 172, 'row'); p.image(x - 58, y + 42, 't-' + t, 64); p.text(x + 32, y + 42, say(TOOL[t][0], l), 21, C.pale, { width: 118 }); p.text(x, y - 14, say(TOOL[t][1], l), 19, C.soft, { width: 190 }); if (had) p.text(x, y - 60, say(T.have, l), 22, C.lamp); else if (can) p.button(x, y - 58, 150, 42, `${say(T.buy, l)}  ${PRICE[t]}`, () => { s.coins -= PRICE[t]; s.own.push(t); store(ctx, s); ctx.audio.play('yes', { volume: 0.6 }); ctx.platform.event('buy', { what: t }); shed(ctx, close); }, 'main', 21); else p.text(x, y - 60, say(T.more, l, PRICE[t] - s.coins), 21, C.soft); });
  p.button(0, -216, 200, 52, say(T.close, l), close, 'side'); p.back = close;
}
function pages(ctx: Ctx, close: () => void, from = 0): void {
  const p = open(ctx), l = langOf(ctx), have = [...s.pages].sort((a, b) => a - b), per = 5; p.shade(); p.panel(0, 0, 840, 490); p.text(0, 208, say(T.pages, l), 32, C.lamp, { font: 'title' }); if (!have.length) p.text(0, 20, say(T.empties, l), 23, C.pale, { width: 660 });
  have.slice(from, from + per).forEach((n, i) => { const y = 146 - i * 66; p.image(-364, y, 'page', 48); p.text(-364, y + 1, String(n + 1), 21, C.ink, { font: 'num' }); p.text(30, y, say(PAGES[n], l), 22, C.pale, { width: 700, align: 'left' }); });
  if (from) p.button(-300, -206, 110, 54, '←', () => pages(ctx, close, from - per), 'side'); if (from + per < have.length) p.button(300, -206, 110, 54, '→', () => pages(ctx, close, from + per), 'side'); p.button(0, -206, 200, 54, say(T.close, l), close, 'main'); p.back = close;
}

// ───────── Twenty evenings ─────────
function map(ctx: Ctx): void {
  enter(ctx); ctx.platform.mayLeave(true); pic(ctx, 'title', 0, 0, 1280, 760).alpha = 0.55; ctx.audio.music('dusk', { volume: 0.4 }); if (s.at >= 20 && !s.ended) finale(ctx); else tiles(ctx);
}
function tiles(ctx: Ctx): void {
  const p = open(ctx), l = langOf(ctx); p.key(-440, 232, 64, 64, () => ctx.goto('title'), p.image(-440, 232, 'b-back', 60)); p.back = () => ctx.goto('title'); p.text(0, 234, say(T.nights, l), 34, '#fff4d6', { font: 'title', outline: { color: C.ink, width: 7 } }); p.panel(268, 234, 130, 46, 'dark'); p.image(228, 234, 'coin', 36); p.text(254, 235, String(s.coins), 25, C.lamp, { font: 'num', align: 'left' }); p.button(410, 234, 124, 48, say(T.shed, l), () => shed(ctx, () => tiles(ctx)), 'side', 21); let now = 0;
  NIGHTS.forEach((g, n) => { const x = -376 + (n % 5) * 188, y = 148 - Math.floor(n / 5) * 116, can = n <= s.at, done = n < s.at, a = p.panel(x, y, 178, 106, !can ? 'quiet' : n === s.at ? 'main' : 'side'); const c = n === s.at ? C.ink : can ? C.pale : C.soft; if (!can) a.alpha = 0.72; p.text(x - 74, y + 28, String(n + 1), 34, c, { font: 'num', align: 'left' }); if (can) { p.image(x + 46, y + 2, 'guest-' + g.guest, 84, 87); if (s.full.includes(n)) p.image(x - 4, y + 28, 'ribbon', 38, 32); else if (done) p.image(x - 4, y + 28, 'tick', 30); p.text(x - 74, y - 24, `${s.best[n] ?? '–'}/${g.spots.length}`, 21, c, { font: 'num', align: 'left' }); p.key(x, y, 178, 106, () => ctx.goto('play', { kind: 'night', n }), a); if (n === s.at) p.first(); } else p.text(x + 20, y - 4, say(T.locked, l), 20, C.soft, { room: 110 }); void now; });
}
function finale(ctx: Ctx): void { s.ended = true; store(ctx, s); const p = open(ctx), l = langOf(ctx); p.shade(0.5); p.panel(0, 0, 720, 420); p.image(0, 96, 'guest-9', 150, 155); p.text(0, -36, say(T.finale, l), 27, C.pale, { width: 600 }); p.text(0, -96, say(T.own, l), 22, C.lamp); p.button(0, -156, 240, 62, say(T.close, l), () => tiles(ctx), 'main'); p.back = () => tiles(ctx); }

// ───────── A garden of one's own ─────────
let mine: { spots: Spot[]; long: number } = { spots: [], long: 100 }, brush = 0;
function own(ctx: Ctx): void { enter(ctx); ctx.platform.mayLeave(true); mine = s.mine ? { spots: s.mine.spots.map((q) => ({ ...q })), long: s.mine.long } : { spots: [], long: 100 }; pic(ctx, 'yard-8', 0, 62, 1280 * 0.84, 760 * 0.84); ctx.audio.music('dusk', { volume: 0.35 }); editor(ctx); }
const put = (c: number, r: number): [number, number] => { const [x, y] = place(c, r, 8); return [x * 0.84, y * 0.84 + 62]; };
function editor(ctx: Ctx, words = ''): void {
  const p = open(ctx), l = langOf(ctx); p.key(-446, 236, 60, 60, () => ctx.goto('title'), p.image(-446, 236, 'b-back', 56)); p.back = () => ctx.goto('title'); { const [x, y] = put(2.5, 0); p.image(x, y + 20, 'well', 74, 87); }
  for (let c = 0; c < 6; c++) for (let r = 1; r <= 8; r++) { const [x, y] = put(c, r), at = mine.spots.findIndex((q) => q.c === c && q.r === r), a = p.image(x, y, 'bed', 62, 37, -3); a.alpha = at < 0 ? 0.45 : 1; if (at >= 0) p.image(x, y + 26, 'open-' + KINDS[mine.spots[at].k].id, 60, 70, -2 + c * 0.1); const hit = p.panel(x, y + 4, 76, 50, 'pick', 6); hit.alpha = 0.01; p.key(x, y, 76, 50, () => { if (at >= 0) mine.spots.splice(at, 1); else if (mine.spots.length < 24) mine.spots.push({ k: brush, c, r }); s.mine = mine; store(ctx, s); editor(ctx); }, hit); }
  p.panel(0, -196, 940, 136, 'dark'); KINDS.forEach((k, i) => { const x = -426 + i * 58, a = p.panel(x, -166, 54, 62, brush === i ? 'lampon' : 'row'); p.image(x, -164, 'open-' + k.id, 46, 53); p.key(x, -166, 54, 62, () => { brush = i; editor(ctx, `${say(FLOWER[i], l)} · ${k.wait} / ${k.open} · ${say(HABIT[i], l)}`); }, a); }); p.text(-140, -226, words || say(T.plant, l), 21, words ? C.lamp : C.soft, { room: 580 });
  p.key(196, -166, 50, 50, () => { mine.long = Math.max(40, mine.long - 5); s.mine = mine; store(ctx, s); editor(ctx); }, p.image(196, -166, 'b-minus', 48)); p.text(268, -166, `${mine.long} s`, 25, C.lamp, { font: 'num' }); p.key(340, -166, 50, 50, () => { mine.long = Math.min(150, mine.long + 5); s.mine = mine; store(ctx, s); editor(ctx); }, p.image(340, -166, 'b-plus', 48)); p.button(418, -166, 84, 50, say(T.clear, l), () => { mine = { spots: [], long: mine.long }; s.mine = mine; store(ctx, s); editor(ctx); }, 'side', 20);
  p.button(256, -228, 170, 50, say(T.try, l), () => { if (mine.spots.length < 3) { editor(ctx, say(T.few, l)); return; } if (!fair(mine.spots, mine.long)) { editor(ctx, say(T.unfair, l)); return; } ctx.goto('play', { kind: 'own', garden: garden(mine) }); }, 'main', 23); p.button(410, -228, 110, 50, say(T.visit, l), () => letters(ctx), 'side', 20);
}
const garden = (m: { spots: Spot[]; long: number }): Night => ({ spots: m.spots, long: m.long, need: Math.ceil(m.spots.length * 0.7), guest: m.spots.length % 10, must: [], free: 0, stream: false });
function letters(ctx: Ctx, wrong = false): void {
  const p = open(ctx), l = langOf(ctx), back = (): void => editor(ctx); p.shade(); p.panel(0, 60, 760, 320); p.text(0, 160, say(T.code, l), 23, C.pale, { width: 680 }); field = ctx.ui.input({ anchor: 'center', dy: 70, width: 640, height: 50, size: 22, max: 80, value: mine.spots.length ? code(mine.spots, mine.long) : '' }); if (wrong) p.text(0, 14, say(T.badcode, l), 21, C.coral);
  p.button(-120, -50, 200, 56, say(T.back, l), back, 'side'); p.button(120, -50, 200, 56, say(T.visit, l), () => { const g = decode(field?.value ?? ''); if (!g) letters(ctx, true); else ctx.goto('play', { kind: 'own', garden: garden(g) }); }, 'main'); p.back = back;
}

// ───────── In the garden ─────────
function shut(ctx: Ctx): void { sheet?.kill(); sheet = null; ctx.platform.mayLeave(false); }
function pause(ctx: Ctx): void {
  if (sheet) return; const p = open(ctx), l = langOf(ctx), m = play!.mode; ctx.platform.mayLeave(true); p.shade(0.5); p.panel(0, -6, 420, 420); p.text(0, 156, say(T.paused, l), 30, C.lamp, { font: 'title', room: 370 }); p.button(0, 80, 320, 62, say(T.resume, l), () => shut(ctx), 'main', 26); p.button(0, 10, 320, 54, say(T.help, l), () => help(ctx, () => pause2(ctx)), 'side'); p.button(0, -54, 320, 54, say(T.redo, l), () => ctx.goto('play', m), 'side', 22); p.button(0, -118, 320, 54, say(m.kind === 'own' ? T.own : T.list, l), () => ctx.goto(m.kind === 'own' ? 'own' : 'map'), 'side'); p.button(0, -174, 320, 44, say(T.title, l), () => ctx.goto('title'), 'quiet', 21); p.back = () => shut(ctx);
}
const pause2 = (ctx: Ctx): void => { sheet?.kill(); sheet = null; pause(ctx); };
function result(ctx: Ctx, e: End): void {
  const m = play!.mode, l = langOf(ctx), total = e.fates.length; ctx.platform.mayLeave(true); const p = open(ctx); p.shade(0.5); p.panel(0, 0, 920, 510); let coins = 0, page = -1, fresh = false;
  if (m.kind === 'night') { const n = m.n; coins = pay(n, e.ok); s.coins += coins; s.best[n] = Math.max(s.best[n] ?? 0, e.open); if (e.ok && n === s.at) { s.at++; fresh = true; } if (e.all && !s.full.includes(n)) { s.full.push(n); s.pages.push(n); page = n; } store(ctx, s); ctx.platform.event(e.ok ? 'level_pass' : 'level_fail', { night: n + 1, open: e.open, of: total }); } else ctx.platform.event('own_garden', { open: e.open, of: total });
  p.text(-200, 214, e.ok || m.kind === 'own' ? say(T.got, l, e.open) : e.corner ? say(T.missed, l, total - e.open) : say(T.cornerMiss, l), 32, e.ok ? C.lamp : C.coral, { font: 'title', room: 480 });
  // Every flower as a bar, eight o'clock as one line from top to bottom.
  const w = 470, x0 = -440, h = Math.min(48, 350 / total), sc = w / 130, eight = x0 + 78 * sc; p.panel(x0 + w / 2, 8, w + 14, 356, 'dark'); e.fates.map((f, i) => ({ ...f, i })).sort((a, b) => KINDS[b.k].wait - KINDS[a.k].wait).forEach((f, j) => { const k = KINDS[f.k], y = 176 - h * (j + 0.5); if (f.off === null) { p.text(eight, y, say(T.dry, l), 19, C.soft); return; } const a = Math.max(-76, k.wait - f.end), b = Math.min(50, a + k.open), ww = Math.max(6, (b - a) * sc), bar = p.keep(ctx.world.spawn({ x: eight + a * sc + ww / 2, y, shape: { kind: 'rect', width: ww, height: Math.max(8, h * 0.56), color: LOOK[f.k].c, radius: 3 }, layer: LAYER.text })); bar.alpha = f.off === 0 ? 1 : 0.45; if (f.off) p.text(f.off > 0 ? eight + 8 : eight - 8, y, f.off > 0 ? say(T.early, l, Math.ceil(f.off)) : say(T.late, l, Math.ceil(-f.off)), 19, C.coral, { align: f.off > 0 ? 'left' : 'right' }); });
  p.keep(ctx.world.spawn({ x: eight, y: 8, shape: { kind: 'rect', width: 3, height: 350, color: C.lamp }, layer: LAYER.text + 1 })); p.image(eight, 188, 'lamp', 40);
  const X = 262, guest = m.kind === 'night' ? NIGHTS[m.n].guest : garden({ spots: e.fates.map((f, i) => ({ k: f.k, c: 0, r: i })), long: 0 }).guest; p.image(X, 158, 'guest-' + guest, 128, 132); p.text(X, 74, say(GUEST[guest], l), 20, C.soft, { room: 300 }); if (m.kind === 'night') p.text(X, 22, `“${say(TALK[guest][e.all ? 2 : m.n % 2], l)}”`, 22, C.pale, { width: 336 }); else p.text(X, 22, say(T.best, l, e.open, total), 23, C.pale);
  let y = -34; if (coins) { p.image(X - 34, y, 'coin', 36); p.text(X - 8, y, '+' + coins + (e.ok ? '' : `  (${say(T.half, l)})`), 25, C.lamp, { align: 'left' }); y -= 38; } if (page >= 0) { p.image(X - 120, y, 'page', 36); p.text(X - 94, y, say(T.page, l), 21, C.lamp, { align: 'left', room: 230 }); }
  const list = (): void => { void ctx.platform.ads.break().then(() => ctx.goto(m.kind === 'own' ? 'own' : 'map')); }, again = (): void => ctx.goto('play', m.kind === 'own' ? { kind: 'own', garden: m.garden } : m);
  if (m.kind === 'night' && e.ok) { const next = m.n + 1 < 20 && m.n + 1 <= s.at; p.button(X, -124, 310, 62, say(next ? T.next : T.list, l), next ? (): void => { void ctx.platform.ads.break().then(() => ctx.goto('play', { kind: 'night', n: m.n + 1 })); } : list, 'main', 26); p.first(); } else { p.button(X, -124, 310, 62, say(T.again, l), again, 'main', 24); p.first(); } if (fresh && s.at === 20) ctx.audio.play('won', { volume: 0.6 });
  p.button(X - 80, -194, 150, 52, e.ok && m.kind === 'night' ? say(T.redo, l) : say(m.kind === 'own' ? T.own : T.list, l), e.ok && m.kind === 'night' ? again : list, 'side', 20); p.button(X + 80, -194, 150, 52, say(m.kind === 'own' ? T.title : T.shed, l), m.kind === 'own' ? (): void => ctx.goto('title') : (): void => shed(ctx, () => ctx.goto('map')), 'side', 20);
  if (page >= 0) { const q = p.text(-200, -206, `“${say(PAGES[page], l)}”`, 20, C.pale, { width: 460 }); void q; } p.back = list; ctx.audio.play(e.ok ? 'won' : 'lost', { volume: 0.5 }); ctx.audio.music('dusk', { volume: 0.3 });
}

const SFX = ['tap', 'step', 'pour', 'fill', 'yes', 'no', 'bloom', 'shut', 'tick', 'gate', 'start', 'won', 'lost'];
export default defineGame({
  screen: { width: 960, height: 540, orientation: 'landscape', fill: true },
  assets: {
    images: PICTURES, sounds: Object.fromEntries(SFX.map((n) => [n, `sfx/${n}.wav`])), music: { dusk: 'sfx/dusk.wav' },
    fonts: { num: 'fonts/num.ttf', title: { ja: 'fonts/title.ttf', en: 'fonts/title.ttf', zh: 'fonts/title-zh.ttf' }, text: { ja: 'fonts/text.ttf', en: 'fonts/text.ttf', zh: 'fonts/text-zh.ttf' } },
  },
  // In this order a gamepad has them on A, X, B.
  actions: {
    move: { kind: 'stick', label: 'Move', keys: 'both' },
    ok: { kind: 'button', label: 'Water', keys: ['Space', 'Enter', 'NumpadEnter'] },
    eye: { kind: 'button', label: 'Bands', keys: ['Tab', 'KeyX', 'KeyE'] },
    undo: { kind: 'button', label: 'Back', keys: ['Backspace', 'KeyZ'] },
    pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
  },
  start: 'title',
  scenes: {
    title: { controls: 'none', enter(ctx) { title(ctx); }, update(_ctx, dt) { sheet?.update(dt); } },
    map: { controls: 'none', enter(ctx) { map(ctx); }, update(_ctx, dt) { sheet?.update(dt); } },
    own: { controls: 'none', enter(ctx) { own(ctx); }, update(_ctx, dt) { sheet?.update(dt); } },
    play: {
      controls: 'none',
      enter(ctx, data) { enter(ctx); const m = (data ?? { kind: 'night', n: Math.min(s.at, 19) }) as Mode; ctx.platform.event('level_start', { kind: m.kind, night: m.kind === 'night' ? m.n + 1 : 0 }); play = new Play(ctx, s, m, { pause: () => pause(ctx), end: (e) => result(ctx, e) }); ctx.audio.music('dusk', { volume: 0.4 }); },
      update(_ctx, dt) { dt = Math.min(dt, 0.1); const was = !sheet; if (sheet) sheet.update(dt); play?.update(dt, was); },
    },
  },
});
