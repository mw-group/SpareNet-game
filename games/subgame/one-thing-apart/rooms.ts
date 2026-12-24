// One Thing Apart, the title, the town with its seven streets, the tune book, the last night, and a parade of one's own.

import type { Actor, Ctx } from '../../../engine/api/core';
import { CORAL, NAVY, SUN, WHITE } from './art';
import { clamp, easeBack, L, NAVY_SOFT, Panel, Stage } from './kit';
import { Figure } from './men';
import { PARADES, paradeOf, TOLLS } from './parades';
import { showHelp } from './pieces';
import { begin } from './play';
import { coins, load, marched, next, passed, store } from './progress';
import { complete, differ, fromCode, man, toCode, type Man, type Parade } from './rules';
import { hear, music } from './sounds';
import { bar, BAR, BEAT, Player } from './tune';
import { STREETS, TALK } from './words';

/** A line that walks by for ever, one thing changing from one to the next. */
const WALK = ['2000', '2100', '2110', '1110', '1112', '1212', '1222', '0222', '0220', '0020', '0021', '2021', '2001'].map(man);
const purse = (s: Stage, x: number, y: number): Actor => { s.sheet(x, y, 190, 72, L.hud); s.pic('coin', x - 58, y, L.hud + 1, 1.1); return s.text(x + 24, y, String(coins(load(s.ctx))), 38, NAVY, L.hud + 1); };

export function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx), p = load(ctx), to = next(p), begun = Object.keys(p.done).length > 0;
  s.menu = true; s.first = 'start';
  music(ctx);
  s.pic('bg-title', 0, 0, L.back);
  const name = s.say('title'), size = Math.min(168, 1240 / s.wide(name));
  // The letters stand like a parade themselves: every other one a step higher.
  const parts = s.lang === 'en' ? name.split(' ') : [...name], wides = parts.map((w) => s.wide(w) * size + (s.lang === 'en' ? size * 0.26 : 6));
  let x = -wides.reduce((a, w) => a + w, 0) / 2;
  parts.forEach((w, i) => { const at = x + wides[i] / 2, y = 246 + (i % 2 ? 9 : -9), a = s.sign(at, y, w, size, i === parts.length - 1 ? SUN : WHITE, L.hud, '#0d5f5b'); x += wides[i]; a.visible = false; void s.run(0.45, (k) => { a.visible = true; a.y = y + 90 * (1 - easeBack(k)); a.alpha = Math.min(1, k * 3); }, 0.08 + i * 0.09); });
  const sub = s.say('subtitle'), sz = Math.min(38, 900 / s.wide(sub));
  s.sheet(0, 122, s.wide(sub) * sz + 80, 66, L.hud, NAVY); s.text(0, 123, sub, sz, WHITE, L.hud + 1);
  const men = WALK.map((m, i) => new Figure(s, m, i * 124 - 760, -306, 1.12));
  s.each((dt) => men.forEach((f, i) => { f.x -= 34 * dt; if (f.x < -800) f.x += WALK.length * 124; f.tx = f.x; f.lift = 7 * Math.abs(Math.sin(ctx.time.now * 4.4 + (i % 2) * 0.5)); f.tick(dt); }));
  s.button(0, 12, 460, 108, begun ? (to < 0 ? s.say('town') : s.say('goOn')) : s.say('start'), 'red', L.hud, 'start', () => { if (to < 0) ctx.goto('town'); else begin(ctx, to); });
  const more: [string, string][] = begun ? [['town', 'blue'], ['book', 'teal'], ...(p.ended ? [['own', 'sun'] as [string, string]] : []), ['help', 'dark']] : [['help', 'dark']];
  more.forEach(([k, c], i) => s.button((i - (more.length - 1) / 2) * 290, -94, 270, 82, s.say(k), c, L.hud, k, () => { if (k === 'help') { s.first = 'next'; showHelp(s, () => { s.first = 'start'; }); } else ctx.goto(k); }));
}

