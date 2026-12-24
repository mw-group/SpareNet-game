// Last One Dry: the river in the morning, the hut with sixteen pegs, the girl with the gear, a rival of one's own.
import { defineGame, type Actor, type Ctx } from '../../../engine/api/core';
import { C, GIRL as GIRLN, HAMMER as OLD, PICTURES, TWO, YOU, need } from './art';
import { GEAR, HABITS, PEOPLE, PRICE, RIVALS, dice, match, type Gear, type Habit, type Move, type Rival } from './log';
import { Play, River, type End, type Mode } from './play';
import { LAYER, Sheet, dress, load, store, write, type Store } from './ui';
import { GIRL, HABITN, HAMMER, HELLO, HER, HINT, MOVES, NAMES, T, TITLE, WET, langOf, say } from './words';

let sheet: Sheet | null = null, play: Play | null = null, river: River | null = null, s: Store;
const open = (ctx: Ctx): Sheet => { sheet?.kill(); return (sheet = new Sheet(ctx)); };
const enter = (ctx: Ctx): void => { s = load(ctx); dress(ctx); play = null; river = null; sheet?.kill(); sheet = null; };
const hatsOn = (): number => s.hats.filter(Boolean).length, bands = (): number => s.bands.length;
const G = { sandals: [T.gSandals, T.dSandals], spikes: [T.gSpikes, T.dSpikes], pole: [T.gPole, T.dPole] } as const;

