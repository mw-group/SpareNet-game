// One match against a team: best of three rounds, seen from the side.
import type { Actor, Ctx, Loop } from '../../../engine/api/core';
import { forget, pic } from './art';
import { INK, PAL } from './look';
import { Crew, Ground, Rope } from './puppets';
import { Bout, COST, GOAL, TEAMS, TIME, powerOf, type Mark } from './rules';
import { Page, langOf, say, sk, write, type Lang, type Line } from './ui';
import { T, TEAMS as NAMES } from './words';

export interface Result { won: boolean; rounds: [number, number]; fooled: number; empty: number; fastest: number }
type Kill = { kill(): void };
const wind = (b: number, most: number): string => 'rope.' + Math.max(0, Math.min(4, Math.round((b / most) * 4)));

/** What both kinds of match have on top: where the cloth is, rounds, time. */
export class Top {
  private cloth: Actor; private time: Actor; private pips: Actor[] = [];
  constructor(private ctx: Ctx, left: string, right: string) {
    sk.panel({ x: 0, y: 309, width: 700, height: 92, style: 'card', layer: 60 }); sk.panel({ x: 0, y: 288, width: 520, height: 18, style: 'slot', layer: 61 }); for (const s of [-1, 0, 1]) ctx.world.spawn({ x: s * 252, y: 290, layer: 62, shape: { kind: 'rect', width: s ? 10 : 4, height: s ? 38 : 26, color: s < 0 ? PAL.gold : s > 0 ? PAL.navy : '#8a6a4a', radius: 2 } });
    this.cloth = ctx.world.spawn({ x: 0, y: 288, image: pic(ctx, 'cloth'), layer: 64 }); this.cloth.scaleX = this.cloth.scaleY = 0.36; write(ctx, -250, 333, left, 24, INK, 63, { align: 'left', room: 200 }); write(ctx, 250, 333, right, 24, INK, 63, { align: 'right', room: 200 }); this.time = write(ctx, 0, 334, '60', 27, INK, 63);
    for (const s of [-1, 1]) for (const i of [0, 1]) this.pips.push(ctx.world.spawn({ x: s * (306 + i * 30), y: 290, image: pic(ctx, 'hole'), layer: 62 })); for (const a of this.pips) a.scaleX = a.scaleY = 0.55;
  }
  score(a: number, b: number): void { this.pips.forEach((p, i) => { const on = i < 2 ? a > i : b > i - 2; p.setImage(pic(this.ctx, on ? 'medal' : 'hole')); }); }
  update(x: number, t: number, dt: number): void { this.cloth.x += (Math.max(-1.08, Math.min(1.08, -x / GOAL)) * 252 - this.cloth.x) * Math.min(1, dt * 14); const s = String(Math.max(0, Math.ceil(TIME - Math.max(0, t)))); if (this.time.state.s !== s) { this.time.state.s = s; this.time.setText(s); } }
}
/** Breath of one side, with a line for every shout that is left in it. */
export class Lungs {
  private bar: Actor | null = null; private last = -1; private tone = '';
  constructor(private ctx: Ctx, readonly x: number, readonly most: number, readonly w = 330, readonly y = -314) { sk.panel({ x, y: y - 4, width: w + 84, height: 62, style: 'card', layer: 60 }); const l = ctx.world.spawn({ x: x - w / 2 - 6, y, image: pic(ctx, 'lung'), layer: 62 }); l.scaleX = l.scaleY = 0.72; sk.panel({ x: x + 20, y, width: w, height: 28, style: 'slot', layer: 61 }); for (let v = COST; v < most; v += COST) ctx.world.spawn({ x: x + 20 - w / 2 + (v / most) * w, y, layer: 63, shape: { kind: 'rect', width: 3, height: 28, color: '#fbf0d8' } }); }
  update(v: number): void { const w = Math.round((v / this.most) * this.w), tone = v < COST ? PAL.red : v < COST * 2 ? PAL.gold : PAL.good; if (w === this.last && tone === this.tone) return; this.last = w; if (!this.bar || tone !== this.tone) { this.bar?.kill(); this.tone = tone; this.bar = this.ctx.world.spawn({ x: 0, y: this.y, layer: 62, shape: { kind: 'rect', width: this.w, height: 22, color: tone } }); } this.bar.scaleX = Math.max(0.001, w / this.w); this.bar.x = this.x + 20 - this.w / 2 + w / 2; }
}

