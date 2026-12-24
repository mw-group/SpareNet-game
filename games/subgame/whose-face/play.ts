// One stretch of the way on the screen: draws what sim.ts holds, takes hands from fingers, keys and pad, and says what happened.
import type { Actor, Ctx } from '../../../engine/api/core';
import { GH, GW, PAL, lump, nine, plate } from './art';
import { Desk, type Sheet } from './desk';
import { STAGES, Sim, clansOf, ownedAt, type Clan, type Face, type Mob, type News } from './sim';
import { hear } from './sounds';
import { crowdOf, load, store, type Kept } from './store';
import { CLAN, HELP, PLACE, W, say, type T3 } from './words';

export interface Trip { n: number; faces: (Face | null)[]; mode: 'plain' | 'rev' | 'one' }
/** Points per metre, and how much larger the figures are than they were drawn. */
const M = 100, K = 1.25, X = (x: number): number => x * M, Y = (y: number): number => (y - 9) * M;
export const theme = (font = 'text') => ({ font, ink: PAL.ink, plate, nine, hear });
interface Look { body: Actor; ring: Actor; sign: Actor; top: Actor; back: Actor; fill: Actor; face: Actor | null; pic: string; step: number }
interface Pad { x: number; y: number; r: number; back: Actor; face: Actor; key: Actor; veil: Actor }

export class Play {
  sim: Sim; private keep: Kept; private desk: Desk; private base: Sheet; private looks = new Map<number, Look>(); private camX = 0; private camY = 0;
  private ground: Actor; private edges: Actor[] = []; private gate: Actor; private rocks: Actor[] = []; private spots: Actor[] = []; private shots: Actor[] = []; private me: Actor; private mine: Actor; private stick: Actor; private halo: Actor; private wave: Actor; private veil: Actor | null = null; private arrow: Actor;
  private hp!: Actor; private deep!: Actor; private hpBack!: Actor; private cones!: Actor; private dots: Actor[] = []; private deepFace!: Actor; private boss: { back: Actor; fill: Actor; name: Actor } | null = null;
  private pads: Pad[] = []; private hold = new Map<number, number>(); private thumb: { id: number; x: number; y: number } | null = null; private knob: Actor; private dish: Actor;
  private bub: { back: Actor; text: Actor; t: number } | null = null; private line: { back: Actor; text: Actor; t: number } | null = null; private queue: T3[] = []; private field = -1; private swing = 0; private step = 0; private done = false; private pausing = false; private seen = { x: 0, y: 0 }; private quiet = 0; private shown = -1;

  constructor(private ctx: Ctx, private trip: Trip) {
    const keep = (this.keep = load(ctx)), { world } = ctx, st = STAGES[trip.n], pic = (image: string, w: number, h: number, layer: number): Actor => world.spawn({ x: 0, y: 0, image, size: { width: w, height: h }, layer });
    this.sim = new Sim(trip.n, trip.faces, keep.skills, () => ctx.random.next(), { reverse: trip.mode === 'rev', crowd: Math.round(6 + (crowdOf(keep) / 96) * 8) });
    this.ground = pic('ground-' + st.ground, GW * K, GH * K, 0); this.edges = [-1, 1].map(() => { const a = pic('ground-' + st.ground, GW * K, GH * K, 0); a.scaleY = -1; return a; }); this.gate = pic('gate', 270 * K, 130 * K, 8); this.halo = pic('ring-own', 96 * K, 50 * K, 9); this.me = pic('me', 90 * K, 110 * K, 20); this.mine = pic('face-own', 84 * K, 84 * K, 21); this.stick = pic('stick', 26 * K, 78 * K, 19); this.wave = pic('wave', 220 * K, 400 * K, 60); this.wave.visible = false; this.arrow = pic('arrow', 84, 84, 90); this.arrow.angle = 90; this.arrow.visible = false;
    if (st.ground === 'fog') this.veil = pic('veil', 1500 * K, 1900 * K, 70);
    this.desk = new Desk(ctx, theme()); this.base = this.desk.sheet(100); this.base.own = true;
    this.dish = pic(plate(ctx, 'dish', 190, 190), 190, 190, 101); this.knob = pic(plate(ctx, 'knob', 92, 92), 92, 92, 102); this.dish.visible = this.knob.visible = false; this.hud(); this.enter(); this.update(0);
    ctx.platform.event('level_start', { level: trip.n + 1, mode: trip.mode });
    if (trip.n === 0 && !keep.tips.includes('move')) { this.tip('move', ctx.input.device === 'touch' ? W.tMove : ctx.input.device === 'pad' ? W.tMoveP : W.tMoveK); this.tip('hit', W.tHit); }
    if (trip.n === 1) this.tip('swap', W.tSwap); if (trip.n === 3) this.tip('flip', W.tFlip); if (trip.n === 6) this.tip('elder', W.tElder); if (trip.n === 8) this.tip('flood', W.tFlood); if (trip.n === 10) this.tip('fog', W.tFog);
  }