// ───────── Title ─────────
function title(ctx: Ctx): void {
  enter(ctx); const l = langOf(ctx); river = new River(ctx, 0, -40); river.speed = 1.4; const foe = s.at < 16 ? s.at : 15; need(ctx, [`p${YOU}-dig`, `p${foe}-mill-0`]); ctx.world.spawn({ x: -190, y: 24, image: `p${YOU}-dig`, size: { width: 288, height: 256 }, layer: LAYER.man }); const b = ctx.world.spawn({ x: 190, y: 24, image: `p${foe}-mill-0`, size: { width: 288, height: 256 }, layer: LAYER.man }); b.scaleX = -1;
  const t = write(ctx, 0, l === 'zh' ? 198 : 204, say(TITLE, l), l === 'en' ? 62 : l === 'ja' ? 100 : 92, C.white, LAYER.hud, { font: 'title', outline: { color: C.ink, width: 18 } }); if (t.width > 900) t.scaleX = t.scaleY = 900 / t.width; menu(ctx); ctx.audio.music('mouth', { volume: 0.4 });
}
function menu(ctx: Ctx): void {
  const p = open(ctx), l = langOf(ctx); p.panel(0, 126, 620, 40, 'strip', -40); p.text(0, 126, say(T.under, l), 22, C.white, { room: 590 }); p.button(0, 10, 220, 92, say(T.go, l), () => (s.taught ? ctx.goto('hut') : ctx.goto('play', { kind: 'lesson' })), 'red', 34);
  p.button(-315, -226, 270, 62, say(T.two, l), () => two(ctx), 'side', 23); p.button(0, -226, 270, 62, say(T.make, l), () => workshop(ctx), 'side', 23); p.button(315, -226, 270, 62, say(T.help, l), () => help(ctx, () => menu(ctx)), 'side', 23);
}
function help(ctx: Ctx, close: () => void): void {
  const p = open(ctx), l = langOf(ctx), d = ctx.input.device; p.shade(); p.panel(0, 6, 880, 500, 'page'); p.text(0, 218, say(T.help, l), 32, C.wine, { font: 'title', room: 700 }); [0, 1, 2].forEach((m) => { const x = -290 + m * 250; p.image(x, 136, 'tile-' + m, 84); p.image(x + 62, 136, 'beats', 30, 36); p.image(x + 108, 136, 'tile-' + ((m + 1) % 3), 52); });
  p.text(0, 62, say(T.who, l), 24, C.ink, { width: 820 }); p.text(0, 2, say(T.speed, l) + ' ' + say(T.lamps, l), 21, C.ink, { width: 820 }); p.text(0, -66, say(T.nothing, l), 21, C.ink, { width: 820 }); p.text(0, -122, say(d === 'touch' ? T.touch : d === 'pad' ? T.pad : T.keys, l), 21, C.wine, { width: 820 }); p.button(-150, -198, 260, 66, `${say(T.slow, l)}: ${say(s.slow ? T.on : T.off, l)}`, () => { s.slow = !s.slow; store(ctx, s); help(ctx, close); }, 'side', 23); p.button(150, -198, 260, 66, say(T.yes, l), close, 'red', 26); p.first(1); p.back = close;
}
function two(ctx: Ctx): void {
  const p = open(ctx), l = langOf(ctx); p.shade(); p.panel(0, 0, 680, 420, 'page'); p.image(-230, 40, `p${YOU}-ride`, 252, 224); p.image(230, 40, `p${TWO}-ride`, 252, 224).scaleX *= -1; p.text(0, 160, say(T.two, l), 32, C.wine, { font: 'title', room: 620 }); p.text(0, 50, say(T.twoHow, l), 24, C.ink, { width: 280 }); if (s.row) p.text(0, -40, say(T.bestRow, l, s.row), 22, C.wine); p.button(0, -128, 280, 76, say(T.go, l), () => ctx.goto('play', { kind: 'two', streak: 0, side: 0 }), 'red', 30); p.button(0, -240, 220, 54, say(T.back, l), () => menu(ctx), 'side', 22); p.back = () => menu(ctx);
}
/** A rival made by hand: how often what, and one habit. */
function workshop(ctx: Ctx, tested = -1): void {
  const p = open(ctx), l = langOf(ctx), can = hatsOn() + s.gave >= 4 || s.at >= 4; p.shade(); p.panel(0, 0, 860, 490, 'page'); p.text(0, 208, say(T.make, l), 32, C.wine, { font: 'title', room: 700 }); p.back = () => menu(ctx); if (!can) { p.image(0, 60, 'hidden', 120); p.text(0, -50, say(T.makeLock, l), 26); p.button(0, -170, 240, 66, say(T.back, l), () => menu(ctx), 'red', 26); return; }
  const o = s.own, all = Object.keys(HABITS) as Habit[]; p.text(0, 160, say(T.makeHow, l), 23, C.ink, { room: 800 }); const save = (): void => { store(ctx, s); workshop(ctx); };
  [0, 1, 2].forEach((m) => { const y = 98 - m * 66; p.image(-370, y, 'tile-' + m, 54); p.text(-270, y, say(MOVES[m], l), 24, C.ink, { room: 130 }); p.button(-170, y, 60, 54, '-', () => { o.mix[m] = Math.max(0, o.mix[m] - 1); save(); }, 'side', 30); for (let i = 0; i < 10; i++) p.panel(-116 + i * 30, y, 24, 34, i < o.mix[m] ? ['red', 'yellow', 'blue'][m] : 'off'); p.button(208, y, 60, 54, '+', () => { o.mix[m] = Math.min(10, o.mix[m] + 1); save(); }, 'side', 30); });
  p.text(-300, -108, say(T.habit, l), 24, C.ink, { room: 150 }); const k = o.habit < 0 ? -1 : o.habit, turn = (d: number): void => { o.habit = ((k + 1 + d + all.length + 1) % (all.length + 1)) - 1; save(); }; p.button(-170, -108, 60, 54, '<', () => turn(-1), 'side', 30); p.text(20, -108, k < 0 ? say(T.none, l) : say(HABITN[all[k]], l), 24, C.wine, { room: 290 }); p.button(208, -108, 60, 54, '>', () => turn(1), 'side', 30);
  need(ctx, [`p${TWO}-full`]); p.image(330, 20, `p${TWO}-full`, 216, 192).scaleX *= -1; const sum = o.mix[0] + o.mix[1] + o.mix[2]; const r: Rival = { habit: k < 0 ? 'stomp' : all[k], often: k < 0 ? 0 : 0.5, grab: 0, mix: sum ? [o.mix[0], o.mix[1], o.mix[2]] : [1, 1, 1] }; if (tested < 0) { const d = dice(7); let n = 0; for (let i = 0; i < 100; i++) if (match(r, PEOPLE.usual, [], d)[0] === 2) n++; tested = n; } const top = Math.max(...o.mix) / (sum || 1); p.text(0, -160, top > 0.85 ? say(T.naked, l) : say(T.test, l, tested), 22, C.wine, { room: 800 });
  p.button(130, -208, 260, 60, say(T.fight, l), () => ctx.goto('play', { kind: 'own', r }), 'red', 26); p.button(-130, -208, 220, 56, say(T.back, l), () => menu(ctx), 'side', 22); p.first(p.count - 2);
}

