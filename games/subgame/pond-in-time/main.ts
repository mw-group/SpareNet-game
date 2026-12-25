// Pond in Time: neighbours take turns, frogs one leaf apart call together. You only choose who sits where.
import { defineGame, type Actor, type Ctx } from '../../../engine/api/core';
import { PICTURES, bath, pic } from './art';
import { INK } from './look';
import { Pool, type Mode } from './pond';
import { awayPay } from './rules';
import { open, store_, type Save } from './save';
import { Basket, Sheets, Songs, Tub, after, hello } from './sheets';
import { SOUNDS } from './sounds';
import { Page, dress, langOf, say, type Line } from './ui';
import { T } from './words';

interface Sheet { update(dt: number): void; kill(): void }
let page: Page | null = null, sheet: Sheet | null = null, pool: Pool | null = null, k: Save, age = 0, shown: { a: Actor; at: number; beat: number }[] = [], stamp = 0;

function how(ctx: Ctx, back: () => void): Page {
  const p = new Page(ctx, 220), lang = langOf(ctx), d = ctx.input.device; p.shade(0.55); p.panel(0, 6, 1140, 690); p.text(0, 304, say(T.how, lang), 42, INK, { font: 'title' }); let y = 260;
  ([[T.r1, 'near', 0.6], [T.r2, 'frog.0.0', 0.75], [T.r3, 'frog.1.1', 0.7], [T.r4, 'lamp', 0.72], [T.r5, 'tub', 0.8]] as [Line, string, number][]).forEach(([l, im, s]) => { const a = p.text(60, 0, say(l, lang), 28, INK, { align: 'left', wrap: 900 }), h = Math.max(a.height, 74); a.y = y - h / 2; p.image(-478, a.y, pic(ctx, im), s); y -= h + 8; });
  const q = p.text(0, 0, say(d === 'touch' ? T.kT : d === 'pad' ? T.kP : T.kK, lang), 25, '#5a5870', { wrap: 1040 }); q.y = y - q.height / 2 - 4; p.button(0, -286, 280, 72, say(T.back, lang), back, 'main', 30); p.back = back; return p;
}
const close = (): void => { sheet?.kill(); sheet = null; };
function pause(ctx: Ctx): void {
  const lang = langOf(ctx), p = new Page(ctx, 200), go = (): void => { close(); ctx.platform.mayLeave(false); }; sheet = p; ctx.platform.mayLeave(true); p.shade(0.45); p.panel(0, 0, 560, 440); p.text(0, 156, say(T.paused, lang), 42, INK, { font: 'title' }); p.button(0, 60, 400, 84, say(T.resume, lang), go, 'main', 34); p.button(0, -40, 400, 76, say(T.how, lang), () => { close(); sheet = how(ctx, () => { close(); pause(ctx); }); }, 'side', 29); p.button(0, -134, 400, 76, say(T.toTitle, lang), () => ctx.goto('title'), 'side', 29); p.back = go; p.point();
}
const shut = (): void => { close(); page?.kill(); page = null; pool?.kill(); pool = null; shown = []; };

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: { images: PICTURES, sounds: SOUNDS, fonts: { title: { ja: 'fonts/title-ja.ttf', en: 'fonts/title.ttf', zh: 'fonts/title-zh.ttf' }, text: { ja: 'fonts/text.ttf', zh: 'fonts/text-zh.ttf', en: 'fonts/text.ttf' } } },
  // In this order a gamepad has them on A, X, B, Y, RB, LB.
  actions: { move: { kind: 'stick', label: 'Choose', keys: 'both' }, ok: { kind: 'button', label: 'Pick up', keys: ['Space'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] }, lead: { kind: 'button', label: 'Lead', keys: ['Enter', 'NumpadEnter'] }, solo: { kind: 'button', label: 'Listen', keys: ['ShiftLeft', 'ShiftRight'] }, lamp: { kind: 'button', label: 'Lamp', keys: ['KeyT'] }, basket: { kind: 'button', label: 'Basket', keys: ['Digit1'] }, tub: { kind: 'button', label: 'Tub', keys: ['Digit2'] }, back: { kind: 'button', label: 'Back', keys: ['Backspace'] } },
  start: 'title',
  scenes: {
    title: {
      controls: 'none',
      enter(ctx) {
        dress(ctx); ctx.audio.loop('night', { volume: 0.4 }); bath(ctx, 0); age = 0; const lang = langOf(ctx), s = open(ctx); shown = [[-300, 30, 0], [-104, -26, 4], [104, 30, 7], [300, -26, 2]].map(([x, y, v], i) => { const l = ctx.world.spawn({ x, y: y - 6, image: pic(ctx, 'leaf.' + (i % 3)), layer: 1 }); l.scaleX = l.scaleY = 1.7; const a = ctx.world.spawn({ x, y: y + 6, image: pic(ctx, `frog.${v}.0`), layer: 4 }); a.scaleX = a.scaleY = 1.6; a.state.v = v; return { a, at: i % 2 ? 0.5 : 0, beat: 0 }; }); for (let i = 0; i < 8; i++) { const a = ctx.world.spawn({ x: Math.sin(i * 3) * 560, y: Math.cos(i * 5) * 290, image: pic(ctx, 'fly'), layer: 30, update: (q, dt) => { const t = (q.state.t = ((q.state.t as number) ?? i * 2) + dt); q.x += Math.sin(t * 0.7 + i) * 22 * dt; q.y += Math.cos(t * 0.5 + i * 2) * 16 * dt; q.alpha = 0.35 + 0.35 * Math.sin(t * 1.6 + i); } }); a.scaleX = a.scaleY = 1.1; }
        const p = (page = new Page(ctx, 60).awake()); p.text(0, 262, say(T.title, lang), lang === 1 ? 92 : 106, '#fff8e4', { font: 'title', room: 1160, outline: { color: '#12304f', width: 14 } }); p.panel(0, 170, 880, 56, 'note', 1); p.text(0, 170, say(T.under, lang), 27, INK, { room: 840 }); p.button(0, -186, 460, 104, say(T.start, lang), () => { s.begun = true; store_(ctx, s); ctx.goto(s.ended ? 'free' : 'pond'); }, 'main', 40); p.button(0, -296, 340, 76, say(T.how, lang), () => { sheet = how(ctx, close); }, 'side', 29); p.point();
      },
      update(ctx, dt) { age += dt; for (const s of shown) { const u = (age / 1.2 + s.at) % 1, on = u < 0.3; if (on !== !!s.beat) { s.beat = on ? 1 : 0; s.a.setImage(pic(ctx, `frog.${s.a.state.v as number}.${on ? 1 : 0}`)); if (on) { const r = ctx.world.spawn({ x: s.a.x, y: s.a.y - 14, image: pic(ctx, 'ripple'), layer: 0 }); r.scaleX = r.scaleY = 0.5; void r.tween({ scaleX: 2.6, scaleY: 2.6, alpha: 0 }, 1.8).then(() => { if (r.alive) r.kill(); }); } } } if (sheet) sheet.update(dt); else page?.update(dt); }, leave: shut,
    },
    pond: { controls: 'none', enter(ctx) { stay(ctx, { kind: 'night' }); }, update: tick, leave: shut },
    free: { controls: 'none', enter(ctx) { stay(ctx, { kind: 'free' }); }, update: tick, leave: shut },
    sheet: { controls: 'none', enter(ctx, data) { stay(ctx, { kind: 'sheet', n: ((data ?? { n: 0 }) as { n: number }).n }); }, update: tick, leave: shut },
    end: {
      controls: 'none',
      enter(ctx) { dress(ctx); bath(ctx, 2); ctx.audio.loop('rain', { volume: 0.4 }); ctx.audio.play('end', { volume: 0.6 }); ctx.platform.event('game_over', { ended: 1 }); const lang = langOf(ctx); age = 0; shown = [[0, 150], [-86, 40], [86, 40], [-172, -70], [0, -70], [172, -70], [-258, -180], [-86, -180], [86, -180], [258, -180]].map(([x, y], i) => { const l = ctx.world.spawn({ x, y: y - 6, image: pic(ctx, 'leaf.' + (i % 3)), layer: 1 }); l.scaleX = l.scaleY = 1.2; const a = ctx.world.spawn({ x, y: y + 6, image: pic(ctx, `frog.${i}.0`), layer: 4 }); a.scaleX = a.scaleY = 1.12; a.state.v = i; const row = [0, 1, 1, 2, 2, 2, 3, 3, 3, 3][i], col = i - [0, 1, 3, 6][row]; return { a, at: (((col * 2 + row * 2) % 3) + 0) / 3, beat: 0 }; }); for (let i = 0; i < 40; i++) { const a = ctx.world.spawn({ x: ((i * 211) % 1700) - 850, y: ((i * 137) % 800) - 400, image: pic(ctx, 'drop'), layer: 26, update: (q, dt) => { q.y -= dt * 560; q.x -= dt * 60; if (q.y < -410) { q.y = 410; q.x = ((q.x + 1737) % 1700) - 800; } } }); a.alpha = 0.6; } const p = (page = new Page(ctx, 60)); p.panel(0, 286, 1000, 96, 'card'); p.text(0, 287, say(T.end, lang), 44, INK, { font: 'title', room: 940 }); p.button(0, -306, 380, 76, say(T.free, lang), () => ctx.goto('free'), 'main', 32); if (ctx.input.device !== 'touch') p.point(); },
      update(ctx, dt) { age += dt; for (const s of shown) { const u = (age / 1.2 + s.at) % 1, on = u < 0.28; if (on !== !!s.beat) { s.beat = on ? 1 : 0; const v = s.a.state.v as number; s.a.setImage(pic(ctx, `frog.${v}.${on ? 1 : 0}`)); if (on) { ctx.audio.play('v' + v, { volume: 0.25 }); const r = ctx.world.spawn({ x: s.a.x, y: s.a.y - 12, image: pic(ctx, 'ripple'), layer: 0 }); r.scaleX = r.scaleY = 0.4; void r.tween({ scaleX: 2.4, scaleY: 2.4, alpha: 0 }, 1.8).then(() => { if (r.alive) r.kill(); }); } } } page?.update(dt); }, leave: shut,
    },
  },
});

