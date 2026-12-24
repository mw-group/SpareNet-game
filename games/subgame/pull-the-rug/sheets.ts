// Front page, the corridor with its ten doors, packing three rugs, the pantry, the house rules, the morning after.
import type { Actor } from '../../../engine/api/core';
import { fold, inOut, look, out, type Btn, type Stage } from './kit';
import { bellTime } from './play';
import { DOORS, GEAR, GEAR_IDS, H, LONG_NIGHT, ROOMS, RUG_FROM, RUG_IDS, W, type GuestId, type RugId } from './rules';
import { hear, waltz } from './sounds';
import { load, store, type Save } from './view';
import { GUESTNAMES, HELP, HELPKEYS, ROOMNAMES, RUGNAMES } from './words';

const WHITE = '#fff3da', PALE = '#f8dc96', DEEP = '#6e1422', INK = '#1b1420';

/** The same little scene again and again: they step on the runner, he pulls. */
function show(s: Stage, x: number, y: number): void {
  const who = ['plain-0', 'large', 'plain-1', 'plain-2'], strips: Actor[] = []; for (let i = 0; i < 12; i++) strips.push(s.pic('rug-runner-' + i, 0, y - 6, 2)); strips.forEach((a) => { a.scaleY = 0.62; });
  const butler = s.pic('butler-a', x - 330, y + 54, 12, { scale: 1.5 }), folks = who.map((w, i) => ({ w, a: s.pic(w + '-a', 0, y + 54, 8 + i * 0.1, { scale: 1.3 }), home: x - 130 + i * 120 }));
  let t = 0; s.each((dt) => {
    t = (t + dt) % 6.4; const pull = t > 3, k = Math.min(1, Math.max(0, (t - 3) / 0.34)), q = k * k * (2 - k);
    strips.forEach((a, i) => { const u = x - 250 + i * 36; a.x = u + (x - 262 - u) * q; a.scaleX = 1 - 0.7 * q; a.y = y - 6 + Math.sin(q * Math.PI) * (i % 2 ? 8 : -8); a.alpha = t > 5.6 ? (t - 5.6) / 0.5 : q > 0.8 ? (1 - q) * 5 : 1; if (t > 5.4) { a.x = u; a.scaleX = 1; a.y = y - 6; } });
    butler.setImage(look(s.ctx, t > 2.9 && t < 3.7 ? 'butler-pull' : 'butler-a')); butler.y = y + 82;
    folks.forEach((f, i) => {
      const stay = 1 + i * 0.32, slide = Math.min(1, Math.max(0, (t - 3) / 0.62)), away = t - 5 - i * 0.12;
      if (!pull) { const c = Math.min(1, t / stay), step = Math.floor((t + i * 0.3) * 4) % 2; f.a.x = 760 + i * 90 + (f.home - 760 - i * 90) * c; f.a.scaleX = -1.3; f.a.alpha = 1; f.a.setImage(look(s.ctx, `${f.w}-${c < 1 && step ? 'b' : 'a'}`)); f.a.y = y + 70 + (c < 1 ? step * 4 : 0); }
      else if (t < 5) { const e = out(slide), to = x + 60 + i * 118; f.a.scaleX = 1.3; f.a.x = f.home + (to - f.home) * e; f.a.y = y + 70 + Math.sin(slide * Math.PI) * 26; f.a.setImage(look(s.ctx, `${f.w}-${slide < 1 ? 's' : t < 4.2 ? 'd' : 'h'}`)); }
      else { f.a.setImage(look(s.ctx, `${f.w}-${Math.floor(t * 5 + i) % 2 ? 'a' : 'b'}`)); f.a.x += (away > 0 ? 520 : 0) * dt; f.a.alpha = f.a.x > 640 ? 0 : 1; }
    });
  });
}

