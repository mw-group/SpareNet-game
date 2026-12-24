// One Clap Valley: clap once, and what stands in the valley turns the one sound into a sentence.
//
// rules.ts how sound walks, the requests, names of rhythms; play.ts one valley; main.ts the title, the path with the guests,
// the clock with its twelve valleys and the end; art.ts all pictures (drawn in brush.ts, or files); desk.ts sheets and buttons;
// words.ts all texts; store.ts what is remembered. check.mjs proves the twenty requests, sound/make.py makes the sounds.
import { defineGame, type Actor, type Ctx } from '../../../engine/api/core';
import { ALL, IMAGES, prepare } from './art';
import { Desk } from './desk';
import { BEAT, COLS, LANDS, REQUESTS, clap, count, fromName, ground, humming, unprint, type Land } from './rules';
import { MUSIC, SOUNDS, hear, wind } from './sounds';
import { fresh, load, store, type Kept } from './store';
import { Play, Sounding, groundOf, helpSheet, theme, type Mode } from './play';
import { GUESTS, at, words } from './words';

const ink = '#4a3f37';
let desk: Desk | null = null, play: Play | null = null, sounding: Sounding | null = null, tick: ((dt: number) => void) | null = null;

const spawn = (ctx: Ctx, image: string, x: number, y: number, w: number, h: number, layer: number): Actor => ctx.world.spawn({ x, y, image, size: { width: w, height: h }, layer });
/** What lies beside the page on a wide screen. */
/** A long name without spaces breaks where a reader would break it, never before its last character. */
const twoLines = (n: string): string => n.length < 7 || n.includes(' ') ? n : n.replace(/^(.{2,}?[的のな])(?=.{2})|^(.{5})/, '$1$2\n');
function ground0(ctx: Ctx, color = '#d9c9a6'): void { ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 4000, height: 2400, color }, layer: -20 }); }
/** On the hour the valley of that hour claps by itself, wherever the player is, except at work in a valley. */
let lastHour = new Date().getHours();
function onTheHour(ctx: Ctx, fn: (h: number) => void): void { ctx.time.every(1, () => { const h = new Date().getHours(); if (h !== lastHour) { lastHour = h; fn(h % 12); } }); }

async function ready(ctx: Ctx): Promise<void> {
  // The title's own pictures first, then the rest while a few pebbles count along.
  await prepare(ctx, ['opening', 'stone', 'halo', 'wave', 'ripple', 'jar', 'bamboo', 'bell', 'back']);
}

