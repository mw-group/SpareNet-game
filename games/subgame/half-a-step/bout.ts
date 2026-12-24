// A bout: one person against the thirty, two at one screen, or the wall of a hundred. The rules are in rules.ts; here is what one
// sees and hears. The camera never moves, the floor is always whole, and when a sword goes up the hall falls silent.

import type { Actor, Ctx } from '../../../engine/api/core';
import { HALLS, INKS, pic, POSES, ready } from './art';
import { CREAM, easeOut, Heap, INK, PAPER, Stage, wrap, Z } from './kit';
import { body, Brain, Duel, FALL, foeBody, FOES, LIVES, OPENS, rowFoe, STREAK, type Fighter, type Move, type Step } from './rules';
import { hear, hush, type Air } from './sounds';
import { load, once, prizeFor, save } from './state';
import { FOE } from './words';

export interface What { id?: number; duo?: { points: number; steps: boolean }; row?: number }
const TILE = 50, FEET = -112, SIZE = 0.92;
export const hallOf = (id: number): number => Math.floor((id - 1) / 6);

/** Wall, far picture and the floor whose fields are half steps. Returns where a field lies. */
export function floor(s: Stage, hall: number, wide = 24): (x: number) => number {
  const c = s.ctx, [wall, , , a, b] = HALLS[hall], X = (x: number): number => (x - wide / 2) * TILE; s.box(0, 200, 2600, 900, wall, Z.back); pic(c, 'hall' + hall, 0, 130, Z.back + 1); s.box(0, -330, 2600, 330, INKS.ink, Z.far);
  s.box(0, FEET - 8, wide * TILE + 16, 100, INKS.ink, Z.far + 1, 3); for (let i = 0; i < wide; i++) { const x = X(i + 0.5); s.box(x, FEET - 8, TILE - 4, 88, i % 2 ? a : b, Z.far + 2, 2); if (i % 3 === 1) s.box(x + 4, FEET - 24, TILE - 20, 2, INKS.ink, Z.far + 3).alpha = 0.16; if (i % 4 === 2) s.box(x - 5, FEET + 14, TILE - 24, 2, INKS.ink, Z.far + 3).alpha = 0.14; } return X;
}
/** A body made of three pictures: posture, head and sword. */
export class Doll {
  readonly all: Actor[]; private body: Actor; private head: Actor; private blade: Actor; private hand = [46, -4]; private angle = 30; private bend = 0; pose = 'ready'; readonly size: number;
  constructor(readonly s: Stage, readonly kind: 'me' | 'foe' | 'robe', headId: string, readonly dir: 1 | -1, readonly reach: number, layer: number, scale = 1) {
    const c = s.ctx; this.size = SIZE * scale; for (const p of Object.keys(POSES)) ready(c, `${kind}-${p}`); this.body = pic(c, kind + '-ready', 0, 0, layer + 1, this.size); this.head = pic(c, 'head-' + headId, 0, 0, layer + 2, 0.8 * this.size); this.blade = pic(c, 'sword', 0, 0, layer + (kind === 'me' ? 3 : 3), 1); this.all = [this.body, this.head, this.blade];
  }
  show(on: boolean): void { for (const a of this.all) a.visible = on; }
  put(x: number, y: number, pose: string, dt: number, sway = 0, rush = 16): void {
    const p = POSES[pose], k = Math.min(1, dt * rush), d = this.dir, z = this.size, base = y + 130 * z; if (pose !== this.pose) { this.pose = pose; this.body.setImage(ready(this.s.ctx, `${this.kind}-${pose}`)); }
    this.hand[0] += (p.hand[0] - this.hand[0]) * Math.min(1, k * 1.6); this.hand[1] += (p.hand[1] - this.hand[1]) * Math.min(1, k * 1.6); let turn = p.angle - this.angle; if (turn < -200) turn += 360; this.angle += turn * k; this.bend += (p.head - this.bend) * k;
    this.body.x = x; this.body.y = base + sway; this.body.scaleX = d; const nx = p.neck[0] + p.head * 0.1, ny = p.neck[1] + 22; this.head.x = x + d * nx * z; this.head.y = base + ny * z + sway * 1.6; this.head.scaleX = d; this.head.angle = -d * this.bend;
    // The sword is as long as its reach: in the last moment of a hit its tip is exactly that many fields away.
    const long = (this.reach * TILE - 84 * z) / 126, a = (this.angle * Math.PI) / 180, cx = Math.cos(a), sy = Math.sin(a), hx = x + d * this.hand[0] * z, hy = base + this.hand[1] * z + sway; this.blade.scaleX = long * d; this.blade.x = hx + d * cx * 62 * long; this.blade.y = hy + sy * 62 * long; this.blade.angle = d * this.angle;
  }
}
const poseOf = (f: Fighter, over: boolean, lost: boolean): string => {
  if (lost) return 'hit'; if (over && f.state === 'won') return 'strike'; if (f.state === 'step') return f.act > 0 ? 'in' : 'out'; if (f.state === 'hop') return f.t < 0.12 ? 'in' : 'ready'; if (f.state === 'miss') return f.t < 0.1 ? 'strike' : 'miss'; if (f.state === 'fall') return 'strike'; return POSES[f.state] ? f.state : 'ready';
};