export function title(s: Stage): void {
  const saved = load(s), song = waltz(s.ctx, 0.5, 0.9); s.each((dt) => song.tick(dt));
  s.pic('back', 0, 0, -60); const f = s.pic('floor-0', 0, -330, -40, { w: 1280, h: 420 }); f.alpha = 1; s.pic('wall-0', 0, -104, -39, { w: 1290, h: 60 });
  const size = s.lang === 0 ? 164 : s.lang === 1 ? 142 : 172; s.sign(s.say('title'), 0, 232, size, { color: WHITE, outline: { color: '#a01a2a', width: 14 }, layer: 40, fit: 1100 });
  s.face('tag', 0, 114, 640, 62, 39); s.text(s.say('sub'), 0, 115, 31, { color: PALE, layer: 40, fit: 600 });
  show(s, 0, -214);
  const go = s.button({ x: 0, y: 10, w: 380, h: 116, label: s.say(saved.done || saved.seen.length ? 'on' : 'go'), id: 'go', size: 52, go: () => { hear(s.ctx, 'pull'); s.ctx.goto(saved.done || saved.seen.length ? 'map' : 'play', saved.done ? { at: saved.at } : { room: 0 }); } });
  s.button({ x: 520, y: 312, w: 200, h: 78, label: s.say('help'), kind: 'quiet', id: 'help', size: 28, go: () => helpSheet(s) }); s.focus('go'); void go;
}

/** The corridor: ten doors, light under those that still have guests. */
export function map(s: Stage, data: unknown): void {
  const { ctx } = s, d = (data ?? {}) as { at?: number; open?: boolean }, saved = load(s), song = waltz(ctx, saved.done >= 10 ? 0 : 1 - saved.done / 12, 0.7); s.each((dt) => song.tick(dt));
  s.pic('back', 0, 0, -60); s.sign(s.say(saved.done >= 10 ? 'quiet' : 'rooms'), 0, 306, 44, { color: PALE, fit: 760 });
  s.button({ x: -580, y: 306, w: 84, h: 84, icon: 'i-back', kind: 'round', id: 'back', go: () => ctx.goto('title') });
  s.face('tag', 528, 306, 190, 68, 40); s.pic('i-coin', 468, 306, 41, { w: 52 }); s.text(String(saved.coins), 548, 306, 36, { font: 'sign', color: WHITE, layer: 41 });
  for (let i = 0; i < 10; i++) {
    const x = -480 + (i % 5) * 240, y = i < 5 ? 118 : -106, open = i <= saved.done, done = i < saved.done;
    const lit = s.face(done ? 'quiet' : open ? 'gold' : 'quiet', x, y, 222, 204, 1); lit.alpha = open ? 1 : 0.6;
    const door = s.pic('door-T', x, y + 24, 3, { scale: 1.12 }); if (!open) door.alpha = 0.35; if (open && !done) { const l = s.pic('halo', x, y - 24, 4, { w: 104, h: 26 }); let t = i; s.each((dt) => { t += dt; l.alpha = 0.55 + 0.2 * Math.sin(t * 1.6); }); }
    if (open) s.sign(String(i + 1), x, y + 18, 44, { color: done ? '#c79a55' : WHITE, layer: 5 }); else s.pic('i-lock', x, y + 24, 5, { w: 54 });
    s.text(ROOMNAMES[i][s.lang], x, y - 62, 27, { color: open && !done ? INK : PALE, layer: 5, fit: 200, font: 'sign' });
    if (done) { s.pic(saved.bells[i] ? 'bell' : 'bell-off', x + 78, y + 66, 6, { w: 50 }); if (saved.best[i]) { s.pic('i-pull', x - 78, y + 68, 6, { w: 44 }); s.text(String(saved.best[i]), x - 78, y + 32, 26, { color: WHITE, layer: 6, font: 'sign' }); } }
    s.hot({ x, y, w: 222, h: 204, id: 'd' + i, go: () => { if (!open) { hear(ctx, 'nope'); note(s, s.say('shut')); return; } hear(ctx, 'tap'); enter(s, i, saved); } });
  }
  s.button({ x: saved.ended ? -260 : 0, y: -290, w: 320, h: 100, label: s.say('shop'), icon: 'i-glass', kind: 'main', id: 'shop', size: 38, go: () => shopSheet(s) });
  if (saved.ended) { s.button({ x: 116, y: -290, w: 380, h: 100, label: s.say('long') + (saved.longBest ? `  ${saved.longBest}` : ''), icon: 'i-moon', kind: 'gold', id: 'long', size: 34, go: () => enter(s, 10, saved) }); s.button({ x: 440, y: -290, w: 230, h: 100, label: s.say('morning'), kind: 'quiet', id: 'morning', size: 28, go: () => ctx.goto('morning') }); }
  s.scope.back = () => ctx.goto('title'); s.focus('d' + Math.min(9, d.at ?? Math.min(9, saved.done))); if (d.open && (d.at ?? 0) <= saved.done) enter(s, d.at!, saved);
}
let noted: Actor[] = [];
function note(s: Stage, t: string): void { for (const a of noted) if (a.alive) a.kill(); const all = noted = [s.face('tag', 0, 226, 620, 66, 56), s.text(t, 0, 226, 29, { layer: 57, color: PALE, fit: 580 })]; void s.wait(2.4).then(() => all.forEach((a) => a.kill())); }

