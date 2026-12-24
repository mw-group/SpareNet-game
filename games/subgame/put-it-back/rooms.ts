// Everything around the houses: the title on the roofs, the streets, the handiwork, the rows of five, the morning after.

import type { Actor, Ctx } from '../../../engine/api/core';
import { pic, ready } from './art';
import { AMBER, CREAM, easeOut, Heap, lengthOf, NAVY, PALE, PAPER, SLATE, SOFT, Stage, wrap, Z, type Button } from './kit';
import type { What } from './play';
import { house, NIGHTS, nightLimit, SKILLS, STREETS } from './rules';
import { hear } from './sounds';
import { count, current, done, learn, load, open, save, stamps, type Won } from './state';
import { ARI, HOUSE, SKILL, STREET } from './words';

const noise = (n: number): number => { const q = Math.sin(n * 127.1) * 43758.5453; return q - Math.floor(q); };
const FRONT = ['#d9584a', '#e8a24c', '#4aa39b', '#7f74c9', '#d97f9c', '#4e7fb8', '#6b9a57'];
/** Night sky with stars, shared by all rooms; every room puts something else in front. */
function night(s: Stage, color = '#1c2154'): void { s.box(0, 0, 2600, 1600, color, Z.back); for (let i = 0; i < 60; i++) { const a = pic(s.ctx, 'dot', -700 + noise(i) * 1400, -120 + noise(i + 99) * 480, Z.back + 1, 0.1 + noise(i + 50) * 0.16); a.alpha = 0.75; } }
/** The outside of a house: as many rows of windows as floors. Standing on (x, y). */
function front(s: Stage, h: Heap, id: number, x: number, y: number, w: number, layer: number, asleep: boolean, off = false): number {
  const floors = house(id).floors, fh = [96, 78, 62, 50, 42][floors - 1], tall = floors * fh + 18, color = off ? '#3a4080' : FRONT[(id * 3) % 7], c = s.ctx; h.add(s.box(x, y + tall / 2, w + 10, tall + 10, NAVY, layer, 5)); h.add(s.box(x, y + tall / 2, w, tall, color, layer + 1, 2));
  h.add(s.box(x + w / 2 - 9, y + tall / 2, 18, tall, NAVY, layer + 1)).alpha = 0.18; for (let i = 0; i < 4; i++) { h.add(s.box(x, y + tall + 8 + i * 13, w + 34 - i * 34, 14, NAVY, layer)); h.add(s.box(x, y + tall + 7 + i * 13, w + 24 - i * 34, 12, off ? '#4a5090' : i % 2 ? '#8a3f4e' : '#a04a55', layer + 1)); } h.add(s.box(x + w * 0.24, y + tall + 52, 22, 34, NAVY, layer - 1));
  for (let f = 0; f < floors; f++) for (let k = 0; k < 3; k++) { if (f === 0 && k === 1) continue; const wx = x + (k - 1) * w * 0.3, wy = y + f * fh + fh * 0.56, ww = w * 0.17, wh = fh * 0.5; h.add(s.box(wx, wy, ww + 7, wh + 7, NAVY, layer + 2, 2)); const on = !asleep && !off && noise(id * 9 + f * 3 + k) > 0.45; h.add(s.box(wx, wy, ww, wh, on ? '#ffd27a' : off ? '#2b3170' : '#27306e', layer + 3)); h.add(s.box(wx, wy, 3, wh, NAVY, layer + 4)); }
  const dw = w * 0.21, dh = Math.min(74, fh * 0.86); h.add(s.box(x, y + dh / 2, dw + 8, dh + 6, NAVY, layer + 2, 3)); h.add(s.box(x, y + dh / 2, dw, dh, off ? '#2b3170' : '#2fa39a', layer + 3)); if (asleep) { const z = h.add(pic(c, 'z', x + w * 0.42, y + tall + 60, layer + 5, 1)); let t = noise(id) * 3; s.each((dt) => { t = (t + dt) % 3; z.y = y + tall + 56 + t * 14; z.alpha = Math.min(1, t * 2, (3 - t) * 1.2); }, () => z.alive); } return tall + 60;
}
function coins(s: Stage, h: Heap, n: number, x = 470): Actor { h.add(s.panel(x + 26, 318, 150, 56, Z.hud, SLATE)); h.add(pic(s.ctx, 'sleep', x - 14, 318, Z.hud + 1, 0.72)); return h.add(s.text(x + 46, 317, String(n), 30, AMBER, Z.hud + 1, { font: 'title', room: 80 })); }
const back = (s: Stage, go: () => void): Button => { s.onBack = go; return s.button({ x: -545, y: 318, w: 134, h: 60, label: s.say('back'), layer: Z.hud, tag: 'back', go: go, size: 26 }); };