export function townScene(ctx: Ctx, data?: { look?: number }): void {
  const s = new Stage(ctx), p = load(ctx), to = next(p, (data?.look ?? 0) * 4 - 1);
  s.menu = true; s.first = to < 0 ? 'p0' : 'p' + to;
  music(ctx);
  s.pic('bg-town', 0, 0, L.back);
  s.button(-640, 340, 84, 78, '', 'dark', L.hud, 'back', () => ctx.goto('title'), 'i-back');
  s.sign(0, 340, s.say('town'), 62, NAVY, L.hud);
  purse(s, 584, 340);
  TOLLS.forEach((toll, i) => {
    const x = (i % 4 - 1.5) * 340, y = i < 4 ? 132 : -196, open = p.open.includes(i), name = s.pick(STREETS[i]), good = marched(p, i) >= 3;
    s.sheet(x, y, 324, 304, L.men, open ? WHITE : '#f3dfae');
    s.sign(x, y + 116, name, Math.min(38, 270 / s.wide(name)), good ? '#16857f' : open ? NAVY : NAVY_SOFT, L.men + 1);
    const who = s.pic('keeper-' + i, x - (open ? 104 : 92), y - 30, L.men + 1, open ? 0.72 : 0.8);
    s.each(() => { who.scaleY = who.scaleX * (1 + 0.012 * Math.sin(ctx.time.now * 2 + i)); });
    if (good) s.pic('tick', x - 138, y + 116, L.men + 1, 0.8);
    if (open) for (let k = 0; k < 4; k++) {
      const n = i * 4 + k, done = p.done[n] !== undefined, u = x + 14 + (k % 2) * 96, v = y + 32 - (k >> 1) * 96, all = s.button(u, v, 88, 86, String(k + 1), done ? 'teal' : n === to ? 'red' : 'blue', L.men + 1, 'p' + n, () => begin(ctx, n));
      // A star when every tune of a parade is in the book.
      if (done && (p.tunes[n]?.length ?? 0) >= Math.min(6, PARADES[n].tunes)) all.push(s.pic('star', u + 36, v + 34, L.men + 2, 0.72));
    } else {
      s.pic('lock', x + 76, y + 40, L.men + 1, 1.05);
      s.button(x + 72, y - 60, 156, 88, String(toll), coins(p) >= toll ? 'red' : 'dark', L.men + 1, 'open' + i, () => ask(i, toll), 'coin');
    }
  });
  const side = 1.5 * 340;
  s.button(side, -120, 300, 92, s.say('book'), 'teal', L.men, 'book', () => ctx.goto('book'));
  s.button(side, -226, 300, 92, p.ended ? s.say('own') : s.say('help'), 'blue', L.men, p.ended ? 'own' : 'help', () => { if (p.ended) ctx.goto('own'); else { s.first = 'next'; showHelp(s, () => undefined); } });
  s.sheet(side, -314, 300, 60, L.men, NAVY); s.text(side, -313, `${passed(p)} / 7`, 34, WHITE, L.men + 1);
  const ask = (i: number, toll: number): void => {
    const can = coins(p) >= toll, q = new Panel(s, 820, 440, s.pick(STREETS[i])); s.first = can ? 'clear' : 'ok';
    q.add(s.pic('keeper-' + i, -290, 20, L.panel + 1, 1.05)); q.text(90, 40, s.fold(s.pick(TALK[i][0]), 34, 520), 34);
    q.button(-215, -146, 260, 92, s.say('back'), 'dark', 'ok', () => q.close());
    const t = can ? s.say('clear') : s.say('poor', toll - coins(p));
    q.button(140, -146, 420, 92, t, can ? 'red' : 'dark', 'clear', () => { if (!can) { hear(ctx, 'nope'); return; } p.open.push(i); store(ctx, p); hear(ctx, 'buy'); ctx.platform.event('street_open', { street: i + 1 }); ctx.goto('town', { look: i }); });
  };
}