/** Before the door: the room from above, who is in there, and three rugs to carry. The first two rooms need no packing. */
function enter(s: Stage, i: number, saved: Save): void {
  const { ctx } = s; if (i < 2 && !saved.ended) { ctx.goto('play', { room: i }); return; }
  const room = i === 10 ? LONG_NIGHT : ROOMS[i], o = s.open({ w: 1160, h: 680, back: () => o.close() }); let kit: RugId[] = i < 2 ? ['runner', 'square', 'mat'] : [...saved.kit];
  s.sign(i === 10 ? s.say('long') : ROOMNAMES[i][s.lang], -330, 276, 44, { color: PALE, fit: 420 });
  // The plan of the room
  const px = -350, py = 110, z = 26; s.pic('floor-' + i, px, py, 41, { w: W * z, h: H * z }); for (const [x, y] of room.posts) { s.pic('post', px + (x - 6) * z, py - (y - 4.5) * z + 16, 43, { w: 26 }); }
  for (const q of room.doors) { const [x, y] = DOORS[q], a = s.pic('way', px + (x - 6) * z * 1.02, py - (y - 4.5) * z * 1.02, 43, { w: 34, angle: q === 'L' ? 0 : q === 'R' ? 180 : q === 'T' ? -90 : 90 }); a.alpha = 1; }
  // Who is in there
  const n = new Map<GuestId, number>(); for (const [k, c] of i === 10 ? ([['plain', 0], ['hasty', 0], ['large', 0], ['pillow', 0]] as [GuestId, number][]) : room.waves.flat()) n.set(k, (n.get(k) ?? 0) + c);
  const kinds = [...n]; kinds.forEach(([k, c], q) => { const x = px + (q - (kinds.length - 1) / 2) * Math.min(130, 440 / kinds.length), one = kinds.length < 6; s.pic(k === 'plain' ? 'plain-1-a' : k + '-a', x, -84, 42, { w: one ? 156 : 130 }); if (c > 1) s.text('×' + c, x, -160, 30, { color: WHITE, font: 'sign' }); void GUESTNAMES; });
  if (i < 10) { s.pic('bell', px - 190, -212, 42, { w: 48 }); s.text(s.say('bellHow', bellTime(i)), px + 24, -212, 26, { color: PALE, fit: 350 }); } else s.text(s.say('bestIs', saved.longBest), px, -222, 30, { color: PALE });
  // Three on the back, and the pile to choose from
  s.sign(s.say('pack'), 210, 276, 38, { color: WHITE, fit: 560 }); const have = RUG_IDS.filter((r) => i === 10 || i >= RUG_FROM[r] || saved.done > RUG_FROM[r]); let made: (Btn | Actor)[] = [];
  const drop = (): void => { for (const a of made) if ('remove' in a) a.remove(); else a.kill(); made = []; };
  const ok = s.button({ x: -350, y: -290, w: 340, h: 90, label: s.say('enter'), id: 'enter', size: 40, go: () => { if (kit.length < 3) { hear(ctx, 'nope'); return; } saved.kit = kit; saved.at = Math.min(9, i); store(s, saved); hear(ctx, 'pull'); ctx.goto('play', { room: i }); } });
  s.button({ x: 510, y: 290, w: 76, h: 76, icon: 'i-back', kind: 'round', id: 'close', go: () => o.close() });
  const draw = (at?: string): void => {
    drop();
    for (let q = 0; q < 3; q++) { const x = 10 + q * 196, id = kit[q]; const b = s.button({ x, y: 184, w: 184, h: 104, kind: id ? 'on' : 'quiet', id: 'k' + q, off: !id, quiet: true, go: () => { hear(ctx, 'tap'); kit = kit.filter((_, c) => c !== q); draw('k' + q); } }); made.push(b); if (id) made.push(s.pic('card-' + id, x, 188, 44, { w: 140 })); }
    have.forEach((r, q) => {
      const y = 82 - q * 86, c = kit.filter((a) => a === r).length, [name, what] = RUGNAMES[r];
      made.push(s.button({ x: 206, y, w: 576, h: 80, kind: 'card', id: r, quiet: true, go: () => { if (c >= 2) { hear(ctx, 'nope'); note(s, s.say('twice')); return; } if (kit.length >= 3) { hear(ctx, 'nope'); note(s, s.say('full')); return; } hear(ctx, 'tap'); kit = [...kit, r]; draw(r); } }));
      made.push(s.pic('card-' + r, -20, y + 2, 44, { w: 104 }), s.text(name[s.lang], 50, y + 17, 28, { layer: 44, align: 'left', font: 'sign', color: DEEP, fit: 380 }), s.text(what[s.lang], 50, y - 17, 24, { layer: 44, align: 'left', fit: 380 })); if (c) made.push(s.text('×' + c, 464, y + 2, 30, { layer: 44, font: 'sign', color: '#a01a2a' }));
    });
    ok.enable(kit.length === 3); if (at) s.focus(at);
  };
  draw(); s.focus('enter');
}

