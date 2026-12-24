// One lake: drifting, aiming, throwing, and what the eyes make of it.

import type { Actor } from '../../../engine/api/core';
import { fx, type Fx } from '../../../engine/api/fx';
import { C, SLICES, SURFACE, WINDOWS } from './art';
import { L, px, py, Scene, STEP } from './common';
import { LAKES } from './lakes';
import { cast, HAND, LIE, poles, REACH, seen, spot, STEEP, WIDE, WIDER, type Lake, type Throw } from './rules';
import { hear } from './sounds';
import { clamp, ease, easeBack, easeOut, Heap, lengthOf } from './stage';
import { HIT, MISSED, THRICE, TWICE, WATER_FIRST, WATER_LIES, WATER_NAMES, type Line, type Word } from './words';

interface Lamp { x: number; d: number; kind: number; on: number; lit: boolean; body: Actor; post: Actor; glow: Actor; clear: Actor; ghost?: Actor; dots?: Actor[]; mark?: Actor }
interface Pole { boat: number; angle: number; way: number; from: number; bits: Actor[]; tip: Actor; fade: number; hit: boolean }
/** How many straight pieces a pole under water is drawn with. */
const BITS = 9;
/** Nothing is drawn deeper than this: what seems to lie below the bottom of the picture shows at its rim. */
const LOW = 10.9;

export class Play {
  private s: Scene; private lake: Lake; private n: number; private fx: Fx;
  private boat = 0; private want = 0; private angle = 30; private lamps: Lamp[] = []; private flying: { t: Throw; pole: Pole; way: number; next: number } | null = null;
  private stuck: Pole[] = []; private left: number; private used = 0; private over = false; private dry = 0; private looking: boolean;
  private grip: 'boat' | 'aim' | null = null; private grab = 0; private mouse = { x: 0, y: 0 }; private pointing = false; private swing = 0; private speed = 0;
  private ship: Actor; private girl: Actor; private arm: Actor; private mast: Actor[] = []; private held: Actor[] = []; private line: Actor[] = []; private enters: Actor; private stop: Actor; private arrow: Actor;
  private stones: { r: number[]; cut: Actor[]; rim: Actor[] }[] = []; private icons: Actor[] = []; private talk = new Heap(); private quiet = 0; private help: Actor[] | null = null; private demo: Actor[] = []; private moved = false; private thrown = false;
  private reach: number; private mud: Actor; private paused: Heap | null = null; private time = 0; private rest = 0;

