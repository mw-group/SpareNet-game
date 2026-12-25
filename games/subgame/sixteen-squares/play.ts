// Sixteen Squares of Me, one walk: hands, falls, flags, the people beside the way, and coming home.
import type { Actor, Ctx } from '../../../engine/api/core';
import { AREAS, CREAM, INK, ME, MINT, PEOPLE, RED, type Pose } from './art';
import { clamp, easeBack, easeInOut, easeOut, L, mix, Panel, Stage } from './kit';
import { area, BEST, LEVELS } from './levels';
import { doorAt, done, finished, home, load, loose, store } from './progress';
import { build, high, STEP, tall, Walk, wide, type Item } from './run';
import { hear, music, pitch } from './sounds';
import { C, FEET, LOW, View } from './view';
import { NAMES, PLACES, TALK } from './words';

export interface Go { k?: number; mode?: 'little' | 'own'; own?: number; items?: Item[]; again?: boolean }

export function playScene(ctx: Ctx, data?: Go): void {
  const s = new Stage(ctx), p = load(ctx), own = data?.mode === 'own' ? data.own ?? 0 : -1, little = data?.mode === 'little', k = own >= 0 ? -1 : clamp(data?.k ?? Math.min(19, done(p)), 0, 19), items = own >= 0 ? p.own[own].items : LEVELS[k], best = k >= 0 ? BEST[k] : null, from = little && best ? best.least : 16;
  const course = build(items), w = new Walk(course, from), v = new View(s, course, own >= 0 ? own : area(k)), half = (): number => ctx.screen.full.width / 2, top = ctx.screen.full.height / 2, safe = ctx.screen.safe; music(ctx, 'road', 0.3); for (const n of ['crumb', 'drop', 'puff']) s.art.need(n);
  for (let n = 2; n <= from; n++) s.art.need('me-' + n + '-stand');

  // ── The one who walks ──
  const me = s.pic(`me-${from}-stand`, 0, 0, L.map + 8); let squash = 0, wasX = w.x, wasY = w.y, acc = 0, wantJump = false, wantDrop = false, shake = 0, base = 0, camX = w.x + 8, held = false, live = false, falls = 0, atFlag = -1, stride = 0;
  const pose = (): Pose => w.brace && w.ground ? 'brace' : !w.ground ? w.vy > 0 ? 'up' : 'down' : w.vx ? Math.floor(stride) % 2 ? 'walk0' : 'walk1' : 'stand';
  me.state.walk = w;
  const stones = new Map<object, Actor>();

  // ── What is fixed to the screen ──
  s.button(-half() + 66 + safe.left, top - 60 - safe.top, 88, 84, '', 'dark', L.hud, 'pause', () => { if (live) pause(); }, 'i-pause');
  const rx = half() - 100 - safe.right, ty = top - 58 - safe.top; s.sheet(rx, ty, 168, 76, L.hud); s.pic('stone', rx - 44, ty, L.hud + 1, 1.5); const count = s.sign(rx + 28, ty, String(w.n), 50, INK, L.hud + 1); let shown = w.n;
  const clock = finished(p) ? s.text(rx, ty - 62, '', 28, INK, L.hud + 1) : null;
  let note: Actor[] = [], noted = ''; const tell = (text: string, color = INK): void => { if (text === noted) return; noted = text; for (const a of note) a.kill(); note = []; if (!text) return; const z = 32, l = s.fold(text, z, 1000), n = l.split('\n'), W = Math.max(...n.map((q) => s.wide(q))) * z + 60, H = n.length * 44 + 26; note = [s.sheet(0, top - 66 - safe.top - (n.length - 1) * 22, W, H, L.hud), s.text(0, top - 66 - safe.top - (n.length - 1) * 22, l, z, color, L.hud + 1)]; };
  // Buttons for thumbs
  const pads = [-1, 1, 2, 3].map((q) => { const x = q < 2 ? -half() + safe.left + (q < 0 ? 100 : 256) : half() - safe.right - (q === 2 ? 108 : 270), y = -top + 96 + safe.bottom + (q === 3 ? -14 : 0), z = q === 2 ? 168 : q === 3 ? 124 : 144, a = ctx.world.spawn({ x: x, y: y, layer: L.hud, image: s.art.button(z, z, q === 2 ? 'red' : q === 3 ? 'gold' : 'blue') }), i = s.pic(['i-left', '', 'i-right', 'i-jump', 'i-drop'][q + 1], x, y + 6, L.hud + 1, q === 3 ? 1 : 1.3); a.alpha = 0.86; return { q: q, x: x, y: y, z: z, a: a, i: i }; });
  let thumb = 0; const canDrop = k < 0 || k > 3 || little; const hands = (): { x: number } => {
    const { input } = ctx, m = input.stick('move'); let x = Math.abs(m.x) > 0.35 ? Math.sign(m.x) : 0; if (input.pressed('ok') || s.dy > 0) wantJump = true; if (input.pressed('drop') || s.dy < 0) wantDrop = true;
    const on = input.device === 'touch'; thumb = 0; for (const b of pads) { b.a.visible = b.i.visible = on && (b.q !== 3 || canDrop); } if (on) for (const f of input.pointers) { if (f.y > top - 130) continue; if (f.down && f.x < -half() + 380 + safe.left) thumb = f.x < (pads[0].x + pads[1].x) / 2 ? -1 : 1; else if (f.pressed && f.x > 0) { if (canDrop && Math.abs(f.x - pads[3].x) < 74 && Math.abs(f.y - pads[3].y) < 84) wantDrop = true; else wantJump = true; } }
    if (thumb) x = thumb; for (const b of pads) { const hot = b.q === thumb; b.a.scaleX = b.a.scaleY = hot ? 0.94 : 1; } return { x: x };
  };

  // ── People beside the way ──
  let bubble: Actor[] = []; const talk = (who: number, x: number, y: number, line: string, face = true): void => { hush(); const n = 'p-' + PEOPLE[who], tallness = [48, 20, 34, 36, 36][who], f = face ? v.put(s.pic(n, 0, 0, L.map + 4), x, y + tallness / 2 * 4 / C - 0.1) : null, z = 31, l = s.fold(line, z, 620), r = l.split('\n'), W = Math.max(...r.map((q) => s.wide(q))) * z + 56, H = r.length * 42 + 30, Y = y + tallness * 4 / C + 1.4 + H / 2 / C; bubble = [v.put(s.sheet(0, 0, W, H, L.map + 12), x, Y), v.put(s.text(0, 0, l, z, INK, L.map + 13), x, Y)]; if (f) bubble.push(f); }; const hush = (): void => { for (const a of bubble) if (a.alive) a.kill(); bubble = []; };
  const person = k >= 0 && !little ? TALK[k] : undefined; if (person) talk(person[0], 10.2, 0, s.pick(person[1]));

  // ── News ──
  const pop = (image: string, n: number, x: number, y: number, speed = 130, g = -300, color?: string): void => { const [X, Y] = v.at(x, y); s.fx.burst({ image: image, count: n, speed: speed, life: 0.5, size: 1.6, gravity: g, ...(color ? { color: color } : {}) }, X, Y); };
  const news = (): void => { for (const e of w.news.splice(0)) {
    if (e.what === 'jump') { hear(ctx, 'jump', { rate: 1.35 - e.n * 0.03 }); squash = 0.12; pop('puff', 3, e.x, e.y, 70, 0); } else if (e.what === 'step') { hear(ctx, 'step', { rate: pitch(e.n), volume: 0.9 }); squash = 0.16; pop('crumb', 5, e.x, e.y); } else if (e.what === 'land') { hear(ctx, 'land', { volume: 0.5, rate: 1.4 - e.n * 0.035 }); squash = -0.14; } else if (e.what === 'drop') { hear(ctx, 'drop', { rate: pitch(e.n) * 0.8 }); const [X, Y] = v.at(e.x, e.y), a = s.pic('stone', X, Y + 60, L.map + 9), d = -w.face * 90, cx = v.cx; void s.run(0.45, (q) => { a.x = X + d * q + (cx - v.cx) * C; a.y = Y + 60 + 60 * Math.sin(q * Math.PI) - 48 * q; a.angle = -d * q * 2; a.alpha = q > 0.8 ? (1 - q) * 5 : 1; }).then(() => a.kill()); } else if (e.what === 'pick') { hear(ctx, 'pick', { rate: pitch(e.n) * 1.4 }); squash = 0.1; } else if (e.what === 'blown') { hear(ctx, 'blown'); shake = 1; } else if (e.what === 'flag') { hear(ctx, 'flag'); falls = 0; atFlag = w.flag; const f = v.flags[w.flag]; void s.run(0.3, (q) => { f.scaleX = f.scaleY = 1 + 0.25 * Math.sin(q * Math.PI); }); } else if (e.what === 'walk') hear(ctx, 'walk' + v.area, { volume: 0.35, rate: 1.25 - e.n * 0.03 }); else if (e.what === 'fall') void fall(); else if (e.what === 'goal') void arrive();
  } };
  async function fall(): Promise<void> {
    live = false; falls++; hear(ctx, 'fall', { volume: 0.7 }); pop('drop', 12, w.x, w.y + 2, 260, -500); me.visible = false; await s.wait(0.45); w.again(); wasX = w.x; wasY = w.y; me.visible = true; live = true; pop('puff', 6, w.x, w.y + 1.5, 90, 0);
    course.bits.forEach((_, i) => { v.bits[i].visible = !w.taken.has(i); }); const i = w.flag >= 0 ? course.flags[w.flag].after : 0, need = best?.need[i] ?? 0, lost = k >= 0 && falls >= 2 && w.n < need;
    if (w.flag >= 0 && lost) v.flags[w.flag].setImage(s.art.need('flag-1'));
    if (lost) { talk(1, w.x + 5, w.y, s.say('hintLost')); if (!redo.length) redo = s.button(0, -top + 90 + safe.bottom, 380, 104, s.say('again'), 'green', L.hud, 'again', again); return; }
    if (falls >= 10 && !w.lent && w.n < 16) { w.lend(); hear(ctx, 'pick'); talk(1, w.x + 4, w.y, s.say('lend')); return; }
    if (falls >= 3 && k > 0) { const t = items[i][0], next = items[i + 1]?.[0]; talk(1, w.x + 4, w.y, s.say(t === 'gap' ? next === 'wind' && w.n < 14 ? 'hintWind' : 'hintGap' : t === 'wall' ? 'hintWall' : t === 'wind' ? 'hintWind' : t === 'pick' ? next === 'wall' ? 'hintWall' : 'hintGap' : 'hintHole')); }
  }
  let redo: Actor[] = []; const again = (): void => ctx.goto('play', { ...data, k: k, again: true });

  // ── Hints from what stands ahead ──
  const guide = (): void => {
    const keys = ctx.input.device !== 'touch'; if (k === 0 && !little) { tell(w.steps ? s.say('gone') : !w.ground && w.x > 11 ? s.say('first') : w.x > 12 ? s.say('firstJump') : s.say(keys ? 'firstWalkKeys' : 'firstWalk'), !w.steps && !w.ground && w.x > 11 ? RED : INK); return; }
    for (const g of v.signs) if (w.x > g.p.x0 - 11 && w.x < g.p.x0 + 1) { if (w.n < g.need) { tell(s.say('wind', g.need), RED); return; } if (w.n > g.max) { tell(`${s.say('hole', g.max)}\n${s.say(keys ? 'dropKeys' : 'drop')}`, RED); return; } }
    if (w.n === 2 && w.ground && course.places.some((q) => (q.item[0] === 'gap' || q.item[0] === 'wall' && q.item[1] > 4) && q.x0 > w.x && q.x0 < w.x + 9)) { tell(s.say('none'), RED); return; } tell('');
  };

  s.each((dt) => {
    const t = ctx.time.now, h = hands(); if (held || s.covered) { wantJump = wantDrop = false; }
    if (live && !held) { acc += Math.min(dt, 0.05); let n = 0; while (acc >= STEP && n++ < 8 && live) { acc -= STEP; wasX = w.x; wasY = w.y; w.tick({ x: h.x, jump: wantJump, drop: wantDrop && canDrop }); wantJump = wantDrop = false; if (w.over) break; } news(); guide(); }
    const f = clamp(acc / STEP, 0, 1), x = mix(wasX, w.x, f), y = mix(wasY, w.y, f); if (w.ground) base = w.y; else if (w.y < base) base = Math.max(w.y, base - 8);
    if (live || !pan) { camX += (x + 7 - camX) * Math.min(1, dt * 7); const goal = base + LOW; v.look(camX, v.cy + (goal - v.cy) * Math.min(1, dt * 4.5), t); }
    stride += Math.abs(w.vx) * dt * 1.6; squash += (0 - squash) * Math.min(1, dt * 11); shake = Math.max(0, shake - dt * 2); const [X, Y] = v.at(x, y); me.setImage(s.art.need(`me-${w.n}-${pose()}`)); me.scaleX = w.face * (1 - squash); me.scaleY = 1 + squash; me.x = X; me.y = Y + FEET * me.scaleY; me.angle = shake > 0 ? shake * 22 : 0;
    for (const q of w.stones) { let a = stones.get(q); if (!a) { a = s.pic('stone', 0, 0, L.map + 7); stones.set(q, a); } const [u, z] = v.at(q.x, q.y - 0.5); a.x = u; a.y = z; a.alpha = q.t < 0.5 ? q.t * 2 : 1; } for (const [q, a] of stones) if (!w.stones.includes(q as never)) { if (a.visible) s.fx.burst({ image: 'crumb', count: 5, speed: 60, life: 0.5, size: 1.4, gravity: -200 }, a.x, a.y); a.kill(); stones.delete(q); }
    course.bits.forEach((b, i) => { v.bits[i].visible = !w.taken.has(i); if (v.bits[i].visible) v.bits[i].y += Math.sin(t * 3 + i) * 5; }); v.judge(w.n);
    const wall = course.places.find((q) => q.item[0] === 'wall' && q.x0 > w.x - 1 && q.x0 - w.x < 13 && w.y < q.y + (q.item[1] as number)) ?? null; v.notch(wall, w.ground ? w.y : wall ? Math.max(wall.y, w.y - 0) : 0, w.ground ? w.n : w.n - 1, high);
    if (shown !== w.n) { shown = w.n; count.setText(String(w.n)); void s.run(0.22, (q) => { count.scaleX = count.scaleY = 1 + 0.35 * Math.sin(q * Math.PI); }); } if (clock) clock.setText(w.time.toFixed(1));
    if (bubble.length > 2 && !falls && w.x > 19 && k >= 0) hush();
  });

  // ── Pictures of the way before setting out ──
  let pan = false; const glide = async (back: boolean): Promise<void> => {
    pan = true; live = false; const a = w.x + 7, b = course.goal - 4, n = Math.min(3.6, 1 + (b - a) / 45); let skip = false; const at = (q: number): [number, number] => { const X = mix(a, b, q); let y = 0; for (const e of course.places) if (e.x0 < X) y = e.item[0] === 'wall' ? e.y + e.item[1] : e.item[0] === 'shaft' ? e.y - 7 : e.y; return [X, y + LOW]; };
    tell(s.say(ctx.input.device === 'touch' ? 'skip' : 'skipKeys')); let cy = at(back ? 1 : 0)[1]; let u = 0; await new Promise<void>((end) => { let off = false; s.each((dt) => { if (off) return; u += dt / n; if (ctx.input.pressed('ok') || ctx.input.pointers.some((f) => f.pressed)) skip = true; const q = easeInOut(clamp(u, 0, 1)), [X, Y] = at(back ? 1 - q : q); cy += (Y - cy) * Math.min(1, dt * 5); v.look(X, cy, ctx.time.now); if (u >= 1.12 || skip) { off = true; end(); } }); });
    wantJump = false; camX = w.x + 7; base = w.y; v.look(camX, base + LOW, 0); pan = false; tell(''); live = true;
  };
  const name = own >= 0 ? s.say('slot', own + 1) : `${k + 1}  ${s.pick(NAMES[k])}`, z = Math.min(60, 700 / s.wide(name)), plate = [s.sheet(0, -250, s.wide(name) * z + 110, 128, L.held, AREAS[v.area].deep), s.sign(0, -250, name, z, CREAM, L.held + 1)]; void s.run(0.3, (q) => { for (const a of plate) a.alpha = 1 - q; }, k === 0 ? 1.1 : 1.6).then(() => { for (const a of plate) a.kill(); });
  v.look(w.x + 7, LOW, 0); if (k > 0 && !data?.again && !little) void glide(true); else live = true;
  ctx.platform.event('level_start', { level: k + 1, squares: from });

  function pause(): void { const { platform } = ctx; platform.mayLeave(true); held = true; s.first = 'resume'; const q = new Panel(s, 640, 610, s.say('pause')), end = (): void => { q.close(); platform.mayLeave(false); held = false; }; q.button(0, 110, 480, 104, s.say('resume'), 'red', 'resume', end); q.button(0, -10, 480, 96, s.say('look'), 'blue', 'look', () => { end(); void glide(false); }); q.button(0, -120, 480, 96, s.say('again'), 'green', 'again', () => { end(); again(); }); q.button(0, -230, 480, 96, s.say('leave'), 'dark', 'leave', () => { end(); ctx.goto(own >= 0 ? 'make' : 'wall'); }); }

  // ── Home ──
  async function arrive(): Promise<void> {
    live = false; held = true; tell(''); hush(); for (const a of redo) if (a.alive) a.kill(); hear(ctx, 'win'); const n = Math.max(1, w.n - w.lent), before = k >= 0 ? p.best[k] : 0, sum = home(p); if (k >= 0) { p.steps += w.steps; if (little) { if (!p.little.includes(k)) p.little.push(k); } else { p.best[k] = Math.max(before, n); if (!p.times[k] || w.time < p.times[k]) p.times[k] = Math.round(w.time * 10) / 10; } } else p.own[own].walked = Math.max(p.own[own].walked, n); store(ctx, p); ctx.platform.event('level_complete', { level: k + 1, squares: n, seconds: Math.round(w.time) }); void sum;
    // The squares jump to the wall one after the other.
    const [gx, gy] = v.at(course.goal + 3, course.goalY + 7.5), [mx, my] = v.at(w.x, w.y + tall(w.n) / 2); await Promise.all(Array.from({ length: n }, (_, i) => { const a = s.pic('stone', mx, my, L.held); a.visible = false; const X = gx + (i % 6 - 2.5) * 24, Y = gy + Math.floor(i / 6) * 26 + 60; return s.run(0.4, (q) => { a.visible = true; a.x = mix(mx, X, q); a.y = mix(my, Y, q) + 110 * Math.sin(q * Math.PI); }, 0.2 + i * 0.07).then(() => hear(ctx, 'put', { rate: 0.9 + i * 0.03, volume: 0.6 })); })); await s.wait(0.3);
    s.first = 'go'; const q = new Panel(s, 860, 590, ''), y0 = 214, h = s.say('home', n); q.add(s.sign(0, y0, h, Math.min(58, 760 / s.wide(h)), RED, L.panel + 1)); const row = best && !little ? best.left : n, max = best && !little ? best.left : 0;
    { for (let i = 0; i < row; i++) { const a = s.pic('stone', (i - (row - 1) / 2) * 42, 130, L.panel + 1, 1.1); if (i >= n) a.alpha = 0.2; q.add(a); if (i >= before && i < n && before) void s.run(0.3, (e) => { a.scaleX = a.scaleY = 1.1 * easeBack(e); }, 0.2 + (i - before) * 0.1); } }
    const say = little ? s.say('littleDone', from) : n >= max && max ? s.say('most') : before && n > before ? s.say('betterBy', n - before) : before && n === before ? s.say('same') : before ? s.say('fewer', before) : w.lent ? s.say('lent') : s.say('arr' + (own >= 0 ? 0 : n < 4 ? 4 : n > 13 ? 3 : (k + 1) % 4 === 0 ? 5 : k % 3)); q.text(0, 64, s.fold(say, 32, 760), 32, 'center', MINT); const time = finished(p) && k >= 0 && !little ? `${s.say('now', w.time.toFixed(1))}   ${s.say('record', p.times[k].toFixed(1))}` : k >= 0 && !little ? s.say('onWall', loose(p)) : ''; q.text(0, 10, time, 29);
    if (k >= 0 && !little) { const to = k + 1, last = to >= LEVELS.length; q.button(-130, -98, 500, 116, s.say(last ? 'end' : 'next'), 'red', 'go', () => last ? ctx.goto('end') : doorAt(p, to) >= 0 ? ctx.goto('door', { d: doorAt(p, to) }) : ctx.goto('play', { k: to })); } else q.button(-130, -98, 500, 116, s.say('again'), 'red', 'go', again);
    q.button(270, -98, 240, 116, s.say(own >= 0 ? 'make' : 'wall'), 'dark', 'wall', () => ctx.goto(own >= 0 ? 'make' : 'wall')); if (k >= 0 && !little) q.button(0, -224, 420, 92, s.say('again'), 'green', 'again', again); void ME; void PLACES; void easeOut; void wide; void atFlag;
  }
}