async function title(ctx: Ctx): Promise<void> {
  const w = words(ctx), keep = load(ctx);
  ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 4000, height: 2400, color: '#cfd9c0' }, layer: -20 });
  const me = visit; await ready(ctx); if (me !== visit) return;
  spawn(ctx, 'opening', 0, 0, 720, 1280, 0);
  const name = ctx.world.spawn({ x: 0, y: 456, text: { text: w.title, size: w.title.length > 8 ? 78 : w.title.length > 4 ? 92 : 150, font: 'title', color: '#4a3f37', outline: { color: '#fbf5e6', width: 8 } }, layer: 5 });
  if (name.width > 660) name.scaleX = name.scaleY = 660 / name.width;
  ctx.world.spawn({ x: 0, y: 352, text: { text: w.blurb, size: 27, font: 'text', color: '#5a4d43', outline: { color: '#f6efdd', width: 4 }, width: 620 }, layer: 5 });
  // A small valley that already works: one tap on the stone and it answers.
  const spots: [number, number, string][] = [[-150, -60, 'jar'], [150, -60, 'bamboo'], [0, 118, 'bell'], [0, -250, 'back']], S = 1.5;
  const halo = spawn(ctx, 'halo', 0, -60, 260, 260, 3); halo.alpha = 0.7;
  const stone = spawn(ctx, 'stone', 0, -60, 84 * S, 84 * S, 6), things = spots.map(([x, y, p]) => spawn(ctx, p, x, y, 92, 92, 6));
  const say = ctx.world.spawn({ x: 0, y: -156, text: { text: w.tapStone, size: 27, font: 'text', color: ink, outline: { color: '#f6efdd', width: 5 } }, layer: 8 });
  let t = 99, rung = 0; const beats: [number, number][] = [[2, 0], [4, 1], [6, 2], [8, 3], [10, 0], [12, 1]], voice = ['D', 'B', 'L', ''];
  const go = (): void => { if (t < 3 * BEAT) return; t = 0; rung = 0; say.visible = false; ctx.audio.play('clap', { volume: 0.9 }); stone.scaleX = stone.scaleY = 0.9; void stone.tween({ scaleX: 1, scaleY: 1 }, 0.3, 'back'); for (const d of [0, 90, 180, 270]) { const a = spawn(ctx, 'wave', 0, -60, 64, 78, 5); a.angle = d; const q = (d * Math.PI) / 180; void a.tween({ x: Math.cos(q) * 270, y: -60 + Math.sin(q) * 270, alpha: 0 }, 1.25, 'linear').then(() => a.kill()); } };
  desk = new Desk(ctx, theme()); const s = desk.sheet(40);
  s.hot(0, -60, 150, 150, [stone], go, true);
  const known = Object.keys(keep.done).length > 0 || keep.tips.length > 0;
  // The rest is painted behind the title, so that nothing empty comes after the button.
  let gone = false; const rest = prepare(ctx, [groundOf({ kind: 'ask', i: 0 }), ...ALL]);
  s.button(0, -400, 380, 110, 'main', known ? w.goOn : w.enter, () => { if (gone) return; gone = true; void rest.then(() => { if (me === visit) ctx.goto(known ? 'gate' : 'play', { kind: 'ask', i: 0 } satisfies Mode); }); }, { size: 40, color: '#fff8ea', font: 'title' });
  s.button(-136, -530, 250, 80, 'side', w.help, () => helpSheet(desk!, w), { size: 27 });
  s.button(136, -530, 250, 80, 'side', w.settings, () => settings(ctx), { size: 27 });
  s.first = 1; s.eager = true; if (Desk.keyed) desk.stand(s.hots[1]);
  wind(ctx, keep.wind);
  onTheHour(ctx, go);
  tick = (dt) => {
    halo.scaleX = halo.scaleY = 1 + 0.06 * Math.sin(ctx.time.now * 1.6);
    t += dt; while (rung < beats.length && beats[rung][0] * BEAT <= t) { const k = beats[rung][1], a = things[k]; if (voice[k]) ctx.audio.play(voice[k], { volume: rung > 3 ? 0.45 : 0.8 }); a.scaleX = a.scaleY = 1.16; void a.tween({ scaleX: 1, scaleY: 1 }, 0.24, 'out'); rung++; }
    if (ctx.input.pressed('clap')) go();
  };
}
function settings(ctx: Ctx): void {
  const w = words(ctx), keep = load(ctx), s = desk!.over(); s.back = () => s.close();
  s.plate('paper', 0, 0, 480, 430); s.text(0, 150, w.settings, 34, { font: 'title' });
  const b = s.button(0, 58, 340, 78, 'side', '', () => { keep.wind = !keep.wind; store(ctx, keep); wind(ctx, keep.wind); t.setText(`${w.music}  ${keep.wind ? w.on : w.off}`); }), t = s.text(0, 60, `${w.music}  ${keep.wind ? w.on : w.off}`, 27); b.parts.push(t); b.home.push(t.y);
  s.button(0, -34, 340, 78, 'side', w.reset, () => { const q = desk!.over(); q.back = () => q.close(); q.plate('paper', 0, 0, 460, 240); q.text(0, 52, w.reset + '？'.replace('？', w.reset === 'Start over' ? '?' : '？'), 30); q.button(-108, -48, 190, 76, 'side', w.close === 'Good' ? 'No' : w.close === 'よし' ? 'やめる' : '不了', () => q.close()); q.button(108, -48, 190, 76, 'main', w.close === 'Good' ? 'Yes' : w.close === 'よし' ? 'はい' : '好', () => { store(ctx, fresh()); ctx.goto('title'); }, { color: '#fff8ea' }); }, { size: 27 });
  s.button(0, -140, 240, 78, 'main', w.close, () => s.close(), { color: '#fff8ea', size: 28 }); s.first = 2;
}

