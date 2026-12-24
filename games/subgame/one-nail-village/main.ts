// The Village on One Nail: a mobile of houses under a bridge, and people who walk about in it.
//
// village.ts the rules without a picture (check.mjs walks through all fourteen steps); play.ts hangs it up and takes the hands;
// main.ts title, other people's villages, the end; art.ts all pictures (drawn by brush.ts, or files); desk.ts sheets and buttons;
// words.ts all texts; store.ts what is remembered; others.ts twelve villages (found by solve.mjs); sound/make.py makes the sounds.
import { defineGame, type Actor, type Ctx } from '../../../engine/api/core';
import { ALL, IMAGES, PAL, TITLE, prepare } from './art';
import { Desk } from './desk';
import { OTHERS } from './others';
import { Play, helpSheet, theme, type How } from './play';
import { MUSIC, SOUNDS, hear, tune } from './sounds';
import { fresh2, lit, load, newSecond, store } from './store';
import { kindOf, hung, unpack } from './village';
import { W, say } from './words';

let desk: Desk | null = null, play: Play | null = null, tick: ((dt: number) => void) | null = null, visit = 0;
const pic = (ctx: Ctx, image: string, x: number, y: number, w: number, h: number, layer: number): Actor => ctx.world.spawn({ x, y, image, size: { width: w, height: h }, layer });
const back = (ctx: Ctx, color: string): void => { ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 4000, height: 2400, color }, layer: -40 }); };
const page = (enter: (ctx: Ctx, live: () => boolean) => Promise<void>) => ({ controls: 'none' as const, enter(ctx: Ctx) { desk = null; play = null; tick = null; const me = ++visit; void enter(ctx, () => me === visit); }, update(_: Ctx, dt: number) { tick?.(dt); desk?.update(dt); } });
const cream = '#fff4e0';