/** The thing on whose back the master's line stands. */
const NOTED = 'kettle scale trumpet boot blanket chess0 helm telescope luckycat clock paints hangers alarm cage globe chime0 skates crown fishbowl jar teapot plugs medbox kite keys plates books painting hat.2 tiger'.split(' ');

export function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx), g = load(ctx); night(s, '#191d4c'); s.lead('start');
  // The moon stands behind the boy, so that he and his bag are one black and orange shape against it.
  const halo = pic(ctx, 'glow', 330, 60, Z.back + 1, 5); (halo as { tint?: string }).tint = '#ffcf7a'; halo.alpha = 0.32; const moon = pic(ctx, 'big-moon', 330, 60, Z.back + 2, 6.2); void moon;
  for (let i = 0; i < 12; i++) { const w = 150, tall = 60 + noise(i + 31) * 150, x = -680 + i * 126; s.box(x, -360 + tall / 2, w, tall, i % 2 ? '#262c6b' : '#20255c', Z.far); for (let j = 0; j < 2; j++) if (noise(i * 5 + j) > 0.35) s.box(x - 30 + j * 56, -360 + tall - 36, 18, 24, '#ffb84d', Z.far + 1).alpha = 0.7; }
  // Tiles of the roof he walks on.
  const slope = 0.12, yOf = (x: number): number => -196 + (x - 330) * slope; for (let i = 0; i < 26; i++) for (let j = 0; j < 4; j++) { const x = -120 + i * 34 + (j % 2) * 17, a = s.box(x, yOf(x) - 14 - j * 32, 36, 36, (i + j) % 3 ? '#a04a55' : '#b8566a', Z.thing - j, 9); a.angle = Math.atan(slope) * 57.3; } const base = s.box(330, -420, 1100, 230, '#5a2f4e', Z.thing - 6); base.angle = 6.8;
  const sack = pic(ctx, 'big-bag', 0, 0, Z.tree, 3.5), boy = pic(ctx, 'big-h-walk0', 0, 0, Z.tree + 2, 2.5), peek = ['trumpet', 'kettle', 'lampshade', 'umbrella', 'frame'].map((n) => n); for (let i = 0; i < 6; i++) ready(ctx, 'big-h-walk' + i);
  const goods = ['alarm', 'globe', 'kettle', 'umbrella'].map((n, i) => pic(ctx, 'big-i-' + n, 0, 0, Z.tree - 1, [1.5, 1.6, 1.7, 1.9][i])); void peek; let t = 0;
  s.each((dt) => { t += dt; const k = t * 3.2, x = 372 + Math.sin(t * 0.35) * 26, y = yOf(x) + 146 + Math.abs(Math.sin(k)) * 5; boy.setImage(ready(ctx, 'big-h-walk' + (Math.floor((k / Math.PI) * 3) % 6))); boy.x = x; boy.y = y; boy.angle = -13; sack.x = x - 128; sack.y = y + 72 + Math.sin(k) * 4; sack.angle = Math.sin(k) * 2; goods.forEach((a, i) => { const q = 0.35 + i * 0.52; a.x = sack.x + Math.cos(q) * 150 - 20; a.y = sack.y + Math.sin(q) * 128 + 12 + Math.sin(k + i) * 3; a.angle = (q - 1.57) * 57 * 0.6 + Math.sin(k + i) * 3; }); });
  // The name, large, in the empty sky at the left.
  const name = s.say('title'), rows = s.lang === 'en' ? 'The Burglar\nWho Gave\nBack' : s.lang === 'ja' ? '返しにきた\n泥棒' : '还东西的\n小偷', size = s.lang === 'en' ? 82 : s.lang === 'ja' ? 98 : 124, high = rows.split('\n').length; void name;
  rows.split('\n').forEach((r, i) => { const y = 250 - i * size * 1.12; for (const [dx, dy, c, z] of [[5, -6, NAVY, 0], [0, 0, i === high - 1 ? AMBER : CREAM, 1]] as const) s.text(-594 + dx, y + dy, r, size, c, Z.hud + z, { align: 'left', font: 'title', dark: true }); });
  const below = 250 - (high - 1) * size * 1.12 - size * 0.5 - 40; s.text(-590, below, s.say('tagline'), 28, PALE, Z.hud, { align: 'left' });
  const n = count(g), y0 = below - 92; s.button({ x: -430, y: y0, w: 320, h: 88, label: n ? `${s.say('go')} · ${current(g)}` : s.say('start'), size: 38, main: true, layer: Z.hud, tag: 'start', go: () => (n ? ctx.goto('streets') : ctx.goto('play', { id: 1 })) });
  if (n) { s.text(-590, -336, `${n}/30    ${s.say('stamps')} ${stamps(g)}/90`, 24, CREAM, Z.hud + 1, { align: 'left' }); }
  s.lead('start');
}