/** The path at the gate: twenty guests, six empty valleys, the clock and whoever passes by. */
async function gate(ctx: Ctx): Promise<void> {
  const w = words(ctx), keep = load(ctx), solved = Object.keys(keep.done).length;
  ground0(ctx); const me = visit; await prepare(ctx, ALL); if (me !== visit) return;
  spawn(ctx, 'opening', 0, 0, 720, 1280, 0); const veil = ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 720, height: 1280, color: '#f6eedb' }, layer: 1 }); veil.alpha = 0.62;
  desk = new Desk(ctx, theme()); const s = desk.sheet(40), go = (m: Mode): void => ctx.goto('play', m);
  s.back = () => ctx.goto('title');
  s.text(-330, 594, w.path, 40, { font: 'title', at: 'left' }); s.pic('foot', -318, 548, 17, 20); s.text(-302, 548, w.pathSub(solved), 25, { at: 'left', color: '#7a6a5a' });
  s.pic('pebble', 186, 594, 32, 32); s.text(208, 594, String(keep.stones), 26, { at: 'left', font: 'number' });
  s.button(312, 594, 70, 64, 'side', '', () => ctx.goto('title'), { icon: 'gate' });
  let waiting = 0;
  REQUESTS.forEach((q, i) => {
    const row = Math.floor(i / 4), c = row % 2 ? 3 - (i % 4) : i % 4, x = -264 + c * 176, y = 436 - row * 152, d = keep.done[q.id], open = !!d || waiting < 3;
    if (!d && open) waiting++;
    // The path winds from one to the next.
    if (i) { const pr = Math.floor((i - 1) / 4), pc = pr % 2 ? 3 - ((i - 1) % 4) : (i - 1) % 4, px = -264 + pc * 176, py = 436 - pr * 152; for (let k = 1; k <= 3; k++) { const f = spawn(ctx, 'foot', px + ((x - px) * k) / 4, py + ((y - py) * k) / 4 - (row === pr ? 52 : 6), 13, 15, 3); f.alpha = d ? 0.85 : 0.22; f.angle = row !== pr ? 180 : x > px ? -90 : 90; f.y += k % 2 ? 4 : -4; } }
    const p = s.plate(open ? (d ? 'slot' : 'lit') : 'slot', x, y, 162, 138, 1), who = s.pic('who-' + q.id, x, y + 14, 88, 105, 2); p.alpha = open ? 1 : 0.5; who.alpha = open ? 1 : 0.16;
    const parts = [p, who];
    if (d) { parts.push(s.pic('tick', x + 52, y + 44, 30, 30, 3), s.text(x, y - 51, `${d.least} / ${q.least}`, 25, { font: 'number', color: d.least <= q.least ? '#a5502f' : '#7a6a5a' })); if (d.least < q.least) parts.push(s.pic('pebble', x + 54, y - 50, 22, 22, 3)); }
    else { const t = s.text(x, y - 51, open ? twoLines(at(ctx, GUESTS[q.id].name)) : String(i + 1), 25, { width: 156 }); if (t.height > 44) { t.y = y - 40; t.scaleX = t.scaleY = 0.92; who.y = y + 28; who.scaleX = who.scaleY = 0.72; } if (!open) t.alpha = 0.4; parts.push(t); }
    const h = s.hot(x, y, 162, 138, parts, () => go({ kind: 'ask', i }));
    if (!open) h.off = true; else if (!d && waiting === 1) s.first = s.hots.indexOf(h);
  });
  s.text(-330, -276, w.landsHead, 25, { at: 'left', color: '#7a6a5a' });
  LANDS.forEach((l, i) => {
    const x = -290 + i * 116, y = -348, on = solved >= l.after, icon = { plain: 'stone', brook: 'puddle', rocks: 'oldslant', bamboo: 'bamboo', moon: 'halo', shore: 'ripple' }[l.land];
    const p = s.plate('slot', x, y, 108, 112, 1), a = s.pic(icon, x, y + 14, 58, 58, 2), t = s.text(x, y - 36, on ? w.lands[l.land] : w.opensAt(l.after), 25); if (t.width > 104) t.scaleX = t.scaleY = 104 / t.width;
    if (!on) for (const q of [p, a, t]) q.alpha = 0.4;
    s.hot(x, y, 108, 112, [p, a, t], () => go({ kind: 'free', land: l.land })).off = !on;
  });
  // Somebody comes by once each time the game is opened on a new day.
  const day = Math.floor((Date.now() - new Date().getTimezoneOffset() * 60000) / 86400000);
  if (solved >= 2 && (!keep.hum || keep.hum.day !== day)) { keep.hum = { day, want: humming(keep.own, () => ctx.random.next()).want, done: false, line: day }; delete keep.at.hum; store(ctx, keep); }
  const wide = (x: number, icon: string, label: string, fn: () => void, on: boolean): void => { const b = s.button(x, -466, 222, 92, 'side', label, fn, { icon, size: 25 }); if (!on) s.able(b, false); };
  wide(-236, 'clock', w.clock, () => ctx.goto('clock'), solved >= 1);
  wide(0, 'shoe', keep.hum?.done ? w.passerDone : w.passer, () => go({ kind: 'hum' }), !!keep.hum && !keep.hum.done);
  wide(236, 'tag', w.hear, () => nameIn(ctx, go), solved >= 1);
  s.button(0, -572, 330, 88, 'main', w.enter, () => { const n = REQUESTS.findIndex((q) => !keep.done[q.id]); go(n >= 0 ? { kind: 'ask', i: n } : { kind: 'free', land: 'plain' }); }, { size: 32, color: '#fff8ea', font: 'title' });
  wind(ctx, keep.wind); if (Desk.keyed) desk.stand(s.hots[s.first]);
  tick = null;
}
function nameIn(ctx: Ctx, go: (m: Mode) => void): void {
  const w = words(ctx), s = desk!.over();
  s.plate('paper', 0, 150, 620, 330); s.text(0, 262, w.nameIn, 28, { font: 'title' }); const bad = s.text(0, 110, w.nameHint, 25, { color: '#8a7a6a' });
  const field = ctx.ui.input({ anchor: 'center', dy: 184, width: 540, height: 60, size: 27, max: 26, background: '#fffaf0', color: ink, onEnter: () => use() });
  const shut = (): void => { field.remove(); s.close(); }, use = (): void => { const want = fromName(field.value); if (!want) { bad.setText(w.nameBad); hear(ctx, 'no'); return; } const name = field.value.toUpperCase(); shut(); go({ kind: 'name', want, name }); };
  s.back = shut; s.button(-140, 42, 230, 76, 'side', w.close === 'Good' ? 'Back' : w.close === 'よし' ? 'もどる' : '返回', shut); s.button(140, 42, 230, 76, 'main', w.close, use, { color: '#fff8ea' }); field.focus();
}