async function title(ctx: Ctx, live: () => boolean): Promise<void> {
  const keep = load(ctx), known = keep.tips.length > 0 || keep.story.step > 0, open = lit(keep); back(ctx, PAL.sky); await prepare(ctx, [...TITLE, 'lens', 'heart', 'hand']); if (!live()) return;
  pic(ctx, 'title', 0, 0, 760, 1350, -20); pic(ctx, 'bridge', 0, 520, 1500, 412, -5); pic(ctx, 'nail', 0, 266, 90, 150, 6);
  const name = ctx.world.spawn({ x: 0, y: 500, text: { text: say(ctx, W.title), size: 84, font: 'title', color: cream, outline: { color: PAL.ink, width: 14 }, shadow: { color: PAL.ink, dy: -7 } }, layer: 9 }); if (name.width > 660) name.scaleX = name.scaleY = 660 / name.width;
  // A small mobile: whoever is tapped jumps, and the beam answers.
  const beam = pic(ctx, 'beam0', 0, 172, 490, 46, 4), rope = pic(ctx, 'rope', 0, 200, 10, 50, 3), hang: [string, number, number][] = [['hut1', -2, 0], ['garden', -1, 0], ['tea', 0, 0], ['hut2', 0, 1], ['bread', 1, 0], ['light', 2, 0], ['hut4', -2, 1]], jump = hang.map(() => 0), parts = hang.map(([n]) => pic(ctx, n, 0, 0, 124, 120, 5)), men = [pic(ctx, 'p-bun', 0, 0, 52, 59, 7), pic(ctx, 'p-bean', 0, 0, 52, 59, 7)]; void rope; let tilt = 0, v = 0.6, time = 0;
  desk = new Desk(ctx, theme()); const s = desk.sheet(40), hots = parts.map((_, i) => s.hot(0, 0, 118, 112, [], () => { v += hang[i][1] * 14 + (hang[i][1] ? 0 : 8); jump[i] = 1; hear(ctx, ['hang2', 'hang1', 'hang3', 'hang2', 'hang2', 'hang3', 'hang1'][i]); }, true));
  // The rest is painted behind the title, so that nothing empty comes after the button.
  let gone = false; const rest = prepare(ctx, ALL), leave = (f: () => void): void => { if (gone) return; gone = true; void rest.then(() => { if (live()) f(); }); };
  s.first = hots.length; s.eager = true; s.button(0, -330, 420, 110, 'main', say(ctx, known ? W.go : W.start), () => leave(() => ctx.goto('play', { mode: 'story' })), { size: 38, font: 'title', color: cream });
  if (open) { s.button(-166, -446, 316, 86, 'side', say(ctx, W.second), () => leave(() => ctx.goto('play', { mode: 'second' })), { size: 28 }); s.button(166, -446, 316, 86, 'side', say(ctx, W.others), () => leave(() => ctx.goto('others')), { size: 28 }); }
  const low = open ? -550 : -456; s.button(-166, low, 316, 86, 'side', say(ctx, W.help), () => helpSheet(desk!, ctx), { size: 28 }); s.button(166, low, 316, 86, 'side', say(ctx, W.sets), () => settings(ctx), { size: 28 });
  if (!open) { s.plate('dusk', 0, -562, 664, 92, 0); s.text(0, -562, say(ctx, W.blurb), 24, { color: cream, width: 640 }); } if (Desk.keyed) desk.stand(s.hots[s.first]); tune(ctx, keep.sound);
  tick = (dt) => { time += dt; v += (-tilt * 6 - v * 0.9 + Math.sin(time * 0.7) * 3) * dt; tilt += v * dt; const a = (tilt * Math.PI) / 180; beam.angle = -tilt; hang.forEach(([, h, k], i) => { jump[i] = Math.max(0, jump[i] - dt * 2); const x = h * 112 * Math.cos(a), y = 172 - h * 112 * Math.sin(a) - 66 - k * 106 + Math.sin(jump[i] * Math.PI) * 14; parts[i].x = hots[i].x = x; parts[i].y = hots[i].y = y; parts[i].angle = v * 0.25; }); men[0].x = parts[4].x - 22; men[0].y = parts[4].y - 38; men[1].x = parts[0].x + 24; men[1].y = parts[0].y - 38 + Math.abs(Math.sin(time * 5)) * 7; };
}
function settings(ctx: Ctx): void {
  const keep = load(ctx), s = desk!.over('#2a1c38', 0.5), label = (): string => `${say(ctx, W.music)}  ${say(ctx, keep.sound ? W.on : W.off)}`; s.back = () => s.close(); s.plate('paper', 0, 0, 520, 480); s.text(0, 172, say(ctx, W.sets), 36, { font: 'title' });
  const b = s.button(0, 72, 380, 84, 'side', label(), () => { keep.sound = !keep.sound; store(ctx, keep); tune(ctx, keep.sound); b.parts[1].setText(label()); }, { size: 28 });
  s.button(0, -28, 380, 84, 'side', say(ctx, W.reset), () => { const q = desk!.over('#2a1c38', 0.5); q.back = () => q.close(); q.plate('paper', 0, 0, 500, 290); q.text(0, 66, say(ctx, W.reset) + '?', 33); q.button(-114, -56, 204, 84, 'side', say(ctx, W.no), () => q.close(), { size: 28 }); q.button(114, -56, 204, 84, 'main', say(ctx, W.yes), () => { store(ctx, { ...fresh2(), sound: keep.sound }); ctx.goto('title'); }, { size: 28, color: cream }); }, { size: 28 });
  s.button(0, -156, 260, 84, 'main', say(ctx, W.ok), () => s.close(), { size: 29, color: cream }); s.first = 2;
}
/** Twelve villages of other people, and one that a friend sent. */
async function others(ctx: Ctx, live: () => boolean): Promise<void> {
  const keep = load(ctx); back(ctx, '#e7a883'); await prepare(ctx, ALL); if (!live()) return; pic(ctx, 'sky2', 0, 0, 760, 1500, -20); desk = new Desk(ctx, theme()); const s = desk.sheet(40); s.back = () => ctx.goto('title'); tune(ctx, keep.sound);
  s.plate('dusk', -44, 574, 590, 104, 0); s.text(-318, 592, say(ctx, W.others), 38, { at: 'left', font: 'title', color: cream }); s.text(-318, 546, say(ctx, W.villages, keep.solved.length), 25, { at: 'left', color: cream }); s.button(306, 574, 88, 84, 'side', '', () => ctx.goto('title'), { icon: 'back' });
  OTHERS.forEach((o, n) => { const x = -232 + (n % 3) * 232, y = 414 - Math.floor(n / 3) * 224, done = keep.solved.includes(n), t = unpack(o.answer)!, list = hung(t).filter((id) => !/^s\d/.test(id) && kindOf(id) !== 'hut').slice(0, 3), parts = [s.plate(done ? 'lit' : 'slot', x, y, 218, 208, 1), s.text(x - 78, y + 66, String(n + 1), 38, { font: 'number' }), s.text(x + 34, y + 66, '× ' + hung(t).length, 27, { font: 'number', color: '#8a6a5a' })]; list.forEach((id, i) => parts.push(s.pic(id, x + (i - (list.length - 1) / 2) * 66, y - 24, 80, 77, 3))); if (done) parts.push(s.pic('tick', x + 84, y - 78, 46, 46, 5)); s.hot(x, y, 218, 208, parts, () => ctx.goto('play', { mode: 'other', n })); });
  s.button(0, -500, 420, 92, 'main', say(ctx, W.read), () => { const q = desk!.over('#2a1c38', 0.55); q.plate('paper', 0, 60, 660, 400, 0); q.text(0, 200, say(ctx, W.read), 34, { font: 'title' }); const note = q.text(0, 34, '', 26, { color: '#b2457a' }), f = ctx.ui.input({ anchor: 'center', dy: 112, width: 300, size: 18, max: 160, placeholder: 'V1…', onEnter: () => read() }), end = (): void => { f.remove(); q.close(); }, read = (): void => { const code = f.value.trim(); if (!unpack(code)) { note.setText(say(ctx, W.bad)); hear(ctx, 'no'); return; } f.remove(); ctx.goto('play', { mode: 'visit', code }); }; q.back = end; q.button(-124, -66, 220, 84, 'side', say(ctx, W.no), end, { size: 28 }); q.button(124, -66, 220, 84, 'main', say(ctx, W.ok), read, { size: 28, color: cream }); }, { size: 30, color: cream }); const f = OTHERS.findIndex((_, n) => !keep.solved.includes(n)); s.first = Math.max(0, f) + 1; if (Desk.keyed) desk.stand(s.hots[s.first]);
}
async function end(ctx: Ctx, live: () => boolean): Promise<void> {
  const keep = load(ctx); back(ctx, '#1d2145'); await prepare(ctx, ALL); if (!live()) return; pic(ctx, 'sky3', 0, 0, 760, 1500, -20); pic(ctx, 'bridge', 0, 520, 1500, 412, -5); tune(ctx, keep.sound); hear(ctx, 'lit');
  const glow = pic(ctx, 'glow', -160, 60, 420, 400, 1), light = pic(ctx, 'light', -160, 40, 260, 252, 2), k1 = pic(ctx, 'p-keeper', -210, -50, 96, 108, 4), k2 = pic(ctx, 'p-wei', -110, -50, 96, 108, 4), far = [pic(ctx, 'nail', 226, 250, 40, 66, 1), pic(ctx, 'beam1', 226, 186, 196, 20, 2), pic(ctx, 'hut3', 156, 148, 60, 58, 3), pic(ctx, 'bread', 296, 162, 60, 58, 3), pic(ctx, 'glow', 226, 160, 300, 220, 0), pic(ctx, 'p-lan', 226, 108, 34, 38, 4)]; for (const a of far) a.alpha = 0; void k1;
  desk = new Desk(ctx, theme()); const s = desk.sheet(40), lines = [W.end1, W.end2, W.end3]; let i = 0, time = 0; s.plate('paper', 0, -330, 680, 220, 1); const x = s.text(0, -330, say(ctx, lines[0]), 31, { width: 600 }); s.button(0, -540, 340, 104, 'main', say(ctx, W.ok), () => { if (++i < 3) { x.setText(say(ctx, lines[i])); hear(ctx, i === 1 ? 'hello' : 'good'); if (i === 1) for (const a of far) void a.tween({ alpha: 1 }, 1.4, 'out'); } else { if (!hung(keep.second.town).length && !keep.second.basket.length) keep.second = newSecond(); store(ctx, keep); ctx.goto('title'); } }, { size: 34, color: cream, font: 'title' }); if (Desk.keyed) desk.stand(s.hots[0]);
  tick = (dt) => { time += dt; glow.scaleX = glow.scaleY = 1 + Math.sin(time * 1.6) * 0.07; light.angle = Math.sin(time * 0.8) * 1.2; k2.y = -50 + Math.abs(Math.sin(time * 4)) * 8; far[5].y = 108 + (i ? Math.abs(Math.sin(time * 5)) * 10 : 0); far[1].angle = Math.sin(time) * 3 - 5; };
}