export function shopSheet(s: Stage): void {
  const saved = load(s), leave = (): void => s.ctx.goto('map', { at: saved.at }), o = s.open({ w: 1140, h: 676, back: leave }); void o;
  s.sign(s.say('shop'), -40, 276, 46, { color: PALE }); s.pic('i-coin', 330, 278, 42, { w: 52 }); const coins = s.text(String(saved.coins) + '    ', 392, 278, 38, { font: 'sign', color: WHITE }); coins.setText(String(saved.coins)); s.button({ x: 506, y: 278, w: 80, h: 80, icon: 'i-back', kind: 'round', id: 'close', go: leave });
  let made: (Btn | Actor)[] = [];
  const draw = (at?: string): void => {
    for (const a of made) if ('remove' in a) a.remove(); else a.kill(); made = []; coins.setText(String(saved.coins));
    GEAR_IDS.forEach((g, q) => {
      const y = 176 - q * 102, have = saved.gear[g], price = GEAR[g][have]; made.push(s.face('card', 0, y, 1040, 92, 41), s.pic('i-' + g, -464, y + 2, 42, { w: 72 }), s.text(s.say(g), -400, y + 18, 32, { align: 'left', font: 'sign', color: DEEP, layer: 42, fit: 340 }), s.text(s.say(g + 'T'), -400, y - 20, 25, { align: 'left', layer: 42, fit: 440 }));
      for (let c = 0; c < 3; c++) { const a = s.pic('i-' + g, 120 + c * 54, y, 42, { w: 46 }); a.alpha = c < have ? 1 : 0.2; made.push(a); }
      if (price) made.push(s.button({ x: 400, y: y + 2, w: 210, h: 80, label: String(price), icon: 'i-coin', kind: saved.coins >= price ? 'main' : 'quiet', id: g, size: 34, quiet: true, go: () => { if (saved.coins < price) { hear(s.ctx, 'nope'); note(s, s.say('poor')); return; } saved.coins -= price; saved.gear = { ...saved.gear, [g]: have + 1 }; store(s, saved); hear(s.ctx, 'buy'); draw(g); } })); else made.push(s.text(s.say('done'), 400, y, 30, { font: 'sign', color: DEEP, layer: 42 }));
    });
    s.focus(at && GEAR[at as 'wax'][saved.gear[at as 'wax']] ? at : 'close');
  };
  draw(GEAR_IDS.find((g) => GEAR[g][saved.gear[g]] && GEAR[g][saved.gear[g]] <= saved.coins));
}