export function boutScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx), g = load(ctx), w = (data ?? { id: 1 }) as What, duo = w.duo, wall = w.row !== undefined; let at = 0, left = LIVES, streak = 0, beaten = 0;
  let o = wall ? rowFoe(w.row!, 0) : FOES[(w.id ?? 1) - 1]; const hall = duo ? 0 : wall ? w.row! % 5 : hallOf(o.id), wide = duo ? 24 : o.wide; let X = floor(s, hall, wide); s.busy = true; ctx.platform.mayLeave(false); ctx.platform.event('level_start', { level: duo ? 'duo' : wall ? 'row' + (w.row! + 1) : o.id });
  const need = duo ? duo.points : 3, score = [0, 0], air: Air = hush(ctx, hall), mine = duo ? (duo.steps ? ['breath', 'feet', 'quick', 'answer', 'stand', 'bind', 'hop', 'long'] : []) : g.skills;
  const kindOf = (id: number): 'foe' | 'robe' => (id === 19 ? 'robe' : 'foe'), sizeOf = (id: number): number => (id === 1 ? 0.8 : id === 5 || id === 16 ? 1.1 : id === 4 ? 0.92 : 1);
  const me = new Doll(s, 'me', 'me', 1, 4, Z.tree), dolls = new Map<number, Doll>(); let him: Doll; const doll = (id: number, reach: number): Doll => { let d = dolls.get(id); if (!d) { d = new Doll(s, kindOf(id), String(id), -1, reach, Z.thing, sizeOf(id)); dolls.set(id, d); } for (const q of dolls.values()) q.show(q === d); return d; }; him = doll(duo ? 28 : o.id, duo ? 4 : o.reach);
  let mem: Step[] = [], rush = 0, v = new Duel(body(mine, { stride: duo ? 1 : o.stride }), duo ? body(mine) : foeBody(o), wide), brain = duo ? null : new Brain(o, Math.random);

  // ───────── what lies on the floor: how far each one reaches ─────────
  const bar = (color: string, y: number, reach: number): Actor => { const a = s.box(0, y, reach * TILE - 6, 12, color, Z.far + 5, 4); return a; }, mineBar = bar('#4f82ea', FEET - 62, 4), hisBar = bar(INKS.red, FEET - 78, duo ? 4 : o.reach);
  const marks: Actor[] = [], breath = [0, 1].map(() => [0, 1, 2, 3].map(() => pic(ctx, 'breath', 0, 0, Z.water, 0.62)));
  // Points above: three plates a side, names on paper.
  const top = new Heap(), names = new Heap(); const nameOf = (i: number): string => (duo ? s.say(i ? 'two' : 'one') : i ? s.line(FOE[o.id - 1].name) : ''); function header(): void {
    names.clear(); top.clear(); if (wall) { top.add(s.panel(0, 318, 560, 66, Z.hud, PAPER)); for (let i = 0; i < LIVES; i++) top.add(pic(ctx, i < left ? 'heart' : 'heart-off', -240 + i * 34, 318, Z.hud + 2, 0.72)); top.add(s.text(186, 318, `${beaten} / 100`, 34, INK, Z.hud + 2, { font: 'title' })); }
    else { top.add(s.panel(0, 318, Math.min(5, need) * 80 + 90, 58, Z.hud - 1, PAPER)); top.add(s.box(0, 318, 4, 40, INK, Z.hud)); } if (!wall) for (const i of [0, 1]) for (let k = 0; k < Math.min(5, need); k++) { const on = score[i] > k + (need > 5 ? Math.max(0, score[i] - 5) * 0 : 0); top.add(pic(ctx, on ? 'heart' : 'heart-off', (i ? 1 : -1) * (54 + k * 40), 318, Z.hud + 1, 0.92)); } if (need > 5) for (const i of [0, 1]) top.add(s.sign((i ? 1 : -1) * 290, 318, String(score[i]), 44, CREAM, Z.hud + 2));
    if (nameOf(1)) { const t = nameOf(1), n = Math.min(300, [...t].reduce((a, c) => a + (c >= '\u2e80' ? 1 : 0.56), 0) * 30 + 50); names.add(s.panel(wall ? 440 : 400, wall ? 318 : 318, n, 54, Z.hud, PAPER)); names.add(s.text(wall ? 440 : 400, 318, t, 28, INK, Z.hud + 2, { font: 'title' })); }
  } header();
  s.button({ x: -584, y: 316, w: 76, h: 62, label: 'II', size: 26, layer: Z.hud, tag: 'pause', go: rest }); s.onBack = rest;

  // ───────── words on the board under the floor ─────────
  const low = new Heap(); let lowT = 0, lowText = ''; function say(t: string, stay = 2.4): void { lowT = stay; if (t === lowText) return; lowText = t; low.clear(); const q = wrap(t, 32, 600), n = Math.min(640, Math.max(...q.split('\n').map((r) => [...r].reduce((a, c) => a + (c >= '\u2e80' ? 1 : 0.58), 0))) * 32 + 60); low.add(s.panel(0, -270, n, q.includes('\n') ? 100 : 64, Z.hud + 4, PAPER)); low.add(s.text(0, -270, q, 32, INK, Z.hud + 6)); }

  // ───────── hands ─────────
  interface Plate { x: number; y: number; r: number; who: 0 | 1; m: Move; a: Actor[]; id: number }
  const plates: Plate[] = [], plate = (x: number, y: number, r: number, who: 0 | 1, m: Move, word: string, color: string): void => { const a = [s.dot(x, y, r, INKS.paper, Z.hud), s.dot(x, y, r - 6, color, Z.hud + 1), s.text(x, y, word, Math.min(46, (r * 1.5) / Math.max(1, [...word].reduce((n, c) => n + (c >= '\u2e80' ? 1 : 0.6), 0))), CREAM, Z.hud + 2, { font: 'title' })]; plates.push({ x: x, y: y, r: r, who: who, m: m, a: a, id: -1 }); };
  if (duo) { plate(-560, -262, 62, 0, 'out', s.say('out'), '#2456b8'); plate(-420, -262, 62, 0, 'in', s.say('in'), '#2456b8'); plate(-270, -262, 68, 0, 'hit', s.say('hit'), INKS.red); plate(560, -262, 62, 1, 'out', s.say('out'), '#5a5266'); plate(420, -262, 62, 1, 'in', s.say('in'), '#5a5266'); plate(270, -262, 68, 1, 'hit', s.say('hit'), INKS.red); }
  else { plate(-540, -264, 78, 0, 'out', s.say('out'), '#2456b8'); plate(-364, -264, 78, 0, 'in', s.say('in'), '#2456b8'); plate(520, -258, 88, 0, 'hit', s.say('hit'), INKS.red); }
  const edge: Record<string, number> = {}, held = [false, false]; let age = 0, paused = false, over = false, begun = false;
  function wish(i: 0 | 1, m: Move): void { const f = v.f[i]; if (f.state === 'cross') return; f.early = f.state === 'idle' ? Math.min(0.05, age) : 0; v.press(i, m); }
  function hands(): void {
    const I = ctx.input; age = I.age(I.pressed('hit') ? 'hit' : undefined); const touch = I.device === 'touch', now = ctx.time.now, both: Record<string, number> = edge; const tap = (i: 0 | 1, m: Move): void => {
      // Two at once: in with back is the stamp, in with the sword is the long hit.
      both[i + m] = now; const near = (q: Move): boolean => now - (both[i + q] ?? -9) < 0.07; if ((m === 'in' && near('out')) || (m === 'out' && near('in'))) { if (v.f[i].b.hop) { v.f[i].want = 'hop'; v.f[i].wantT = 0.12; return; } } if ((m === 'hit' && near('in')) || (m === 'in' && near('hit'))) { if (v.f[i].b.long && !v.f[i].longUsed) { wish(i, 'long'); return; } } wish(i, m);
    };
    held[0] = held[1] = false; for (const p of plates) for (const a of p.a) a.visible = touch;
    if (touch) for (const p of I.pointers) { let on = plates.find((q) => Math.hypot(p.x - q.x, p.y - q.y) < q.r + 22); if (!duo && !on && p.x > 60 && p.y < 260) on = plates[2]; if (!on) continue; if (p.pressed) { tap(on.who, on.m); on.id = p.id; const a = on.a[1]; void s.run(0.12, (k) => { a.scaleX = a.scaleY = 0.9 + 0.1 * k; }); } if (p.down && on.m === 'hit') held[on.who] = true; }
    else if (!duo && I.pointer.pressed && !s.under(I.pointer.x, I.pointer.y)) tap(0, 'hit'); if (!duo && !touch && I.pointer.down) held[0] = true;
    const push = (name: string, x: number, go: (d: number) => void): void => { const q = x > 0.55 ? 1 : x < -0.55 ? -1 : 0; if (q !== (both[name] ?? 0)) { both[name] = q; if (q) go(q); } };
    if (duo) { const one = I.device === 'pad' ? I.stick('walk') : I.stick('wa'); push('a', one.x, (d) => tap(0, d > 0 ? 'in' : 'out')); push('b', I.stick('ar').x, (d) => tap(1, d < 0 ? 'in' : 'out')); push('au', I.device === 'pad' ? 0 : one.y, (d) => { if (d > 0) tap(0, 'hit'); }); push('bu', I.device === 'pad' ? 0 : I.stick('ar').y, (d) => { if (d > 0) tap(1, 'hit'); }); if (I.pressed('hit')) tap(0, 'hit'); if (I.pressed('hit2')) tap(1, 'hit'); held[0] ||= one.y > 0.5 || I.down('hit'); held[1] ||= I.stick('ar').y > 0.5 || I.down('hit2'); }
    else { push('a', I.stick('walk').x, (d) => tap(0, d > 0 ? 'in' : 'out')); if (I.pressed('hit') || I.pressed('ok')) tap(0, 'hit'); held[0] ||= I.down('hit') || I.down('ok'); }
  }
  async function rest(): Promise<void> { if (paused || over) return; paused = true; ctx.platform.mayLeave(true); const a = await s.ask(s.say('rest'), duo ? s.say('duokeys') : g.lost[o.id] ? s.line(FOE[o.id - 1].habit) : s.line(FOE[o.id - 1].name), [s.say('go'), s.say('redo'), s.say('leave')], 0); if (a === 1) { air.stop(); ctx.goto('bout', w); return; } if (a === 2) { air.stop(); ctx.goto(duo ? 'duo' : wall ? 'row' : 'halls', { id: o.id }); return; } ctx.platform.mayLeave(false); paused = false; }

  function puff(x: number, y: number, n: number, color: string[]): void { s.fx.burst({ look: 'soft', count: n, life: [0.3, 0.6], speed: [50, 190], drag: 3, size: [11, 2], color: color, pickColor: true, alpha: [1, 0] }, x, y); }
  /** A thin line from the tip of the sword to the other one: by how much. */
  function measure(from: number, to: number, text: string): void { const y = FEET + 150, a = X(from), b = X(to), line = s.box((a + b) / 2, y, Math.max(3, Math.abs(b - a)), 3, CREAM, Z.effect), t = s.text((a + b) / 2, y + 26, text, 28, CREAM, Z.effect + 1, { font: 'title' }), e = [a, b].map((x) => s.box(x, y, 3, 18, CREAM, Z.effect)); void s.wait(0.7).then(() => { for (const q of [line, t, ...e]) q.kill(); }); }
  let quiet = 0, met = -1; const show = (i: number): Doll => (i ? him : me), xOf = (i: number): number => X(v.f[i].x);
  function notes(): void {
    for (const n of v.notes) {
      const i = Math.max(0, n.who), x = xOf(i);
      if (n.kind === 'step') { hear(ctx, 'step', { volume: i ? 0.3 : 0.42, rate: (i ? 0.92 : 1.06) + Math.random() * 0.08 }); if (i && o.id === 18) hear(ctx, 'slide', { volume: 0.25 }); } else if (n.kind === 'hop') hear(ctx, 'step', { volume: 0.5, rate: 0.85 }); else if (n.kind === 'lift') { hear(ctx, 'lift', { volume: 0.4, rate: v.f[i].fast ? 1.5 : 1 }); quiet = 0.9; } else if (n.kind === 'fake') hear(ctx, 'lift', { volume: 0.2, rate: 1.3 });
      else if (n.kind === 'air') { hear(ctx, 'air', { volume: 0.55 }); const f = v.f[i], a = pic(ctx, 'air', x + f.dir * 110, FEET + 160, Z.effect, 1.05); a.scaleX = f.dir; void s.run(0.24, (k) => { a.alpha = 1 - k; }).then(() => a.kill()); if (f.act < 1.6) measure(f.x + f.dir * f.reach, v.f[1 - i].x, s.say('short')); else if (!i) s.float(x + 90, FEET + 200, s.say('shorter'), 28, CREAM, 0.4); if (i && o.id === 1 && !g.best[1] && met < 2) { met = 2; say(s.say('second'), 2.2); } }
      else if (n.kind === 'cross') { hear(ctx, 'cross', { volume: 0.7 }); puff((xOf(0) + xOf(1)) / 2, FEET + 200, 8, ['#fbf3df', '#f0cf62']); if (!duo) say(s.say('press'), 1.2); } else if (n.kind === 'slip') { hear(ctx, 'slip', { volume: 0.6 }); } else if (n.kind === 'part') hear(ctx, 'part', { volume: 0.5 }); else if (n.kind === 'both') { hear(ctx, 'cross', { volume: 0.8, rate: 0.8 }); say(s.say('both'), 1.3); }
      else if (n.kind === 'gasp') { hear(ctx, 'gasp', { volume: i ? 0.2 : 0.5 }); if (!i) s.float(x, FEET + 250, s.say('breathe'), 30, CREAM, 0.3); } else if (n.kind === 'call') { hear(ctx, 'block', { volume: 0.5 }); say(s.say('call'), 1.6); }
      else if (n.kind === 'point') void point();
    }
  }
  function start(): void { rush = brain?.rush ?? 0; mem = v.log; if (wall) { o = rowFoe(w.row!, at); him = doll(o.id, o.reach); hisBar.scaleX = o.reach / 4; if (dolls.size > 4) { const [k] = dolls.keys(); if (k !== o.id) { for (const a of dolls.get(k)!.all) a.kill(); dolls.delete(k); } } } v = new Duel(body(mine, { stride: duo ? 1 : o.stride }), duo ? body(mine) : foeBody(o), wide); brain = duo ? null : new Brain(o, Math.random, wall ? 0 : score[0], wall ? 0 : score[1], mem, wall ? 0 : rush); air.last(!wall && Math.max(...score) === need - 1); header(); }
  async function point(): Promise<void> {
    const e = v.end!, won = e.who === 0; begun = false; score[e.who]++; const x = xOf(1 - e.who), d = Math.round(Math.abs(v.f[0].at - v.f[1].at) * 2) / 2;
    if (e.why === 'hit') { hear(ctx, 'hit', { volume: 0.9 }); const b = pic(ctx, 'bang', x - (won ? 1 : -1) * 14, FEET + 214, Z.effect, 1); void s.run(0.5, (k) => { b.scaleX = b.scaleY = 0.5 + 0.7 * easeOut(Math.min(1, k * 4)); b.angle = 12; b.alpha = k > 0.7 ? (1 - k) / 0.3 : 1; }).then(() => b.kill()); puff(x, FEET + 205, 14, ['#fbf3df', '#e2472b', '#f0cf62']); if (duo || won) s.float((X(v.f[0].x) + X(v.f[1].x)) / 2, FEET + 270, s.say('clean'), 34, CREAM, 0.7); else say(s.say(d > 4 ? 'five' : 'four'), 1.4); } else { hear(ctx, 'block', { volume: 0.7 }); say(s.say('edge'), 1.4); }
    if (wall) { if (won) { beaten++; if (++streak % STREAK === 0) left = Math.min(LIVES, left + 1); } else { left--; streak = 0; } at++; } header(); await s.wait(won ? 1 : 1.15);
    const last = wall ? at >= 100 || left <= 0 : score[0] >= need || score[1] >= need; if (last) { finish(); return; } start(); await s.wait(0.25); hear(ctx, 'fan', { volume: 0.4 }); begun = true;
  }
  function finish(): void {
    over = true; air.stop(); ctx.platform.mayLeave(true); if (duo) { ctx.platform.event('level_end', { level: 'duo' }); ctx.goto('result', { duo: duo, score: score }); return; }
    if (wall) { const was = g.rows[w.row!] ?? 0; g.rows[w.row!] = Math.max(was, beaten); save(ctx); ctx.platform.rank.submit(beaten, 'row' + (w.row! + 1)); ctx.platform.event('game_over', { level: 'row' + (w.row! + 1), score: beaten }); ctx.goto('result', { row: w.row, beaten: beaten, was: was, opens: was < OPENS && beaten >= OPENS }); return; }
    const win = score[0] >= need; ctx.platform.event(win ? 'level_end' : 'game_over', { level: o.id, score: score.join('-') }); const got = prizeFor(ctx, g, o.id, score[0], score[1]); ctx.goto('result', { id: o.id, score: score, got: got });
  }

  // ───────── every frame ─────────
  let now = 0; s.each((dt) => {
    now += dt; if (lowT > 0 && (lowT -= dt) <= 0) { low.clear(); lowText = ''; } if (!paused) {
      dt = Math.min(dt, 0.05); if (begun) { hands(); v.f[0].hold = held[0] || v.crossT < 0.12; if (duo) v.f[1].hold = held[1] || v.crossT < 0.12; for (let n = Math.max(1, Math.round(dt * 120)), k = 0; k < n && !v.end; k++) { brain?.think(v, dt / n); v.step(dt / n); if (v.notes.length) notes(); } } else hands();
      quiet = Math.max(0, quiet - dt); air.level(quiet > 0 ? 0.12 : 1);
    }
    const near = Math.abs(v.f[1].x - v.f[0].x);
    for (const i of [0, 1]) {
      const f = v.f[i], d = show(i), lost = !!v.end && v.end.who !== i && v.end.why === 'hit', p = begun || v.end ? poseOf(f, !!v.end, lost) : bow > 0 ? 'bow' : 'ready', breathe = Math.sin(now * (f.breath ? 2.2 : 7) + i * 2) * (f.breath ? 1.5 : 3); let x = X(f.x); if (f.state === 'cross') x += Math.sin(now * 5) * 2;
      d.put(x, FEET, p, dt, p === 'ready' ? breathe : 0, f.state === 'fall' ? 1 / FALL / 0.35 : f.state === 'lift' && f.fast ? 34 : 17); breath[i].forEach((a, k) => { const n = f.b.breath; a.visible = k < n; a.x = x + (k - (n - 1) / 2) * 24; a.y = FEET - 34; a.setImage(ready(ctx, k < f.breath ? 'breath' : 'breath-off')); });
    }
    mineBar.x = X(v.f[0].x) + 2 * TILE; hisBar.x = X(v.f[1].x) - (v.f[1].b.reach / 2) * TILE; mineBar.alpha = near <= v.f[0].reach + 0.01 ? 1 : 0.7; hisBar.alpha = near <= v.f[1].reach + 0.01 ? 1 : 0.7;
    extras();
  });
  // The dozing one snores, the counter counts, the mask changes.
  const over2 = s.text(0, 0, '', 40, CREAM, Z.effect, { font: 'title', room: 60 }); let bow = 1; function extras(): void { const b = brain; over2.visible = false; if (!b || v.end) return; const x = X(v.f[1].x); if (b.asleep && begun) { over2.visible = true; over2.setText('z'); over2.x = x + 20; over2.y = FEET + 270 + Math.sin(now * 2) * 5; } else if (o.id === 7 && b.count > 0 && begun) { over2.visible = true; over2.setText(String(b.count)); over2.x = x; over2.y = FEET + 278; } }
  void marks;

  // ───────── the bow, the fan ─────────
  void (async () => {
    hear(ctx, 'block', { volume: 0.6 }); if (g.lost[o.id] && !duo && !wall) say(s.line(g.lost[o.id] > 1 ? FOE[o.id - 1].win : FOE[o.id - 1].habit), 5); else if (!duo && !wall && !g.best[o.id] && o.id < 3) say(s.say(ctx.input.device === 'touch' ? 'first' : ctx.input.device === 'pad' ? 'pads' : 'keys'), 4.5); else if (duo && ctx.input.device === 'keys') say(s.say('duokeys'), 4); await s.wait(0.75); bow = 0; const fan = pic(ctx, 'fan', 0, 130, Z.effect, 1.15); hear(ctx, 'fan', { volume: 0.6 }); await s.run(0.4, (k) => { fan.scaleX = fan.scaleY = Math.min(1, k * 4); fan.angle = -24 * (1 - easeOut(k)); }); void s.run(0.2, (k) => { fan.alpha = 1 - k; fan.y = 130 - 60 * k; }).then(() => fan.kill()); begun = true;
    // The very first bout: he hits as soon as one stands at four. Say so once, then let the sword teach.
    if (o.id === 1 && !g.best[1] && !duo && !wall) s.each(() => { if (met < 1 && v.f[1].x - v.f[0].x <= 5.1 && begun) { met = 1; if (once(ctx, g, 'dodge')) say(s.say('dodge'), 3); } });
  })();
  // Only so that an automatic playtest can follow.
  ctx.world.spawn({ x: 0, y: 0, tags: ['bout'], update: (a) => { a.state.v = v; a.state.score = score; a.state.begun = begun; a.state.at = at; } });
}