// ───────── The hut ─────────
function hut(ctx: Ctx, data?: unknown): void { enter(ctx); ctx.platform.mayLeave(true); need(ctx, ['hut']); ctx.world.spawn({ x: 0, y: 0, image: 'hut', size: { width: 1008, height: 560 }, layer: LAYER.sky }); ctx.audio.music('mouth', { volume: 0.32 }); wall(ctx, (data as { n?: number } | undefined)?.n ?? Math.min(s.at, 15)); }
const PEG = (n: number): [number, number] => [-330 + (n % 8) * 104, 186 - Math.floor(n / 8) * 112];
function wall(ctx: Ctx, at: number, bare = false): void {
  const p = open(ctx), l = langOf(ctx); p.key(-440, 232, 64, 64, () => ctx.goto('title'), p.image(-440, 232, 'b-back', 62)); p.back = () => ctx.goto('title');
  for (let n = 0; n < 16; n++) { const [x, y] = PEG(n), shut = n > s.at; if (n === at) p.panel(x, y, 100, 106, 'pin'); p.image(x, y + 32, 'peg', 40); if (s.bands.includes(n)) p.image(x, y - 38, 'band', 88, 30); if (s.hats[n]) p.image(x, y + 2, 'hat-' + n, 96, 70); else if (!shut) p.text(x, y - 4, String(n + 1), 26, n === s.at ? C.yellow : C.sand, { font: 'num', outline: { color: C.ink, width: 6 } }); if (shut) continue; p.key(x, y, 100, 106, () => wall(ctx, n, bare), p.panel(x, y, 100, 106, 'clear', 5)); }
  p.panel(80, -134, 760, 246, 'page'); need(ctx, [`p${at}-full`]); p.image(352, -112, `p${at}-full`, 270, 240).scaleX *= -1; p.text(-20, -44, say(NAMES[at], l), 32, C.wine, { font: 'title', room: 520 }); p.text(-20, -98, `“${say(HELLO[at], l)}”`, 23, C.ink, { width: 500 }); if (s.hats[at] || s.known.includes(at)) p.text(-20, -152, say(HINT[at], l), 20, C.blue, { room: 520 });
  p.button(s.gear.length ? -120 : -20, -214, 300, 74, say(T.go, l), () => ctx.goto('play', { kind: 'rival', n: at, bare: bare || !s.gear.length }), 'red', 30); p.first(p.count - 1); if (s.gear.length) p.button(150, -214, 210, 62, (bare ? '✓ ' : '') + say(T.bare, l), () => wall(ctx, at, !bare), bare ? 'yellow' : 'side', 21);
  // The girl and what she would swap.
  need(ctx, [`p${GIRLN}-full`]); p.image(-398, -146, `p${GIRLN}-full`, 270, 240); s.gear.forEach((g, i) => p.image(-440 + i * 58, -246, 'g-' + g, 52, 42, 1)); const next = GEAR.filter((g) => !s.gear.includes(g) && hatsOn() >= PRICE[g]); if (next.length) { p.button(-398, 8, 160, 66, say(T.swap, l), () => shop(ctx, at), 'yellow', 24); }
}
/** Hats for gear: first what, then which hats go back. */
function shop(ctx: Ctx, at: number): void {
  const p = open(ctx), l = langOf(ctx), ok = GEAR.filter((g) => !s.gear.includes(g) && hatsOn() >= PRICE[g]); p.shade(); p.panel(0, 0, 820, 440, 'page'); p.back = () => wall(ctx, at); p.image(-330, 118, `p${GIRLN}-cheer`, 216, 192); ok.forEach((g, i) => { const y = 130 - i * 96; p.image(-190, y, 'g-' + g, 92, 74); p.text(20, y + 22, say(G[g][0], l), 25, C.wine, { room: 260 }); p.text(20, y - 16, say(G[g][1], l), 18, C.ink, { width: 300 }); p.button(300, y, 190, 72, say(T.offer, l, PRICE[g]), () => give(ctx, at, g, []), 'yellow', 21); if (!i) p.first(p.count - 1); }); p.button(0, -172, 220, 58, say(T.back, l), () => wall(ctx, at), 'side', 22);
}
function give(ctx: Ctx, at: number, g: Gear, chosen: number[]): void {
  const p = open(ctx), l = langOf(ctx), full = chosen.length === PRICE[g]; p.back = () => shop(ctx, at); for (let n = 0; n < 16; n++) if (s.hats[n]) { const [x, y] = PEG(n), on = chosen.includes(n); if (on) p.panel(x, y, 100, 106, 'pin'); const a = p.image(x, y + (on ? -8 : 2), 'hat-' + n, 96, 70); p.key(x, y, 100, 106, () => give(ctx, at, g, on ? chosen.filter((c) => c !== n) : full ? chosen : [...chosen, n]), a); }
  p.panel(0, -134, 820, 230, 'page'); p.image(-320, -120, 'g-' + g, 150, 120); p.text(60, -76, say(T.pick, l, PRICE[g]), 25, C.ink, { width: 520 }); p.text(60, -132, `${chosen.length}/${PRICE[g]}`, 26, C.wine, { font: 'num' }); if (full) p.button(170, -202, 260, 66, say(T.swap, l), () => { for (const c of chosen) s.hats[c] = false; s.gave += chosen.length; s.gear.push(g); store(ctx, s); ctx.platform.event('swap', { what: g }); got(ctx, at, g); }, 'red', 27); p.button(-60, -202, 180, 58, say(T.back, l), () => shop(ctx, at), 'side', 22); if (full) p.first(p.count - 2);
}
function got(ctx: Ctx, at: number, g: Gear): void { const p = open(ctx), l = langOf(ctx); p.shade(); p.panel(0, 0, 620, 420, 'page'); p.image(-190, 40, `p${GIRLN}-cheer`, 270, 240); p.image(90, 110, 'g-' + g, 180, 144); p.text(90, 14, say(G[g][0], l), 30, C.wine, { font: 'title', room: 340 }); p.text(90, -56, say(G[g][1], l), 22, C.ink, { width: 340 }); p.button(0, -150, 260, 68, say(T.yes, l), () => wall(ctx, at), 'red', 26); p.back = () => wall(ctx, at); ctx.audio.play('won', { volume: 0.5 }); }