export class Match {
  private bout!: Bout; private us: Crew; private them: Crew; private rope: Rope; private ground: Ground; private top: Top; private lungs: Lungs; private lang: Lang; private score: [number, number] = [0, 0]; private state: 'play' | 'end' | 'card' = 'play'; private age = 0; private heave = 0; private power = 0; private hurt = 0; private wait = 0; private press: { t: number; y: number; done: boolean } | null = null; private dug = 0; private note: Kill[] = []; private noteEnd = 0; private creak: Loop; private crowd: Loop; private fog: Actor[] = []; private icon: Actor | null = null; private page: Page | null = null; private hand: Actor | null = null; private fooled = 0; private empty = 0; private fastest = 99; private hits = 0; private lesson: number; private plate: Kill[] = []; private plateText = ''; private stepT = 0; private shift = 0; private puffs: { a: Actor; vx: number; vy: number; t: number }[] = [];
  constructor(private ctx: Ctx, readonly no: number, private levels: number[], first: boolean, private done: (r: Result) => void) {
    this.lang = langOf(ctx); forget(ctx, String(no)); const t = TEAMS[no]; this.ground = new Ground(ctx, t.place); this.rope = new Rope(ctx); this.them = new Crew(ctx, 1, String(no)); this.us = new Crew(ctx, -1, 'us'); this.top = new Top(ctx, say(T.we, this.lang), say(NAMES[no][0], this.lang)); this.lungs = new Lungs(ctx, -420, powerOf(levels).lungs); this.lesson = first ? 0 : 9;
    this.creak = ctx.audio.loop('creak', { volume: 0 }); this.crowd = ctx.audio.loop('crowd', { volume: 0.12 }); this.round();
  }
  private round(): void { this.bout = new Bout(TEAMS[this.no], powerOf(this.levels), () => this.ctx.random.next()); this.state = 'play'; this.heave = this.hurt = 0; this.press = null; this.hint(say(T.ready, this.lang)); this.ctx.audio.play('whistle', { volume: 0.5 }); this.top.score(...this.score); for (const f of this.fog) f.kill(); this.fog = []; }
  get playing(): boolean { return this.state === 'play'; }

  // ───────── Words on the field ─────────
  private hint(text: string): void { if (text === this.plateText) return; this.plateText = text; for (const a of this.plate) a.kill(); this.plate = []; if (!text) return; const t = write(this.ctx, 150, -314, text, 28, INK, 66, { room: 640 }); this.plate = [t, sk.panel({ x: 150, y: -316, width: Math.max(220, t.width * t.scaleX + 50), height: 60, style: 'note', layer: 65 })]; }
  private flash(line: Line, color: string, big = 34): void { for (const a of this.note) a.kill(); const t = write(this.ctx, 0, 176, say(line, this.lang), big, color, 72, { font: 'title', room: 560 }), p = sk.panel({ x: 0, y: 174, width: t.width * t.scaleX + 56, height: big + 34, style: 'note', layer: 71 }); this.note = [t, p]; this.noteEnd = this.age + 1.15; }
  private shout(v: number): void { const [x, y] = this.us.headOf(0), c = this.ctx, z = c.world.spawn({ x: x + 46, y: y + 92, image: pic(c, 'zap'), layer: 68 }), s = 0.55 + v * 0.55, t = write(c, x + 46, y + 94, say(T.heave, this.lang), 26 + v * 18, PAL.red, 69, { font: 'title', room: 190 }); z.scaleX = z.scaleY = s * 0.5; void z.tween({ scaleX: Math.max(s, (t.width * t.scaleX + 62) / 200), scaleY: s * 0.85 }, 0.09, 'back'); c.time.after(0.55, () => { void z.tween({ alpha: 0 }, 0.2).then(() => z.kill()); void t.tween({ alpha: 0 }, 0.2).then(() => t.kill()); }); }
  private burst(name: string, x: number, y: number, n: number, sp: number): void { for (let i = 0; i < n; i++) { const a = this.ctx.world.spawn({ x: x + this.ctx.random.range(-30, 30), y, image: pic(this.ctx, name), layer: 45 }); a.scaleX = a.scaleY = this.ctx.random.range(0.5, 1); this.puffs.push({ a, vx: this.ctx.random.range(-sp, sp), vy: this.ctx.random.range(0.4, 1) * sp, t: 0.7 }); } }