  constructor(s: Scene, n: number, looking: boolean) {
    this.s = s; this.n = n; this.lake = LAKES[n]; this.looking = looking; this.fx = fx(s.ctx, { layer: L.bubble, limit: 160 });
    const { art, kept, ctx } = s, lake = this.lake, w = lake.water;
    this.reach = kept.tool === 'flame' ? WIDER : REACH;
    this.left = poles(lake, kept.failed[n], kept.tool);
    s.pic(art.get('lake-' + w), 0, 0, L.back);
    this.mud = s.box(0, SURFACE / 2 - 180, 1280, SURFACE + 360, w === 'moon' ? '#4a4d6b' : '#6b5a4c', L.drain); this.mud.alpha = 0;
    for (let i = 0; i < 6; i++) { const g = s.pic(art.get('glint'), -560 + i * 220, SURFACE - 12 - (i * 37) % 26, L.far), sp = 5 + i % 3 * 3; g.alpha = 0.5; s.each((dt) => { g.x += sp * dt; if (g.x > 690) g.x = -690; }); }
    for (let i = 0; i < 3; i++) { const f = s.pic(art.get('fish'), -300 + i * 330, -60 - i * 90, L.far), sp = (i % 2 ? -1 : 1) * (12 + i * 4); f.scaleX = Math.sign(sp); f.alpha = 0.7; s.each((dt) => { f.x += sp * dt; f.y += Math.sin(this.time * 0.6 + i * 2) * 3 * dt; f.alpha = 0.7 * (1 - this.dry); if (Math.abs(f.x) > 700) f.x = -Math.sign(sp) * 690; }); }
    lake.lamps.forEach(([x, d], i) => {
      const kind = (i * 3 + n * 2) % 7;
      const lamp: Lamp = { x: x, d: d, kind: kind, on: looking ? 1 : 0, lit: looking, glow: s.pic(art.get('glow'), 0, 0, L.glow), clear: s.pic(art.get('clear'), 0, 0, L.glow + 1), post: s.pic(art.get('post'), 0, 0, L.post), body: s.pic(art.get((looking ? 'lit-' : 'lamp-') + kind), 0, 0, L.lamp) };
      // An unlit lamp has a pale shimmer round it, so that it is seen at once what is meant.
      if (!looking) { const h = s.pic(art.get('halo'), 0, 0, L.lamp - 2, { width: 170, height: 170 }); s.each(() => { h.x = lamp.body.x; h.y = lamp.body.y; h.alpha = lamp.lit ? 0 : (0.75 + 0.15 * Math.sin(this.time * 1.4 + i)) * (1 - this.dry); }); }
      if (looking) { lamp.ghost = s.pic(art.get('lamp-' + kind), 0, 0, L.lamp - 1); lamp.ghost.alpha = 0; lamp.dots = [0, 1, 2, 3, 4, 5].map(() => s.dot(0, 0, 2.2, C.cream, L.lamp - 2)); }
      // What was lit in an earlier try stays marked at its true place.
      else if (kept.lit[n] >> i & 1) lamp.mark = s.pic(art.get('mark'), px(x), py(d), L.lamp - 1);
      this.lamps.push(lamp);
      this.window(i, looking);
    });
    if (kept.tool === 'lead' && !looking) {
      const deep = this.lamps.reduce((a, b) => b.d > a.d ? b : a);
      deep.mark?.kill(); deep.mark = s.pic(art.get('mark'), px(deep.x), py(deep.d), L.lamp + 1);
      for (let d = 0.25; d < deep.d - 0.4; d += 0.4) s.dot(px(deep.x), py(d), 1.7, '#fffaf0b0', L.post);
    }
    for (const r of lake.rocks) this.stones.push({ r: r, cut: Array.from({ length: SLICES }, (_, i) => s.pic(art.slice(i), 0, 0, L.stone, { width: (r[1] - r[0]) * STEP / SLICES + 0.8, height: 44 })), rim: [0, 1, 2, 3].map(() => s.box(0, 0, 10, 3, C.pencil, L.stone + 1, 1.5)) });
    for (const [a, b] of lake.ice) { const wide = (b - a) * STEP, p = s.pic(art.ice(wide), px((a + b) / 2), SURFACE, L.ice); s.each(() => { p.y = SURFACE + Math.sin(this.time * 0.7 + a) * 1.2; }); }
    this.girl = s.pic(art.get('girl'), 0, 0, L.girl); this.ship = s.pic(art.get('boat'), 0, 0, L.boat); this.arm = s.pic(art.get('arm'), 0, 0, L.held);
    if (kept.flag) this.mast = [s.box(0, 0, 3, 104, '#6b4c34', L.girl - 1), s.pic(art.get('flag-' + kept.flag), 0, 0, L.girl)];
    this.held = [s.box(0, 0, 84, 5, C.wood, L.held - 1, 2.5), s.pic(art.get('flame'), 0, 0, L.held - 1)];
    for (let i = 0; i < 9; i++) this.line.push(s.dot(0, 0, 2.6, C.cream, L.held - 2));
    this.enters = s.pic(art.get('halo'), 0, 0, L.held - 2, { width: 34, height: 34 }); this.stop = s.pic(art.get('cross'), 0, 0, L.held);
    this.arrow = s.pic(art.get('arrow'), 0, 0, L.held); this.arrow.visible = false;
    this.top();
    s.each((dt) => this.step(dt));
    s.steer = false;
    s.onBack = () => { if (this.paused) this.unpause(); else if (this.looking) this.leave(); else this.pause(); };
    s.onGround = (x, y) => this.press(x, y);
    this.place();
    if (looking) { this.shine(); return; }
    ctx.platform.event('level_start', { level: n + 1 });
    if (!kept.told.includes(w)) { kept.told.push(w); s.save(); void s.wait(0.6).then(() => this.speak(WATER_FIRST[w], 5)); }
    else if (n > 4 && lake.poles < lake.lamps.length && !kept.told.includes('two')) { kept.told.push('two'); s.save(); void s.wait(0.6).then(() => this.speakWord('two', 4)); }
    this.helpLine();
  }

  // ───────── the rim of the picture ─────────