  // What lies still on the glass.
  private hud(): void {
    const { base: s, ctx } = this;
    const band = s.put(ctx.world.spawn({ x: 0, y: 700, shape: { kind: 'rect', width: 1400, height: 330, color: PAL.ink }, layer: 100 })); band.alpha = 0.72;
    s.pic('heart', -316, 604, 44, 44, 4); this.hpBack = s.pic(plate(ctx, 'bar', 250, 26), -164, 604, 250, 26, 2); this.hp = s.put(ctx.world.spawn({ x: 0, y: 604, shape: { kind: 'rect', width: 240, height: 16, color: '#ef6a4a', radius: 8 }, layer: 103 }));
    this.deepFace = s.pic('face-own', -316, 560, 44, 44, 4); s.pic(plate(ctx, 'bar', 250, 20), -164, 560, 250, 20, 2); this.deep = s.put(ctx.world.spawn({ x: 0, y: 560, shape: { kind: 'rect', width: 242, height: 12, color: '#8f6bc0', radius: 6 }, layer: 103 }));
    s.pic(plate(ctx, 'bar', 170, 48), 172, 604, 170, 48, 1); s.pic('cone', 118, 604, 38, 38, 4); this.cones = s.text(144, 604, '0', 30, { at: 'left', font: 'number', color: '#fffaf0', outline: { color: PAL.ink, width: 6 } });
    for (let i = 0; i < 3; i++) this.dots.push(s.put(ctx.world.spawn({ x: 112 + i * 26, y: 560, shape: { kind: 'circle', radius: 8, color: '#fffaf0' }, layer: 103 })));
    s.button(306, 592, 88, 84, 'side', '', () => this.pause(), { icon: 'pause' });
    const at: [number, number, number][] = [[128, -520, 74], [282, -474, 74], [168, -340, 92]];
    at.forEach(([x, y, r], i) => { const back = s.pic(plate(ctx, i === 2 ? 'round-act' : 'round', r * 2, r * 2), x, y, r * 2, r * 2, 1), face = s.pic('face-none', x, y, r * 1.36, r * 1.36, 3), veil = s.put(ctx.world.spawn({ x, y, shape: { kind: 'circle', radius: r - 8, color: '#2b2230' }, layer: 104 })); veil.alpha = 0; this.pads.push({ x, y, r, back, face, veil, key: s.text(x + r * 0.62, y + r * 0.72, ['Z', 'X', 'C'][i], 24, { color: '#fffaf0', outline: { color: PAL.ink, width: 6 }, up: 6 }) }); });
    if (STAGES[this.trip.n].boss) { const back = s.pic(plate(ctx, 'bar', 420, 26), 0, 486, 420, 26, 2), fill = s.put(ctx.world.spawn({ x: 0, y: 486, shape: { kind: 'rect', width: 410, height: 16, color: '#ffcf3d', radius: 8 }, layer: 103 })), name = s.text(0, 518, say(ctx, PLACE[this.trip.n]), 24, { font: 'title', color: '#fffaf0', outline: { color: PAL.ink, width: 6 } }); this.boss = { back, fill, name }; for (const a of [back, fill, name]) a.visible = false; }
  }
  /** A new clearing. */
  private enter(): void {
    const { sim: s, ctx } = this; this.field = s.field; for (const a of this.rocks) a.kill(); this.dots.forEach((d, i) => { d.alpha = i <= s.field ? 1 : 0.3; });
    this.rocks = s.rocks.map((r) => { const name = r.pillar ? 'pillar' : r.sluice ? 'sluice' : lump(s.stage.ground), k = (r.r * M * 2.25) / (r.pillar ? 92 : 132), size = { 'lump-tree': [190, 200], pillar: [130, 180], sluice: [150, 170], 'lump-rock': [170, 150], 'lump-hay': [170, 160], 'lump-crate': [160, 160], 'lump-drum': [160, 170], 'lump-grave': [150, 170] }[name] ?? [160, 160]; return ctx.world.spawn({ x: 0, y: 0, image: name, size: { width: size[0] * k, height: size[1] * k }, layer: this.deepness(r.y) }); });
    this.gate.setImage('gate'); this.seen = { x: s.me.x, y: s.me.y }; this.camY = 1e9;
    if (s.stage.boss && s.field === 2) { this.tip('boss' + this.trip.n, s.stage.boss === 'bull' ? W.tBull : s.stage.boss === 'twoface' ? W.tTwo : W.polite); if (s.stage.boss === 'nobody') this.queue.push(W.may); }
  }
  private deepness(y: number): number { return 10 + (18 - y) * 2; }
  /** An advice that comes only once in a lifetime. */
  private tip(key: string, t: T3): void { if (this.keep.tips.includes(key)) return; this.keep.tips.push(key); store(this.ctx, this.keep); this.queue.push(t); }
  private speak(t: T3): void { const { ctx } = this; this.bub?.back.kill(); this.bub?.text.kill(); const text = ctx.world.spawn({ x: 0, y: 0, text: { text: say(ctx, t), size: 24, font: 'text', color: PAL.ink, width: 330 }, layer: 96 }), w = Math.round((text.width + 54) / 20) * 20, h = Math.round((text.height + 46) / 10) * 10; this.bub = { text, back: ctx.world.spawn({ x: 0, y: 0, image: plate(ctx, 'bubble', w, h), size: { width: w, height: h }, layer: 95 }), t: 2.8 }; }