  private call(ago: number): void {
    const b = this.bout; if (b.t < 0) { return; } const m = b.call(ago); if (!m) return; const { ctx } = this, q = b.breath + COST, crew = m.breath < COST ? 'ho2' : q < COST * 2 ? 'ho5' : 'ho8'; ctx.audio.play('lead' + this.lang, { volume: 0.8 }); ctx.time.after(0.09, () => ctx.audio.play(crew, { volume: m.good > 0.9 ? 0.95 : 0.6 })); this.heave = 1; this.power = m.good; this.shout(m.good); this.stepT = 0.4;
    if (m.breath < COST) { this.empty++; this.flash(T.empty, PAL.low); } else if (m.good === 0.5 || (m.good < 0.3 && b.now.quirk === 'sand')) { this.flash(T.slip, PAL.low); ctx.audio.play('slide', { volume: 0.6 }); } else if (m.good > 0.9) { this.hits++; this.hurt = 1; ctx.audio.play('thud', { volume: 0.7 }); this.burst('clod', this.shift - 180, -190, 7, 240); this.burst('dust', this.shift + 150, -200, 3, 90); if (this.lesson < 9) this.lesson++; } else if (m.fake) this.flash(T.fooled, PAL.red); else if (b.now.hit && m.off === 0) this.flash(T.late, PAL.low); else this.flash(m.off < 0 ? (Math.abs(m.off) > 0.35 ? T.earlyH : T.early) : T.late, PAL.low);
  }
  private read(dt: number): void {
    const { input } = this.ctx, q = input.pointer; if (q.pressed && !(q.x > 540 && q.y > 260)) this.press = { t: input.age(), y: q.y, done: false };
    const p = this.press; let dig = input.stick('move').y < -0.5; if (p) { if (!q.down) { if (!p.done) this.call(p.t); this.press = null; } else { p.t += p.done ? 0 : dt; const down = p.y - q.y; if (!p.done && down > 14) p.done = true; else if (!p.done && p.t > 0.06) { p.done = true; this.call(p.t); } if (p.done && down > 34) dig = true; } } this.bout.dug = dig; if (input.pressed('ok')) this.call(input.age('ok'));
  }
  private notes(): void {
    const { ctx, bout: b } = this, foggy = b.quirk === 'fog', front = 118;
    for (const n of b.notes.splice(0)) {
      if (n.kind === 'inhale' && b.t > -9) { ctx.audio.play('in', { volume: foggy ? 1 : 0.55, rate: Math.min(1.9, 1.5 / Math.max(0.5, b.now.inhale)) }); if (b.quirk === 'apron') this.ctx.time.after(0.15, () => { if (this.state === 'play') this.burst('puff', this.shift + front + 60, 20, 4, 60); }); }
      if (n.kind === 'pull') { ctx.audio.play('tug', { volume: 0.35, rate: 0.9 + (this.no % 4) * 0.07 }); const [x, y] = this.them.headOf(0); const a = ctx.world.spawn({ x: x - 60, y: y - 26, image: pic(ctx, 'puff'), layer: 44 }); a.scaleX = a.scaleY = 0.5; this.puffs.push({ a, vx: -70, vy: 14, t: 0.7 }); }
      if (n.kind === 'glance') ctx.audio.play('glance', { volume: 0.35 }); if (n.kind === 'fake') { ctx.audio.play('in', { volume: foggy ? 0.8 : 0.4, rate: 2.1 }); } if (n.kind === 'shout') { ctx.audio.play('other', { volume: 0.5 }); this.mark('horn'); } if (n.kind === 'watch') this.mark('watch', 1.8); if (n.kind === 'stamp') { ctx.audio.play('stamp', { volume: 0.8 }); this.burst('dust', this.shift + 106 + 7 * 59, -180, 5, 110); }
      if (n.kind === 'bell') ctx.audio.play('bell'); if (n.kind === 'won' || n.kind === 'lost') this.finish(n.kind === 'won');
    }
  }
  private mark(name: string, seconds = 0.7): void { this.icon?.kill(); const a = (this.icon = this.ctx.world.spawn({ x: this.shift + 330, y: 190, image: pic(this.ctx, name), layer: 46 })); a.scaleX = a.scaleY = 0.6; void a.tween({ scaleX: 1, scaleY: 1 }, 0.15, 'back'); this.ctx.time.after(seconds, () => a.kill()); }
  private finish(won: boolean): void {
    const { ctx, bout: b } = this; this.state = 'end'; this.wait = 2.3; this.score[won ? 0 : 1]++; this.fooled += b.fooled; if (won && b.t < this.fastest) this.fastest = b.t; this.top.score(...this.score); this.hint(''); this.flash(won ? T.won : T.lost, won ? PAL.red : PAL.navy, 52); this.noteEnd = this.age + 2.2; ctx.audio.play(won ? 'cheer' : 'aww', { volume: 0.8 }); ctx.time.after(0.35, () => { ctx.audio.play('fall', { volume: 0.7 }); this.burst('dust', this.shift + (won ? -330 : 330), -180, 9, 170); });
  }
  private after(): void {
    const [a, z] = this.score, b = this.bout; if (a === 2 || z === 2) { this.state = 'card'; this.done({ won: a === 2, rounds: [a, z], fooled: this.fooled, empty: this.empty, fastest: this.fastest }); return; } if (b.over > 0) { this.round(); return; }
    // The three worst shouts, each against the breath it belonged to.
    this.state = 'card'; const { ctx, lang } = this, p = (this.page = new Page(ctx, 120)); p.shade(0.35); p.panel(0, 20, 980, 480); const worst = b.marks.filter((m) => m.good < 0.9).sort((x, y) => this.weight(y) - this.weight(x)).slice(0, 3).sort((x, y) => x.t - y.t); p.text(0, 212, say(worst.length ? T.replay : T.none, lang), worst.length ? 38 : 32, INK, { font: 'title', room: 900 });
    worst.forEach((m, i) => { const x = (i - (worst.length - 1) / 2) * 306, br = b.list.filter((q) => q.at <= m.t + 0.6).pop()!, k = 250 / (br.len + 1.2), x0 = x - 125 + 0.6 * k, cx = Math.max(x - 130, Math.min(x + 130, x0 + (m.t - br.at) * k)); p.panel(x, 40, 290, 230, 'note', 1); for (let j = 0; j < 26; j++) { const u = (j / 25) * br.inhale, h = 8 + 70 * Math.sin((Math.PI * j) / 25) ** 0.6, a = p.keep(ctx.world.spawn({ x: x0 + u * k, y: -10 + h / 2, layer: 123, shape: { kind: 'rect', width: Math.max(4, (br.inhale * k) / 24), height: h, color: PAL.teal } })); a.alpha = 0.85; } p.keep(ctx.world.spawn({ x, y: -12, layer: 122, shape: { kind: 'rect', width: 262, height: 4, color: '#b98a56' } }));
      p.keep(ctx.world.spawn({ x: cx, y: 36, layer: 125, shape: { kind: 'rect', width: 5, height: 100, color: PAL.red } })); const g = p.image(cx, 98, pic(ctx, 'horn'), 0.42, 6); void g; p.text(x, -46, say(m.fake ? T.fooled : m.breath < COST ? T.empty : m.off < 0 ? T.early : T.late, lang), 28, PAL.red, { room: 270 }); });
    if (worst.length) { p.keep(ctx.world.spawn({ x: -220, y: -108, layer: 124, shape: { kind: 'rect', width: 26, height: 18, color: PAL.teal } })); p.text(-196, -108, say(T.theirs, lang), 24, INK, { align: 'left', room: 200 }); p.keep(ctx.world.spawn({ x: 70, y: -108, layer: 124, shape: { kind: 'rect', width: 6, height: 24, color: PAL.red } })); p.text(90, -108, say(T.yours, lang), 24, INK, { align: 'left', room: 200 }); }
    p.button(0, -172, 320, 80, say(T.next, lang), () => { p.kill(); this.page = null; this.round(); }, 'main', 32); p.point();
  }
  private weight(m: Mark): number { return (m.fake ? 3 : 0) + (m.breath < COST ? 2 : 0) + Math.abs(m.off); }

