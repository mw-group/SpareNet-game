// One time out on a hillside: lever, two dogs, a flock.
import type { Actor, Ctx, Loop } from '../../../engine/api/core';
import { at as seen, deep as depth, forget, hillside, pic } from './art';
import { INK, PAL } from './look';
import { POOL, SHEETS, Trial, type Course, type Sound } from './rules';
import { langOf, say, sk, write, type Lang, type Line } from './ui';
import { CALLS, NO, T } from './words';

export interface Setup { course: Course; field: number; race: boolean; level: number; pair: [number, number]; name: Line; lesson: 0 | 1 | 2 }
const LX = -574, LY0 = -290, LY1 = 10, WALK: [number, number] = [500, -118], DOWN: [number, number][] = [[398, -264], [558, -264]];
/** The small fields are looked at from nearer: on a phone a sheep must stay as big as a fingertip. */
let zoom = 1, slide = 0;
const TALL = 0.95, DROP = -20, at = (x: number, y: number): [number, number] => { const [a, b] = seen(x, y > 43 ? 43 + (y - 43) * 0.3 : y); return [a * zoom + slide, b * TALL + DROP]; }, deep = (y: number): number => depth(y) * zoom;
/** As near as possible with every gate and the fold clear of the lever at the left and the buttons at the right. */
function frame(c: Course, near: number): void {
  const spots: [x: number, left: number, right: number][] = c.gates.flatMap((g) => [-3.5, 3.5].map((d): [number, number, number] => { const [x, y] = seen(g.x + d, g.y); return [x, y > 110 ? -620 : y > -70 ? -425 : -505, y < -30 ? 354 : 620]; })); for (const d of [-4.4, 4.4]) spots.push([seen(c.pen.x + d, c.pen.y)[0], -505, 332]);
  for (zoom = near; zoom > 0.8; zoom -= 0.02) { const lo = Math.max(...spots.map(([x, l]) => l - x * zoom)), hi = Math.min(...spots.map(([x, , r]) => r - x * zoom)); if (lo <= hi) { slide = Math.max(lo, Math.min(hi, 0)); return; } } slide = 0;
}
/** Where the flock went last time, field by field. */
const ghosts: Record<string, [number, number][]> = {};
interface Body { a: Actor; shade: Actor; look: number; pose: string; step: number }