export function streetsScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx), g = load(ctx), from = (data as { id?: number } | undefined)?.id, start = from ?? current(g); let at = STREETS.filter((v) => v <= start).length - 1, pick = start; night(s, '#20265e'); const moon = pic(ctx, 'moon', 230, 268, Z.back + 2, 0.9); void moon;
  s.box(0, -190, 2600, 14, '#4a5090', Z.far); s.box(0, -290, 2600, 190, '#171a45', Z.far); const all = new Heap(), top = new Heap(), low = new Heap(); coins(s, top, g.coins); back(s, () => ctx.goto('title')); if (g.skills.length || g.coins >= SKILLS[0][1]) s.button({ x: 326, y: 318, w: 180, h: 60, label: s.say('skills'), layer: Z.hud, tag: 'skills', size: 26, go: () => ctx.goto('skills', { id: pick }) }); if (done(g, 30)) s.button({ x: 120, y: 318, w: 210, h: 60, label: s.say('row'), layer: Z.hud, tag: 'row', size: 26, go: () => ctx.goto('nights') });
  function street(): void {
    all.clear(); all.add(s.sign(-220, 318, s.line(STREET[at]), s.lang === 'en' ? 36 : 40, CREAM, Z.hud)); const first = STREETS[at];
    for (let i = 0; i < 6; i++) { const id = first + i, x = -455 + i * 182, off = !open(g, id), tall = front(s, all, id, x, -182, 138, Z.thing, done(g, id), off); if (off) all.add(pic(ctx, 'lock', x, -182 + tall * 0.45, Z.tree, 1)); else { const tag = all.add(s.panel(x, -182 + tall + 28, 62, 46, Z.tree, PAPER)); void tag; all.add(s.text(x, -182 + tall + 28, String(id), 28, NAVY, Z.tree + 2, { font: 'title' })); for (let k = 0; k < 3; k++) all.add(pic(ctx, g.stamps[id]?.[k] ? 'stamp' : 'stamp-off', x - 38 + k * 38, -214, Z.tree, 0.52)); }
      s.spot({ x: x, y: -182 + tall / 2, w: 170, h: tall + 90, layer: Z.thing, tag: 'house' + id, alive: ((h) => () => h.alive)(all.add(s.box(x, -400, 1, 1, NAVY, Z.back))), go: () => { if (off) { hear(ctx, 'nope', { volume: 0.4 }); return; } if (pick === id) { go(); return; } hear(ctx, 'tap', { volume: 0.5 }); pick = id; choose(); } }); }
    for (const [d, x] of [[-1, -604], [1, 604]] as const) if (at + d >= 0 && at + d < 5) { const b = s.button({ x: x, y: -20, w: 62, h: 110, label: d < 0 ? '‹' : '›', size: 46, layer: Z.hud, tag: d < 0 ? 'left' : 'right', go: () => { at += d; const first = STREETS[at]; if (pick < first || pick > first + 5) { let p = first; for (let i = 5; i >= 0; i--) if (open(g, first + i) && !done(g, first + i)) p = first + i; pick = p; } street(); choose(); } }); all.add({ kill: () => b.kill() }); }
  }
  const go = (): void => ctx.goto('play', { id: pick }); const mark = pic(ctx, 'h-stand', 0, 0, Z.tree + 6, 0.95); let t = 0; s.each((dt) => { t += dt; const i = pick - STREETS[at]; mark.visible = i >= 0 && i < 6 && open(g, pick); const x = -455 + i * 182 - 78; mark.x += (x - mark.x) * Math.min(1, dt * 9); mark.y = -182 + 52 + Math.abs(Math.sin(t * 2)) * 3; });
  function choose(): void {
    low.clear(); if (!open(g, pick)) return; const h = HOUSE[pick - 1], y = -296; low.add(s.text(-590, y + 20, s.line(h.name), s.lang === 'en' ? 30 : 32, CREAM, Z.hud, { align: 'left', font: 'title' })); const kg = house(pick).items.reduce((a, i) => a + i.kg, 0); low.add(s.text(-590, y - 24, `${s.say('kg', Math.round(kg * 10) / 10)}   ${s.say('secs', house(pick).limit)}${done(g, pick) ? '   ' + s.say('left', Math.round(g.best[pick])) : ''}`, 25, PALE, Z.hud, { align: 'left' }));
    const b = s.button({ x: 440, y: y + 2, w: 290, h: 84, label: s.say('start'), main: true, size: 34, layer: Z.hud, tag: 'go', go: go }); low.add({ kill: () => b.kill() }); if (done(g, 30) && done(g, pick)) { const c = s.button({ x: 130, y: y + 2, w: 290, h: 74, label: s.say('asitwas'), size: 26, layer: Z.hud, tag: 'asitwas', go: () => ctx.goto('play', { id: pick, take: true }) }); low.add({ kill: () => c.kill() }); }
  }
  street(); choose(); s.lead('go');
}