  private top(): void {
    const { s } = this, lake = this.lake;
    // On a plate of its own: the sky behind is too light for pale letters.
    const name = `${this.n + 1}  ${s.line(lake.name)}`, about = `${s.line(WATER_NAMES[lake.water])} · ${s.line(WATER_LIES[lake.water])}`, wide = Math.min(800, Math.max(lengthOf(name, 38), lengthOf(about, 28)) + 70);
    s.plate('button', 0, 304, wide, 98, L.hud - 1); s.text(0, 325, name, 38, C.pencil, L.hud); s.text(0, 283, about, 28, C.slate, L.hud);
    if (this.looking) return;
    s.button({ x: 596, y: 320, w: 66, h: 62, icon: s.art.get('pause'), iconSize: 34, layer: L.hud, tag: 'pause', go: () => this.pause() });
    s.button({ x: 518, y: 320, w: 66, h: 62, icon: s.art.get('again'), iconSize: 36, layer: L.hud, tag: 'retry', go: () => this.restart() });
    this.count();
    if (s.kept.tool) s.pic(s.art.get(s.kept.tool === 'flame' ? 'bigflame' : s.kept.tool), -604, 262, L.hud, { width: 40, height: 40 });
  }
  private count(): void {
    while (this.icons.length > this.left) { const p = this.icons.pop()!; void this.s.run(0.3, (k) => { p.y = 320 + 30 * k; p.alpha = 1 - k; }).then(() => p.kill()); }
    while (this.icons.length < this.left) this.icons.push(this.s.pic(this.s.art.get('polebit'), -612 + this.icons.length * 24, 320, L.hud, { width: 20, height: 55 }));
  }
  /** A lit lamp makes somebody ashore light a window and look out. */
  private window(i: number, now: boolean): void {
    const { s } = this, [x, y] = WINDOWS[(i * 3 + this.n) % 7], w = s.pic(s.art.get('window'), x, y, L.far + 1);
    if (now) return;
    w.visible = false;
    s.each(() => {
      if (!this.lamps[i].lit || w.visible) return;
      w.visible = true; w.alpha = 0;
      const f = s.pic(s.art.get('neighbour'), x, y - 7, L.far + 2); f.alpha = 0;
      void s.run(0.9, (k) => { w.alpha = k; }, 0.5).then(() => s.run(0.6, (k) => { f.alpha = k; f.y = y - 7 + 5 * easeOut(k); })).then(() => s.run(0.6, (k) => { f.alpha = 1 - k; f.y = y - 2 - 5 * k; }, 2.4)).then(() => f.kill());
    }, () => !w.visible);
  }
  /** What to do, for as long as it has not been done. */
  private helpLine(): void {
    const { s } = this, d = s.ctx.input.device;
    if (this.n > 1 || s.kept.best[this.n]) return;
    const h = this.help = s.advice(-318, s.word(d === 'touch' ? 'throwHelpTouch' : d === 'pad' ? 'throwHelpPad' : 'throwHelpKeys')), shine = s.pic(s.art.get('halo'), 0, 0, L.held - 3, { width: 150, height: 110 }), finger = [s.dot(0, 0, 17, '#fffaf0', L.held), s.dot(0, 0, 11, C.coral, L.held)];
    this.demo = [shine, ...finger];
    let t = 0;
    s.each((dt) => {
      // First the bow shines; once the boat has moved, a fingertip shows the throw: to the lamp, then a little lower.
      t += dt; const near = this.lamps.filter((l) => !l.lit).sort((a, b) => Math.abs(a.x - this.boat) - Math.abs(b.x - this.boat))[0], k = t % 3.2, show = this.moved && !this.thrown && this.grip !== 'aim' && !!near;
      shine.visible = !this.moved && !this.over; shine.alpha = 0.6 + 0.2 * Math.sin(this.time * 1.8); shine.x = px(this.boat) - 10; shine.y = SURFACE + 34;
      finger.forEach((f, i) => { f.visible = show; f.alpha = (i ? 0.9 : 0.8) * clamp(Math.min(k * 3, (3 - k) * 3), 0, 1); if (near) { f.x = px(near.x) - 90 * (1 - ease(clamp(k / 1.1, 0, 1))); f.y = py(this.shown(near.x, near.d)) - 34 * ease(clamp((k - 1.4) / 0.9, 0, 1)); } });
      this.arrow.visible = !this.moved && !this.over; this.arrow.x = px(this.boat) + 62 + 5 * Math.sin(this.time * 2.4); this.arrow.y = SURFACE + 8;
      if (this.moved && this.thrown) { this.help = null; shine.kill(); for (const f of finger) f.kill(); void s.run(0.6, (k) => { for (const a of h) if (a.alive) a.alpha = 1 - k; }).then(() => { for (const a of h) a.kill(); }); }
    }, () => !!this.help);
  }
  private speakWord(w: Word, time = 3): void { this.speakText(this.s.word(w), time); }
  private speak(l: Line, time = 3.4): void { this.speakText(this.s.line(l), time); }
  private speakText(text: string, time: number): void {
    if (this.over) return;
    const { s } = this;
    this.talk.clear(); this.quiet = time;
    const words = s.wrapped(text, 26, 520), rows = words.split('\n').length, w = Math.min(600, 76 + Math.max(...words.split('\n').map((v) => lengthOf(v, 26)))), h = 34 + rows * 33, p = this.talk.add(s.plate('button', 0, 0, w, h, L.talk)), t = this.talk.add(s.text(0, 0, words, 26, C.pencil, L.talk + 1)), tail = this.talk.add(s.dot(0, 0, 5, '#f2e8d0', L.talk));
    let k = 0;
    s.each((dt) => {
      k = Math.min(1, k + dt * 6);
      // Beside her head, on the side where there is room.
      const right = px(this.boat) < 120;
      p.x = t.x = right ? px(this.boat) + 26 + w / 2 : px(this.boat) - 160 - w / 2; p.y = SURFACE + 74 + h / 2; t.y = p.y + 2; tail.x = right ? p.x - w / 2 - 8 : p.x + w / 2 + 8; tail.y = p.y - h / 2 + 8; p.alpha = t.alpha = tail.alpha = k;
    }, () => p.alive);
  }

