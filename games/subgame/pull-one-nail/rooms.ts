// Pull One Nail, the title, the wall with all pictures, the last page and the workshop of riddles.

import type { Actor, Ctx } from '../../../engine/api/core';
import { CREAM, INK, TOMATO } from './art';
import { Board } from './board';
import { easeBack, H, L, Panel, Stage, W } from './kit';
import { LEVELS } from './levels';
import { music, showHelp, wall } from './pieces';
import { go } from './play';
import { allowance, count, isHung, load, next, open, ropes, spool, store } from './progress';
import { fromCode, loosen, taskOf, toCode, toWord, ways, type Task } from './rules';
import { hear } from './sounds';

// ── Title: a picture that asks for its nail to be pulled ──
export function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx), p = load(ctx), done = count(p);
  s.menu = true; s.first = 'start';
  music(ctx);
  wall(s, done >> 2);
  const name = s.say('title'), size = Math.min(124, 640 / s.wide(name));
  // The letters are nailed to the wall one by one; one hangs loose.
  const letters = s.lang === 'en' ? name.split(' ') : [...name], widths = letters.map((w) => s.wide(w) * size), space = s.lang === 'en' ? size * 0.3 : 0;
  let x = -(widths.reduce((a, w) => a + w, 0) + space * (letters.length - 1)) / 2;
  letters.forEach((w, i) => {
    const loose = i === letters.length - 1, at = x + widths[i] / 2, a = s.sign(at, 560, w, size, loose ? '#e3a834' : CREAM, L.hud);
    x += widths[i] + space;
    a.visible = false;
    void s.run(0.4, (k) => { if (!a.alive) return; a.visible = true; a.scaleX = a.scaleY = Math.max(0.01, easeBack(k)); }, 0.1 + i * 0.09).then(() => { if (loose) void s.run(0.7, (k) => { a.angle = -9 * easeBack(k); a.y = 560 - 12 * k; }, 0.5); });
  });
  s.text(0, 462, s.say('subtitle'), Math.min(32, 640 / s.wide(s.say('subtitle'))), INK, L.hud);
  const b = new Board(s, { y: 330, nails: 2, image: 'pic-' + (done >= LEVELS.length ? 'family' : done ? LEVELS[Math.min(next(p), LEVELS.length - 1)].id : 'cat'), rope: Math.min(p.rope, ropes(p) - 1), gold: done >= LEVELS.length, pillows: -262 });
  b.bare = true;
  b.set(toWord('abAB'));
  // It invites by itself now and then.
  let quiet = 0;
  s.each((dt) => {
    quiet += dt;
    const { input } = ctx, q = input.pointer;
    if (s.covered || b.busy) return;
    if (q.pressed) { const i = b.nailAt(q.x, q.y, 56); if (i >= 0) { quiet = 0; void b.pull(b.gone ^ 1 << i); return; } }
    for (const i of [0, 1]) if (input.pressed('n' + (i + 1))) { quiet = 0; void b.pull(b.gone ^ 1 << i); return; }
    if (b.gone && quiet > 2.2) { quiet = 0; void b.pull(0); } else if (!b.gone && quiet > 7) { quiet = 0; void b.pull(1 + (ctx.time.now % 2 | 0)); }
  });
  s.button(0, -400, 500, 118, done >= LEVELS.length ? s.say('wall') : done ? s.say('goOn', next(p) + 1) : s.say('start'), 'red', L.hud, 'start', () => { if (done >= LEVELS.length) ctx.goto('wall'); else go(ctx, next(p)); });
  if (done && done < LEVELS.length) s.button(-160, -530, 300, 92, s.say('wall'), 'wood', L.hud, 'wall', () => ctx.goto('wall'));
  if (p.ended) s.button(done < LEVELS.length ? 0 : -160, done < LEVELS.length ? -636 : -530, 300, 92, s.say('own'), 'wood', L.hud, 'own', () => ctx.goto('own'));
  s.button(done ? 160 : 0, -530, 300, 92, s.say('help'), 'teal', L.hud, 'help', () => { s.first = 'next'; showHelp(s, () => { s.first = 'start'; }); });
}