export function bookScene(ctx: Ctx, data?: { look?: number }): void {
  const s = new Stage(ctx), p = load(ctx), list = PARADES.map((_r, i) => i).filter((i) => p.tunes[i]);
  s.menu = true;
  music(ctx);
  s.pic('bg-town', 0, 0, L.back);
  s.button(-640, 340, 84, 78, '', 'dark', L.hud, 'back', () => ctx.goto('town'), 'i-back');
  s.sign(0, 340, s.say('book'), 62, NAVY, L.hud);
  s.sheet(0, -30, 1340, 640, L.men);
  if (!list.length) { s.text(0, 0, s.say('noTune'), 38, NAVY, L.men + 1); return; }
  let page = clamp(Math.floor(Math.max(0, list.indexOf(data?.look ?? list[0])) / 4), 0, 99), things: Actor[] = [];
  const show = (): void => {
    for (const a of things) if (a.alive) a.kill();
    things = []; s.first = 'hear' + list[page * 4];
    list.slice(page * 4, page * 4 + 4).forEach((n, k) => {
      const y = 206 - k * 146, r = paradeOf(n), line = p.tunes[n][0], name = `${s.pick(STREETS[n >> 2])} ${n % 4 + 1}`, pitch = Math.min(46, 740 / line.length);
      things.push(s.sign(-500, y + 22, name, Math.min(34, 270 / s.wide(name)), NAVY, L.men + 1), s.text(-500, y - 24, `${p.tunes[n].length} / ${Math.min(6, PARADES[n].tunes)}`, 30, NAVY_SOFT, L.men + 1));
      line.forEach((m, i) => { const f = new Figure(s, r.men[m], -330 + i * pitch, y - 44, 0.58); f.layer = L.men + 1; f.tick(0); things.push(...f.parts); });
      things.push(...s.button(560, y, 170, 92, s.say('hear'), 'red', L.men + 1, 'hear' + n, () => ctx.goto('play', { parade: n, listen: line })));
      if (p.tunes[n].length > 1) things.push(...s.button(452, y, 40, 92, '', 'teal', L.men + 1, 'turn' + n, () => { p.tunes[n].push(p.tunes[n].shift()!); store(ctx, p); show(); }, 'i-next'));
      if (k) things.push(ctx.world.spawn({ x: 0, y: y + 73, layer: L.men + 1, shape: { kind: 'rect', width: 1240, height: 3, color: '#c9ebe8' } }));
    });
    const pages = Math.ceil(list.length / 4);
    if (pages > 1) { things.push(s.text(430, 340, `${page + 1} / ${pages}`, 34, NAVY, L.hud)); things.push(...s.button(340, 340, 84, 78, '', 'blue', L.hud, 'prev', () => { page = (page + pages - 1) % pages; show(); }, 'i-back'), ...s.button(520, 340, 84, 78, '', 'blue', L.hud, 'more', () => { page = (page + 1) % pages; show(); }, 'i-next')); }
  };
  show();
}