  // ───────── where things seem to be ─────────

  /** How clear the water is at a place: 1 beside a burning lamp, 0 away from all. */
  private bright(x: number, d: number): number { let k = this.dry; for (const l of this.lamps) if (l.on > 0 && !this.looking) k = Math.max(k, l.on * ease(clamp((1.7 - Math.hypot(l.x - x, l.d - d)) / 0.7, 0, 1))); return k; }
  private shown(x: number, d: number): number { if (d <= 0) return d; const k = this.bright(x, d), v = k < 1 ? seen(x - this.boat, d, LIE[this.lake.water]) : d; return Math.min(LOW, v + (d - v) * k); }
  private place(): void {
    const n = LIE[this.lake.water];
    for (const l of this.lamps) {
      const d = this.shown(l.x, l.d), low = d >= LOW - 0.01 ? 0.45 : 1;
      l.body.x = l.post.x = l.glow.x = l.clear.x = px(l.x); l.body.y = l.glow.y = l.clear.y = py(d); l.post.y = py(d) - 166; l.body.alpha = low;
      l.glow.alpha = l.on * (0.62 + 0.05 * Math.sin(this.time * 1.3 + l.x)); l.glow.scaleX = l.glow.scaleY = 0.4 + 0.6 * l.on; l.clear.alpha = l.on * 0.9; l.post.alpha = 0.6 * low;
      if (l.ghost) { const v = Math.min(LOW, seen(l.x - this.boat, l.d, n)); l.ghost.x = px(l.x); l.ghost.y = py(v); l.ghost.alpha = 0.6 * this.dry; l.dots!.forEach((o, i) => { o.x = px(l.x); o.y = py(v + (l.d - v) * (i + 1) / 7); o.alpha = Math.abs(v - l.d) > 0.9 ? 0.7 * this.dry : 0; }); }
      if (l.mark?.alive) l.mark.alpha = 0.8 * (1 - l.on);
    }
    for (const { r, cut, rim } of this.stones) {
      const [x0, x1, d0, d1] = r, tl = py(this.shown(x0, d0)), tr = py(this.shown(x1, d0)), bl = py(this.shown(x0, d1)), br = py(this.shown(x1, d1)), a = px(x0), b = px(x1);
      cut.forEach((c, i) => { const k = (i + 0.5) / SLICES, t = tl + (tr - tl) * k, u = bl + (br - bl) * k; c.x = a + (b - a) * k; c.y = (t + u) / 2; c.scaleY = Math.max(1, t - u) / 44; });
      const side = (o: Actor, xa: number, ya: number, xb: number, yb: number): void => { o.x = (xa + xb) / 2; o.y = (ya + yb) / 2; o.angle = Math.atan2(yb - ya, xb - xa) * 180 / Math.PI; o.scaleX = (Math.hypot(xb - xa, yb - ya) + 2) / 10; };
      side(rim[0], a, tl, b, tr); side(rim[1], a, bl, b, br); side(rim[2], a, tl, a, bl); side(rim[3], b, tr, b, br);
    }
    for (const p of this.stuck) this.bend(p);
    const bx = px(this.boat), by = SURFACE + HAND * STEP + Math.sin(this.time * 1.1) * 1.4;
    this.ship.x = bx; this.ship.y = by; this.girl.x = bx - 27 - this.swing * 3; this.girl.y = by + 15; this.arm.x = bx - 13 + this.swing * 5; this.arm.y = by + 7; this.arm.angle = -26 + this.swing * 40;
    if (this.mast.length) { const [m, f] = this.mast; m.x = bx - 102; m.y = by + 26; f.x = bx - 127; f.y = by + 58; f.scaleY = 1 + 0.04 * Math.sin(this.time * 2); f.scaleX = -1; }
    const r = this.angle * Math.PI / 180, sx = Math.sin(r), sy = -Math.cos(r), ready = !this.flying && !this.over && !this.looking && this.left > 0, enter = this.boat + HAND * Math.tan(r), ice = this.lake.ice.some(([p, q]) => enter > p && enter < q);
    this.held[0].x = bx + sx * 6; this.held[0].y = by + sy * 6; this.held[0].angle = this.angle - 90; this.held[1].x = bx + sx * 38; this.held[1].y = by + sy * 38 + 5;
    for (const h of this.held) h.visible = ready;
    const long = HAND * STEP / Math.cos(r);
    this.line.forEach((o, i) => { const w = 48 + (i + 1) * 13; o.visible = ready && w < long - 6; o.x = bx + sx * w; o.y = by + sy * w; o.alpha = 0.85; });
    this.enters.visible = ready && !ice; this.enters.x = this.stop.x = px(enter); this.enters.y = SURFACE; this.stop.y = SURFACE + 20; this.stop.visible = ready && ice;
  }
  /** A pole is straight, but under water it is seen the way everything there is seen. */
  private bend(p: Pole): void {
    const at = (w: number): [number, number] => { const [x, d] = spot(p.boat, p.angle, w); return [px(x), py(this.shown(x, d))]; }, end = p.way, dry = p.from, back = Math.max(0.2, dry - 0.75);
    let [x, y] = at(Math.min(back, end));
    for (let i = 0; i <= BITS; i++) {
      const w = i === 0 ? Math.min(dry, end) : dry + (end - dry) * i / BITS, b = p.bits[i], ok = i === 0 || end > dry, [u, v] = ok ? at(w) : [x, y];
      b.visible = ok; b.x = (x + u) / 2; b.y = (y + v) / 2; if (ok) b.angle = Math.atan2(v - y, u - x) * 180 / Math.PI; b.scaleX = (Math.hypot(u - x, v - y) + 2.5) / 20; b.alpha = p.fade; x = u; y = v;
    }
    p.tip.x = x; p.tip.y = y; p.tip.angle = p.bits[end > dry ? BITS : 0].angle + 90; p.tip.alpha = p.fade;
  }