/** Twelve hours, twelve valleys. */
async function clock(ctx: Ctx): Promise<void> {
  const w = words(ctx), keep = load(ctx);
  ground0(ctx); const me = visit; await prepare(ctx, ALL); if (me !== visit) return;
  spawn(ctx, 'opening', 0, 0, 720, 1280, 0); const veil = ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 720, height: 1280, color: '#f6eedb' }, layer: 1 }); veil.alpha = 0.7;
  desk = new Desk(ctx, theme()); const s = desk.sheet(40), full = keep.hours.filter((h) => h && count(unprint(keep.at['hour-' + keep.hours.indexOf(h)] ?? ''))).length;
  s.back = () => ctx.goto('gate');
  s.text(0, 584, w.clockHead, 42, { font: 'title' }); s.text(0, 530, full === 12 ? w.twelve : w.clockText, 25, { color: '#7a6a5a', width: 640 });
  s.plate('paper', 0, 76, 690, 690, 0); const now = new Date(), hand = ctx.world.spawn({ x: 0, y: 76, shape: { kind: 'rect', width: 7, height: 150, color: '#b7573a', radius: 3 }, layer: 43 }); s.put(hand);
  const point = (h: number): void => { const a = (h / 12) * Math.PI * 2; hand.x = Math.sin(a) * 70; hand.y = 76 + Math.cos(a) * 70; hand.angle = (-h / 12) * 360; }; point((now.getHours() % 12) + now.getMinutes() / 60);
  s.pic('stone', 0, 76, 84, 84, 6);
  const S = 0.105, spots = Array.from({ length: 12 }, (_, h) => { const a = (h / 12) * Math.PI * 2; return { x: Math.sin(a) * 262, y: 76 + Math.cos(a) * 262 }; });
  const plates: Actor[] = []; let turn = -1;
  sounding = new Sounding(ctx, { ring: () => { if (turn >= 0) { const p = plates[turn]; p.scaleX = p.scaleY = 1.1; void p.tween({ scaleX: 1, scaleY: 1 }, 0.2); } }, end: () => next() }, (c) => { const o = spots[Math.max(0, turn)]; return { x: o.x + ((c % COLS) - 4) * 75 * S, y: o.y + 6 - (Math.floor(c / COLS) - 5.5) * 75 * S * 0.8 }; }, 0.16, 60);
  let queue: number[] = [];
  const listen = (h: number): boolean => { const o = keep.hours[h]; if (!o) return false; turn = h; point(h); sounding!.start(clap(unprint(keep.at['hour-' + h] ?? ''), ground(o.land))); return true; };
  const next = (): void => { while (queue.length) if (listen(queue.shift()!)) return; turn = -1; label(false); point((new Date().getHours() % 12) + new Date().getMinutes() / 60); };
  for (let h = 0; h < 12; h++) {
    const { x, y } = spots[h], o = keep.hours[h], cells = unprint(keep.at['hour-' + h] ?? ''), parts = [s.plate(o ? 'lit' : 'slot', x, y, 112, 116, 1)];
    plates.push(parts[0]);
    if (o) { const g = ground(o.land); cells.forEach((c, i) => { const f = c || (g.fixed[i] === 'w' ? '' : g.fixed[i]), px = x + ((i % COLS) - 4) * 75 * S, py = y + 6 - (Math.floor(i / COLS) - 5.5) * 75 * S * 0.8; if (f) parts.push(s.put(ctx.world.spawn({ x: px, y: py, shape: { kind: 'circle', radius: 3.6, color: { D: '#b7573a', B: '#7fa04e', L: '#d6a03a', F: '#4f8a44', w: '#7fb2c9' }[f as 'D'] ?? '#8d867a' }, layer: 44 }))); else if (i % 2 === 0) parts.push(s.put(ctx.world.spawn({ x: px, y: py, shape: { kind: 'circle', radius: 1, color: '#c9bda4' }, layer: 43 }))); }); }
    parts.push(s.text(x - 36, y + 42, String(h || 12), 25, { font: 'number', color: '#8a5a3a' }));
    s.hot(x, y, 112, 116, parts, () => hourSheet(ctx, h, keep, () => { queue = []; turn = -1; sounding!.stop(); listen(h); }));
  }
  const day = s.button(0, -390, 340, 96, 'main', w.day, () => { if (sounding!.busy || queue.length) { queue = []; sounding!.stop(); next(); return; } if (!keep.hours.some(Boolean)) { warn.setText(w.dayNone); return; } queue = Array.from({ length: 12 }, (_, i) => i); label(true); next(); }, { size: 30, color: '#fff8ea', font: 'title' }), warn = s.text(0, -308, '', 23, { color: '#a5502f' });
  const label = (on: boolean): void => day.parts[1].setText(on ? w.stop : w.day);
  s.button(0, -500, 250, 80, 'side', w.leave, () => ctx.goto('gate'), { size: 26 }); s.first = now.getHours() % 12;
  wind(ctx, keep.wind); onTheHour(ctx, (h) => listen(h));
  tick = (dt) => sounding?.update(dt);
}
function hourSheet(ctx: Ctx, h: number, keep: Kept, listen: () => void): void {
  const w = words(ctx), s = desk!.over(), o = keep.hours[h], solved = Object.keys(keep.done).length; s.back = () => s.close();
  const edit = (land: Land): void => { keep.hours[h] = { land }; store(ctx, keep); ctx.goto('play', { kind: 'hour', h, land } satisfies Mode); };
  if (o) {
    s.plate('paper', 0, 0, 480, 470); s.text(0, 170, `${w.hour(h || 12)}  ${w.lands[o.land]}`, 32, { font: 'title' });
    s.button(0, 80, 320, 80, 'main', w.listen, () => { s.close(); listen(); }, { color: '#fff8ea', size: 28 }); s.button(0, -14, 320, 76, 'side', w.edit, () => edit(o.land), { size: 27 });
    s.button(0, -102, 320, 72, 'side', w.clear, () => { keep.hours[h] = null; delete keep.at['hour-' + h]; store(ctx, keep); ctx.goto('clock'); }, { size: 25 }); s.button(0, -184, 200, 68, 'side', w.close, () => s.close(), { size: 25 }); return;
  }
  s.plate('paper', 0, 0, 560, 480); s.text(0, 180, `${w.hour(h || 12)}  ${w.choose}`, 30, { font: 'title' });
  LANDS.forEach((l, i) => { const b = s.button(-130 + (i % 2) * 260, 96 - Math.floor(i / 2) * 88, 246, 78, solved >= l.after ? 'side' : 'side', solved >= l.after ? w.lands[l.land] : w.opensAt(l.after), () => edit(l.land), { size: 25 }); if (solved < l.after) s.able(b, false); });
  s.button(0, -178, 200, 70, 'side', w.close, () => s.close(), { size: 25 });
}