// ── The wall: 23 pictures as they hang ──
export function wallScene(ctx: Ctx, data?: { look?: number }): void {
  const s = new Stage(ctx), p = load(ctx);
  s.menu = true; s.first = 'p' + (data?.look ?? next(p));
  music(ctx);
  wall(s, count(p) >> 2);
  s.sign(-110, 642, s.say('wall'), Math.min(54, 400 / s.wide(s.say('wall'))), CREAM, L.hud);
  s.sheet(236, 640, 210, 70, L.hud);
  s.pic('spool', 172, 641, L.hud + 1, 0.9);
  s.text(254, 640, String(spool(p)), 40, INK, L.hud + 1);
  const rope = 'rope-' + Math.min(p.rope, ropes(p) - 1);
  LEVELS.forEach((l, i) => {
    const row = i >> 2, inRow = row === 5 ? 3 : 4, x = ((i % 4) - (inRow - 1) / 2) * 172 + 7 * Math.sin(i * 2.7), y = 484 - row * 176 + 9 * Math.sin(i * 4.1);
    const have = isHung(p, l), can = open(p, i), gold = have && p.used[l.id] <= l.short;
    // Two strands up to a nail.
    for (const d of [-1, 1]) {
      const a = s.ctx.world.spawn({ x: x + d * 24, y: y + 66, image: s.art.need(have ? rope : 'rope-0'), layer: L.wall + 1 });
      a.angle = d * -36; a.scaleX = 5.8; a.scaleY = 0.55; a.visible = have;
    }
    const nail = s.pic('nail-' + (i % 4), x, y + 82, L.wall + 2, 0.44); nail.visible = have;
    const frame = s.pic(gold ? 'frame-gold' : 'frame', x, y, L.wall + 3, 0.55), pic = s.pic(have || can ? 'pic-' + l.id : 'pic-blank', x, y, L.wall + 4, 0.55);
    const all: Actor[] = [frame, pic];
    if (!have) {
      pic.alpha = can ? 0.45 : 0.8; frame.alpha = can ? 1 : 0.55;
      if (!can) all.push(s.pic('lock', x, y - 2, L.wall + 5, 0.8));
      else if (l.own) all.push(s.pic('spool', x - 52, y - 40, L.wall + 5, 0.72), s.text(x - 18, y - 42, String(l.short), 28, CREAM, L.wall + 6));
      else if (i === next(p)) { const h = s.pic('halo', x, y, L.wall + 1, 2.1); s.each(() => { h.alpha = 0.75 + 0.2 * Math.sin(ctx.time.now * 2); }); }
    } else if (l.own) all.push(s.pic('spool', x - 52, y - 40, L.wall + 5, 0.72));
    else for (let k = 0; k < p.hung[l.id]; k++) { const a = s.pic(rope, x - 58 + k * 13, y - 54, L.wall + 6); a.angle = 60; a.scaleX = 2; a.scaleY = 0.9; }
    s.tappable(all, 'p' + i, 154, 124, () => choose(i));
  });
  s.button(-160, -626, 300, 92, s.say('toTitle'), 'wood', L.hud, 'back', () => ctx.goto('title'));
  if (p.ended) s.button(160, -626, 300, 92, s.say('own'), 'red', L.hud, 'own', () => ctx.goto('own'));
  else s.button(160, -626, 300, 92, s.say('help'), 'teal', L.hud, 'help', () => { s.first = 'next'; showHelp(s, () => undefined); });

  const tell = (title: string, text: string): void => {
    hear(ctx, 'nope'); s.first = 'ok';
    const q = new Panel(s, 640, 400, title);
    q.text(0, 10, s.fold(text, 30, 560), 30).button(0, -120, 300, 92, s.say('ok'), 'red', 'ok', () => q.close());
  };
  const choose = (i: number): void => {
    const l = LEVELS[i];
    if (!open(p, i)) { tell(s.say('lockTitle'), s.say('lockText')); return; }
    if (allowance(p, l) < l.short) { tell(s.say('poorTitle'), s.say('poorText', l.short)); return; }
    if (!(l.own && isHung(p, l))) { go(ctx, i); return; }
    s.first = 'again';
    const q = new Panel(s, 620, 470, s.say('used', p.used[l.id]));
    q.button(0, 50, 460, 90, s.say('again'), 'red', 'again', () => go(ctx, i));
    q.button(0, -54, 460, 90, s.say('takeDown'), 'wood', 'down', () => { delete p.hung[l.id]; delete p.used[l.id]; store(ctx, p); ctx.goto('wall', { look: i }); });
    q.text(0, -118, s.say('takeDownNote'), 24, 'center', '#7a675a');
    q.button(0, -178, 220, 76, s.say('back'), 'teal', 'ok', () => q.close());
  };
  if (data?.look !== undefined && !isHung(p, LEVELS[data.look])) choose2(data.look);
  function choose2(i: number): void { const l = LEVELS[i]; if (open(p, i) && allowance(p, l) < l.short) tell(s.say('poorTitle'), s.say('poorText', l.short)); }
}