  // ───────── hands ─────────

  private press(x: number, y: number): void {
    if (this.over || this.paused) return;
    const bx = px(this.boat), near = x > bx - 150 && x < bx + 80 && y > SURFACE - 26 && y < SURFACE + 100;
    if (near || (this.looking && y > SURFACE - 26)) { this.grip = 'boat'; this.grab = this.looking && !near ? 0 : x - bx; }
    else if (y < SURFACE && !this.looking) { this.grip = 'aim'; this.pointing = true; this.aimAt(x, y); }
  }
  private aimAt(x: number, y: number): void { this.angle = clamp(Math.atan2(x - px(this.boat), SURFACE + STEP - Math.min(y, SURFACE - 4)) * 180 / Math.PI, -STEEP, STEEP); }
  private step(dt: number): void {
    this.time += dt;
    if (this.quiet > 0 && (this.quiet -= dt) <= 0) this.talk.clear();
    if (this.paused) { this.place(); return; }
    const { input } = this.s.ctx, p = input.pointer, st = input.stick('move'), turn = input.stick('aim');
    if (this.rest > 0) this.rest -= dt;
    if (this.looking) this.dry = Math.min(1, this.dry + dt * 0.9);
    this.mud.alpha = 0.5 * this.dry;
    if (this.grip && !p.down) { if (this.grip === 'aim' && p.y < SURFACE) this.shoot(); this.grip = null; }
    if (!this.over) {
      if (this.grip === 'boat') this.want = (p.x - this.grab - px(0)) / STEP;
      const pull = Math.abs(st.x) > 0.3 ? st.x : 0, back = !this.looking && (pull < 0 || (this.grip === 'boat' && this.want < this.boat - 1.2));
      if (pull) this.want = this.boat + (pull > 0 || this.looking ? Math.sign(pull) * 1.5 : 0); else if (this.grip !== 'boat') this.want = this.boat;
      if (back && this.quiet <= 0) this.speakWord('forward', 3);
      const go = clamp(this.want, this.looking ? 0 : this.boat, WIDE) - this.boat, top = this.flying ? 0 : clamp(go * 5, -5, 5);
      this.speed += (top - this.speed) * Math.min(1, dt * (Math.abs(top) < Math.abs(this.speed) ? 30 : 9));
      if (Math.abs(this.speed) > 0.02 && !this.flying) { this.boat = clamp(this.boat + this.speed * dt, 0, WIDE); if (go > 0.05) this.moved = true; }
      if (this.grip === 'aim') this.aimAt(p.x, p.y);
      else if (input.device === 'keys' && (p.x !== this.mouse.x || p.y !== this.mouse.y)) { if (this.mouse.x || this.mouse.y) this.pointing = true; if (this.pointing && p.y < SURFACE && !this.grip) this.aimAt(p.x, p.y); }
      this.mouse = { x: p.x, y: p.y };
      const lift = Math.abs(st.y) > 0.5 ? st.y : Math.abs(turn.y) > 0.25 ? turn.y : Math.abs(turn.x) > 0.25 ? turn.x : 0;
      if (lift) { this.pointing = false; this.angle = clamp(this.angle + lift * dt * (input.down('fine') ? 6 : 34), -STEEP, STEEP); }
      if (input.pressed('use') && !this.looking) this.shoot();
    }
    if (this.flying) this.fly(dt);
    this.place();
  }