export function helpSheet(s: Stage): void {
  let page = 0; const o = s.open({ w: 940, h: 600, back: () => o.close() }); let made: (Actor | Btn)[] = [];
  s.sign(s.say('help'), 0, 236, 44, { color: PALE }); s.button({ x: 400, y: 232, w: 80, h: 80, icon: 'i-back', kind: 'round', id: 'close', go: () => o.close() });
  const next = s.button({ x: 0, y: -226, w: 300, h: 90, label: '1 / 6', id: 'next', size: 36, go: () => { if (page >= HELP.length) { o.close(); return; } page++; draw(); } });
  const draw = (): void => {
    for (const a of made) if ('remove' in a) a.remove(); else a.kill(); made = []; next.set(`${page + 1} / ${HELP.length + 1}`);
    const line = page < HELP.length ? HELP[page][0][s.lang] : HELPKEYS[s.lang], kind = page < HELP.length ? HELP[page][1] : 'keys'; made.push(s.text(fold(line, 32, 780), 0, -98, 32, { color: WHITE }));
    const p = (n: string, x: number, y: number, w: number, flip = false): void => { const a = s.pic(n, x, y, 43, { w }); if (flip) a.scaleX = -1; made.push(a); };
    if (kind === 'touch') { p('rug-runner', 40, 40, 440); p('butler-a', -260, 110, 210); p('plain-1-a', 60, 110, 190, true); p('plain-0-a', 180, 110, 190, true); }
    if (kind === 'button') { made.push(s.face('act', -160, 90, 196, 196, 42), s.face('act', 160, 90, 196, 196, 42)); p('i-lay', -160, 104, 112); p('i-pull', 160, 104, 112); made.push(s.text(s.say('lay'), -160, 38, 28, { color: WHITE, font: 'sign', layer: 44 }), s.text(s.say('pull'), 160, 38, 28, { color: WHITE, font: 'sign', layer: 44 })); }
    if (kind === 'slide') { p('butler-pull', -300, 100, 210); p('way', -170, 80, 50); p('plain-2-s', -60, 90, 190); p('large-s', 90, 90, 210); p('post', 260, 90, 80); p('bang', 200, 100, 90); }
    if (kind === 'dance') { p('grip', -40, 34, 260); p('butler-k', -80, 100, 200); p('plain-0-a', 20, 100, 200, true); p('glass-off', 230, 90, 90); }
    if (kind === 'clock') { p('clock', -180, 90, 200); p('plain-3-h', 20, 90, 200); p('i-coin', 200, 90, 100); }
    if (kind === 'keys') { p('hand', -160, 100, 110); p('halo', -160, 40, 130); p('i-turn', 60, 90, 100); p('i-pause', 200, 90, 90); }
  };
  draw(); s.focus('next');
}