export function skillsScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx), g = load(ctx), h = new Heap(); s.box(0, 0, 2600, 1600, '#5b3a6e', Z.back); for (let i = 0; i < 9; i++) s.box(-640 + i * 160, 0, 80, 1600, '#ffffff', Z.back + 1).alpha = 0.035; s.box(0, -330, 2600, 120, '#3a2450', Z.back + 2);
  back(s, () => ctx.goto('streets', data)); s.sign(-250, 318, s.say('skills'), 42, CREAM, Z.hud);
  function show(): void {
    h.clear(); coins(s, h, g.coins); const list = SKILLS.filter(([id], i) => g.skills.includes(id) || SKILLS.slice(0, i).filter(([q]) => !g.skills.includes(q)).length < 3), wide = 226;
    list.forEach(([id, cost], i) => {
      const row = Math.floor(i / 5), inRow = Math.min(5, list.length - row * 5), x = (i % 5 - (inRow - 1) / 2) * (wide + 20), y = list.length <= 5 ? -10 : 124 - row * 288, own = g.skills.includes(id), can = g.coins >= cost; h.add(s.panel(x, y, wide, 262, Z.thing, own ? PAPER : { ...PAPER, color: '#cfc4dd', color2: '#bfb2d2' })); h.add(pic(ctx, 'k-' + id, x, y + 84, Z.thing + 2, 1.15));
      h.add(s.text(x, y + 32, s.line(SKILL[id].name), Math.min(27, 200 / Math.max(1, lengthOf(s.line(SKILL[id].name), 1))), NAVY, Z.thing + 2, { font: 'title' })); h.add(s.text(x, y - 24, wrap(s.line(SKILL[id].text), 21, 196), 21, SOFT, Z.thing + 2));
      if (own) h.add(s.text(x, y - 98, s.say('known'), 24, '#2f7d62', Z.thing + 2, { font: 'title' })); else { const b = s.button({ x: x, y: y - 94, w: 190, h: 54, label: s.say('cost', cost), main: can, off: !can, size: 25, layer: Z.thing + 2, tag: 'k-' + id, go: () => { if (!learn(ctx, g, id)) return; hear(ctx, 'learn', { volume: 0.7 }); show(); s.fx.burst({ look: 'soft', count: 22, life: [0.5, 0.9], speed: [80, 240], drag: 2, size: [14, 3], color: ['#ffb84d', '#fff1cf'], pickColor: true, alpha: [0.9, 0] }, x, y + 60); } }); h.add({ kill: () => b.kill() }); }
    });
  } show();
}