function stay(ctx: Ctx, mode: Mode): void {
  dress(ctx); k = open(ctx); stamp = 0; const hours = k.last ? (Date.now() - k.last) / 3600000 : 0, pay = hours > 0.15 ? awayPay(hours, k.volume) : 0; k.flies += pay; k.last = Date.now(); store_(ctx, k); const on = mode.kind === 'night' ? 'pond' : 'free';
  pool = new Pool(ctx, k, mode, { open: (what) => { if (what === 'pause') { if (mode.kind === 'sheet') { ctx.goto('free'); return; } pause(ctx); } else if (what === 'basket') sheet = new Basket(ctx, k, pool!, close); else if (what === 'tub') sheet = new Tub(ctx, k, pool!, close); else if (what === 'songs') sheet = new Songs(ctx, k, pool!, close); else sheet = new Sheets(ctx, k, mode.kind === 'sheet' ? mode.n : -1, (n) => { if (mode.kind === 'sheet' && mode.n === n) close(); else ctx.goto('sheet', { n }); }, close); },
    over: (done, volume) => { if (mode.kind === 'sheet') { if (done) { k.solved[mode.n] = true; store_(ctx, k); ctx.audio.play('good', { volume: 0.5 }); pool!.say(T.right, 3); ctx.time.after(2.6, () => ctx.goto('free')); } else { ctx.audio.play('nearly', { volume: 0.5 }); pool!.say(T.wrong, 6, pool!.heardNow()); pool!.refresh(); } return; } page = after(ctx, k, done, volume, (ended) => { if (ended) ctx.goto('end'); else if (k.nights % 3 === 0) void ctx.platform.ads.break().then(() => ctx.goto('pond')); else ctx.goto('pond'); }); } });
  if (mode.kind === 'night') sheet = hello(ctx, k, pay, close); else if (pay > 0) pool.say(T.away, 5); void on;
}
function tick(ctx: Ctx, dt: number): void { stamp += dt; if (stamp > 20) { stamp = 0; k.last = Date.now(); store_(ctx, k); } if (page) { page.update(dt); return; } if (sheet) { sheet.update(dt); return; } if (ctx.input.pressed('pause')) { pause(ctx); return; } pool?.update(dt); }