export default defineGame({
  screen: { width: 720, height: 1280, orientation: 'portrait' },
  assets: { images: IMAGES, fonts: { title: { ja: 'fonts/title-ja.ttf', zh: 'fonts/title-zh.ttf', en: 'fonts/title-en.ttf' }, text: { ja: 'fonts/text-ja.ttf', zh: 'fonts/text-zh.ttf', en: 'fonts/text-en.ttf' }, number: 'fonts/text-en.ttf' }, sounds: SOUNDS, music: MUSIC },
  // In the order of a gamepad's buttons: A, X, B, Y, RB, LB.
  actions: { move: { kind: 'stick', label: '+', keys: 'both' }, ok: { kind: 'button', label: 'A', keys: ['Space', 'Enter', 'NumpadEnter'] }, go: { kind: 'button', label: 'X', keys: ['Enter', 'NumpadEnter'] }, back: { kind: 'button', label: 'B', keys: ['Backspace'] }, lens: { kind: 'button', label: 'Y', keys: ['KeyZ'] }, in: { kind: 'button', label: '+', keys: ['WheelUp', 'Equal'] }, out: { kind: 'button', label: '-', keys: ['WheelDown', 'Minus'] }, t0: { kind: 'button', label: '1', keys: ['Digit1'] }, t1: { kind: 'button', label: '2', keys: ['Digit2'] }, t2: { kind: 'button', label: '3', keys: ['Digit3'] }, t3: { kind: 'button', label: '4', keys: ['Digit4'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] } },
  start: 'title',
  scenes: {
    title: page(title), others: page(others), end: page(end),
    play: { controls: 'none', enter(ctx, data) { desk = null; play = null; tick = null; const me = ++visit, how = (data as How | undefined) ?? { mode: 'story' }; back(ctx, PAL.sky); void prepare(ctx, ALL).then(() => { if (me === visit) play = new Play(ctx, how); }); tune(ctx, load(ctx).sound); }, update(_, dt) { play?.update(dt); } },
  },
});