export function nightsScene(ctx: Ctx): void {
  const s = new Stage(ctx), g = load(ctx); night(s, '#12333f'); s.box(0, -350, 2600, 60, '#0c2229', Z.far); back(s, () => ctx.goto('streets')); s.sign(-130, 318, s.say('row'), 42, CREAM, Z.hud); s.text(0, 252, wrap(s.say('nights'), 26, 1100), 26, '#a8d0cc', Z.hud); const many = g.nights.filter((v) => v !== null).length;
  NIGHTS.forEach((_, i) => { const x = -480 + (i % 5) * 240, y = 160 - Math.floor(i / 5) * 118, off = i > many + 2, t = g.nights[i]; s.button({ x: x, y: y, w: 220, h: 98, label: `${s.say('night', i + 1)}`, note: t === null ? s.say('secs', nightLimit(i)) : s.say('best', s.say('secs', t)), main: t === null && !off, off: off, size: 27, layer: Z.hud, tag: 'night' + i, go: () => ctx.goto('play', { id: 0, night: i, at: 0 }) }); });
}

export function morningScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx), g = load(ctx), d = (data ?? { id: 1, stars: [true, true, true], left: 12, won: { coins: 15, fresh: [true, true, true], first: true, record: false } }) as { id?: number; night?: number; time?: number; take?: boolean; stars?: boolean[]; left?: number; won?: Won }; hear(ctx, 'morning', { volume: 0.6 });
  // Three flat bands of a red morning; the street lies at the bottom.
  ['#ffcf8a', '#ffb070', '#f58a62', '#d9686a'].forEach((c, i) => s.box(0, -200 + i * 190, 2600, 200, c, Z.back)); const sun = pic(ctx, 'big-sun', -330, -260, Z.back + 1, 4.2); void s.run(1.6, (k) => { sun.y = -260 + 190 * easeOut(k); }); s.box(0, -330, 2600, 160, '#7a3f5e', Z.far); s.box(0, -252, 2600, 10, NAVY, Z.far + 1); const h = new Heap();
  if (d.night !== undefined) {
    NIGHTS[d.night].forEach((id, i) => front(s, h, id, -480 + i * 176, -248, 132, Z.thing, true)); s.panel(0, 236, 760, 170, Z.hud, PAPER); s.sign(0, 270, `${s.say('night', d.night + 1)}  ${s.say('secs', Math.round((d.time ?? 0) * 10) / 10)}`, 46, NAVY, Z.hud + 2); s.text(0, 202, `${s.say('best', s.say('secs', g.nights[d.night] ?? 0))}`, 28, SOFT, Z.hud + 2); s.button({ x: 430, y: -300, w: 290, h: 84, label: s.say('go'), main: true, size: 32, layer: Z.hud, tag: 'next', go: () => ctx.goto('nights') }); s.button({ x: 120, y: -300, w: 260, h: 74, label: s.say('again'), layer: Z.hud, tag: 'again', go: () => ctx.goto('play', { id: 0, night: d.night, at: 0 }) }); s.onBack = () => ctx.goto('nights'); s.lead('next'); return;
  }
  const id = d.id ?? 1, hs = house(id), next = current(g);
  if (d.take) {
    // Everything he carried out, piled up in front of the empty house, for the photograph.
    if (!g.photos.includes(id)) { g.photos.push(id); save(ctx); } front(s, h, id, 250, -248, 210, Z.thing, false); const sorted = [...hs.items].sort((a, b) => b.kg - a.kg); sorted.forEach((it, i) => { const row = i < 5 ? 0 : i < 8 ? 1 : 2, n = i - [0, 5, 8][row], a = pic(ctx, 'big-i-' + it.what, -420 + row * 46 + n * 96, 300, Z.tree + row, 1.5), y = -200 + row * 88; void s.run(0.35, (k) => { a.y = 420 + (y - 420) * k * k; }, 0.2 + i * 0.12).then(() => hear(ctx, 'down', { volume: 0.35, rate: 1 + i * 0.05 })); }); pic(ctx, 'big-h-give', 90, -160, Z.tree + 4, 1.6);
    s.panel(0, 282, 720, 110, Z.hud, PAPER); s.sign(0, 282, s.say('photo'), 42, NAVY, Z.hud + 2); s.button({ x: 470, y: -306, w: 250, h: 78, label: s.say('go'), main: true, size: 30, layer: Z.hud, tag: 'next', go: () => ctx.goto('streets', { id: id }) }); s.button({ x: 190, y: -306, w: 270, h: 72, label: s.say('save'), layer: Z.hud, tag: 'photo', go: () => { hear(ctx, 'photo', { volume: 0.6 }); void ctx.platform.photo({ name: 'house-' + id }); } }); s.onBack = () => ctx.goto('streets', { id: id }); s.lead('next'); return;
  }
  front(s, h, id, -452, -248, 200, Z.thing, true); const last = id === 30 && !!d.won?.first, what = NOTED[id - 1];
  // The thing, and what the master wrote on the back of it.
  const note = s.line(HOUSE[id - 1].note), paper = s.panel(190, 92, 800, 300, Z.hud, PAPER); void paper; pic(ctx, 'big-i-' + what, -92, 96, Z.hud + 2, 2.5); const size = s.lang === 'en' ? 33 : 36, lines = wrap(note, size, 480); const words = s.text(322, 104, lines, size, NAVY, Z.hud + 2); words.alpha = 0; void s.run(0.5, (k) => { words.alpha = k; }, 0.35); s.sign(190, 290, s.say('home'), s.lang === 'en' ? 40 : 46, NAVY, Z.hud + 1);
  (['dark', 'quiet', 'neat'] as const).forEach((k, i) => { const x = -10 + i * 250, on = d.stars?.[i], y = -116; const base = pic(ctx, on ? 'stamp' : 'stamp-off', x - 76, y, Z.hud + 2, 1.05); if (on) { const mark = pic(ctx, 's-' + k, x - 76, y, Z.hud + 3, 1.05); for (const a of [base, mark]) { a.alpha = 0; void s.run(0.16, (q) => { a.alpha = q; a.scaleX = a.scaleY = 1.9 - 0.9 * q; }, 0.7 + i * 0.22); } void s.wait(0.84 + i * 0.22).then(() => hear(ctx, 'stamp', { volume: 0.5, rate: 0.9 + i * 0.12 })); } const room = 156, t = s.say(k); s.text(x + 32, y, wrap(t, 23, room), 23, on ? NAVY : '#8a4a56', Z.hud + 2); });
  if (d.won) { const c = d.won.coins; void s.wait(1.5).then(() => { const a = pic(ctx, 'sleep', 474, 208, Z.hud + 6, 0.8); const t = s.text(530, 207, '+' + c, 32, NAVY, Z.hud + 6, { font: 'title' }); void t; hear(ctx, 'coin', { volume: 0.6 }); void s.run(0.25, (k) => { a.scaleX = a.scaleY = 1 + 0.3 * Math.sin(k * Math.PI); }); }); }
  s.text(-452, 300, s.say('left', Math.round(d.left ?? 0)), 34, NAVY, Z.hud, { font: 'title' }); if (last) { g.ended = true; save(ctx); s.panel(0, 200 - 0, 1, 1, Z.back); const p = s.panel(190, -190, 800, 56, Z.hud, SLATE); void p; s.text(190, -190, s.say('end'), Math.min(27, 760 / Math.max(1, lengthOf(s.say('end'), 1))), CREAM, Z.hud + 2); } else { const line = ARI[g.said++ % ARI.length]; if (id % 4 === 1) s.text(190, -190, s.line(line), 26, NAVY, Z.hud + 2); save(ctx); }
  const more = id < 30 && open(g, id + 1) && !done(g, id + 1) ? id + 1 : next; s.button({ x: 480, y: -300, w: 270, h: 84, label: s.say(last ? 'go' : 'next'), main: true, size: 32, layer: Z.hud, tag: 'next', go: () => (last ? ctx.goto('streets') : ctx.goto('play', { id: more } as What)) }); s.button({ x: 196, y: -300, w: 250, h: 74, label: s.say('again'), layer: Z.hud, tag: 'again', go: () => ctx.goto('play', { id: id }) }); s.button({ x: -80, y: -300, w: 250, h: 74, label: s.say('streets'), layer: Z.hud, tag: 'map', go: () => ctx.goto('streets', { id: more }) }); s.onBack = () => ctx.goto('streets', { id: more }); s.lead('next');
}