  update(dt: number): void {
    const { ctx, sim: s } = this;
    if (this.desk.stack.length > 1) { if (this.pausing && ctx.input.pressed('pause')) { this.desk.top!.back!(); return; } this.desk.update(dt); return; }
    if (ctx.input.pressed('pause') && !this.done) { this.pause(); return; }
    if (!this.done) {
      const h = this.hands(dt);
      s.step(Math.min(dt, 0.05), h); for (const n of s.news) this.told(n);
      if (s.field !== this.field) { hear(ctx, 'gate'); this.enter(); }
      if (s.over && !this.done) { this.done = true; ctx.time.after(s.over === 'won' ? 0.5 : 1.3, () => this.result()); }
    }
    this.draw(dt);
  }

  // Hands.
  private hands(dt: number): { x: number; y: number; one: boolean; two: boolean; act: boolean } {
    const { input } = this.ctx, v = input.stick('move'), h = { x: v.x, y: v.y, one: input.pressed('one'), two: input.pressed('two'), act: input.down('act') };
    if (this.desk.update(dt, false)) return h;
    for (const f of input.pointers) {
      if (f.pressed) { const i = this.pads.findIndex((p) => Math.hypot(p.x - f.x, p.y - f.y) < p.r + 14); if (i >= 0) { this.hold.set(f.id, i); if (i === 0) h.one = true; if (i === 1) h.two = true; if (i === 2) h.act = true; } else if (!this.thumb && f.y < 460) this.thumb = { id: f.id, x: f.x, y: f.y }; }
      if (this.thumb?.id === f.id) { if (!f.down) this.thumb = null; else { const dx = f.x - this.thumb.x, dy = f.y - this.thumb.y, d = Math.hypot(dx, dy); if (d > 10) { h.x = dx / Math.max(62, d); h.y = dy / Math.max(62, d); } if (d > 80) { this.thumb.x = f.x - (dx / d) * 80; this.thumb.y = f.y - (dy / d) * 80; } this.knob.x = this.thumb.x + (dx / Math.max(1, d)) * Math.min(d, 62); this.knob.y = this.thumb.y + (dy / Math.max(1, d)) * Math.min(d, 62); this.dish.x = this.thumb.x; this.dish.y = this.thumb.y; } }
      if (!f.down) this.hold.delete(f.id); else if (this.hold.get(f.id) === 2) h.act = true;
    }
    this.dish.visible = this.knob.visible = !!this.thumb; this.dish.alpha = 0.5; this.knob.alpha = 0.85;
    return h;
  }