// ── The end: evening light, the family hangs, the neighbour plays it right ──
export function endScene(ctx: Ctx): void {
  const s = new Stage(ctx), p = load(ctx);
  s.menu = true;
  music(ctx, 'evening');
  wall(s, 5);
  const dusk = ctx.world.spawn({ x: 0, y: 0, layer: L.back + 1, shape: { kind: 'rect', width: W + 80, height: H + 80, color: '#e08a3a' } });
  dusk.alpha = 0;
  void s.run(4, (k) => { dusk.alpha = 0.26 * k; });
  const b = new Board(s, { y: 400, nails: 4, image: 'pic-family', gold: true, rope: ropes(p) - 1, pillows: -160 });
  b.bare = true;
  b.set(toWord(LEVELS[22].way));
  const people = ['landlady', 'grandma', 'girl', 'grandpa', 'pianist', 'carpenter', 'neighbour'];
  people.forEach((g, i) => {
    const a = s.pic(`guest-${g}-glad`, (i - 3) * 100, -760, L.hud + (i % 2), 0.74), y = -318 - (i % 2) * 26;
    void s.run(0.6, (k) => { a.y = -760 + (y + 760) * easeBack(k); }, 0.6 + i * 0.22);
  });
  const lines = [1, 2, 3].map((n) => { const a = s.text(0, -430 - (n - 1) * 56, s.say('end' + n), Math.min(32, 640 / s.wide(s.say('end' + n))), CREAM, L.hud + 4); a.alpha = 0; return a; });
  lines.forEach((a, i) => { void s.run(0.8, (k) => { a.alpha = k; }, 2.6 + i * 2.2); });
  void s.wait(1.2).then(async () => {
    // Everybody may pull once.
    for (const m of [1, 2, 4, 8]) { await b.pull(m); await s.wait(0.5); }
    await b.pull(0);
    for (let i = 0; i < 4; i++) { s.fx.burst({ look: 'star', count: 12, life: [1, 1.8], speed: [80, 240], angle: 90, spread: 160, gravity: 200, drag: 1.4, area: 200, size: [26, 6], color: ['#fff2b8', '#e3a834'] }, (i - 1.5) * 140, 180); await s.wait(0.25); }
  });
  void s.wait(3.4).then(() => { hear(ctx, 'end'); s.first = 'end'; s.button(0, -628, 440, 100, s.say('endButton'), 'red', L.hud + 5, 'end', () => { music(ctx); ctx.goto('wall'); }); });
}

