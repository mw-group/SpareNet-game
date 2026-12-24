// One room: what rules.ts says, seen and heard. Walking, aiming, the line along which the bullet will grow, popcorn on the floor.
import type { Actor, Ctx } from '../../../engine/api/core';
import { Art, BEAST, blockName, C, floorOf, SHAPES, shapeOf, U } from './art';
import { FX, FY, Heap, L, Scene, type Best } from './common';
import { extra, ROOMS, TOOLS } from './rooms';
import { D, fly, MORE, Play, size, SORTS, TICK, W, type Foe, type Kind } from './rules';
import { hear } from './sounds';
import { clamp, easeBack } from './stage';
import { MA, ROOM_NAMES, YON } from './words';

/** Where the middle of a body is in its picture, from the upper edge, in pixels. */
const MIDDLE: Record<Kind, number> = { rice: 10, bean: 11, dash: 11, spud: 13, glass: 12, oil: 12, twin: 14, gourd: 20 };
const MARKS = [2, 4, 8, 12, 16, 22, 28];
interface Body { foe: Foe; pic: Actor; shadow: Actor; num: Actor; step: number; foot: number; lift: number }
interface Corn { a: Actor; x: number; y: number; z: number; vx: number; vy: number; vz: number; spin: number }

export class Room {
  private readonly s: Scene; private readonly n: number; private readonly p: Play; private readonly bodies = new Map<number, Body>(); private readonly heavy: boolean;
  private hero: Actor; private heroShade: Actor; private sling: Actor; private foot = 0; private step = 0; 
  private ball: Actor; private ballNum: Actor; private shape = -1; private puff = 0; private trail = 0; private angle = 0; private aiming = false; private dots: Actor[] = []; private marks: Actor[] = []; private verdict: Actor[] = [];
  private corn: Corn[] = []; private lying: Actor[] = []; private rings: Actor[] = []; private hearts: Actor[] = []; private leftNum: Actor; private shotNum: Actor; private shown = { left: -1, shots: -1, hearts: -1 };
  private tip = new Heap(); private tipLeft = 0; private walkFinger = -1; private aimFinger = -1; private base = { x: 0, y: 0 }; private from = { x: 0, y: 0 }; private pull = { x: 0, y: 0 }; private moved = false; private ringOut: Actor; private knob: Actor; private mouse = { x: 1e9, y: 1e9, on: false };
  private rest = 0; private over = false; private paused = false; private sheet: Heap | null = null; private clock = 0; private hand: Actor | null = null; private long = 0;