  // Things that happened.
  private told(n: News): void {
    const { ctx, sim: s, keep } = this;
    if (n.k === 'hit') { const l = this.looks.get(n.on); if (l) { l.body.scaleY = 0.86; } this.flash('star', n.x, n.y + 0.7, 62); hear(ctx, 'hit'); }
    else if (n.k === 'ouch') { hear(ctx, 'ouch'); this.flash('star', s.me.x, s.me.y + 0.6, 50); }
    else if (n.k === 'home') { hear(ctx, 'mask'); this.mask(n.clan, n.x, n.y); if (n.cones) this.pay(n.x, n.y, Math.min(4, Math.ceil(n.cones / 5))); }
    else if (n.k === 'lost') { hear(ctx, 'lost'); this.mask('none', n.x, n.y); }
    else if (n.k === 'face') { hear(ctx, n.f ? 'on-' + clansOf(n.f)[0] : 'off'); this.mine.scaleX = this.mine.scaleY = 1.5; this.flash('puff', s.me.x, s.me.y + 0.8, 120); if (n.f) { this.tip('family', W.family); this.tip('walk', W.tWalk); this.tip('act', W.tAct); } if (this.trip.n > 0 && n.f === 'ox' && !keep.tips.includes('me1')) { keep.tips.push('me1'); this.speak(W.me1); } }
    else if (n.k === 'got') { hear(ctx, 'got'); const i = s.faces.indexOf(n.f), p = this.pads[i], a = ctx.world.spawn({ x: X(s.me.x) - this.camX, y: Y(s.me.y) - this.camY + 60, image: 'face-' + n.f, size: { width: 110, height: 110 }, layer: 120 }); void a.tween({ x: p.x, y: p.y }, 0.7, 'in-out').then(() => a.kill()); if (n.f === 'ox') this.tip('got', W.tGot); }
    else if (n.k === 'miss') { hear(ctx, 'miss'); this.tip('miss', W.miss); } else if (n.k === 'stuck') { hear(ctx, 'stuck'); this.speak(W.stuck); } else if (n.k === 'come') { hear(ctx, 'come'); this.flash('puff', n.x, n.y, 110); this.tip('come', W.come); }
    else if (n.k === 'act') { hear(ctx, 'act-' + n.f); if (n.f === 'ox') this.flash('puff', s.me.x, s.me.y - 0.3, 170); this.me.scaleY = 0.8; } else if (n.k === 'swing') { hear(ctx, 'swing'); this.swing = 0.26; const a = (s.me.dir * Math.PI) / 180, w = this.flash('swing', s.me.x + Math.cos(a) * 0.9, s.me.y + 0.3 + Math.sin(a) * 0.9, 170); w.angle = s.me.dir - 90; }
    else if (n.k === 'throw') hear(ctx, 'throw'); else if (n.k === 'open') { hear(ctx, 'open'); this.gate.setImage('gate-open'); this.tip('open', W.open); } else if (n.k === 'down') { hear(ctx, 'down'); }
    else if (n.k === 'steal') { hear(ctx, 'steal'); this.speak(n.f === 'own' ? W.own : W.stolen); } else if (n.k === 'back') { hear(ctx, 'got'); this.speak(W.got); } else if (n.k === 'bridge') hear(ctx, 'crash'); else if (n.k === 'flood') { hear(ctx, 'flood'); } else if (n.k === 'crowd') { hear(ctx, 'crowd'); this.queue.push(W.crowd); } else if (n.k === 'turn') { hear(ctx, 'miss'); const l = this.looks.get(n.id); if (l) l.body.scaleX = 0.1; }
  }
  private flash(image: string, x: number, y: number, size: number): Actor { const a = this.ctx.world.spawn({ x: X(x) - this.camX, y: Y(y) - this.camY, image, size: { width: size, height: size * (image === 'swing' ? 0.65 : image === 'puff' ? 0.8 : 1) }, layer: 62 }); a.scaleX = a.scaleY = 0.6; a.state = { wx: X(x), wy: Y(y) }; void a.tween({ scaleX: 1.1, scaleY: 1.1, alpha: 0 }, 0.32, 'out').then(() => a.kill()); return a; }
  /** The mask flies off and lands in the grass. */
  private mask(c: string, x: number, y: number): void { const px = X(x) - this.camX, py = Y(y) - this.camY + 40, s = this.ctx.random.next() < 0.5 ? -1 : 1, a = this.ctx.world.spawn({ x: px, y: py, image: 'face-' + c, size: { width: 66, height: 66 }, layer: 63 }); void a.tween({ x: px + s * 34, y: py + 62, angle: s * -120 }, 0.24, 'out').then(() => a.tween({ x: px + s * 62, y: py - 50, angle: s * -280, alpha: 0.2 }, 0.34, 'in')).then(() => a.kill()); }
  private pay(x: number, y: number, n: number): void { for (let i = 0; i < n; i++) { const a = this.ctx.world.spawn({ x: X(x) - this.camX + (i - n / 2) * 24, y: Y(y) - this.camY, image: 'cone', size: { width: 34, height: 34 }, layer: 110 }); void a.tween({ y: a.y + 40 + i * 8 }, 0.22, 'out').then(() => a.tween({ x: 118, y: 604 }, 0.42 + i * 0.07, 'in')).then(() => { a.kill(); if (!i) hear(this.ctx, 'cone'); }); } }