// ───────── On the log ─────────
function shut(ctx: Ctx): void { sheet?.kill(); sheet = null; ctx.platform.mayLeave(false); }
function pause(ctx: Ctx): void {
  const p = open(ctx), l = langOf(ctx), m = play!.mode; ctx.platform.mayLeave(true); p.shade(); p.panel(0, 0, 540, 490, 'page'); p.text(0, 184, say(T.paused, l), 28, C.wine, { font: 'title', room: 490 }); p.button(0, 96, 380, 76, say(T.resume, l), () => shut(ctx), 'red', 28); p.button(0, 16, 380, 58, `${say(T.slow, l)}: ${say(s.slow ? T.on : T.off, l)}`, () => { s.slow = !s.slow; store(ctx, s); pause(ctx); }, 'side', 23); p.button(0, -54, 380, 58, say(T.help, l), () => help(ctx, () => pause(ctx)), 'side', 23); if (m.kind === 'rival') p.button(0, -124, 380, 58, say(T.hut, l), () => ctx.goto('hut', { n: m.n }), 'side', 23); p.button(0, m.kind === 'rival' ? -194 : -124, 380, 58, say(T.title, l), () => ctx.goto('title'), 'side', 23); p.back = () => shut(ctx);
}
function result(ctx: Ctx, e: End): void {
  const m = play!.mode, l = langOf(ctx), win = e.won > e.lost; ctx.platform.mayLeave(true); if (m.kind === 'lesson') { s.taught = true; store(ctx, s); ctx.platform.event('level_pass', { kind: 'lesson' }); ctx.goto('play', { kind: 'rival', n: 0, bare: true }); return; } const p = open(ctx); p.shade(); p.panel(0, 0, 900, 500, 'page');
  if (m.kind === 'two') { const side = win ? 0 : 1, row = side === m.side && m.streak ? m.streak + 1 : 1; if (row > s.row) s.row = row; store(ctx, s); ctx.platform.event('level_pass', { kind: 'two', row }); need(ctx, [`p${side ? TWO : YOU}-cheer`]); const a = p.image(-280, 20, `p${side ? TWO : YOU}-cheer`, 360, 320); if (side) a.scaleX *= -1; p.text(120, 150, say(T.stays, l, say(side ? T.right : T.left, l)), 34, C.wine, { font: 'title', room: 520 }); p.text(120, 60, say(T.streak, l, row), 44, C.ink, { font: 'title', room: 520 }); p.text(120, -6, say(T.bestRow, l, s.row), 22, C.blue); p.button(120, -100, 380, 88, say(T.nextUp, l), () => ctx.goto('play', { kind: 'two', streak: row, side }), 'red', 30); p.button(120, -194, 260, 60, say(T.title, l), () => ctx.goto('title'), 'side', 22); p.back = () => ctx.goto('title'); ctx.audio.play('won', { volume: 0.5 }); return; }
  const n = m.kind === 'rival' ? m.n : -1, fresh = win && n === s.at; let hint = false; if (n >= 0) { if (win) { if (fresh) s.at++; s.hats[n] = true; if (!s.known.includes(n)) s.known.push(n); if (!e.lost && !s.bands.includes(n)) s.bands.push(n); s.fails = 0; void ctx.platform.rank.submit(bands(), 'dry'); } else { s.fails++; if (s.fails >= 3 && !s.known.includes(n)) { s.known.push(n); hint = true; } } store(ctx, s); } ctx.platform.event(win ? 'level_pass' : 'level_fail', { rival: n + 1, won: e.won, lost: e.lost });
  need(ctx, [`p${YOU}-cheer`, 'wet-' + YOU, `p${OLD}-full`, `p${GIRLN}-cheer`, 'tick']); if (win) p.image(-330, 122, `p${YOU}-cheer`, 234, 208); else { p.image(-330, 90, 'wet-' + YOU, 240, 180); } p.text(90, 206, say(win ? T.dry : T.splash, l), 44, win ? C.wine : C.blue, { font: 'title', room: 580 }); p.text(90, 152, `${e.won} : ${e.lost}`, 30, C.ink, { font: 'num' });
  if (n >= 0 && win) { p.image(-90, 98, 'hat-' + n, 120, 88); p.text(170, 100, say(HER.includes(n) ? T.hatWonF : T.hatWon, l), 25, C.ink, { room: 400 }); if (!e.lost) { p.image(-90, 40, 'band', 96, 33); p.text(170, 62, say(T.bandWon, l), 21, C.ochre, { room: 340 }); } else p.text(170, 62, `“${say(WET[n], l)}”`, 21, C.blue, { room: 420 }); } else { const t = hint ? `“${say(HINT[n], l)}”` : n < 0 ? say(T.yours, l) : `“${say(HAMMER[(s.fails + n) % 3], l)}”`; if (n >= 0) p.image(-90, 82, hint ? `p${GIRLN}-cheer` : `p${OLD}-full`, 126, 112); p.text(n < 0 ? 90 : 190, 82, t, 23, hint ? C.wine : C.ink, { width: 480 }); }
  // Beat by beat: you above, the other one below; a line under what was a habit.
  p.panel(0, -55, 860, 118, 'dark'); p.text(0, -11, say(T.last, l) + (n >= 0 ? '  ' + say(T.habitLine, l) : ''), 18, C.white, { room: 830 }); const r = e.last.slice(-22); r.forEach((b, i) => { const x = -((r.length - 1) * 38) / 2 + i * 38; p.image(x, -42, 'tile-' + b.a, 32); p.image(x, -78, 'tile-' + b.b, 32); if (b.habit) p.panel(x, -101, 32, 5, 'yellow', 3); });
  const on = (): void => { void ctx.platform.ads.break().then(() => (n < 0 ? ctx.goto('play', m) : win && s.at < 16 && fresh ? ctx.goto('hut', { n: s.at }) : win ? ctx.goto('hut', { n }) : ctx.goto('play', m))); }; p.button(n < 0 ? 0 : 110, -186, 400, 82, say(win && n >= 0 ? (fresh && s.at < 16 ? T.next : T.hut) : T.again, l), on, 'red', 28); p.first(p.count - 1); if (n >= 0) p.button(-260, -186, 260, 62, say(win ? T.again : T.hut, l), () => (win ? ctx.goto('play', m) : ctx.goto('hut', { n })), 'side', 20); else p.button(-320, -186, 200, 62, say(T.title, l), () => ctx.goto('title'), 'side', 20); p.back = () => ctx.goto(n < 0 ? 'title' : 'hut', { n: Math.max(0, n) });
  if (n === 15 && fresh) p.text(170, 26, say(T.all, l), 21, C.wine, { room: 480 }); else if (win && n >= 0) p.text(170, 26, say(GIRL[hatsOn() % 4 === 3 ? 1 : 0], l, hatsOn()), 19, C.ink, { room: 420 }); ctx.audio.play(win ? 'won' : 'lost', { volume: 0.5 });
}
export type Pick3 = Move;

