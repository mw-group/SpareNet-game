// Between the matches: twelve teams, three exercises, what comes after a match, and the old rope.
import type { Actor, Ctx } from '../../../engine/api/core';
import { forget, pic } from './art';
import { INK, PAL } from './look';
import { cover } from './puppets';
import type { Result } from './match';
import { TEAMS, loses, price, wins } from './rules';
import { Page, langOf, load, say, store, write, type Line } from './ui';
import { ENDS, LOUD, MASTER, OLD, OURS, T, TEAMS as NAMES, WINK } from './words';

export interface Save { levels: number[]; badges: number; beaten: number; medals: [number, number][]; fast: number[]; played: number; row: number; ended: boolean; begun: boolean }
export const open = (ctx: Ctx): Save => load<Save>(ctx, { levels: [0, 0, 0], badges: 0, beaten: 0, medals: TEAMS.map(() => [0, 0]), fast: TEAMS.map(() => 0), played: 0, row: 0, ended: false, begun: false });

const KINDS: [Line, string, number][] = [[T.strength, 'sack', 7], [T.lungs, 'balloon', 2], [T.rest, 'skip', 0]];
export class Village {
  page: Page; private sheet: Page | null = null; private show: { a: Actor; im: Actor; k: number; t: number; x: number; y: number }[] = []; private age = 0;
  constructor(private ctx: Ctx, private go: (where: string, no?: number) => void) { forget(ctx, 'none'); cover(ctx, 'board', 0, -50, 1300); this.page = this.draw(); this.page.point(); }
  private draw(at = -1): Page {
    const { ctx } = this, k = open(ctx), lang = langOf(ctx), p = new Page(ctx, 20).awake(); this.show = []; p.back = () => this.go('title');
    p.panel(0, 314, 1240, 74, 'card'); p.text(-600, 315, say(T.village, lang), 38, PAL.red, { font: 'title', align: 'left', room: 330 }); p.image(-226, 318, pic(ctx, 'badge'), 0.95, 5); p.text(-190, 315, String(k.badges), 36, INK, { align: 'left' });
    p.button(520, 315, 176, 58, say(T.back, lang), () => this.go('title'), 'side', 26); if (k.ended) p.button(270, 315, 300, 58, say(T.row, lang), () => this.go('row'), 'gold', 26); if (k.row && k.ended) p.text(100, 315, say(T.rowBest, lang, k.row), 24, INK, { align: 'right', room: 220 });
    p.text(-420, 247, say(T.train, lang), 28, '#6a4428', { room: 300 });
    KINDS.forEach(([name, im, who], i) => {
      const y = 136 - i * 172, cost = price(k.levels[i]), can = k.badges >= cost; p.button(-448, y, 336, 154, '', () => this.buy(i), 'side'); const h = p.image(-548, y + 14, pic(ctx, `head.us.${who}.${0}`), 0.72, 3), b = p.image(-548, y + (i === 2 ? 6 : i === 0 ? 62 : -26), pic(ctx, im), i === 2 ? 0.75 : i === 0 ? 0.6 : 0.3 + Math.min(0.3, k.levels[i] * 0.02), 4); this.show.push({ a: h, im: b, k: i, t: 9, x: h.x, y: h.y });
      p.text(-478, y + 42, say(name, lang), 30, INK, { align: 'left', room: 186 }); p.text(-478, y + 2, say(T.level, lang, k.levels[i]), 25, '#7a5230', { align: 'left', room: 186 }); p.panel(-396, y - 44, 156, 46, can ? 'gold' : 'dull', 2); p.image(-438, y - 42, pic(ctx, 'badge'), 0.62, 5); p.text(-382, y - 42, String(cost), 28, can ? INK : '#8a7050');
    });
    TEAMS.forEach((t, i) => {
      const x = -152 + (i % 4) * 222, y = 172 - Math.floor(i / 4) * 194, open_ = i <= k.beaten, next = i === k.beaten; p.button(x, y, 208, 182, '', () => (open_ ? this.ask(i) : this.no(x, y, T.locked)), next ? 'gold' : open_ ? 'side' : 'dull');
      if (open_) { const h = p.image(x, y + 26, pic(ctx, `head.${i}.0.${i < k.beaten ? 5 : 0}`), 0.86, 3); void h; } else p.image(x, y + 24, pic(ctx, 'lock'), 0.95, 3); p.text(x, y - 60, say(NAMES[i][0], lang), 24, open_ ? INK : '#8a7050', { room: 192 });
      if (i < k.beaten) k.medals[i].forEach((m, j) => p.image(x + (j ? 78 : -78), y + 62, pic(ctx, m ? 'medal' : 'hole'), 0.6, 5)); if (next) p.image(x + 78, y + 62, pic(ctx, 'horn'), 0.42, 5); void t;
    });
    if (at >= 0) p.first(at); else p.first((k.ended ? 2 : 1) + 3 + Math.min(11, k.beaten)); return p;
  }
  private no(x: number, y: number, l: Line): void { const c = this.ctx; c.audio.play('no', { volume: 0.5 }); const a = write(c, x, y - 4, say(l, langOf(c)), 26, PAL.cream, 40, { room: 320, outline: { color: PAL.navy, width: 7 } }); void a.tween({ y: y + 30 }, 1.3, 'out').then(() => a.kill()); }
  private buy(i: number): void {
    const { ctx } = this, k = open(ctx), cost = price(k.levels[i]); if (k.badges < cost) { this.no(-448, 136 - i * 172, T.poor); return; } k.badges -= cost; k.levels[i]++; store(ctx, k); ctx.audio.play(['sack', 'blow', 'skip'][i], { volume: 0.7 }); const at = this.page.place, on = this.page.shown; this.page.kill(); this.page = this.draw(at); if (on) this.page.point(); this.show[i].t = 0; const s = this.show[i]; s.a.setImage(pic(ctx, `head.us.${KINDS[i][2]}.2`));
  }
  private ask(no: number): void {
    const { ctx } = this, k = open(ctx), lang = langOf(ctx), p = (this.sheet = new Page(ctx, 120)); p.shade(0.55); p.panel(0, 0, 960, 560); p.image(-350, 176, pic(ctx, `head.${no}.0.2`), 1.25); p.text(-180, 206, say(NAMES[no][0], lang), 46, PAL.red, { font: 'title', align: 'left', room: 600 });
    p.text(-180, 146, `${say(no < k.beaten ? T.less : ['Win:', '勝てば', '赢了得'], lang)}`, 26, '#7a5230', { align: 'left', room: 560 }).state.w = 1; if (no >= k.beaten) { p.image(-20, 148, pic(ctx, 'badge'), 0.72, 5); p.text(8, 146, `× ${wins(no)}`, 28, INK, { align: 'left' }); }
    p.panel(60, -4, 760, 190, 'note', 1); p.image(-376, -12, pic(ctx, 'master.0'), 0.95, 5); p.text(60, 62, say(T.hint, lang), 24, '#8a7050', { room: 640 }); p.text(60, -14, say(NAMES[no][1], lang), 28, INK, { wrap: 690 });
    if (k.fast[no]) p.text(-450, -132, say(T.fast, lang, k.fast[no].toFixed(1)), 26, INK, { align: 'left', room: 236 }); if (no < k.beaten) [T.medal1, T.medal2].forEach((l, j) => { p.image(j ? 116 : -176, -132, pic(ctx, k.medals[no][j] ? 'medal' : 'hole'), 0.62, 5); p.text(j ? 144 : -148, -132, say(l, lang), 24, INK, { align: 'left', room: j ? 320 : 236 }); });
    const shut = (): void => { p.kill(); this.sheet = null; }; p.button(180, -214, 380, 90, say(T.go, lang), () => this.go('match', no), 'main', 38); p.button(-240, -214, 260, 78, say(T.back, lang), shut, 'side', 28); p.back = shut; p.point();
  }
  update(dt: number): void {
    this.age += dt; for (const s of this.show) { s.t += dt; if (!s.a.alive) continue; if (s.t < 1.6) { const u = Math.abs(Math.sin(s.t * 6.3)); s.a.y = s.y + (s.k === 2 ? u * 26 : s.k === 0 ? -u * 10 : 0); s.im.angle = s.k === 2 ? Math.sin(s.t * 12) * 9 : 0; if (s.k === 1) { const g = 0.4 + s.t * 0.35; s.im.scaleX = s.im.scaleY = g; } if (s.k === 0) s.im.y = s.y + 48 - u * 10; } else if (s.t < 1.6 + dt * 1.5) { s.a.setImage(pic(this.ctx, `head.us.${KINDS[s.k][2]}.4`)); s.a.y = s.y; s.im.angle = 0; } } if (this.sheet) this.sheet.update(dt); else this.page.update(dt);
  }
  kill(): void { this.sheet?.kill(); this.page.kill(); }
}