/** All twenty are in: they stand in the valley together. */
async function end(ctx: Ctx): Promise<void> {
  const w = words(ctx), keep = load(ctx);
  ground0(ctx, '#cfd9c0'); const me = visit; await prepare(ctx, ALL); if (me !== visit) return;
  spawn(ctx, 'opening', 0, 0, 720, 1280, 0); const crowd: Actor[] = [];
  REQUESTS.forEach((q, i) => { const row = Math.floor(i / 5), a = spawn(ctx, 'who-' + q.id, -270 + (i % 5) * 135 + (row % 2) * 18 - 8, 40 - row * 118, 120, 144, 5 + row); a.alpha = 0; ctx.time.after(0.4 + i * 0.14, () => { a.y -= 18; void a.tween({ alpha: 1, y: a.y + 18 }, 0.35, 'out'); }); crowd.push(a); });
  desk = new Desk(ctx, theme()); const s = desk.sheet(40);
  s.text(0, 420, w.allDone, 44, { font: 'title', outline: { color: '#fbf5e6', width: 7 }, width: 640 }); s.text(0, 310, w.allText, 27, { width: 560, outline: { color: '#f6efdd', width: 4 } });
  s.button(0, -540, 330, 96, 'main', w.close, () => ctx.goto('gate'), { size: 32, color: '#fff8ea' });
  wind(ctx, keep.wind); let t = -3.6, k = 0; const notes = REQUESTS[19].want;
  tick = (dt) => { t += dt; while (k < notes.length && notes[k].t * BEAT <= t) { ctx.audio.play(notes[k].v, { volume: 0.8 }); crowd.forEach((a, i) => { if (i % notes.length === k) { a.scaleY = 1.08; void a.tween({ scaleY: 1 }, 0.25); } }); k++; } if (t > 5) { t = 0; k = 0; } };
}