  private shoot(): void {
    if (this.flying || this.over || this.left <= 0 || this.paused || this.time < 0.4 || this.rest > 0) return;
    const { s } = this, t = cast(this.lake, this.boat, this.angle, this.reach);
    if (t.ice) { hear(s.ctx, 'nope', { volume: 0.6 }); this.speakWord('ice', 2.4); return; }
    this.left--; this.used++; this.thrown = true; this.count();
    const pole: Pole = { boat: this.boat, angle: this.angle, way: 0.4, from: HAND / Math.cos(this.angle * Math.PI / 180), bits: Array.from({ length: BITS + 1 }, (_, i) => s.box(0, 0, 20, i ? 5 : 5.5, i ? '#a9805a' : '#c49a70', L.pole, 2.5)), tip: s.pic(s.art.get('flame'), 0, 0, L.pole + 1, { width: 24, height: 35 }), fade: 1, hit: false };
    this.stuck.push(pole); this.flying = { t: t, pole: pole, way: 0.4, next: 0 };
    hear(s.ctx, 'throw', { volume: 0.7 });
    void s.run(0.16, (k) => { this.swing = easeOut(k); }).then(() => s.run(0.5, (k) => { this.swing = 1 - ease(k); }));
  }
  private fly(dt: number): void {
    const f = this.flying!, { s } = this, wet = f.way > f.pole.from, before = f.way;
    f.way = Math.min(f.t.way, f.way + dt * (wet ? 19 : 30));
    if (!wet && f.way > f.pole.from) {
      hear(s.ctx, 'water', { volume: 0.8 });
      this.fx.burst({ look: 'drop', count: [7, 10], life: [0.3, 0.6], speed: [70, 190], angle: 90, spread: 70, gravity: 620, size: [9, 4], color: [C.cream, '#cfe6e4'], face: 'flight' }, px(f.t.enter), SURFACE);
      this.fx.burst({ look: 'ring', count: 1, life: 0.8, size: [10, 90], grow: 'out', color: C.cream, alpha: [0.5, 0], sizeVary: 0 }, px(f.t.enter), SURFACE);
    }
    f.pole.way = f.way;
    if (wet && Math.floor(before * 2) !== Math.floor(f.way * 2)) this.fx.burst({ look: 'ring', count: 1, life: [0.7, 1.2], speed: [8, 24], angle: 90, spread: 60, gravity: -40, size: [6, 9], color: '#e8f4f0', alpha: [0.6, 0.4, 0] }, f.pole.tip.x, f.pole.tip.y);
    while (f.next < f.t.hits.length && f.t.hits[f.next].way <= f.way + 0.02) { const h = f.t.hits[f.next++]; if (!this.lamps[h.lamp].lit) { f.pole.hit = true; this.light(h.lamp); } }
    if (f.way >= f.t.way) { this.flying = null; this.rest = 0.25; this.land(f.pole, f.t); }
  }
  private light(i: number): void {
    const { s } = this, l = this.lamps[i], { kept } = s;
    l.lit = true; l.body.setImage(s.art.get('lit-' + l.kind)); kept.lit[this.n] |= 1 << i; s.save();
    // The deeper the lamp, the lower the bell.
    hear(s.ctx, 'lit', { volume: 0.8, rate: clamp(1.5 - l.d * 0.085, 0.65, 1.4) });
    void s.run(1.5, (k) => { l.on = ease(k); });
    void s.run(0.4, (k) => { l.body.scaleX = l.body.scaleY = 0.85 + 0.15 * easeBack(k); });
    this.fx.burst({ look: 'soft', count: 10, life: [0.8, 1.6], speed: [14, 50], gravity: -26, size: [11, 2], color: ['#fff3cf', '#ffc866'], alpha: [0.9, 0.6, 0], glow: true }, px(l.x), l.body.y);
  }
  private land(p: Pole, t: Throw): void {
    const { s } = this, { kept } = s, got = t.hits.length, all = this.lamps.every((l) => l.lit);
    if (!all) hear(s.ctx, t.stone ? 'stone' : 'mud', { volume: p.hit ? 0.3 : 0.7 });
    this.fx.burst({ look: 'smoke', count: 5, life: [0.8, 1.4], speed: [8, 26], drag: 1, size: [16, 44], color: t.stone ? '#c9ccd0' : '#7a6a58', alpha: [0, 0.35, 0] }, p.tip.x, p.tip.y);
    p.tip.setImage(s.art.get('tip'));
    if (p.hit) void s.run(1.2, (k) => { p.fade = 1 - 0.86 * k; }, 0.8);
    if (all) { void s.wait(0.9).then(() => this.finish(true)); return; }
    if (this.left <= 0) { void s.wait(1.1).then(() => this.finish(false)); return; }
    if (p.hit) {
      if (got > 1) this.speak(got > 2 ? THRICE : TWICE, 2.4);
      else if (!kept.told.includes('hit')) { kept.told.push('hit'); s.save(); this.speak(HIT[0], 3); }
      else if (this.used % 3 === 0) this.speak(HIT[(this.n + this.used) % HIT.length], 3);
      return;
    }
    if (t.stone) { this.speakWord('stone', 2.4); return; }
    // The dark lamp nearest to the way tells whether it was too high or too low.
    let near: Lamp | null = null, side = 0;
    const r = p.angle * Math.PI / 180;
    for (const l of this.lamps) if (!l.lit) { const v = (l.x - p.boat) * Math.cos(r) - (l.d + HAND) * Math.sin(r), w = (l.x - p.boat) * Math.sin(r) + (l.d + HAND) * Math.cos(r); if (w > 0 && w < t.way + 0.5 && (!near || Math.abs(v) < Math.abs(side))) { near = l; side = v; } }
    if (!near || Math.abs(side) > 2.6) { this.speakWord('wide', 3); return; }
    const above = p.angle > 0 ? side < 0 : side > 0;
    if (Math.abs(p.angle) > 12 && (this.n < 4 || this.used % 2)) this.speakWord(above ? 'over' : 'under', 3); else this.speak(MISSED[(this.n + this.used) % MISSED.length], 3.2);
  }