export function endScene(ctx: Ctx): void {
  const s = new Stage(ctx), player = new Player(ctx);
  s.menu = true;
  music(ctx, false);
  s.pic('bg-night', 0, 0, L.back); s.pic('street-6', 0, -70, L.back + 1);
  const men = WALK.map((m, i) => new Figure(s, m, 760 + i * 124, -318, 1.12));
  [0, 1, 2, 3, 4, 5, 6].forEach((i) => { const a = s.pic('keeper-' + i, (i - 3) * 196, -108, L.back + 2, 0.92); s.each(() => { a.angle = 2.5 * Math.sin(ctx.time.now * Math.PI / BEAT / 4 + i); a.y = -108 + 5 * Math.abs(Math.sin(ctx.time.now * Math.PI / BEAT / 2 + i)); }); });
  // One bar of every street, over and over, as they walk by.
  let t = -0.8, at = -1;
  s.each((dt) => {
    t += dt; const now = Math.floor(t / BAR);
    if (now > at && now >= 0) { at = now; player.start(bar(WALK[at % WALK.length], at, at >> 1, 0).map((n) => ({ ...n, volume: n.volume * 0.8 }))); }
    if (at >= 0) for (const n of player.tick(t - at * BAR)) if (/drum|flute|squeeze/.test(n.name)) men[at % men.length].hop = 0.26;
    men.forEach((f, i) => { f.x -= 91 * dt; if (f.x < -800) f.x += WALK.length * 124; f.tx = f.x; f.lift = 7 * Math.abs(Math.sin(t / BEAT * Math.PI)) * (i % 2 ? 1 : 0.8); f.tick(dt); });
  });
  [1, 2, 3].forEach((n) => { const v = s.say('end' + n), a = s.sign(0, 322 - (n - 1) * 68, v, Math.min(50, 1200 / s.wide(v)), n === 3 ? SUN : WHITE, L.hud, '#151a45'); a.alpha = 0; void s.run(0.8, (k) => { a.alpha = k; }, 0.8 + (n - 1) * 2.2); });
  for (let i = 0; i < 5; i++) void s.wait(1.2 + i * 1.4).then(() => { s.fx.burst({ image: s.art.need('confetti-' + i), count: 26, life: [1.8, 3], speed: [80, 300], angle: 90, spread: 360, gravity: 200, size: [22, 16] }, (i - 2) * 250, 180); });
  void s.wait(6.6).then(() => { s.first = 'end'; s.button(500, 60, 300, 100, s.say('endButton'), 'red', L.hud, 'end', () => { music(ctx); ctx.goto('town'); }); });
  ctx.platform.event('game_end', { parades: Object.keys(load(ctx).done).length });
}