  constructor(s: Scene) {
    this.s = s; const { art, kept, ctx } = s; this.n = kept.at; this.heavy = kept.heavy; const room = ROOMS[this.n], more = kept.lost.room === this.n && kept.lost.heavy === this.heavy ? extra(kept.lost.times) : 0; this.p = new Play(room, kept.pick.filter((t) => kept.own.includes(t)), more, Math.floor(ctx.random.next() * 1e9), this.heavy);
    s.pic(art.get(`room-${floorOf(this.n)}-${this.n % 2}`), 0, 0, L.sky, { width: 1280, height: 720 }); for (const b of this.p.boxes) { const y0 = Math.max(0, b[1]), y1 = Math.min(D, b[3]), name = blockName(room.walls, b); s.box(FX((b[0] + b[2]) / 2), FY(y0) - 8, (b[2] - b[0]) * U, 16, '#0a1516', L.ground - 1).alpha = 0.5; const a = s.pic(art.get(name), FX((b[0] + b[2]) / 2), FY((y0 + y1) / 2), L.ground + 1, { width: (b[2] - b[0]) * U, height: (y1 - y0) * U }); a.alpha = 1; }
    this.heroShade = s.pic(art.get('shadow'), 0, 0, L.shade, { width: 66, height: 26 }); this.heroShade.alpha = 0.45; this.hero = ctx.world.spawn({ x: 0, y: 0, image: art.get('hero-0'), layer: 50, tags: ['hero'] }); this.sling = s.pic(art.get('sling'), 0, 0, 51); this.ball = s.pic(art.get('shot-0'), 0, 0, L.air); this.ballNum = s.pic(art.num(1, 'y'), 0, 0, L.air + 1, Art.numSize(1)); this.ball.visible = this.ballNum.visible = false;
    for (let i = 0; i < 46; i++) { const a = s.box(0, 0, 9, 9, C.cream, L.line); a.visible = false; this.dots.push(a); } for (const m of MARKS) { const a = s.pic(art.num(m, 'c'), 0, 0, L.line + 1, Art.numSize(m, 0.7)); a.visible = false; this.marks.push(a); } for (let i = 0; i < 5; i++) { const a = s.pic(art.get('tick'), 0, 0, L.air + 2); a.visible = false; this.verdict.push(a); }
    this.ringOut = s.dot(0, 0, 74, C.cream, L.hud); this.ringOut.alpha = 0.16; this.knob = s.dot(0, 0, 34, C.cream, L.hud + 1); this.knob.alpha = 0.4; this.ringOut.visible = this.knob.visible = false;
    // At the sides: hearts and tools on the left, what is left and the shots on the right.
    for (let i = 0; i < this.p.hearts0; i++) this.hearts.push(s.pic(art.get('heart'), -586, 300 - i * 62, L.hud)); this.p.tools.forEach((t, i) => { s.plate('dark', -586, -296 + i * 92, 100, 84, L.hud); s.pic(art.get('tool-' + t), -586, -294 + i * 92, L.hud + 1, { width: 72, height: 66 }); });
    s.button({ x: 586, y: 304, w: 92, h: 84, icon: art.get('bars'), iconSize: 40, layer: L.hud, tag: 'pause', go: () => this.pause() }); s.pic(art.get('corn'), 586, 186, L.hud, { width: 56, height: 56 }); this.leftNum = s.pic(art.num(1), 586, 136, L.hud, Art.numSize(1, 1.2)); s.pic(art.get('sling'), 586, 40, L.hud, { width: 58, height: 54 }).angle = 90; this.shotNum = s.pic(art.num(1), 586, -14, L.hud, Art.numSize(1, 1.2)); s.box(586, -46, 60, 4, C.dim, L.hud); s.pic(art.num(room.line, 'd'), 586, -74, L.hud, Art.numSize(room.line)); if (kept.best(this.n)?.stamp) s.pic(art.get('stamp'), 586, -138, L.hud, { width: 64, height: 64 });
    s.steer = false; s.onBack = () => this.pause(); ctx.platform.mayLeave(false); ctx.platform.event('level_start', { level: this.n + 1, heavy: this.heavy }); this.show(); this.intro(); s.each((dt) => this.tick(dt));
    s.warm([...room.waves.flatMap((w) => [`${w[0]}-1`, `${w[0]}-2`]), 'hero-1', 'hero-2', 'hero-b0', 'hero-b1', 'hero-b2', 'shot-1', 'shot-2', 'shot-3', 'shot-4', 'corn', 'corn-2', 'swirl', 'cross', 'ring']);
  }

  // ───────── words at the right moment ─────────

  private hint(text: string, seconds = 4.5): void { this.tip.clear(); this.tipLeft = seconds; if (text) for (const a of this.s.tag(0, this.p.me.y > 4 ? -286 : 286, text, 30, L.tip, 'paper', 960)) this.tip.add(a); }
  private once(key: string, text: string): boolean { const { kept } = this.s; if (kept.told.includes(key)) return false; kept.told.push(key); this.s.save(); this.hint(text, 6); return true; }
  private intro(): void {
    const { s } = this, d = s.ctx.input.device, name = s.sign(0, 40, `${this.n + 1}  ${s.line(ROOM_NAMES[this.n])}`, 68, C.straw, L.tip, { line: C.ink, width: 12 }), kinds = ROOMS[this.n].waves.map((w) => w[0]); name.alpha = 0; void s.run(0.25, (k) => { name.alpha = k; name.y = 60 - 20 * k; }).then(() => s.run(0.5, (k) => { name.alpha = 1 - k; }, 0.8)).then(() => name.kill());
    if (this.n === 0 && !s.kept.done[0]) { this.hint(s.word(d === 'touch' ? 'walk' : d === 'pad' ? 'walkPad' : 'walkKeys'), 9); if (d === 'touch') { const h = this.hand = s.pic(s.art.get('finger'), 300, -60, L.tip + 1); let t = 0; s.each((dt) => { t = (t + dt) % 2.2; const k = clamp((t - 0.4) / 0.9, 0, 1); h.x = 330 - 150 * k; h.y = -60 - 40 * k; h.alpha = t > 1.6 ? 0.25 : 1; }, () => h.alive); } }
    else if (kinds.includes('glass')) this.once('glass', s.word('glass')); else if (this.n === 2) this.once('wall', s.word('wall')); else if (kinds.includes('gourd')) this.once('gourd', s.word('gourd', SORTS.gourd.weight + (this.heavy ? MORE : 0))); else if (this.n === 7) this.once('oil', s.word('oil'));
  }