// ── The workshop: any winding is a riddle ──
export function ownScene(ctx: Ctx): void {
  const s = new Stage(ctx), p = load(ctx), Y = 160;
  music(ctx);
  wall(s, 1);
  let nails = 3, b!: Board, cards: Actor[] = [], chips: Actor[] = [], busy = false, grab: { x: number; y: number; touch: boolean } | null = null;
  s.button(-306, 640, 84, 84, '', 'wood', L.hud, 'pause', () => pause(), 'i-pause');
  s.sign(40, 642, s.say('own'), Math.min(52, 480 / s.wide(s.say('own'))), CREAM, L.hud);
  s.sheet(0, 560, 650, 62, L.hud);
  s.text(0, 560, s.say('ownNote'), Math.min(28, 600 / s.wide(s.say('ownNote'))), INK, L.hud + 1);
  const show = (): void => {
    for (const a of [...cards, ...chips]) a.kill();
    const all = ways(nails), t: Task = taskOf(nails, b.word), per = Math.min(7, all.length), rows = Math.ceil(all.length / per);
    cards = !loosen(b.word).length ? [] : all.map((m, i) => { const a = ctx.world.spawn({ x: (i % per - (per - 1) / 2) * 98, y: rows > 1 ? 474 - (i / per | 0) * 87 : 440, image: s.art.card(t, m), layer: L.hud }); return a; });
    const gap = Math.min(50, 660 / Math.max(1, b.word.length));
    chips = b.word.map((v, i) => s.pic(`step-${Math.abs(v) - 1}${v > 0 ? 'r' : 'l'}`, (i - (b.word.length - 1) / 2) * gap, -474, L.hud, Math.min(1, gap / 42)));
  };
  const build = (n: number): void => {
    if (b) b.kill();
    nails = n;
    b = new Board(s, { y: Y, nails: n, image: 'pic-blank', rope: Math.min(p.rope, ropes(p) - 1), pillows: -380 });
    b.limit = 16; b.onStep = show; b.onStop = () => hear(ctx, 'nope');
    show();
  };
  build(3);
  [2, 3, 4].forEach((n, i) => s.button(-290 + i * 86, -558, 78, 70, String(n), 'plum', L.hud, 'nails' + n, () => { if (!b.busy) build(n); }));
  s.button(170, -558, 300, 74, s.say('enter'), 'teal', L.hud, 'enter', () => enter());
  s.button(0, -644, 440, 88, s.say('makeCode'), 'red', L.hud, 'make', () => make());
  const back = (q: Panel) => (): void => { q.close(); busy = false; };
  const pause = (): void => {
    if (busy || s.covered) return;
    busy = true; grab = null; b.held = false; ctx.platform.mayLeave(true); s.first = 'resume';
    const q = new Panel(s, 580, 470, s.say('paused'));
    q.button(0, 50, 420, 92, s.say('resume'), 'red', 'resume', () => { back(q)(); ctx.platform.mayLeave(false); });
    q.button(0, -56, 420, 84, s.say('wall'), 'wood', 'wall', () => ctx.goto('wall')).button(0, -156, 420, 84, s.say('toTitle'), 'wood', 'title', () => ctx.goto('title'));
  };
  const make = (): void => {
    if (busy) return;
    if (!b.word.length) { hear(ctx, 'nope'); return; }
    busy = true; hear(ctx, 'gift'); s.first = 'ok';
    const t = taskOf(nails, b.word), code = toCode(t, b.word.length), q = new Panel(s, 640, 500, s.say('code'));
    q.add(s.sign(0, 50, code.slice(0, 3) + ' ' + code.slice(3), 92, TOMATO, L.panel + 1));
    q.text(0, -46, s.say('codeNote'), Math.min(27, 570 / s.wide(s.say('codeNote'))), 'center', '#7a675a');
    q.button(-145, -156, 270, 92, s.say('play'), 'teal', 'play', () => ctx.goto('play', { friend: { task: t, length: b.word.length } })).button(145, -156, 270, 92, s.say('ok'), 'red', 'ok', back(q));
    ctx.platform.event('riddle_made', { nails: nails, steps: b.word.length });
  };
  const enter = (): void => {
    if (busy) return;
    busy = true; s.first = 'play';
    const q = new Panel(s, 640, 470, s.say('enter'), 120), say = s.text(0, 40 + 28, '', 28, TOMATO, L.panel + 2);
    q.add(say);
    const field = ctx.ui.input({ anchor: 'center', dy: 150, width: 400, height: 84, size: 44, max: 8, placeholder: s.say('enterNote'), color: INK, background: '#fffaf0', onEnter: () => take() });
    const take = (): void => { const f = fromCode(field.value); if (!f) { hear(ctx, 'nope'); say.setText(s.say('badCode')); return; } field.remove(); ctx.goto('play', { friend: f }); };
    q.button(-145, -30, 270, 92, s.say('back'), 'wood', 'ok', () => { field.remove(); back(q)(); }).button(145, -30, 270, 92, s.say('play'), 'red', 'play', take);
  };
  s.each((dt) => {
    if (busy || s.covered) return;
    const { input } = ctx, q = input.pointer;
    if (q.pressed && !b.busy) {
      const touch = input.device === 'touch';
      if (!b.pulled && b.nearBead(q.x, q.y, touch ? 62 : 46)) { grab = { x: b.head[0] - q.x, y: b.head[1] + Y - q.y, touch: touch }; b.held = true; }
      else { const i = b.nailAt(q.x, q.y); if (i >= 0 && b.word.length) { void b.pull(b.gone ^ 1 << i); return; } }
    }
    if (grab) {
      if (q.down) { const k = Math.min(1, dt * 9); grab.x -= grab.x * k; grab.y += ((grab.touch ? 58 : 0) - grab.y) * k; b.moveTo(q.x + grab.x, q.y + grab.y - Y); } else { grab = null; b.held = false; void b.settle(); }
      return;
    }
    if (b.busy) return;
    for (let i = 0; i < nails; i++) if (input.pressed('n' + (i + 1)) && b.word.length) { void b.pull(b.gone ^ 1 << i); return; }
    if (input.pressed('ok')) { make(); return; }
    if (input.pressed('hint')) { enter(); return; }
    if (input.pressed('pull')) { build(nails === 4 ? 2 : nails + 1); return; }
    if (input.pressed('back')) { if (b.pulled) void b.pull(0); else void b.undo(); return; }
    if (s.dx && !b.pulled) void b.hop(s.dx, input.stick('move').y < -0.4);
  });

}