// ── My own parade: whoever joins changes one thing, so it can always be walked ──
export function ownScene(ctx: Ctx): void {
  const s = new Stage(ctx);
  s.menu = true; s.first = 'c0';
  music(ctx);
  s.pic('bg-play', 0, 0, L.back); s.pic('street-6', 0, 320, L.back + 1);
  let line: Man[] = [man('0002')], ring = false, men: Figure[] = [], things: Actor[] = [];
  s.button(-640, 340, 84, 78, '', 'dark', L.hud, 'back', () => ctx.goto('town'), 'i-back');
  const plate = s.say('ownNote'); s.sheet(-40, 340, 900, 72, L.hud); s.text(-40, 341, plate, Math.min(34, 840 / s.wide(plate)), NAVY, L.hud + 1);
  s.button(560, 340, 250, 80, s.say('enter'), 'teal', L.hud, 'enter', () => enter());
  s.each((dt) => men.forEach((f) => f.tick(dt)));
  const codeOf = (m: Man): string => m.look.join(''), parade = (): Parade => ({ men: line, first: -1, last: -1, ring: ring }), closes = (): boolean => line.length > 3 && differ(line[line.length - 1], line[0]).length === 1;
  /** Middle of what is seen on the sheet of each part. */
  const OFF = [[0, 58], [0, -40], [0, -34], [42, -66]], NAMES = ['hat', 'body', 'tool', 'pet'];
  const show = (): void => {
    for (const a of things) if (a.alive) a.kill();
    things = [];
    const n = line.length, pitch = Math.min(112, 1290 / n), k = clamp(pitch / 92, 0.76, 1.04);
    while (men.length > n) men.pop()!.kill();
    line.forEach((m, i) => { const x = (i - (n - 1) / 2) * pitch; if (men[i] && codeOf(men[i].m) !== codeOf(m)) { men[i].kill(); men[i] = undefined as never; } men[i] ??= new Figure(s, m, x + 200, 24, k); men[i].to(x, 24, k); if (i) things.push(s.pic('link-' + differ(line[i - 1], m)[0], x - pitch / 2, 14, L.link, Math.min(0.9, pitch / 84))); });
    if (n > 1) men[n - 1].hop = 0.28;
    // Two choices for each of the four things.
    const last = line[n - 1];
    for (let t = 0; t < 4; t++) [1, 2].forEach((d, j) => {
      const v = (last.look[t] + d) % 3, look = last.look.slice(); look[t] = v;
      const used = n > 1 || line.length ? line.some((m) => codeOf(m) === look.join('')) : false, x = (t - 1.5) * 330 + (j - 0.5) * 150, y = -150, tile = s.sheet(x, y, 138, 142, L.hud, used || n >= 20 ? '#e8c0b4' : WHITE), part = s.pic(`${NAMES[t]}-${v}`, x - OFF[t][0] * 1.15, y - OFF[t][1] * 1.15, L.hud + 1, 1.15);
      if (used || n >= 20) part.alpha = 0.3;
      things.push(...s.tappable([tile, part], 'c' + (t * 2 + j), 138, 142, () => { if (used || line.length >= 20) { hear(ctx, 'nope'); return; } hear(ctx, 'put'); ctx.audio.play(['n-drum', 'n-flute', 'n-squeeze'][look[2]], { rate: 1.26, volume: 0.35 }); line.push({ look: look }); if (!closes()) ring = false; s.first = 'c' + (t * 2 + j); show(); }));
    });
    // Before anybody follows, the first one changes instead of a second joining.
    things.push(...s.button(-560, -312, 150, 92, '', n > 1 ? 'blue' : 'dark', L.hud, 'undo', () => { if (line.length > 1) { line.pop(); if (!closes()) ring = false; hear(ctx, 'lift'); } else { const m = line[0].look, c = (m[0] * 27 + m[1] * 9 + m[2] * 3 + m[3] + 31) % 81; line = [{ look: [c / 27 | 0, (c / 9 | 0) % 3, (c / 3 | 0) % 3, c % 3] }]; hear(ctx, 'page'); } s.first = 'undo'; show(); }, 'i-undo'));
    things.push(s.sheet(-420, -312, 110, 80, L.hud, NAVY), s.text(-420, -311, String(n), 42, WHITE, L.hud + 1));
    things.push(...s.button(-140, -312, 380, 92, s.say('ringable'), closes() ? (ring ? 'red' : 'blue') : 'dark', L.hud, 'ring', () => { if (!closes()) { hear(ctx, 'nope'); return; } ring = !ring; s.first = 'ring'; show(); }));
    things.push(...s.button(350, -312, 520, 100, s.say('makeCode'), n > 3 ? 'red' : 'dark', L.hud, 'make', () => make()));
  };
  const make = (): void => {
    const p = parade();
    if (line.length < 4 || !complete(p, line.map((_m, i) => i))) { hear(ctx, 'nope'); return; }
    const code = toCode(p), q = new Panel(s, 940, 460, s.say('code')); s.first = 'ok'; hear(ctx, 'buy');
    q.add(s.sign(0, 34, (code.match(/.{6}/g) ?? []).join(' '), 68, CORAL, L.panel + 1));
    q.button(-160, -140, 290, 96, s.say('play'), 'blue', 'play', () => ctx.goto('play', { friend: fromCode(code)! })).button(160, -140, 290, 96, s.say('ok'), 'red', 'ok', () => q.close());
    ctx.platform.event('parade_made', { men: line.length, ring: ring });
  };
  const enter = (): void => {
    const q = new Panel(s, 820, 420, s.say('enter'), 90), note = s.text(0, 20, '', 32, CORAL, L.panel + 2); s.first = 'play';
    q.add(note);
    const field = ctx.ui.input({ anchor: 'center', dy: 108, width: 640, height: 88, size: 42, max: 22, placeholder: s.say('enterNote'), color: NAVY, background: '#c9ebe8', onEnter: () => take() });
    const take = (): void => { const f = fromCode(field.value); if (!f) { hear(ctx, 'nope'); note.setText(s.say('badCode')); return; } field.remove(); ctx.goto('play', { friend: f }); };
    q.button(-160, -56, 290, 92, s.say('back'), 'dark', 'ok', () => { field.remove(); q.close(); }).button(160, -56, 290, 92, s.say('play'), 'red', 'play', take);
  };
  show();
}