/** The morning after: tea, a key, and the largest carpet of the house. */
export function morning(s: Stage): void {
  const { ctx } = s, saved = load(s), first = !saved.ended, song = waltz(ctx, 0, 0.8); s.each((dt) => song.tick(dt));
  s.pic('back', 0, 0, -60); const fl = s.pic('floor-11', 0, -100, -50, { w: 1240, h: 520 }); fl.alpha = 1; s.pic('wall-3', 0, 212, -49, { w: 1240, h: 104 });
  // The great carpet is all five of them, sewn in one.
  const cloth: Actor[] = []; for (let r = 0; r < 2; r++) for (let i = 0; i < 10; i++) { const a = s.pic('rug-big-' + i, -430 + i * 88, -10 - r * 208, -20, { w: 137, h: 224 }); cloth.push(a); }
  const things: { a: Actor; x: number; y: number; v: number }[] = ([['piano', 250, 90, 1], ['sofa', -40, 104, 1.1], ['lamp', -190, 128, 1.4], ['gramophone', 420, 30, 1.2], ['palm', 90, -40, 1.3], ['table', -90, -70, 1.25], ['sofa', 300, -150, 1], ['palm', 440, -110, 1.35], ['lamp', 130, -170, 1.5]] as [string, number, number, number][]).map(([n, x, y, v]) => ({ a: s.pic(n, x, y, 6 - y / 40), x, y, v }));
  const butler = s.pic('butler-h', -520, -60, 14, { scale: 1.35 }), host = s.pic('host-a', -760, -40, 13, { scale: 1.3 }), tea = s.pic('tea', -700, 0, 15, { w: 58 }); let words: Actor[] = [];
  const tell = (t: string): void => { for (const a of words) a.kill(); words = [s.face('tag', 0, -302, 1120, 96, 50), s.text(fold(t, 31, 1040), 0, -301, 31, { color: WHITE, layer: 51, fit: 1060 })]; const w = words; void s.run(0.25, (k) => w.forEach((a) => { if (a.alive) a.alpha = k; })); };
  s.scope.back = () => ctx.goto('map');
  const story = async (): Promise<void> => {
    await s.wait(0.6); void s.run(1.8, (k) => { host.x = -760 + 380 * k; tea.x = host.x + 62; host.y = -40 + Math.abs(Math.sin(k * 18)) * 5; tea.y = 4 + Math.abs(Math.sin(k * 18)) * 5; host.setImage(look(ctx, Math.floor(k * 12) % 2 ? 'host-b' : 'host-a')); }, inOut).then(() => { host.setImage(look(ctx, 'host-a')); host.scaleX = -1.3; tea.x = host.x - 62; });
    tell(s.say('m1')); await next(); tell(s.say('m2')); await next(); butler.setImage(look(ctx, 'butler-lay')); tea.visible = false; host.setImage(look(ctx, 'host-h')); host.scaleX = 1.3; host.x = -590; host.y = 60; host.layer = 5; tell(s.say('m3')); await pull();
    butler.setImage(look(ctx, 'butler-pull')); hear(ctx, 'great'); void s.run(0.62, (k) => cloth.forEach((a, i) => { const x0 = -430 + (i % 10) * 88; a.x = x0 + (-500 - x0) * k; a.scaleX = 1 - 0.75 * k; a.y = -10 - Math.floor(i / 10) * 208 + Math.sin(k * Math.PI) * (i % 2 ? 20 : -20); a.alpha = k > 0.8 ? (1 - k) * 5 : 1; }), (t) => t * t * (2 - t)).then(() => cloth.forEach((a) => a.kill()));
    await s.wait(0.42); for (let i = 0; i < 7; i++) void s.wait(0.12 + i * 0.13).then(() => hear(ctx, i % 3 ? 'pin' : 'post', { volume: 0.8 }));
    await s.run(1.5, (k) => things.forEach((t, i) => { const to = Math.min(560 - (i % 3) * 34, t.x + 420 * t.v); t.a.x = t.x + (to - t.x) * k; t.a.y = t.y + Math.sin(Math.min(1, k * 1.4) * Math.PI) * 16; t.a.angle = Math.sin(k * Math.PI) * 9; }), out);
    hear(ctx, 'bell'); s.fx.burst({ look: 'paper', count: 40, life: [1.6, 2.6], speed: [120, 380], angle: 90, spread: 130, gravity: 240, drag: 1, size: [15, 10], color: ['#e3a83a', '#fff3da', '#c42a31', '#1f7f7c'], pickColor: true, spin: [60, 300], alpha: [1, 1, 0] }, 260, 0);
    butler.setImage(look(ctx, 'butler-a')); await s.wait(1.2); tell(s.say('m4')); await next(); saved.ended = true; saved.done = 10; store(s, saved); ctx.platform.event('level_end', { level: 12, won: true });
    if (first) { tell(s.say('opened')); await next(); } ctx.goto('map', { at: 9 });
  };
  let b: Btn | null = null;
  const next = async (): Promise<void> => { await s.wait(0.5); await new Promise<void>((done) => { b = s.button({ x: 566, y: -190, w: 100, h: 100, icon: 'i-go', id: 'go', layer: 52, go: () => { b?.remove(); done(); } }); s.focus('go'); }); };
  const pull = async (): Promise<void> => { await s.wait(0.3); await new Promise<void>((done) => { const face = s.face('act', 520, -150, 210, 210, 52), pic = s.pic('i-pull', 520, -134, 53, { w: 120 }), t = s.text(s.say('pull'), 520, -204, 30, { font: 'sign', color: WHITE, layer: 54 }); let q = 0; s.each((dt) => { q += dt; if (face.alive) face.scaleX = face.scaleY = 1 + 0.03 * Math.sin(q * 3); }); const h = s.hot({ x: 520, y: -150, w: 210, h: 210, id: 'pull', go: () => { h.dead = true; for (const a of [face, pic, t]) a.kill(); done(); } }); s.focus('pull'); }); };
  void story();
}