  // The picture of this moment.
  private draw(dt: number): void {
    const { sim: s, ctx } = this, me = s.me, now = ctx.time.now, wide = Math.max(-335, Math.min(335, X(me.x) * 0.72)), high = Math.max(-480, Math.min(400, Y(me.y) - 40));
    if (this.camY > 1e8) { this.camX = wide; this.camY = high; } const e = 1 - Math.exp(-dt * 7); this.camX += (wide - this.camX) * e; this.camY += (high - this.camY) * e; const cx = this.camX, cy = this.camY;
    this.ground.x = -cx; this.ground.y = -cy; this.edges.forEach((a, i) => { a.x = -cx; a.y = (i ? 1 : -1) * GH * K - cy; }); this.gate.x = -cx; this.gate.y = Y(18) - 10 - cy;
    s.rocks.forEach((r, i) => { const a = this.rocks[i]; if (!a) return; if (r.broken) a.setImage('broken'); a.x = X(r.x) - cx; a.y = Y(r.y) + a.height * 0.26 - cy; });
    // Myself: a small body and whatever face I wear.
    const going = Math.hypot(me.vx, me.vy) > 0.5; this.step += dt * (going ? 11 : 0); const bob = going ? Math.abs(Math.sin(this.step)) * 7 : 0, px = X(me.x) - cx, py = Y(me.y) + 42 * K - cy, layer = this.deepness(me.y), down = s.over === 'down';
    this.me.x = px; this.me.y = py + bob - (down ? 14 : 0); this.me.layer = layer; this.me.angle = down ? 80 : going ? Math.sin(this.step) * 4 : 0; this.me.scaleY += (1 - this.me.scaleY) * Math.min(1, dt * 12); this.me.setImage(this.swing > 0 ? 'me-up' : 'me');
    const own = s.finale ? 'none' : s.face ?? 'own'; this.mine.setImage('face-' + own); this.mine.x = px + (down ? 34 : 0); this.mine.y = py + 24 * K + bob * 1.2 - (down ? 26 : 0); this.mine.angle = down ? 80 : 0; this.mine.layer = layer + 0.5; const k = this.mine.scaleY + (1 - this.mine.scaleY) * Math.min(1, dt * 10); this.mine.scaleY = k; this.mine.scaleX = k; this.me.alpha = this.mine.alpha = me.hurt > 0 ? 0.6 : 1;
    this.swing -= dt; this.stick.visible = !s.face; this.stick.x = px + 30 * K; this.stick.y = py + 6 * K + bob; this.stick.angle = this.swing > 0 ? 60 - (this.swing / 0.26) * 150 : -14; this.stick.layer = layer + 0.6; this.halo.setImage('ring-' + (s.face ?? 'own')); this.halo.x = px; this.halo.y = Y(me.y) - 6 - cy;
    const seen = new Set<number>(); for (const m of s.mobs) { seen.add(m.id); this.mob(m, dt, cx, cy, now); } for (const [id, l] of this.looks) if (!seen.has(id)) { for (const a of [l.body, l.ring, l.sign, l.top, l.back, l.fill, l.face]) a?.kill(); this.looks.delete(id); }
    this.pool(this.shots, s.shots, 'stone', 52, 58, (a, o) => { const f = o.t / o.T; a.setImage(o.good ? 'fruit' : 'stone'); a.x = X(o.x) - cx; a.y = Y(o.y) + 40 + Math.sin(f * Math.PI) * 70 - cy; a.angle = f * 300; });
    this.pool(this.spots, s.puddles.filter((p) => p.t < 1e8), 'splash', 260, 6, (a, o) => { a.x = X(o.x) - cx; a.y = Y(o.y) - cy; a.scaleX = a.scaleY = (o.r * 2 * M) / 260; a.alpha = Math.min(1, o.t); });
    this.wave.visible = s.flood >= 0; if (s.flood >= 0) { this.wave.x = X(-7 + s.flood * 9) - 90 - cx; this.wave.y = Y(9) - cy; this.wave.alpha = Math.min(1, (2 - s.flood) * 2.5); }
    if (this.veil) { this.veil.x = px; this.veil.y = py; }
    this.arrow.visible = s.open && !this.done; if (s.open) { this.arrow.x = Math.max(-270, Math.min(270, -cx)); this.arrow.y = Math.min(380, Y(18) - 130 - cy) + Math.sin(now * 5) * 8; }
    this.glass(dt, now); this.talk(dt, px, py);
  }
  private pool<T>(have: Actor[], want: readonly T[], image: string, size: number, layer: number, set: (a: Actor, o: T) => void): void { while (have.length < want.length) have.push(this.ctx.world.spawn({ x: 0, y: 0, image, size: { width: size, height: image === 'splash' ? size * 0.77 : size }, layer })); have.forEach((a, i) => { const o = want[i]; a.visible = !!o; if (o) set(a, o); }); }
  private mob(m: Mob, dt: number, cx: number, cy: number, now: number): void {
    const { ctx, sim: s } = this, base = m.boss === 'bull' ? 'bull' : m.boss === 'twoface' ? 'two-' + m.clan : m.boss === 'nobody' ? 'nobody' : m.villager || (m.state === 'leave' && m.hp <= 0) ? 'folk-' + m.clan : (m.elder ? 'elder-' : '') + m.clan, up = (m.state === 'wind' || m.state === 'dash') && !base.startsWith('folk') && !base.startsWith('two') ? '-up' : '', name = base + up;
    const size = m.boss === 'bull' ? [250, 270] : m.boss === 'twoface' ? [220, 260] : m.boss === 'nobody' ? [160, 220] : base.startsWith('folk') ? [104, 130] : m.elder ? [172, 184] : m.clan === 'crow' ? [112, 119] : m.clan === 'ox' ? [142, 151] : [124, 132]; size[0] *= K; size[1] *= K;
    let l = this.looks.get(m.id); const kind = `${size[0]}`;
    if (l && l.pic !== kind) { for (const a of [l.body, l.ring, l.sign, l.top, l.back, l.fill, l.face]) a?.kill(); l = undefined; }
    if (!l) { const pic = (image: string, w: number, h: number, layer: number): Actor => ctx.world.spawn({ x: 0, y: 0, image, size: { width: w, height: h }, layer }), bar = Math.min(90, size[0] * 0.5); l = { body: pic(name, size[0], size[1], 20), ring: pic('ring-' + (m.villager ? 'own' : m.clan), size[0] * 0.72, size[0] * 0.38, 9), sign: pic('ring-foe', 30, 25, 64), top: pic('warn', 30, 54, 65), back: ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: bar + 6, height: 11, color: PAL.ink, radius: 5 }, layer: 64 }), fill: ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: bar, height: 5, color: '#7fd06a', radius: 2 }, layer: 65 }), face: m.boss === 'nobody' ? pic('face-none', 110 * K, 110 * K, 21) : this.veil ? pic('face-' + m.clan, 74, 74, 72) : null, pic: kind, step: m.id }; this.looks.set(m.id, l); }
    const b = l.body, x = X(m.x) - cx, foot = Y(m.y) - cy, moving = Math.abs(m.vx) > 0.4 || m.state === 'chase' || m.state === 'march' || m.state === 'fight' || m.state === 'leave'; l.step += dt * (m.state === 'sit' || m.state === 'stun' ? 0 : moving ? 10 : 4); const bob = m.state === 'sit' || m.state === 'stun' ? 0 : Math.abs(Math.sin(l.step)) * (m.clan === 'crow' && !m.boss ? 12 : 6), low = m.state === 'sit' ? 0.86 : 1;
    b.setImage(name); b.x = x; b.y = foot + size[1] * 0.4 * low + bob; b.layer = this.deepness(m.y); b.angle = m.state === 'stun' ? Math.sin(now * 5) * 7 : m.state === 'dash' ? -m.look * 12 : moving ? Math.sin(l.step) * 3 : 0;
    const way = m.look < 0 ? -1 : 1; if (Math.sign(b.scaleX) !== way) b.scaleX = way * 0.55; b.scaleX += (way - b.scaleX) * Math.min(1, dt * 12); b.scaleY += (low - b.scaleY) * Math.min(1, dt * 12); b.alpha = m.state === 'leave' ? Math.min(1, m.t) : 1;
    const foe = m.state !== 'leave' && s.hostile(m), here = m.state !== 'leave';
    l.ring.visible = here && (m.mine || m.mark > 0); l.ring.setImage(m.mark > 0 ? 'mark' : 'ring-' + (m.villager ? 'own' : m.clan)); l.ring.x = x; l.ring.y = foot - 3; const tall = foot + size[1] * 0.86;
    l.sign.visible = foe && !m.boss; l.sign.x = x; l.sign.y = tall + 12; l.sign.angle = 0; l.top.visible = here && ((m.state === 'wind' && foe && !m.foe) || m.state === 'stun'); l.top.setImage(m.state === 'stun' ? 'dizzy' : 'warn'); l.top.scaleX = m.state === 'stun' ? 2 : 1; l.top.scaleY = m.state === 'stun' ? 0.55 : 1; l.top.x = x + (m.state === 'stun' ? 0 : 34); l.top.y = tall + (m.state === 'stun' ? 6 : 20);
    const hurt = here && !m.boss && m.hp < m.max; l.back.visible = l.fill.visible = hurt; if (hurt) { l.back.x = x; l.back.y = foot - 18; const w = l.fill.width, f = m.hp / m.max; l.fill.scaleX = Math.max(0.02, f); l.fill.x = x - (w * (1 - f)) / 2; l.fill.y = foot - 18; }
    if (m.boss === 'nobody' && l.face) { l.face.setImage('face-' + (m.stolen ?? 'none')); l.face.x = x; l.face.y = b.y + 38 * K; l.face.layer = b.layer + 0.5; l.face.angle = b.angle; l.face.alpha = b.alpha; }
    else if (this.veil && l.face) { const d = Math.hypot(m.x - s.me.x, m.y - s.me.y); l.face.visible = here && d > 3.6 && d < 9; l.face.alpha = Math.max(0, Math.min(1, (d - 3.6) * 1.4)) * Math.min(1, (9 - d) * 1.2); l.face.x = x; l.face.y = b.y + size[1] * 0.13; for (const a of [l.sign, l.top]) if (d > 4.6) a.visible = false; if (m.mine) l.face.visible = false; }
    if (m.boss && this.boss) { const show = here; for (const a of [this.boss.back, this.boss.fill, this.boss.name]) a.visible = show; const f = Math.max(0.01, m.hp / m.max); this.boss.fill.scaleX = f; this.boss.fill.x = -205 * (1 - f); }
  }
  private glass(dt: number, now: number): void {
    const { sim: s } = this, f = Math.max(0.001, s.me.hp / s.me.max), d = Math.max(0.001, s.deep / 100); this.hp.scaleX += (f - this.hp.scaleX) * Math.min(1, dt * 10 + 0.02); this.hp.x = -164 - 120 * (1 - this.hp.scaleX); this.deep.scaleX = d; this.deep.x = -164 - 121 * (1 - d); this.deepFace.setImage('face-' + (s.face ?? 'own')); this.deepFace.scaleX = this.deepFace.scaleY = s.deep > 80 ? 1.12 + Math.sin(now * 6) * 0.1 : 1; void this.hpBack;
    if (s.cones !== this.shown) { this.shown = s.cones; this.cones.setText(String(s.cones)); } if (s.deep > 80 && s.stuck <= 0) this.tip('stick', W.tStuck);
    const keys = this.ctx.input.device; this.pads.forEach((p, i) => {
      p.key.visible = keys !== 'touch' && (i === 2 || !!s.faces[i]); if (keys === 'pad') p.key.setText(['X', 'B', 'A'][i]); else p.key.setText(['Z', 'X', 'C'][i]);
      if (i === 2) { const c = s.finale || !s.face ? 'own' : clansOf(s.face)[0]; p.face.setImage('i-' + c); const w = s.face ? Math.max(0, s.actCool) / s.actAll : Math.max(0, s.me.cool); p.veil.alpha = w > 0.02 ? 0.34 : 0; p.veil.scaleX = p.veil.scaleY = Math.max(0.05, w); return; }
      const face = s.faces[i], on = !!face && s.face === face; p.back.setImage(plate(this.ctx, on ? 'round-lit' : 'round', p.r * 2, p.r * 2)); p.back.visible = !!face; p.face.visible = !!face; if (face) p.face.setImage(on ? 'face-own' : 'face-' + face); p.face.alpha = s.lost[i] ? 0.15 : 1; p.veil.alpha = s.stuck > 0 && on ? 0.4 : 0; p.veil.scaleX = p.veil.scaleY = Math.max(0.05, s.stuck / 6); p.face.scaleX = p.face.scaleY = on && s.deep > 80 ? 1.08 + Math.sin(now * 6) * 0.08 : 1;
    });
  }
  private talk(dt: number, px: number, py: number): void {
    if (this.bub) { const b = this.bub; b.t -= dt; const x = Math.max(-170, Math.min(170, px)); b.back.x = x; b.back.y = py + 104 * K + b.back.height / 2 - 20; b.text.x = x; b.text.y = b.back.y + 6; if (b.t <= 0) { b.back.kill(); b.text.kill(); this.bub = null; } }
    this.quiet -= dt; if (this.line) { const l = this.line; l.t -= dt; const a = Math.min(1, Math.max(0, l.t * 3)); l.back.alpha = l.text.alpha = a; if (l.t <= 0) { l.back.kill(); l.text.kill(); this.line = null; this.quiet = 0.5; } }
    else if (this.queue.length && this.quiet <= 0 && !this.done) { const t = say(this.ctx, this.queue.shift()!), text = this.ctx.world.spawn({ x: 0, y: 420, text: { text: t, size: 28, font: 'text', color: PAL.ink, width: 560 }, layer: 116 }), h = Math.max(80, Math.round((text.height + 44) / 10) * 10), back = this.ctx.world.spawn({ x: 0, y: 418, image: plate(this.ctx, 'paper', 640, h), size: { width: 640, height: h }, layer: 115 }); const y = (this.boss?.back.visible ? 450 : 520) - h / 2; back.y = y - 2; text.y = y; this.line = { back, text, t: 2.2 + t.length * (/[a-z]/.test(t) ? 0.045 : 0.09) }; }
  }

  // The end of the stretch.
  private result(): void {
    const { ctx, sim: s, keep, trip } = this, won = s.over === 'won', n = trip.n, before = ownedAt(keep.done), friends = s.mine.filter((m) => !m.villager), gain = Math.round(s.cones * (won ? 1 : 0.7)), lines: string[] = []; let last = false;
    keep.cones += gain; const w = this.desk.over(), full = won && friends.length + (n === 11 ? 99 : 0) >= STAGES[n].limit;
    if (won) {
      keep.crowd[n] = Math.min(8, keep.crowd[n] + s.walked + (s.stage.boss ? 1 : 0)); if (full) keep.badge[n] = true;
      const old = STAGES[n].elders; if (old) for (const c of Object.keys(old)) if (!keep.elders.includes(c)) keep.elders.push(c);
      if (trip.mode === 'plain') { if (keep.done === n) { keep.done = n + 1; last = n === 11; } } else if (trip.mode === 'rev') keep.rev = Math.max(keep.rev, n + 1); else keep.one[n] = Math.min(keep.one[n] || 1e9, Math.round(s.time));
      if (full) lines.push(say(ctx, W.fullTeam)); if (trip.mode === 'one') lines.push(say(ctx, W.time, Math.round(s.time)) + '   ' + say(ctx, W.best, keep.one[n]));
    }
    store(ctx, keep); ctx.platform.event(won ? 'level_complete' : 'level_fail', { level: n + 1, mode: trip.mode, seconds: Math.round(s.time), walked: s.walked }); hear(ctx, won ? 'home' : 'fan');
    const fresh = ownedAt(keep.done).filter((f) => !before.includes(f)), row = Math.min(8, s.mine.length); w.plate('paper', 0, 40, 640, 620); w.text(0, 290, say(ctx, PLACE[n]), 34, { font: 'title' });
    if (won) { for (let i = 0; i < row; i++) { const a = w.pic('folk-' + s.mine[i].clan, (i - (row - 1) / 2) * Math.min(96, 560 / row), 196, 88, 110, 3); a.y -= 26; ctx.time.after(0.12 * i, () => { if (a.alive) void a.tween({ y: 196 }, 0.3, 'back'); }); } if (!row) { w.pic('me', 0, 176, 118, 144, 3); w.pic('face-own', 0, 208, 110, 110, 4); } w.text(0, 96, say(ctx, s.walked ? W.won : W.alone, s.walked), 28, { width: 560 }); } else { w.pic('folk-otter', -60, 200, 100, 125, 3); const a = w.pic('face-own', 50, 186, 96, 96, 3); a.angle = 70; w.text(0, 100, say(ctx, W.down, gain), 28, { width: 560 }); }
    w.pic('cone', -86, 48, 46, 46, 4); w.text(14, 48, say(ctx, W.cones, gain), 30, { font: 'text', color: '#a8502a' }); let y = 4; for (const l of lines) { w.text(0, y, l, 25, { color: '#2c7f78' }); y -= 38; }
    if (fresh.length) { fresh.forEach((f, i) => w.pic('face-' + f, (i - (fresh.length - 1) / 2) * 116, y - 48, 96, 96, 4)); w.text(0, y - 112, `${say(ctx, W.newFace)}  ${fresh.map((f) => say(ctx, CLAN[f])).join(' / ')}`, 24, { width: 580 }); }
    w.button(-150, -212, 260, 84, 'side', say(ctx, W.again), () => ctx.goto('play', trip), { size: 27 }); w.button(150, -212, 270, 84, 'main', say(ctx, W.onward), () => ctx.goto(last ? 'end' : 'cross'), { size: 28, color: '#fffaf0' }); w.first = 1;
  }
  private pause(): void {
    const { ctx, keep } = this; if (this.done || this.pausing) return; this.pausing = true; const s = this.desk.over(), shut = (): void => { this.pausing = false; ctx.platform.mayLeave(false); s.close(); }; ctx.platform.mayLeave(true); s.back = shut;
    s.plate('paper', 0, 0, 500, 560); s.text(0, 214, say(ctx, W.rest), 36, { font: 'title' }); s.button(0, 122, 360, 86, 'main', say(ctx, W.back), shut, { size: 30, color: '#fffaf0' }); const b = s.button(0, 26, 360, 80, 'side', ' ', () => { keep.sound = !keep.sound; store(ctx, keep); hills(ctx, this.trip.n, keep.sound); t.setText(label()); }, { size: 27 }), label = (): string => `${say(ctx, W.music)}  ${say(ctx, keep.sound ? W.on : W.off)}`, t = b.parts[1]; t.setText(label());
    s.button(0, -66, 360, 80, 'side', say(ctx, W.help), () => helpSheet(this.desk, ctx), { size: 27 }); s.button(0, -158, 360, 80, 'side', say(ctx, W.leave), () => ctx.goto('cross'), { size: 27 });
  }
}
/** The hill itself: insects and wind, one kind below and one above. */
export function hills(ctx: Ctx, n: number, on: boolean): void { ctx.audio.music(on ? (n < 6 ? 'low' : 'high') : null, { volume: 0.35, fade: 1 }); }
export function helpSheet(desk: Desk, ctx: Ctx): void {
  const s = desk.over(), ts = HELP.map((l) => s.text(-276, 0, say(ctx, l), 24, { width: 572, at: 'left', align: 'left' })), total = ts.reduce((a, t) => a + t.height + 15, 0), h = Math.min(1230, Math.round(total + 390)); let y = h / 2 - 280; s.back = () => s.close();
  s.plate('paper', 0, 0, 660, h); s.text(0, h / 2 - 52, say(ctx, W.help), 34, { font: 'title' }); ring(s, 0, h / 2 - 160, 1); for (const t of ts) { t.y = y - t.height / 2; y -= t.height + 15; } s.button(0, -h / 2 + 60, 250, 78, 'main', say(ctx, W.ok), () => s.close(), { size: 28, color: '#fffaf0' });
}
/** The four faces and their arrows: who cannot stand whom. */
export function ring(s: Sheet, x: number, y: number, k: number, reverse = false): void { const c: Clan[] = ['ox', 'crow', 'ape', 'otter']; c.forEach((f, i) => { s.pic('face-' + f, x + (i - 1.5) * 132 * k, y, 78 * k, 78 * k, 4); if (i < 3) { const a = s.pic('arrow', x + (i - 1) * 132 * k, y, 38 * k, 38 * k, 4); if (reverse) a.angle = 180; } }); const l = s.pic('loop', x, y - 56 * k, 420 * k, 40 * k, 3); if (reverse) l.scaleX = -1; }