const SFX = ['tap', 'tick', 'hop', 'stomp', 'ride', 'dig', 'wobble', 'save', 'splash', 'plop', 'won', 'lost'];
export default defineGame({
  screen: { width: 960, height: 540, orientation: 'landscape' },
  assets: {
    images: PICTURES, sounds: Object.fromEntries(SFX.map((n) => [n, `sfx/${n}.wav`])), music: { mouth: 'sfx/mouth.wav', river: 'sfx/river.wav' },
    fonts: { num: 'fonts/num.ttf', title: { ja: 'fonts/title.ttf', en: 'fonts/title-en.ttf', zh: 'fonts/text-zh.ttf' }, text: { ja: 'fonts/text.ttf', en: 'fonts/text.ttf', zh: 'fonts/text-zh.ttf' } },
  },
  // In this order a gamepad has them on A, X, B, Y, RB, LB. The second gamepad has the same order.
  actions: {
    move: { kind: 'stick', label: 'Move', keys: 'arrows' },
    low1: { kind: 'button', label: 'Dig', keys: ['KeyX'] },
    spare1: { kind: 'button', label: '-', keys: ['KeyO'] },
    mid1: { kind: 'button', label: 'Ride', keys: ['KeyS'] },
    up1: { kind: 'button', label: 'Stomp', keys: ['KeyW'] },
    pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
    ok: { kind: 'button', label: 'OK', keys: ['Space', 'Enter', 'NumpadEnter'] },
    undo: { kind: 'button', label: 'Back', keys: ['Backspace', 'KeyZ'] },
    low2: { kind: 'button', label: 'Dig', keys: ['ArrowDown'], player: 2 },
    spare2: { kind: 'button', label: '-', keys: ['KeyU'], player: 2 },
    mid2: { kind: 'button', label: 'Ride', keys: ['ArrowRight', 'ArrowLeft'], player: 2 },
    up2: { kind: 'button', label: 'Stomp', keys: ['ArrowUp'], player: 2 },
  },
  start: 'title',
  scenes: {
    title: { controls: 'none', enter(ctx) { title(ctx); }, update(_ctx, dt) { river?.update(dt); sheet?.update(dt); } },
    hut: { controls: 'none', enter(ctx, data) { hut(ctx, data); }, update(_ctx, dt) { sheet?.update(dt); } },
    play: {
      controls: 'none',
      enter(ctx, data) { enter(ctx); ctx.platform.mayLeave(false); const m = (data ?? { kind: 'rival', n: Math.min(s.at, 15), bare: false }) as Mode; ctx.platform.event('start', { kind: m.kind, rival: m.kind === 'rival' ? m.n + 1 : 0 }); play = new Play(ctx, s, m, { pause: () => pause(ctx), end: (e) => result(ctx, e) }); ctx.audio.music('river', { volume: 0.5 }); },
      update(_ctx, dt) { dt = Math.min(dt, 0.1); const was = !sheet; if (sheet) sheet.update(dt); play?.update(dt, was); },
    },
  },
});
export type { Actor };
void RIVALS;