  // ───────── hands ─────────

  private hands(): { mx: number; my: number } {
    const { s, p } = this, { input } = s.ctx, st = input.stick('move'), ai = input.stick('aim'); let mx = st.x, my = st.y;
    if (input.device === 'touch') {
      let walk = false, aim = false;
      for (const f of input.pointers) {
        if (f.pressed && f.y < 340 && !s.over(f.x, f.y)) { if (f.x < -30 && this.walkFinger < 0) { this.walkFinger = f.id; this.base = { x: f.x, y: f.y }; } else if (f.x >= -30 && this.aimFinger < 0) { this.aimFinger = f.id; this.from = { x: f.x, y: f.y }; this.moved = false; if (p.shot) { this.call(); this.moved = true; } } }
        if (f.id === this.walkFinger) { if (!f.down) this.walkFinger = -1; else { walk = true; let dx = f.x - this.base.x, dy = f.y - this.base.y; const d = Math.hypot(dx, dy); if (d > 84) { this.base.x += dx * (1 - 84 / d); this.base.y += dy * (1 - 84 / d); dx *= 84 / d; dy *= 84 / d; } if (d > 12) { mx = dx / 62; my = dy / 62; } this.knob.x = this.base.x + dx; this.knob.y = this.base.y + dy; } }
        if (f.id === this.aimFinger) { const dx = f.x - this.from.x, dy = f.y - this.from.y, far = Math.hypot(dx, dy) > 26; if (far) { this.angle = Math.atan2(dy, dx); this.pull = { x: dx, y: dy }; } aim = far; if (!f.down) { this.aimFinger = -1; aim = false; if (far) this.fire(); else if (!this.moved) { this.angle = Math.atan2(f.y - this.hero.y, f.x - this.hero.x); this.fire(); } } }
      }
      this.aiming = aim; this.ringOut.visible = this.knob.visible = walk; this.ringOut.x = this.base.x; this.ringOut.y = this.base.y;
    } else {
      this.ringOut.visible = this.knob.visible = false; this.aiming = true; const q = input.pointer;
      if (Math.hypot(ai.x, ai.y) > 0.35) { const to = Math.atan2(ai.y, ai.x); this.mouse.on = false; if (input.device === 'pad') this.angle = to; else { let d = to - this.angle; while (d > Math.PI) d -= Math.PI * 2; while (d < -Math.PI) d += Math.PI * 2; const v = (input.down('fine') ? 0.8 : 5.5) / 60; this.angle += clamp(d, -v, v); } }
      else if (input.device === 'keys' && (q.x !== this.mouse.x || q.y !== this.mouse.y)) { if (this.mouse.x < 1e8) this.mouse.on = true; this.mouse.x = q.x; this.mouse.y = q.y; } if (this.mouse.on && input.device === 'keys') this.angle = Math.atan2(q.y - this.hero.y, q.x - this.hero.x);
      if (input.pressed('use') || input.pressed('fire') || q.pressed && input.device === 'keys' && !s.over(q.x, q.y)) { if (q.pressed) this.angle = Math.atan2(q.y - this.hero.y, q.x - this.hero.x); if (p.shot) this.call(); else this.fire(); }
    }
    return { mx: mx, my: my };
  }
  /** A shot asked for a moment too early leaves as soon as it can. */
  private want = 0;
  private fire(): void { if (!this.p.fire(this.angle)) { this.want = 0.2; return; } this.want = 0; this.fired(); }
  private fired(): void { hear(this.s.ctx, 'shot' + (1 + this.p.shots % 2), { volume: 0.45, rate: 1.25 }); this.shape = -1; this.trail = 0; this.long = 0; this.hand?.kill(); this.hand = null; }
  private call(): void { this.p.call(); }

  // ───────── every moment ─────────