  // ───────── the end of a lake ─────────

  private finish(won: boolean): void {
    if (this.over) return;
    const { s } = this, { kept } = s, n = this.n, first = won && !kept.best[n];
    this.over = true; this.talk.clear(); this.quiet = 0; for (const a of this.help ?? []) a.kill(); this.help = null; for (const a of this.demo) a.kill(); this.arrow.visible = false;
    if (won) { kept.best[n] = kept.best[n] ? Math.min(kept.best[n], this.used) : this.used; kept.failed[n] = 0; } else kept.failed[n]++;
    s.save(); s.ctx.platform.event('level_end', { level: n + 1, won: won, poles: this.used });
    hear(s.ctx, won ? 'all' : 'none', { volume: won ? 0.75 : 0.6 });
    if (won) this.lamps.forEach((l, i) => { void s.run(1.4, (k) => { l.body.scaleX = l.body.scaleY = 1 + 0.1 * Math.sin(k * Math.PI); }, i * 0.16); });
    const last = n === LAKES.length - 1, best = this.used <= this.lake.least, w = 860, y = -232;
    void s.wait(won ? 0.9 : 0.4).then(() => {
      s.steer = true;
      const sheet = s.plate('sheet', 0, y, w, 216, L.sheet), mid = won ? 40 : 0;
      void s.run(0.35, (k) => { sheet.alpha = k; sheet.scaleX = sheet.scaleY = 0.96 + 0.04 * easeOut(k); });
      s.sign(mid, y + 66, won ? this.used === 1 ? s.word('oneLit') : s.word('allLit', this.used) : s.word('none'), 36, C.pencil, L.sheet + 1);
      s.text(mid, y + 22, won ? s.word(best ? 'best' : 'least', this.lake.least) : kept.failed[n] >= 2 && kept.failed[n] <= 4 ? s.word('gift') : s.line(MISSED[1]), 25, C.slate, L.sheet + 1);
      if (won) { const m = s.pic(s.art.get(best ? 'medal' : 'blank'), -w / 2 + 88, y + 44, L.sheet + 1, { width: 88, height: 88 }); void s.run(0.5, (k) => { m.scaleX = m.scaleY = best ? 1.5 - 0.5 * easeBack(k) : 1; m.alpha = k; }, 0.25); }
      const by = y - 46;
      if (won) {
        s.button({ x: -272, y: by, w: 256, h: 74, label: s.word('drain'), icon: s.art.get('drain'), layer: L.sheet + 2, tag: 'drain', size: 26, go: () => s.ctx.goto('lake', { n: n, look: true }) });
        s.button({ x: -10, y: by, w: 220, h: 74, label: s.word('map'), layer: L.sheet + 2, tag: 'map', size: 27, go: () => s.ctx.goto('map', { n: n }) });
        // A new tool or the flags are ready: the way leads over the map.
        s.button({ x: 256, y: by, w: 256, h: 78, label: s.word(last ? 'river' : 'next'), kind: 'main', color: C.cream, layer: L.sheet + 2, tag: 'next', size: 27, go: () => last ? s.ctx.goto('river') : first && [3, 7, 11].includes(n) ? s.ctx.goto('map', { n: n + 1 }) : s.ctx.goto('lake', { n: n + 1 }) });
        s.lead('next');
      } else {
        s.button({ x: -150, y: by, w: 260, h: 76, label: s.word('map'), layer: L.sheet + 2, tag: 'map', size: 25, go: () => s.ctx.goto('map', { n: n }) });
        s.button({ x: 150, y: by, w: 290, h: 78, label: s.word('again'), kind: 'main', color: C.cream, layer: L.sheet + 2, tag: 'again', size: 26, go: () => s.ctx.goto('lake', { n: n }) });
        s.lead('again');
      }
    });
  }
  private restart(): void { if (this.used || this.moved) this.s.ctx.goto('lake', { n: this.n }); }