/** Counts the scenes, so that a page which was still painting does not appear in the next one. */
let visit = 0;
const wipe = (): void => { visit++; desk = null; play = null; sounding = null; tick = null; };
const page = (enter: (ctx: Ctx) => Promise<void>) => ({
  controls: 'none' as const, enter(ctx: Ctx) { wipe(); void enter(ctx); },
  update(_: Ctx, dt: number) { tick?.(dt); desk?.update(dt); },
});
export default defineGame({
  screen: { width: 720, height: 1280, orientation: 'portrait' },
  assets: { images: IMAGES, fonts: { title: { ja: 'fonts/title-ja.ttf', zh: 'fonts/title-zh.ttf', en: 'fonts/text.ttf' }, text: 'fonts/text.ttf', number: 'fonts/number.ttf' }, sounds: SOUNDS, music: MUSIC },
  // In the order of a gamepad's buttons: A, X, B, Y, RB.
  actions: {
    move: { kind: 'stick', label: '+', keys: 'both' }, ok: { kind: 'button', label: 'A', keys: ['Space', 'Enter', 'NumpadEnter'] }, clap: { kind: 'button', label: 'X', keys: ['KeyC'] }, back: { kind: 'button', label: 'B', keys: ['KeyZ', 'Backspace'] },
    turn: { kind: 'button', label: 'Y', keys: ['KeyX'] }, hum: { kind: 'button', label: 'RB', keys: ['KeyH'] }, take: { kind: 'button', label: '-', keys: ['Mouse2'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
  },
  start: 'title',
  scenes: {
    title: page(title), gate: page(gate), clock: page(clock), end: page(end),
    play: {
      controls: 'none',
      enter(ctx, data) { wipe(); ground0(ctx); const mode = (data as Mode | undefined) ?? { kind: 'ask', i: 0 }; const me = visit; void prepare(ctx, [groundOf(mode), ...ALL]).then(() => { if (me === visit) play = new Play(ctx, mode); }); wind(ctx, load(ctx).wind); },
      update(_, dt) { play?.update(dt); },
    },
  },
});