  private tick(dt: number): void {
    if (this.paused) return; this.clock += dt; if (this.tipLeft > 0 && (this.tipLeft -= dt) <= 0) this.tip.clear(); const { p, s } = this, was = { x: p.me.x, y: p.me.y };
    if (!this.over) {
      const { mx, my } = this.hands(); if (this.want > 0) { this.want -= dt; if (p.fire(this.angle)) { this.want = 0; this.fired(); } }
      this.rest = Math.min(0.1, this.rest + dt); while (this.rest >= TICK && !p.over) { this.rest -= TICK; p.tick(mx, my); this.news(); }
      if (s.ctx.input.pressed('again') && !s.deep) { this.leaveFor(() => s.ctx.goto('room')); return; }
    }
    this.draw(dt, Math.hypot(p.me.x - was.x, p.me.y - was.y)); this.fall(dt);
  }
  private news(): void {
    const { s, p } = this, { ctx } = s;
    for (const v of p.news.splice(0)) {
      if (v.is === 'wall') { hear(ctx, 'wall' + v.n, { volume: 0.5, rate: v.n > 1 ? 1.19 : 1.06 }); this.puff = 1; }
      else if (v.is === 'pop') { const k = clamp(v.n / 26, 0, 1); hear(ctx, 'pop' + (1 + v.foe.id % 4), { volume: 0.6, rate: 1.25 - k * 0.5 }); if (v.n >= 8) hear(ctx, v.n >= 15 ? 'thud2' : 'thud1', { volume: 0.5, rate: 1.1 - k * 0.3 }); this.burst(v.foe, v.dx, v.dy); if (v.row > 1) this.row(v.foe, v.row); if (v.foe.kind === 'twin') this.once('twin', s.word('twin')); }
      else if (v.is === 'slide') { hear(ctx, 'dent' + (1 + v.foe.id % 2), { volume: 0.5 }); const b = this.bodies.get(v.foe.id); if (b) b.lift = 1; this.float(v.foe.x, v.foe.y, v.n, v.why === 'light'); if (v.why === 'glass') this.once('glass2', s.word('glass')) || (this.tipLeft <= 0 && this.hint(s.word('glass'), 2.5)); else if (v.why === 'oil') this.once('oil2', s.word('oil')) || (this.tipLeft <= 0 && this.hint(s.word('oil'), 2.5)); else if (v.n < 3 && this.n < 3) this.once('close', s.word('close')) || (this.n === 0 && this.hint(s.word('close'), 3)); }
      else if (v.is === 'gone') { if (v.called) hear(ctx, 'back', { volume: 0.4 }); const a = s.pic(s.art.get('swirl'), FX(v.x), FY(v.y), L.air); void s.run(0.25, (k) => { a.alpha = 1 - k; a.scaleX = a.scaleY = 0.5 + 0.5 * k; }).then(() => a.kill()); }
      else if (v.is === 'hurt') { hear(ctx, 'ouch' + (1 + p.hearts % 3), { volume: 0.6 }); const h = this.hearts[p.hearts]; if (h) { h.setImage(s.art.get('heart-0')); void s.run(0.3, (k) => { h.scaleX = h.scaleY = 1 + 0.4 * Math.sin(k * Math.PI); }); } }
      else if (v.is === 'won') void this.finish(true); else if (v.is === 'lost') void this.finish(false);
    }
  }
  private draw(dt: number, went: number): void {
    const { s, p } = this, { art } = s, x = FX(p.me.x), y = FY(p.me.y);
    // Yon.
    const walking = went > 0.003; this.step += went * 2.2; const f = walking ? 1 + Math.floor(this.step) % 2 : 0; if (f !== this.foot && f) hear(s.ctx, 'step' + (1 + Math.floor(this.step) % 4), { volume: 0.12 }); this.foot = f; const back = Math.sin(this.angle) > 0.5; this.hero.setImage(art.get(`hero-${back ? 'b' : ''}${f}`)); this.hero.x = x; this.hero.y = y + 14; this.hero.scaleX = Math.cos(this.angle) < 0 ? -1 : 1; this.hero.layer = this.depth(p.me.y); this.hero.alpha = p.safe > 0 && !this.over ? 0.6 : 1; this.heroShade.x = x; this.heroShade.y = y - 34;
    this.sling.x = x + Math.cos(this.angle) * 34; this.sling.y = y + 4 + Math.sin(this.angle) * 30; this.sling.angle = this.angle / Math.PI * 180; this.sling.layer = this.hero.layer + (back ? -1 : 1);
    // What walks.
    for (const q of p.foes) { let b = this.bodies.get(q.id); if (!b) this.bodies.set(q.id, b = this.body(q)); this.place(b, dt); } for (const [id, b] of this.bodies) if (!p.foes.includes(b.foe)) { b.pic.kill(); b.shadow.kill(); b.num.kill(); this.bodies.delete(id); }
    while (this.rings.length < p.rings.length) this.rings.push(s.pic(art.get('ring'), 0, 0, L.shade)); this.rings.forEach((a, i) => { const r = p.rings[i]; a.visible = !!r; if (r) { a.x = FX(r.x); a.y = FY(r.y); a.scaleX = a.scaleY = SORTS[r.kind].r * 2 * U / 80 * (1.5 - 0.6 * (1 - r.left / 0.5)); a.angle = this.clock * 90; } });
    this.bullet(dt); this.line(); this.show();
  }
  private depth(y: number): number { return 20 + Math.round((D - y) * 6) * 2; }
  private body(q: Foe): Body { const { s } = this, k = q.r * 2.1 * U; return { foe: q, pic: s.ctx.world.spawn({ x: 0, y: 0, image: s.art.get(q.kind + '-0'), layer: 20, tags: ['foe', q.kind] }), shadow: Object.assign(s.pic(s.art.get('shadow'), 0, 0, L.shade, { width: k, height: k * 0.4 }), { alpha: 0.45 }), num: s.pic(s.art.num(q.weight, 'c'), 0, 0, L.nums, Art.numSize(q.weight, q.kind === 'gourd' ? 1.2 : 0.85)), step: q.id * 0.37, foot: 0, lift: 0 }; }
  private place(b: Body, dt: number): void {
    const q = b.foe, x = FX(q.x), y = FY(q.y), high = BEAST[q.kind][1] + 2; b.step += dt * Math.hypot(q.hx, q.hy) * 2.4; b.lift = Math.max(0, b.lift - dt * 2.5); const f = q.push > 0 ? 0 : 1 + Math.floor(b.step) % 2; if (f !== b.foot) { b.foot = f; b.pic.setImage(this.s.art.get(`${q.kind}-${f}`)); }
    b.pic.x = x; b.pic.y = y + (MIDDLE[q.kind] - high / 2) * 4 + (f === 1 ? 3 : 0); b.pic.scaleX = (q.hx < -0.05 ? -1 : q.hx > 0.05 ? 1 : Math.sign(b.pic.scaleX) || 1) * (1 + 0.12 * b.lift); b.pic.scaleY = 1 - 0.12 * b.lift; b.pic.angle = q.push > 0 ? 14 * (q.px < 0 ? 1 : -1) : 0; b.pic.layer = this.depth(q.y); b.shadow.x = x; b.shadow.y = y - (high - MIDDLE[q.kind]) * 4 + 8; b.num.x = x + (q.kind === 'gourd' ? 0 : q.r * U * 0.9); b.num.y = b.pic.y + high * 2 + (q.kind === 'gourd' ? 14 : 0);
  }
  private bullet(dt: number): void {
    const { s, p } = this, b = p.shot; this.ball.visible = this.ballNum.visible = !!b; this.puff = Math.max(0, this.puff - dt * 5); if (!b) return; const n = Play.count(b), i = shapeOf(n), [, name, r] = SHAPES[i], x = FX(b.x), y = FY(b.y);
    if (i !== this.shape) { if (this.shape >= 0 && i > this.shape) { this.puff = 1; hear(s.ctx, 'grow', { volume: 0.25, rate: 1.5 - i * 0.18 }); } this.shape = i; this.ball.setImage(s.art.get(name)); }
    const k = Math.max(0.9, size(b.flown) * U * 1.12 / (r * 4)) * (1 + 0.22 * this.puff); this.ball.x = x; this.ball.y = y; this.ball.scaleX = this.ball.scaleY = k; this.ball.angle -= dt * 420 * Math.sign(b.dx || 1) / (1 + i * 0.5); this.ballNum.setImage(s.art.num(n, 'y')); this.ballNum.x = x; this.ballNum.y = y + Math.max(26, size(b.flown) * U) + 26; const z = Art.numSize(n), z1 = Art.numSize(1); this.ballNum.scaleX = z.width / z1.width; this.ballNum.scaleY = 1 + 0.012 * n; this.ballNum.scaleX *= 1 + 0.012 * n;
    if ((this.trail += dt * p.speed) > 0.55) { this.trail = 0; const a = s.pic(s.art.get('tail-' + (s.kept.tail || 'none')), x, y, L.line); a.angle = Math.atan2(b.dy, b.dx) / Math.PI * 180; void s.run(0.7, (v) => { a.alpha = 0.9 * (1 - v); a.scaleX = a.scaleY = 1 - 0.4 * v; }).then(() => a.kill()); }
    // The bullet can be called back: said when one waits for a useless one.
    if ((this.long += dt) > 0.9 && b.bounced && this.n < 3 && p.foes.length) this.once('back', s.word('back'));
  }
  /** Dots a step apart, the numbers it will have, and what it would do to those in its way if they stood still. */
  private line(): void {
    const { p, s } = this, on = this.aiming && !this.over && !p.shot; for (const a of this.dots) a.visible = false; for (const a of this.marks) a.visible = false; for (const a of this.verdict) a.visible = false; if (!on) return;
    const b = p.begin(this.angle); let next = Math.floor(b.flown) + 1, i = 0, v = 0, far = 0; const gone = new Set<Foe>();
    while (far < p.speed * 3.6 && i < this.dots.length) {
      const w = fly(p.boxes, b, 0.1, p.bounces); far += 0.1; if (w === false) break;
      if (b.flown >= next) { const a = this.dots[i++], m = MARKS.indexOf(next); a.visible = true; a.x = FX(b.x); a.y = FY(b.y); a.alpha = b.bounced ? 0.55 : 0.85; a.scaleX = a.scaleY = Math.min(2.2, 0.7 + next * 0.05); if (m >= 0 && !this.marks[m].visible) { const q = this.marks[m]; q.visible = true; q.x = a.x - b.dy * 26; q.y = a.y + b.dx * 26; } next++; }
      const r = size(b.flown), f = p.foes.find((q) => !gone.has(q) && Math.hypot(q.x - b.x, q.y - b.y) < q.r + r); if (!f) continue; const n = Play.count(b), ok = n >= f.weight && !(f.kind === 'glass' && !b.bounced) && !(f.kind === 'oil' && b.bounced); gone.add(f);
      const a = this.verdict[v++]; if (a) { a.visible = true; a.setImage(s.art.get(ok ? 'tick' : 'cross')); a.x = FX(f.x); a.y = FY(f.y) + f.r * U + 44; } if (!ok || !a) break; b.flown -= f.weight; next = Math.floor(b.flown) + 1;
    }
  }
  private show(): void {
    const { p, s } = this, { art } = s, set = (a: Actor, n: number, tone: 'c' | 'y' | 'r'): void => { a.setImage(art.num(n, tone)); const z = Art.numSize(n), o = Art.numSize(1); a.scaleX = z.width / o.width; };
    if (p.left !== this.shown.left) { this.shown.left = p.left; set(this.leftNum, p.left, 'c'); } if (p.shots !== this.shown.shots) { this.shown.shots = p.shots; set(this.shotNum, p.shots, p.shots > p.room.line ? 'r' : 'y'); }
  }