/** Counts a match and shows how it went. `row`: the number of teams beaten in a row, or -1. */
export function after(ctx: Ctx, no: number, r: Result, row: number, go: (where: string) => void): Page {
  const k = open(ctx), lang = langOf(ctx), again = no < k.beaten, p = new Page(ctx, 140), first = r.won && no === 11 && !k.ended && row < 0; k.played++; let got = 0; const old = [...k.medals[no]], tries = k.played;
  if (row < 0) { got = r.won ? wins(no, again) : loses(no); k.badges += got; if (r.won) { k.beaten = Math.max(k.beaten, no + 1); if (r.rounds[1] === 0) k.medals[no][0] = 1; if (r.fooled + r.empty === 0) k.medals[no][1] = 1; } } if (r.won && r.fastest < 90 && (!k.fast[no] || r.fastest < k.fast[no])) k.fast[no] = Math.round(r.fastest * 10) / 10; const best = row >= 0 ? row + (r.won ? 1 : 0) : 0; if (best > k.row) k.row = best; store(ctx, k);
  ctx.platform.event('level_end', { team: no + 1, won: r.won ? 1 : 0, rounds: r.rounds[0] + r.rounds[1] });
  p.shade(0.4); p.panel(0, 0, 1040, 610); p.text(0, 240, say(r.won ? T.matchWon : T.matchLost, lang), 58, r.won ? PAL.red : PAL.navy, { font: 'title', room: 940 }); p.text(0, 176, say(ENDS[r.won ? 0 : 1][tries % ENDS[r.won ? 0 : 1].length], lang), 28, '#7a5230', { room: 960 });
  const who = !r.won && r.fooled > 1 ? 2 : !r.won && r.empty > 3 ? 7 : (tries * 3 + no) % 8, line = !r.won && r.fooled > 1 ? WINK : !r.won && r.empty > 3 ? LOUD : OURS[who][r.won ? 1 : 2]; p.panel(60, 78, 800, 116, 'note', 1); p.image(-430, 82, pic(ctx, `head.us.${who}.${r.won ? 4 : 5}`), 0.98, 5); p.text(60, 106, say(OURS[who][0], lang), 24, '#8a7050', { room: 700 }); p.text(60, 64, say(line, lang), 28, INK, { room: 760 });
  p.panel(-60, -56, 800, 116, 'note', 1); p.image(430, -52, pic(ctx, r.won ? `head.${no}.0.5` : 'master.0'), 0.98, 5); p.text(-60, -28, say(r.won ? NAMES[no][0] : T.hint, lang), 24, '#8a7050', { room: 700 }); p.text(-60, -72, say(r.won ? NAMES[no][2] : MASTER[tries % MASTER.length], lang), 28, INK, { room: 760 });
  if (row < 0) { p.image(-430, -160, pic(ctx, 'badge'), 1, 5); p.text(-394, -160, `+${got}`, 40, INK, { align: 'left' }); if (r.won) [T.medal1, T.medal2].forEach((l, j) => { const m = p.image(j ? 60 : -250, -160, pic(ctx, k.medals[no][j] ? 'medal' : 'hole'), 0.8, 5); if (k.medals[no][j] && !old[j]) { m.scaleX = m.scaleY = 0.1; void m.tween({ scaleX: 0.8, scaleY: 0.8 }, 0.5, 'bounce'); } p.text(j ? 92 : -218, -160, say(l, lang), 25, INK, { align: 'left', room: j ? 390 : 240 }); }); else p.text(-250, -160, r.fastest < 90 ? say(T.fast, lang, r.fastest.toFixed(1)) : '', 26, INK, { align: 'left', room: 400 }); }
  else p.text(0, -160, say(best === 12 ? T.rowAll : r.won ? T.rowBest : T.rowEnd, lang, r.won ? k.row : row + 1), 32, INK, { room: 940 });
  if (first) p.button(0, -244, 380, 90, say(T.tapOn, lang), () => go('end'), 'main', 36); else if (row >= 0) p.button(0, -244, 380, 90, say(r.won && best < 12 ? T.next1 : T.home, lang), () => go(r.won && best < 12 ? 'on' : 'village'), 'main', 36); else { p.button(200, -244, 380, 90, say(r.won ? T.home : T.again, lang), () => go(r.won ? 'village' : 'match'), 'main', 36); p.button(-220, -244, 340, 80, say(r.won ? T.again : T.home, lang), () => go(r.won ? 'match' : 'village'), 'side', 30); } p.point(); return p;
}