  update(dt: number): void {
    const { ctx, bout: b } = this; this.age += dt; if (this.state === 'play') { this.read(dt); b.ease = this.lesson < 2 ? 0.25 : this.lesson < 4 ? 0.6 : 1; b.step(dt); this.notes(); } if (this.state === 'end') { this.wait -= dt; if (this.wait <= 0) this.after(); } if (this.page) this.page.update(dt); if (this.note.length && this.age > this.noteEnd) { for (const a of this.note) a.kill(); this.note = []; }
    this.heave = Math.max(0, this.heave - dt * 1.5); this.hurt = Math.max(0, this.hurt - dt * 1.3); this.dug += ((b.dug ? 1 : 0) - this.dug) * Math.min(1, dt * 12); this.stepT = Math.max(0, this.stepT - dt); const goal = -b.x * 1.5; this.shift += (goal - this.shift) * Math.min(1, dt * 12); const over = this.state === 'play' ? 0 : b.over, e = 1 - Math.min(1, Math.max(0, (this.wait - 1.5) / 0.7)), fall = this.state === 'play' ? 0 : this.state === 'card' ? 1 : e;
    const tired = b.breath < COST, h = this.heave * (0.45 + this.power * 0.55), sink = h * h * (3 - 2 * h); this.ground.update(b.x, this.shift); this.lungs.update(b.breath); this.top.update(b.x, b.t, dt); this.creak.volume = this.state === 'play' && b.t > 0 ? 0.1 + 0.2 * (1 - b.lift()) : 0; this.crowd.volume = 0.1 + Math.abs(b.x) / 500;
    for (let i = 0; i < 8; i++) {
      const w = Math.sin(this.age * 2.2 + i * 1.3), late = Math.max(0, Math.min(1, sink)), lv = this.levels[0] * 0.35;
      this.us.pose(i, this.shift, { lean: 13 + lv * 0.5 + late * (24 + lv) + w * 1.2 - (tired ? 5 : 0) - (over < 0 ? fall * 40 : 0), lift: tired ? 0.35 + 0.3 * Math.sin(this.age * 6 + i) : Math.max(0, 0.16 * w), low: this.dug * 0.9 + late * 0.25, face: over > 0 ? 4 : over < 0 ? 5 : this.heave > 0.25 ? (i === 0 ? 6 : 2) : tired ? 1 : b.dug ? 2 : 0, fall: over > 0 ? fall : 0, step: Math.sin(this.stepT * 26) * (this.stepT > 0 ? 1 : 0) });
      const half = i > 3 ? 1 : 0, lift = this.state === 'play' ? b.lift(half) : 0, sway = b.quirk === 'boat' ? Math.sin(this.age * 1.8) * 8 : 0, smith = b.quirk === 'smith' ? Math.min(8, Math.max(0, b.t) * 0.16) : 0, tug = lift < 0.05 ? 1 : 0, gl = i === 7 && b.glance && this.state === 'play';
      this.them.pose(i, this.shift, { lean: 17 + smith + tug * 7 - lift * 13 - this.hurt * 22 + sway + w * 1.1 - (over > 0 ? fall * 34 : 0), lift, low: tug * 0.12, face: over > 0 ? 5 : over < 0 ? 4 : gl ? 3 : this.hurt > 0.45 ? 5 : lift > 0.12 ? 1 : 2, fall: over < 0 ? fall : 0, step: this.hurt > 0.3 ? Math.sin(this.age * 24) : 0 });
      if (gl && !this.icon?.alive) { const [x, y] = this.them.headOf(7); const g = (this.icon = ctx.world.spawn({ x: x - 34, y: y + 52, image: pic(ctx, 'gleam'), layer: 47 })); g.scaleX = g.scaleY = 0.3; void g.tween({ scaleX: 0.95, scaleY: 0.95, angle: 45 }, 0.16, 'back'); ctx.time.after(0.5, () => g.kill()); }
    }
    this.rope.update(this.shift, 1 - b.lift() * 0.8, wind(b.breath, b.own.lungs), 'rope.5', this.age);
    const fog = b.quirk === 'fog' && this.state === 'play'; if (fog && !this.fog.length) for (let i = 0; i < 9; i++) { const a = ctx.world.spawn({ x: 400 + (i % 3) * 120, y: 130 - Math.floor(i / 3) * 110, image: pic(ctx, 'mist'), layer: 48 }); a.alpha = 0; a.scaleX = a.scaleY = 1.5; this.fog.push(a); } this.fog.forEach((a, i) => { a.alpha += ((fog ? 0.96 : 0) - a.alpha) * Math.min(1, dt * 1.4); a.x = 430 + this.shift + (i % 3) * 120 + Math.sin(this.age * 0.5 + i) * 24; });
    this.puffs = this.puffs.filter((p) => { p.t -= dt; p.vy -= (p.a.layer === 45 ? 420 : 0) * dt * (p.vy < 100 && p.vy > -60 ? 0.2 : 1); p.a.x += p.vx * dt; p.a.y += p.vy * dt; p.a.alpha = Math.min(1, p.t * 3); if (p.t <= 0) p.a.kill(); return p.t > 0; });
    this.teach();
  }
  private teach(): void {
    const { bout: b, lang, ctx } = this; if (this.state !== 'play') { this.hand?.kill(); this.hand = null; return; } const d = ctx.input.device; let line = ''; const early = this.lesson < 2 || (this.lesson < 4 && this.no === 0);
    if (b.t < 0) line = say(T.ready, lang); else if (b.breath < COST) line = say(this.no === 0 && this.lesson < 6 ? T.tired : d === 'touch' ? T.dig : T.digK, lang); else if (this.lesson < 2) line = say(T.tip1, lang); else if (this.lesson < 4) line = say(T.find, lang); this.hint(line);
    const up = b.t > 0 && b.now.inhale > 0 && b.t - b.now.at < b.now.inhale * 0.85 && b.t - b.now.at > b.now.inhale * 0.12 && !b.now.hit; if (early && this.lesson < 2 && up) { if (!this.hand) { const x = ctx.world.spawn({ x: 0, y: -210, image: pic(ctx, 'hand'), layer: 73 }); this.hand = x; const w = write(ctx, 0, -130, say(d === 'touch' ? T.tap : d === 'pad' ? T.pad : T.key, lang), 44, PAL.red, 74, { font: 'title', outline: { color: '#fff8e8', width: 7 } }); const old = x.kill.bind(x); x.kill = () => { w.kill(); old(); }; } this.hand.scaleX = this.hand.scaleY = 1 + 0.14 * Math.sin(this.age * 12); } else if (this.hand) { this.hand.kill(); this.hand = null; }
  }
  kill(): void { this.page?.kill(); this.creak.stop(); this.crowd.stop(); }
}