  // ───────── popcorn ─────────

  private burst(q: Foe, dx: number, dy: number): void {
    const { s } = this, n = Math.min(16, 4 + Math.round(q.weight * 0.7)); for (let i = 0; i < n; i++) { const a = s.pic(s.art.get(i % 3 ? 'corn' : 'corn-2'), 0, 0, L.air - 1), t = s.ctx.random.next() * 6.28, v = 0.8 + s.ctx.random.next() * 2.4; this.corn.push({ a: a, x: q.x, y: q.y, z: 0.3, vx: Math.cos(t) * v + dx * 1.8, vy: Math.sin(t) * v + dy * 1.8, vz: 3 + s.ctx.random.next() * 3, spin: 300 - 600 * s.ctx.random.next() }); }
  }
  private fall(dt: number): void {
    this.corn = this.corn.filter((c) => {
      c.vz -= 13 * dt; c.z += c.vz * dt; c.x = clamp(c.x + c.vx * dt, 0.15, W - 0.15); c.y = clamp(c.y + c.vy * dt, 0.15, D - 0.15); c.a.angle += c.spin * dt; if (c.z <= 0) { c.z = 0; if (c.vz < -2.2) { c.vz *= -0.35; c.vx *= 0.5; c.vy *= 0.5; } else { c.a.x = FX(c.x); c.a.y = FY(c.y); c.a.layer = L.shade - 1; c.a.alpha = 0.55; this.lying.push(c.a); if (this.lying.length > 170) this.lying.shift()!.kill(); return false; } }
      c.a.x = FX(c.x); c.a.y = FY(c.y) + c.z * U; return true;
    });
  }
  private row(q: Foe, n: number): void { const { s } = this, a = s.sign(FX(q.x), FY(q.y) + 60, '×' + n, 44 + n * 6, C.straw, L.tip - 2, { line: C.ink, width: 8 }); hear(s.ctx, 'row', { volume: 0.4, rate: 0.9 + n * 0.12 }); void s.run(0.9, (k) => { a.y = FY(q.y) + 60 + 60 * k; a.alpha = k > 0.6 ? (1 - k) / 0.4 : 1; }).then(() => a.kill()); }
  private float(x: number, y: number, n: number, light: boolean): void { const { s } = this, a = light ? s.pic(s.art.num(n, 'r'), FX(x), FY(y) + 40, L.tip - 2, Art.numSize(n)) : s.pic(s.art.get('cross'), FX(x), FY(y) + 40, L.tip - 2); void s.run(0.8, (k) => { a.y = FY(y) + 44 + 40 * k; a.alpha = 1 - k * k; }).then(() => a.kill()); }