  /** Looking at the lake with the water let out. */
  private shine(): void {
    const { s } = this;
    s.plate('sheet', 0, -298, 1250, 108, L.hud);
    s.text(-95, -278, s.word('drained'), 25, C.pencil, L.hud + 1); s.text(-95, -316, s.word('drainedMove'), 24, C.slate, L.hud + 1);
    s.button({ x: 516, y: -297, w: 170, h: 72, label: s.word('done'), kind: 'main', color: C.cream, layer: L.hud + 2, tag: 'done', go: () => this.leave() });
    s.each(() => { if (s.ctx.input.pressed('use') && this.time > 0.4) this.leave(); });
  }
  private leave(): void { this.s.ctx.goto('map', { n: this.n }); }

  private pause(): void {
    if (this.over || this.paused) return;
    const { s } = this, h = this.paused = new Heap();
    s.deep++; s.ctx.platform.mayLeave(true); this.grip = null;
    h.add(s.box(0, 0, 1900, 1100, '#1d2838a0', L.shade)); h.add(s.plate('sheet', 0, 0, 460, 430, L.sheet)); h.add(s.sign(0, 156, s.word('paused'), 38, C.pencil, L.sheet + 1));
    const b = (y: number, label: string, tag: string, go: () => void, kind = 'button'): void => { h.add(s.button({ x: 0, y: y, w: 340, h: 82, label: label, layer: L.sheet + 2, tag: tag, kind: kind, color: kind === 'main' ? C.cream : undefined, go: go })); };
    b(70, s.word('resume'), 'resume', () => this.unpause(), 'main'); b(-24, s.word('again'), 'over', () => s.ctx.goto('lake', { n: this.n })); b(-118, s.word('map'), 'tomap', () => s.ctx.goto('map', { n: this.n }));
    s.lead('resume');
  }
  private unpause(): void { this.paused?.clear(); this.paused = null; this.s.deep--; this.s.ctx.platform.mayLeave(false); this.grip = null; this.rest = 0.2; }
}