/** The rope at the gate, name by name. */
export class Ending {
  private at = -1; private page: Page; private tags: { kill(): void }[] = []; private rope: Actor; private age = 0;
  constructor(private ctx: Ctx, private done: () => void) {
    forget(ctx, '11'); cover(ctx, 'place.field', -137); cover(ctx, 'ground.mud', -137, -20); const g = ctx.world.spawn({ x: 0, y: 78, image: pic(ctx, 'gate'), layer: 0 }); g.scaleX = 1.24; g.scaleY = 1; this.rope = ctx.world.spawn({ x: 0, y: 700, image: pic(ctx, 'oldrope'), layer: 4 }); this.rope.scaleX = 1.24; this.rope.scaleY = 0.8; for (let i = 0; i < 8; i++) { const b = ctx.world.spawn({ x: -490 + i * 140, y: -208, image: pic(ctx, `torso.11.${i}`), layer: 5 }), h = ctx.world.spawn({ x: -490 + i * 140, y: -112, image: pic(ctx, `head.11.${i}.4`), layer: 6 }); h.scaleX = i < 4 ? -0.9 : 0.9; h.scaleY = 0.9; b.scaleX = i < 4 ? -0.9 : 0.9; b.scaleY = 0.9; } write(ctx, 0, 254, say(T.title, langOf(ctx)), 44, PAL.red, 3, { font: 'title', room: 236 });
    this.page = new Page(ctx, 100); this.next();
  }
  private next(): void {
    const { ctx } = this, lang = langOf(ctx), lines = [T.end1, T.end2, T.end3, T.end4]; this.at++; this.page.kill(); if (this.at >= lines.length) { const k = open(ctx); k.ended = true; store(ctx, k); this.done(); return; }
    if (this.at === 1) { ctx.audio.play('creak1', { volume: 0.5 }); void this.rope.tween({ y: 110 }, 1.4, 'out').then(() => { if (this.rope.alive) OLD.forEach((n, i) => this.tag(i, say(n, lang), PAL.cream)); }); } if (this.at === 3) { this.tag(8, say(['You', 'きみ', '你'], lang), '#ffd23a'); ctx.audio.play('end', { volume: 0.7 }); ctx.audio.play('ho8', { volume: 0.7 }); }
    const p = (this.page = new Page(ctx, 100)); p.panel(0, -292, 1160, 106, 'note'); p.text(-90, -290, say(lines[this.at], lang), 29, INK, { wrap: 880 }); p.button(470, -292, 170, 78, say(T.tapOn, lang), () => this.next(), 'main', 27); p.point();
  }
  private tag(i: number, text: string, color: string): void { const c = this.ctx, x = i === 8 ? 0 : -322 + i * 92, u = (x / 372), y = i === 8 ? 132 : 190 - (1 - u * u) * 138 - (i % 2 ? 62 : 30), b = c.world.spawn({ x, y, layer: 8, shape: { kind: 'rect', width: i === 8 ? 130 : 88, height: i === 8 ? 62 : 48, color, radius: 6 } }), t = write(c, x, y, text, i === 8 ? 34 : 24, INK, 9, { room: i === 8 ? 116 : 80 }); b.scaleY = t.scaleY = 0.01; const s = t.scaleX; void b.tween({ scaleY: 1 }, 0.3 + i * 0.1, 'back'); void t.tween({ scaleY: s }, 0.3 + i * 0.1, 'back'); this.tags.push(b, t); }
  update(dt: number): void { this.age += dt; this.page.update(dt); }
  kill(): void { this.page.kill(); }
}