export class Run {
  readonly t: Trial; private lang: Lang; private sheep: Body[] = []; private dogs: Body[] = []; private tufts: { a: Actor; x: number; y: number }[] = []; private posts: Actor[][] = []; private mark: Actor; private tip: Actor; private knob: Actor; private btn: Actor[] = []; private face: Actor[] = []; private walkBtn: Actor[] = []; private time: Actor; private bar: Actor; private count: Actor; private grab = -1; private age = 0; private note: { kill(): void }[] = []; private noteEnd = 0; private bleat = 2; private hand: Actor | null = null; private hint = ''; private hints: { kill(): void }[] = []; private wait = 0; private wool: Loop; private told = -9; private winds: Actor[] = []; private words: { a: Actor; b: Actor; end: number }[] = []; private touched = false; private lit = '';
  constructor(private ctx: Ctx, private s: Setup, private done: (t: Trial) => void) {
    this.lang = langOf(ctx); this.t = new Trial(s.course, s.race, s.level, s.pair, () => ctx.random.next()); forget(ctx, String(s.field)); frame(s.course, s.field >= 0 && s.field < 5 ? 1.3 : 1.16); const hill = hillside(ctx, s.field); hill.scaleX = Math.max(zoom, (ctx.screen.full.width / 2 + Math.abs(slide)) / 850); hill.scaleY = TALL; hill.x = slide; hill.y = DROP; const c = s.course;
    for (const [x, y] of ghosts[c.id] ?? []) { const [sx, sy] = at(x, y), a = ctx.world.spawn({ x: sx, y: sy, image: pic(ctx, 'dot'), layer: 1 }); a.alpha = 0.5; a.scaleX = a.scaleY = 0.8 * deep(y); }
    if (c.pool) { const [x, y] = at(POOL.x, POOL.y), a = ctx.world.spawn({ x, y, image: pic(ctx, 'pool'), layer: 1.5 }); a.scaleX = (POOL.w * 60 * deep(POOL.y)) / 372; a.scaleY = 0.62; } if (c.sheet) for (const [x, y] of SHEETS) this.put('sheet', x, y, 0.95, 40);
    for (let i = 0; i < 74; i++) { const x = -24 + ((i * 17.3) % 48), y = 3 + ((i * 11.9) % 40), a = this.put('tuft', x, y, 1, 8, -8); this.tufts.push({ a, x, y }); }
    for (const g of c.gates) this.posts.push([-3.5, 3.5].map((d) => this.put('post.0', g.x + d, g.y, 0.92, 44)));
    const { x: px, y: py } = c.pen; [-3, 3].forEach((d) => { const a = this.put('penside', px + d, py - 0.4, 0.95, 8); a.scaleY *= 0.62; }); const [fx, fy] = at(px, py - 2); const f = ctx.world.spawn({ x: fx, y: fy + 16, image: pic(ctx, 'pen'), layer: 21.6 }); f.scaleX = f.scaleY = 0.86 * deep(py); this.put('ge', px - 5.3, py - 1.6, 0.72, 52);
    this.mark = ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, 'tip'), layer: 26 }); this.mark.angle = 180; this.tip = ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, 'tip'), layer: 1.8 }); this.tip.alpha = 0;
    this.t.sheep.forEach((q) => this.sheep.push(this.body(`sheep.${q.tough ? 1 : 0}.3`))); this.t.dogs.forEach((_, i) => this.dogs.push(this.body(`dog.${s.pair[i]}.0.${i}`)));
    // The lever, with both words.
    sk.panel({ x: LX, y: (LY0 + LY1) / 2, width: 66, height: LY1 - LY0 + 78, style: 'slot', layer: 60 }); for (let i = 0; i < 7; i++) ctx.world.spawn({ x: LX, y: LY0 + (i * (LY1 - LY0)) / 6, layer: 61, shape: { kind: 'rect', width: i % 6 ? 20 : 34, height: 3, color: '#f0d48a' } }); this.knob = ctx.world.spawn({ x: LX, y: 0, image: pic(ctx, 'knob'), layer: 63 }); this.knob.scaleX = this.knob.scaleY = 1.12;
    this.label(LX + 88, LY1 + 14, T.together, 24); this.label(LX + 88, LY0 - 6, T.apart, 24);
    s.pair.forEach((k, i) => { const [x, y] = DOWN[i], b = ctx.world.spawn({ x, y, image: pic(ctx, `btn.${i}.0`), layer: 60 }); b.scaleX = b.scaleY = 0.86; this.btn.push(b); const d = ctx.world.spawn({ x: x + 4, y: y + 12, image: pic(ctx, `dog.${k}.2.${i}`), layer: 62 }); d.scaleX = d.scaleY = 0.82; this.face.push(d); }); this.face.forEach((_, i) => { const w = write(ctx, DOWN[i][0], DOWN[i][1] - 38, '', 23, PAL.cream, 62, { room: 104 }); this.btn.push(w); });
    this.walkUi(false);
    // Time, gates, whistles.
    sk.panel({ x: -60, y: 324, width: 1040, height: 54, style: 'card', layer: 60 }); write(ctx, -560, 325, say(s.name, this.lang), 26, INK, 62, { font: 'title', align: 'left', room: 270 }); if (s.race) { const r = ctx.world.spawn({ x: -262, y: 325, image: pic(ctx, 'star'), layer: 62 }); r.scaleX = r.scaleY = 0.62; } sk.panel({ x: -60, y: 324, width: 330, height: 24, style: 'slot', layer: 61 }); this.bar = ctx.world.spawn({ x: -60, y: 324, layer: 62, shape: { kind: 'rect', width: 324, height: 16, color: '#3fae68' } }); this.time = write(ctx, 154, 325, '', 26, INK, 62); const w = ctx.world.spawn({ x: 268, y: 323, image: pic(ctx, 'whistle'), layer: 62 }); w.scaleX = w.scaleY = 0.42; this.count = write(ctx, 326, 325, '0', 28, INK, 62);
    if (c.wind) for (let i = 0; i < 5; i++) { const a = ctx.world.spawn({ x: -700 + i * 300, y: 130 - ((i * 97) % 300), image: pic(ctx, 'wind'), layer: 24 }); a.alpha = 0.55; this.winds.push(a); }
    this.wool = ctx.audio.loop('meadow', { volume: 0.35 }); if (!s.lesson) this.say(CALLS[0], 'caller.0', 4, c.sheep); ctx.audio.play('send', { volume: 0.6 }); this.place(0);
  }
  private label(x: number, y: number, l: Line, size: number): void { const t = write(this.ctx, x, y, say(l, this.lang), size, INK, 62, { room: 130 }); sk.panel({ x, y: y - 1, width: t.width * t.scaleX + 26, height: size + 16, style: 'note', layer: 61 }); t.x = x; }
  /** A thing standing on the grass; `lift` is how far its middle is above its foot. */
  private put(name: string, x: number, y: number, size: number, lift: number, layer = 0): Actor { const k = deep(y), [sx, sy] = at(x, y), a = this.ctx.world.spawn({ x: sx, y: sy + lift * k * size, image: pic(this.ctx, name), layer: 10 + (44 - y) * 0.25 + layer }); a.scaleX = a.scaleY = k * size; return a; }
  private body(name: string): Body { const c = this.ctx; return { a: c.world.spawn({ x: 0, y: 0, image: pic(c, name) }), shade: c.world.spawn({ x: 0, y: 0, image: pic(c, 'shade'), layer: 2 }), look: 1, pose: name, step: c.random.next() * 3 }; }
  /** In the very first lesson the dogs walk up only when they are behind the flock. */
  private get behind(): boolean { return this.t.arc > 0.85 && !this.t.dogs.some((q) => q.a > 34); }
  private walkUi(on: boolean): void { for (const a of this.walkBtn) a.kill(); const [x, y] = WALK, b = sk.panel({ x, y, width: 212, height: 92, style: on ? 'gold' : 'sea', layer: 60 }); this.walkBtn = [b, write(this.ctx, x, y + 2, say(T.walk, this.lang) + (this.ctx.input.device === 'keys' ? (this.lang ? '（空格）'.replace('空格', this.lang === 1 ? 'スペース' : '空格') : ' (Space)') : ''), 30, on ? INK : PAL.cream, 62, { room: 190 })]; }
  /** Somebody speaks, in the sky where no sheep are. */
  private say(l: Line, who: string, seconds: number, ...v: number[]): void { if (this.hint && this.s.lesson) return; for (const a of this.note) a.kill(); const c = this.ctx, t = write(c, -50, -314, say(l, this.lang, ...v), 26, INK, 66, { room: 640 }), w = t.width * t.scaleX, p = sk.panel({ x: -80, y: -316, width: w + 130, height: 66, style: 'note', layer: 64 }), f = c.world.spawn({ x: -80 - w / 2 - 28, y: -308, image: pic(c, 'face.' + who), layer: 66 }); f.scaleX = f.scaleY = 0.36; this.note = [t, p, f]; this.noteEnd = this.age + seconds; this.told = this.age; }
  private float(l: Line, x: number, y: number): void { const c = this.ctx, a = write(c, x, y, say(l, this.lang), 25, INK, 30), b = sk.panel({ x, y: y - 1, width: a.width + 28, height: 44, style: 'note', layer: 29 }); this.words.push({ a, b, end: this.age + 1.8 }); }
  private blow(k: Sound | null): void { if (!k) { return; } if (k === 'stand') return; const { audio } = this.ctx; audio.play(k, { volume: this.s.course.wind ? 0.5 : 0.75 }); this.count.setText(String(this.t.whistles)); this.count.scaleX = this.count.scaleY = 1.35; void this.count.tween({ scaleX: 1, scaleY: 1 }, 0.2); }
  private lie(i: number): void { this.blow(this.t.lie(i)); }

  private read(dt: number): void {
    const { input } = this.ctx, { t } = this, v = input.stick('move').y; let arc = t.arc;
    for (const f of input.pointers) {
      if (f.pressed && f.x < LX + 90 && f.y < LY1 + 70) this.grab = f.id; if (f.id === this.grab) { if (f.down || f.pressed) arc = Math.max(0, Math.min(1, (f.y - LY0) / (LY1 - LY0))); else this.grab = -1; }
      if (f.pressed && f.id !== this.grab) { DOWN.forEach(([x, y], i) => { if (Math.hypot(f.x - x, f.y - y) < 78) this.lie(i); }); if (Math.abs(f.x - WALK[0]) < 124 && Math.abs(f.y - WALK[1]) < 54) { this.touched = !t.walk; this.blow(t.walkUp(!t.walk)); } }
    }
    if (Math.abs(v) > 0.35) arc = Math.max(0, Math.min(1, arc + v * dt * 0.95)); if (arc !== t.arc) this.blow(t.lever(arc));
    if (input.pressed('ok')) this.touched = false; if (this.s.lesson === 1 && !this.behind && !t.walk) this.touched = false; const hold = (input.down('ok') || this.touched) && (this.s.lesson !== 1 || t.walk || this.behind); if (hold !== t.walk) this.blow(t.walkUp(hold)); if (input.pressed('left')) this.lie(0); if (input.pressed('right')) this.lie(1); if (input.pressed('both')) for (const i of [0, 1]) if (t.lying(i)) this.lie(i);
  }
  private place(dt: number): void {
    const { t, ctx } = this, walks = Math.floor(this.age * 7);
    t.sheep.forEach((q, i) => { const b = this.sheep[i], k = deep(q.y), [x, y] = at(q.x, q.y), v = Math.hypot(q.vx, q.vy); if (Math.abs(q.vx) > 0.25) b.look = q.vx > 0 ? -1 : 1; const n = `sheep.${q.tough ? 1 : 0}.${q.look > 0 || (q.stop > 0 && v < 0.4) ? 2 : v > 0.25 ? (walks + i) % 2 : t.over || Math.sin(this.age * 0.5 + i * 2) > -0.3 ? 3 : 2}`; if (n !== b.pose) { b.pose = n; b.a.setImage(pic(ctx, n)); } const hop = v > 0.4 ? Math.abs(Math.sin(this.age * 11 + i)) * 4 * Math.min(1, v / 2) : 0, s = 1.24 * k; b.a.x = x; b.a.y = y + (28 + hop) * s; b.a.scaleX = s * b.look; b.a.scaleY = s; b.a.layer = 10 + (44 - q.y) * 0.25; b.shade.x = x; b.shade.y = y; b.shade.scaleX = b.shade.scaleY = s; });
    t.dogs.forEach((q, i) => { const b = this.dogs[i], k = deep(q.y), [x, y] = at(q.x, q.y), v = Math.hypot(q.vx, q.vy), [cx] = t.centre; if (v > 1.5 && Math.abs(q.vx) > 0.8) b.look = q.vx > 0 ? -1 : 1; else if (v <= 1.5) b.look = cx > q.x ? -1 : 1; const n = `dog.${this.s.pair[i]}.${q.down ? 3 : q.ears > 0.4 && v < 3 ? 4 : v > 0.8 ? walks % 2 : 2}.${i}`; if (n !== b.pose) { b.pose = n; b.a.setImage(pic(ctx, n)); } const s = 1.26 * k; b.a.x = x; b.a.y = y + 32 * s; b.a.scaleX = s * b.look; b.a.scaleY = s; b.a.layer = 10 + (44 - q.y) * 0.25; b.shade.x = x; b.shade.y = y; b.shade.scaleX = b.shade.scaleY = s * 1.05;
      const f = `dog.${this.s.pair[i]}.${t.lying(i) ? 3 : 2}.${i}`; if (this.face[i].state.f !== f) { this.face[i].state.f = f; this.face[i].setImage(pic(ctx, f)); this.btn[i].setImage(pic(ctx, `btn.${i}.${t.lying(i) ? 1 : 0}`)); this.btn[2 + i].setText(say(t.lying(i) ? T.up : T.down, this.lang) + (ctx.input.device === 'keys' ? (i ? ' L' : ' J') : ctx.input.device === 'pad' ? (i ? ' RB' : ' LB') : '')); } });
    for (const u of this.tufts) { let g = Math.sin(this.age * 1.3 + u.x) * 5 + (this.s.course.wind ? -16 : 0); for (const d of t.dogs) { const dx = u.x - d.x, r = Math.hypot(dx, u.y - d.y); if (r < 11 && !d.down) g -= Math.sign(dx) * (1 - r / 11) * 62; } u.a.angle += (g - u.a.angle) * Math.min(1, dt * 7); }
    this.knob.y = LY0 + t.arc * (LY1 - LY0);
  }
  update(dt: number): void {
    const { t, ctx, s } = this; this.age += dt; if (!t.over) { this.read(dt); t.step(dt); } else { this.wait -= dt; for (const q of t.sheep) { const p = s.course.pen, dx = p.x - q.x, dy = p.y - 0.2 - q.y, d = Math.hypot(dx, dy), far = 0.5 + s.course.sheep * 0.1; if (t.over > 0 && d > far) { q.vx = (dx / d) * 2; q.vy = (dy / d) * 2; q.x += q.vx * dt; q.y += q.vy * dt; } else q.vx = q.vy = 0; } if (this.wait < 0 && this.wait > -50) { this.wait = -99; this.done(t); } }
    if (t.walk !== (this.lit === 'on')) { this.lit = t.walk ? 'on' : 'off'; this.walkUi(t.walk); }
    this.notes(); this.place(dt); const left = Math.max(0, t.limit - t.t), full = left / t.limit; this.bar.scaleX = Math.max(0.001, full); this.bar.x = -60 - 162 * (1 - full); const sec = String(Math.ceil(left)); if (this.time.state.v !== sec) { this.time.state.v = sec; this.time.setText(sec); }
    const next = s.course.gates.findIndex((_, i) => !t.passed.includes(i)), g = next >= 0 ? s.course.gates[next] : s.course.pen, [mx, my] = at(g.x, g.y); this.mark.x = mx; this.mark.y = Math.min(258, my + (next >= 0 ? 96 : 84) * deep(g.y) + Math.sin(this.age * 4) * 7); this.mark.visible = !t.over; this.posts.forEach((p, i) => { const n = 'post.' + (t.passed.includes(i) ? 2 : i === next || s.course.free ? 1 : 0); if (p[0].state.n !== n) for (const a of p) { a.state.n = n; a.setImage(pic(ctx, n)); } });
    const [vx, vy] = t.speed, [cx, cy] = t.centre, sp = Math.hypot(vx, vy), tell = s.level >= 7 ? 2 : s.level >= 3 ? 1 : 0; if (tell && sp > 0.4 && !t.over) { const [ax, ay] = at(cx + vx * tell, cy + vy * tell), [bx, by] = at(cx, cy); this.tip.x = ax + (ax - bx) * 0.5; this.tip.y = ay + (ay - by) * 0.5; this.tip.angle = (Math.atan2(ay - by, ax - bx) * 180) / Math.PI - 90; this.tip.alpha += (0.85 - this.tip.alpha) * dt * 5; } else this.tip.alpha *= 0.9;
    for (const w of this.winds) { w.x += dt * -210; if (w.x < -900) { w.x = 900; w.y = 150 - ctx.random.next() * 330; } }
    this.bleat -= dt * (1 + t.sheep.length * 0.05); if (this.bleat < 0) { const wide = Math.max(...t.sheep.map((q) => Math.hypot(q.x - cx, q.y - cy))); this.bleat = wide > 5 ? 0.45 : 2.5 + ctx.random.next() * 4; ctx.audio.play('baa' + ctx.random.int(0, 2), { volume: wide > 5 ? 0.4 : 0.2, rate: wide > 5 ? 1.12 : 0.95 }); } this.wool.volume = 0.32;
    if (this.note.length && this.age > this.noteEnd) { for (const a of this.note) a.kill(); this.note = []; } this.words = this.words.filter((w) => { w.a.y += dt * 9; w.b.y += dt * 9; if (this.age > w.end) { w.a.kill(); w.b.kill(); return false; } return true; }); if (!s.lesson && this.age - this.told > 15 && !t.over && t.calm > 6 && sp > 0.8) this.say(CALLS[2], 'caller.0', 3.5); this.teach();
  }
  private notes(): void {
    const { t, ctx } = this; for (const n of t.notes.splice(0)) {
      if (n.kind === 'gate') { ctx.audio.play('gate', { volume: 0.7 }); if (this.age - this.told > 7 && !this.s.lesson) this.say(CALLS[3], 'caller.0', 3.5); } if (n.kind === 'clap') { ctx.audio.play('clap', { volume: 0.6 }); this.say(t.course.hush ? T.hush : T.clap, 'caller.0', 2.6); } if (n.kind === 'split') { ctx.audio.play('baa1', { volume: 0.5, rate: 1.2 }); if (this.age - this.told > 5) this.say(T.h4, 'ge.2', 4); } if (n.kind === 'pen') { ctx.audio.play('pen', { volume: 0.8 }); ctx.time.after(0.7, () => ctx.audio.play('accordion', { volume: 0.55 })); this.wait = 2.8; } if (n.kind === 'late') { ctx.audio.play('baa0', { volume: 0.5 }); this.wait = 1.6; }
      if (n.kind === 'no') { const q = t.sheep[n.no!], [x, y] = at(q.x, q.y); this.float(NO[ctx.random.int(0, NO.length - 1)], x, y + 72 * deep(q.y)); ctx.audio.play('baa2', { volume: 0.5, rate: 0.8 }); if (this.age - this.told > 12 && !this.s.lesson) this.say(CALLS[1], 'caller.0', 3.2); }
    }
  }
  private teach(): void {
    const { t, s, ctx } = this, d = ctx.input.device; let line: Line | null = null, spot: [number, number] | null = null, drag = false; if (s.lesson && !t.over && t.ready) {
      if (s.lesson === 1) { if (t.arc < 0.86) { line = d === 'keys' ? T.h1k : T.h1; spot = [LX + 26, 0]; drag = true; } else if (t.dogs.some((q) => q.a > 34) && !t.walk) line = T.good; else if (!t.walk) { line = d === 'keys' ? T.h2k : d === 'pad' ? T.h2p : T.h2; spot = [WALK[0] + 30, WALK[1] - 44]; } else if (t.centre[1] < 27) line = T.h5; else line = T.walking; }
      else { const pass = t.passed.length > 0; if (!pass && !t.lying(0)) { line = T.h3b; spot = [DOWN[0][0] + 20, DOWN[0][1] - 44]; } else if (!pass && !t.walk) { line = d === 'keys' ? T.h2k : d === 'pad' ? T.h2p : T.h2; spot = [WALK[0] + 30, WALK[1] - 44]; } else if (pass && t.lying(0)) { line = T.h3c; spot = [DOWN[0][0] + 20, DOWN[0][1] - 44]; } else if (pass) line = T.h5; else line = T.h3; }
    }
    const text = line ? say(line, this.lang) : ''; if (text !== this.hint) { this.hint = text; for (const a of this.hints) a.kill(); this.hints = []; if (text) { for (const a of this.note) a.kill(); this.note = []; const w = write(ctx, -46, -312, text, 29, INK, 66, { room: 640 }), ww = w.width * w.scaleX, f = ctx.world.spawn({ x: -80 - ww / 2 - 26, y: -304, image: pic(ctx, 'face.ge.0'), layer: 66 }); f.scaleX = f.scaleY = 0.4; this.hints = [w, sk.panel({ x: -80, y: -314, width: ww + 138, height: 72, style: 'note', layer: 64 }), f]; } }
    if (spot && !this.hand) this.hand = ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, 'hand'), layer: 80 }); if (!spot && this.hand) { this.hand.kill(); this.hand = null; } if (this.hand && spot) { const u = (this.age % 1.6) / 1.6; this.hand.x = spot[0]; this.hand.y = drag ? this.knob.y - 40 + Math.min(1, u * 1.5) * 130 : spot[1] - Math.abs(Math.sin(this.age * 5)) * 12; this.hand.alpha = drag && u > 0.8 ? (1 - u) * 5 : 1; }
  }
  /** Keeps the way of the flock for the faint line of the next time. */
  kill(): void { this.wool.stop(); if (this.t.path.length > 8) ghosts[this.s.course.id] = this.t.path.slice(); }
}