  // ───────── the end, and a rest ─────────

  private leaveFor(go: () => void): void { this.over = true; this.s.ctx.platform.mayLeave(true); go(); }
  private async finish(won: boolean): Promise<void> {
    if (this.over) return; const { s, p, n } = this, { kept, ctx, art } = s, line = p.room.line, was = kept.best(n); this.over = true; this.aiming = false; this.line(); this.tip.clear(); this.hand?.kill(); this.ringOut.visible = this.knob.visible = false; ctx.platform.event(won ? 'level_end' : 'game_over', { level: n + 1, heavy: this.heavy, won: won, shots: p.shots, biggest: p.biggest }); hear(ctx, won ? 'won' : 'lost', { volume: 0.7 });
    if (!won) {
      const again = kept.lost.room === n && kept.lost.heavy === this.heavy, before = again ? extra(kept.lost.times) : 0; kept.lost = { room: n, heavy: this.heavy, times: (again ? kept.lost.times : 0) + 1 }; s.save(); const gift = extra(kept.lost.times) > before; void s.run(0.35, (k) => { this.hero.angle = 90 * k; }); await s.wait(0.7); this.panel(500); s.sign(0, 150, s.word('lost'), 72, C.straw, L.sheet + 1, { line: C.ink, width: 10 }); s.text(0, 76, s.word('still'), 32, C.cream, L.sheet + 1); s.text(0, 24, gift ? s.word('extra') : `${s.word('left', p.left)}   ${s.word('big', p.biggest)}`, 30, gift ? C.straw : C.dim, L.sheet + 1);
      s.button({ x: 0, y: -76, w: 420, h: 104, label: s.word('again'), size: 42, kind: 'main', layer: L.sheet + 1, tag: 'again', go: () => this.leaveFor(() => ctx.goto('room')) }); s.button({ x: 0, y: -184, w: 420, h: 80, label: s.word('leave'), size: 30, layer: L.sheet + 1, tag: 'leave', go: () => this.leaveFor(() => ctx.goto('door')) }); s.lead('again'); return;
    }
    const stamp = p.shots <= line, first = !was, best: Best = { biggest: Math.max(p.biggest, was?.biggest ?? 0), most: Math.max(p.most, was?.most ?? 0), stamp: stamp || !!was?.stamp, shots: Math.min(p.shots, was?.shots ?? 999) }, newBig = !!was && p.biggest > was.biggest, newMost = !!was && p.most > was.most; (this.heavy ? kept.done2 : kept.done)[n] = best; kept.lost = { room: -1, heavy: false, times: 0 }; if (first && !this.heavy) kept.rice += p.room.pay; if (n < 19) kept.at = n + 1; s.save();
    await s.wait(0.9); if (n === 19 && first) { this.leaveFor(() => ctx.goto('end')); return; } this.panel(640);
    // The bowl fills, the number of the biggest shot stands beside it.
    s.sign(0, 252, s.word('won'), 60, C.straw, L.sheet + 1, { line: C.ink, width: 10 }); const bowl = s.pic(art.get('bowl-0'), -250, 96, L.sheet + 2, { width: 260, height: 208 }); void (async () => { for (let k = 1; k < 4; k++) { await s.wait(0.28); if (!bowl.alive) return; bowl.setImage(art.get('bowl-' + k)); hear(ctx, 'pop' + k, { volume: 0.35 }); await s.run(0.1, (v) => { bowl.scaleY = 1 + 0.06 * Math.sin(v * Math.PI); }); } })();
    const text = (y: number, t: string, fresh: boolean): void => { s.text(-70, y, t, 30, fresh ? C.straw : C.cream, L.sheet + 1, { align: 'left' }); if (fresh) s.text(-70, y - 32, s.word('new'), 24, C.leaf, L.sheet + 1, { align: 'left' }); }; text(172, s.word('big', p.biggest), newBig); text(104, s.word('most', p.most), newMost); s.text(-70, 38, s.word('shots', p.shots, line), 26, C.cream, L.sheet + 1, { align: 'left' });
    if (stamp) { const a = s.pic(art.get('stamp'), 366, 246, L.sheet + 3, { width: 128, height: 128 }); a.alpha = 0; void s.run(0.28, (k) => { a.alpha = Math.min(1, k * 3); a.scaleX = a.scaleY = 2.2 - 1.2 * easeBack(k); }, 0.9).then(() => hear(ctx, 'stamp', { volume: 0.6 })); } else s.pic(art.get('stamp-0'), 366, 246, L.sheet + 1, { width: 110, height: 110 });
    if (first && !this.heavy) { s.pic(art.get('grain'), -314, -30, L.sheet + 1); s.pic(art.num(p.room.pay, 'y'), -262, -30, L.sheet + 1, Art.numSize(p.room.pay, 1.2)); }
    const news = first && !this.heavy && (TOOLS.some((t) => t.after === n + 1) || n + 1 >= 15 && n + 1 < 21), talk = n % 2 ? YON[(n >> 1) % YON.length] : MA[(n >> 1) % MA.length], who = n % 2 ? 'hero-0' : 'ma-1';
    s.pic(art.get(who), -330, -114, L.sheet + 2, n % 2 ? { width: 84, height: 91 } : { width: 84, height: 102 }); for (const a of s.tagAt(-270, -114, news ? s.word('fresh') : s.line(talk), 28, 620)) a.layer += 0;
    const y = -240, go = (x: number, w: number, label: string, tag: string, f: () => void, kind = 'button'): void => { s.button({ x: x, y: y, w: w, h: 92, label: label, size: 32, kind: kind, layer: L.sheet + 1, tag: tag, go: () => this.leaveFor(f) }); };
    go(-280, 250, s.word('doors'), 'doors', () => ctx.goto('doors')); go(0, 250, s.word('again'), 'again', () => { kept.at = n; s.save(); ctx.goto('room'); }); if (news) go(280, 270, s.word('shop'), 'next', () => ctx.goto('shop'), 'main'); else go(280, 270, s.word(n < 19 ? 'next' : 'doors'), 'next', () => ctx.goto(n < 19 ? 'door' : 'doors'), 'main'); s.lead('next');
  }
  private panel(high: number): Heap { const { s } = this, h = new Heap(); s.deep++; const v = h.add(s.box(0, 0, 1700, 1300, '#071214', L.veil)); v.alpha = 0; void s.run(0.2, (k) => { if (v.alive) v.alpha = 0.62 * k; }); h.add(s.plate('sheet', 0, 0, 900, high, L.sheet)); return h; }
  private pause(): void {
    if (this.over || this.sheet || this.s.deep) return; const { s } = this, h = this.sheet = this.panel(500); this.paused = true; s.ctx.platform.mayLeave(true); h.add(s.sign(0, 180, s.word('pause'), 52, C.straw, L.sheet + 1, { line: C.ink, width: 8 })); const close = (): void => { h.clear(); this.sheet = null; this.paused = false; s.deep--; s.onBack = () => this.pause(); s.ctx.platform.mayLeave(false); };
    const go = (y: number, label: string, tag: string, f: () => void, kind = 'button'): void => { h.add(s.button({ x: 0, y: y, w: 460, h: 92, label: label, size: 32, kind: kind, layer: L.sheet + 1, tag: tag, go: f })); }; go(80, s.word('goOn'), 'close', close, 'main'); go(-28, s.word('again'), 'again', () => this.leaveFor(() => s.ctx.goto('room'))); go(-136, s.word('leave'), 'leave', () => this.leaveFor(() => s.ctx.goto('doors'))); s.onBack = close; s.lead('close');
  }
}
export const room = (ctx: Ctx): void => { void new Room(new Scene(ctx, 'room')); };
