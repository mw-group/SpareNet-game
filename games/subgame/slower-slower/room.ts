// One night as it is seen: her back, her fist, the hand, the window.
import type { Actor, Ctx } from '../../../engine/api/core';
import { HEARD, LAMP, PAL, WINDOW, pic } from './art';
import { NIGHTS, Night, SWAP, type NightDef, type Out } from './rules';
import { load } from './state';
import { sk, write, even } from './ui';
import { T, langOf, say, type Lang, type Line } from './words';

/** Who takes turns when everybody is there: two, four or six hands. */
const TURN: Record<number, number[]> = { 2: [0, 1], 4: [0, 1, 3, 4], 6: [0, 1, 3, 4, 2] };
const HAND = { x: 128, y: 214 }, BODY = { x: 96, y: -76, k: 1.1 }, HEAD = { x: -192, y: -26 }, FIST = { x: -146, y: -318, k: 1.3 };
export const FREE = 600;
export interface Easy { place: number; beat: number }
const ease = (t: number): number => { const v = Math.max(0, Math.min(1, t)); return v * v * (3 - 2 * v); };

export class Room {
  readonly n: Night; readonly def: NightDef; private lang: Lang; private all: Actor[] = [];
  private sky: Actor; private moon: Actor; private land: Actor[]; private wash: Actor; private light: Actor; private shade: Actor; private black: Actor;
  private head: Actor; private body: Actor; private hand: Actor; private fist: Actor; private ring: Actor; private lit: Actor; private strap: Actor | null = null; private sign: Actor | null = null; private plate: Actor | null = null;
  private word: Actor | null = null; private wordFor = 0; private wordIs = ''; private puffs: { a: Actor; t: number }[] = []; private zs: { a: Actor; t: number }[] = [];
  private age = 0; private idle = 0; private since = 9; private from = 0; private seen = -1; private look = -1; private jerk = 9; private heard = 9; private pulse = 0.27; private wheelT = 0; private wheelSide = 1; private wheelH = 1; private lost = 0; private blind = 0; private drawOut = 0; private ended = 0; private breath = 0; private half = 0;
  private hum: ReturnType<Ctx['audio']['loop']>; private finger: Actor | null = null; private taught = 0; private who: number; private ring1: boolean; private help: number; private start = 0; private taps: number[] = []; private freeFrom = 0.8; private hop = 9; private told: Record<string, number> = {};
  /** Set while a card lies over the room: the baby breathes, nothing else happens. */
  waiting = true; done: 'asleep' | 'awake' | 'dawn' | 'rest' | null = null;

  constructor(readonly ctx: Ctx, readonly no: number, readonly free: Easy | null = null) {
    this.lang = langOf(ctx); const k = load(ctx), random = (): number => ctx.random.next();
    this.def = free ? { who: free.place, place: free.place, from: 84, to: free.beat, dawn: 1e9, base: 1, noise: [] } : NIGHTS[no]; this.n = new Night(this.def, random); this.who = this.def.who === 5 ? 0 : this.def.who; this.ring1 = k.ring; this.help = free ? 0 : no === 0 ? 99 : k.tries ? 8 : 0; if (free) this.who = [0, 2, 3, 4, 1][free.place];
    const pl = this.def.place, [wx, wy] = WINDOW[pl], [lx, ly] = LAMP[pl], put = (name: string, x: number, y: number, layer: number, s = 1): Actor => { const a = ctx.world.spawn({ x, y, image: pic(ctx, name), layer }); a.scaleX = a.scaleY = s; this.all.push(a); return a; }, rect = (color: string, layer: number, alpha: number): Actor => { const a = ctx.world.spawn({ x: 0, y: 0, layer, shape: { kind: 'rect', width: 720, height: 1280, color } }); a.alpha = alpha; this.all.push(a); return a; };
    put('sky.0', wx, -wy, 0); this.moon = put('moon', wx + 70, -wy + 80, 1); this.sky = put('sky.1', wx, -wy, 2); this.sky.alpha = 0; const lk = pl === 1 ? 1 : pl === 3 ? 2 : 0, low = -wy - WINDOW[pl][3] / 2 + 78; this.land = [put('land.' + lk, wx, low, 3)]; if (pl === 1) this.land.push(put('land.1', wx + 655, low, 3));
    put('room.' + pl, 0, 0, 4); put('lamp.' + pl, lx, -ly, 5); this.wash = rect('#a9c6ea', 6, 0); this.light = put('light', lx, -ly, 7); this.light.alpha = 0.5;
    this.head = put('head.1', HEAD.x, HEAD.y, 10, 1.06); this.ring = put('ring', BODY.x, BODY.y + 6, 11); this.body = put('body.' + (pl === 1 ? 1 : pl === 3 ? 2 : 0), BODY.x, BODY.y, 12, BODY.k); this.lit = put('breath', BODY.x, BODY.y, 13); this.lit.alpha = 0; this.black = rect('#060918', 15, 0);
    this.hand = put('hand.' + this.who, HAND.x, HAND.y, 16); this.shade = put('dark', 0, 0, 18); this.fist = put('fist.1', FIST.x, FIST.y, 20, FIST.k); this.fist.visible = !free; if (this.def.special === 'wheel' || (free && pl === 1)) this.strap = put('strap', 262, 470, 8); if (this.def.special === 'quiet' && no === 16) this.blind = 0.6;
    this.hum = ctx.audio.loop('hum', { volume: 0 }); this.face(1);
  }
  private face(no: number): void { if (this.look !== no) { this.look = no; this.head.setImage(pic(this.ctx, 'head.' + no)); } }
  private tell(l: Line | null, time = 1.8, ...x: string[]): void {
    const s = l ? say(l, this.lang, ...x) : ''; this.wordFor = time; if (s === this.wordIs) return; this.wordIs = s; this.word?.kill(); this.plate?.kill(); this.word = this.plate = null; if (!s) return;
    this.word = write(this.ctx, 0, -546, even(s, 30, 600), 30, PAL.cream, 42); this.plate = sk.panel({ x: 0, y: -546, width: Math.min(690, this.word.width + 70), height: Math.max(74, this.word.height + 34), style: 'hint', layer: 41 });
  }
  private once(key: string, times: number): boolean { this.told[key] = (this.told[key] ?? 0) + 1; return this.told[key] <= times; }
  begin(): void { this.waiting = false; this.idle = 0; if (this.no === 0 && !this.free) { this.tell(T.h0, 999); this.finger = this.ctx.world.spawn({ x: 236, y: -250, image: pic(this.ctx, 'finger'), layer: 30 }); this.all.push(this.finger); } }

  private hit(ago: number): void {
    const { ctx, n } = this; if (this.waiting || this.done || n.state === 'asleep') return;
    if (this.free) { this.taps.push(this.age - ago); this.land1(); if (n.state === 'wait') n.pat(ago); else if (this.taps.length === 5) { const [a, , , , b] = this.taps; this.freeFrom = Math.max(0.5, Math.min(1.6, (b - a) / 4)); } return; }
    const r = n.pat(ago); if (r === 'double') return; this.finger?.kill(); this.finger = null; this.land1(); if (this.help) this.help--;
    if (this.def.special === 'swap' && (n.pats - 1) % SWAP === 0 && n.pats > 1) this.change();
    if (r === 'slow' || r === 'left') { ctx.audio.play('gasp', { volume: 0.8 }); this.jerk = 0; this.tell(r === 'left' ? T.left : T.slow, 2); if (this.no === 0) this.taught = Math.min(this.taught, 1); } else if (r === 'fast') { ctx.audio.play('gasp', { volume: 0.6 }); this.jerk = 0; this.tell(T.fast, 2); } else if (r === 'near') { if (this.once('near', 2)) this.tell(T.near, 1.6); }
    else if (n.onWheel && this.once('wheel', 3)) this.tell(T.wheel, 1.6);
    if (n.onWheel && this.strap) { this.strap.setImage(pic(ctx, 'strapon')); this.hop = 0; }
    if (n.deep > 0) { const z = ctx.world.spawn({ x: HEAD.x + 60, y: HEAD.y + 150, image: pic(ctx, 'z'), layer: 21 }); z.scaleX = z.scaleY = 0.5 + n.deep * 0.09; this.zs.push({ a: z, t: 0 }); if (n.deep === 2) this.tell(T.deep, 99); }
    if (this.no === 0) { if (this.taught === 0 && n.pats === 4) { this.taught = 1; this.tell(T.h1, 6); } else if (this.taught === 1 && n.fingers >= 3) { this.taught = 2; this.tell(T.h2, 6); } } else if (n.fist < 0.6 && n.pats > 3 && this.once('calm', 2) && r === 'good') this.tell(T.calm, 1.8);
    if (this.n.state === 'asleep') { this.ended = 0; this.drawOut = 0; ctx.audio.play('asleep', { volume: 0.7 }); this.tell(T.out, 999); }
  }
  /** The hand comes down: always seen and heard. */
  private land1(): void { const { ctx } = this; ctx.audio.play('pat' + this.who, { volume: 0.95 - 0.5 * this.n.depth }); this.from = this.hand.y; this.since = 0; this.half = 0; const a = ctx.world.spawn({ x: HAND.x - 60, y: HAND.y - 150, image: pic(ctx, 'puff'), layer: 14 }); a.alpha = 0.6; this.puffs.push({ a, t: 0 }); }
  private change(): void {
    const { ctx } = this, list = TURN[this.def.hands ?? 2], next = list[Math.floor((this.n.pats - 1) / SWAP) % list.length]; if (next === this.who) return; const old = ctx.world.spawn({ x: this.hand.x, y: this.hand.y, image: pic(ctx, 'hand.' + this.who), layer: 15.5 }); void old.tween({ x: old.x + 330, y: old.y + 260, alpha: 0 }, 0.7).then(() => { if (old.alive) old.kill(); });
    this.who = next; this.hand.setImage(pic(ctx, 'hand.' + next)); this.hand.x = HAND.x + 90; this.from = HAND.y + 90; if (this.once('swap', 2)) this.tell(T.swap, 1.8);
  }
  halo(on: boolean): void { this.ring1 = on; }
  get last(): number { return this.who; }
  private noise(e: Out): void {
    const { ctx } = this;
    if (e.kind === 'wheel') { ctx.audio.play('wheel', { volume: 0.55 }); this.wheelT = 0; this.wheelSide *= -1; this.wheelH = this.n.wheel; return; } if (e.kind !== 'noise' && e.kind !== 'hic') return; const name = e.kind === 'hic' ? 'hic' : e.name;
    ctx.audio.play(name, { volume: name === 'hic' ? 0.8 : 0.7 }); this.jerk = name === 'hic' ? 0 : 0.12; this.heard = 0; this.pulse = name === 'hic' ? 9 : name === 'boom' ? 0.8 : name === 'phone' ? 0.31 : 0.27; if (name === 'tunnel') this.lost = 5;
    this.sign?.kill(); const [wx, wy, ww] = WINDOW[this.def.place], hic = name === 'hic'; this.sign = ctx.world.spawn({ x: hic ? HEAD.x + 20 : Math.max(-280, Math.min(280, wx + (wx > 0 ? -1 : 1) * (ww / 2 - 40))), y: hic ? HEAD.y + 190 : -wy + 20, image: pic(ctx, 'm.' + HEARD[name]), layer: 24 }); this.tell(hic ? T.hic : T.noise, 2.2);
  }

  update(dt: number, act: boolean): void {
    const { ctx, n, free } = this, { input } = ctx; this.age += dt; this.since += dt; this.jerk += dt; this.heard += dt; this.wheelT += dt; this.hop += dt; this.idle += dt;
    if (act && !this.waiting && this.idle > 0.25) { const key = (['pat', 'left', 'right'] as const).find((q) => input.pressed(q)); if (key) this.hit(Math.min(0.1, input.age(key))); else if (input.pointer.pressed && !(input.pointer.y > 540 && input.pointer.x > 250)) this.hit(Math.min(0.1, input.age())); }
    if (!this.waiting && !this.done) {
      if (free) this.easy(dt); else for (const e of n.step(dt)) this.noise(e);
      if (n.state === 'asleep') this.leaving(dt); else if (n.state === 'awake' || n.state === 'dawn') { this.done = n.state; this.tell(null); this.over(); }
    }
    // Her breath. Late pats find her waiting, breathed out.
    const wait = n.state === 'wait' || this.waiting || n.state === 'asleep' || !!this.done; if (wait) this.half += dt / n.h; const ph = wait ? this.half % 1 : n.phase(), b = ph >= 1 ? 0 : Math.sin(Math.PI * ph ** 0.85) ** 2, calm = n.depth, was = this.breath; this.breath = b;
    if (was < 0.06 && b >= 0.06) ctx.audio.play('in' + (n.h < 0.75 ? 0 : n.h < 0.95 ? 1 : 2), { volume: 0.8 - calm * 0.3 }); if (was > 0.9 && b <= 0.9) ctx.audio.play('out' + (n.h < 0.75 ? 0 : n.h < 0.95 ? 1 : 2), { volume: 0.8 - calm * 0.3 }); this.hum.volume = (0.1 + 0.16 * b) * (this.done ? 0.5 : 1);
    const jump = this.jerk < 0.4 ? Math.sin((this.jerk / 0.4) * Math.PI) : 0, press = this.since < 0.2 ? Math.sin((this.since / 0.2) * Math.PI) * 0.035 : 0, sy = 1 + 0.115 * b - press + jump * 0.05; this.body.scaleY = BODY.k * sy; this.body.scaleX = BODY.k * (1 + 0.025 * b + press * 0.4); this.body.y = BODY.y + (sy - 1) * 200 * BODY.k;
    this.head.y = HEAD.y + b * 5 + jump * 10; this.head.angle = -3 + b * 1.2 - jump * 3; const top = 330 * BODY.k * (sy - 1);
    // The hand rises after each pat and waits a little above her.
    const up = 54, q = this.since, rest = HAND.y - 14; let hy = HAND.y + up; if (n.state === 'wait') hy = HAND.y + up - 10 + Math.sin(this.age * 2) * 6; else if (q < 0.07) hy = this.from + (rest - this.from) * ease(q / 0.07); else if (q < 0.2) hy = rest; else hy = rest + (up + 14) * ease((q - 0.2) / Math.max(0.25, n.h * 0.45)); this.hand.y = Math.max(hy, HAND.y - 14 + top * 0.9) + this.drawOut * 340; this.hand.x += (HAND.x + this.drawOut * 260 - this.hand.x) * Math.min(1, dt * 12); this.hand.angle = (hy - HAND.y) * -0.06; this.hand.alpha = 1 - ease((this.drawOut - 0.6) / 0.4);
    this.fists(jump); this.rings(b, wait); this.window(dt, calm);
    if (!this.done && n.state !== 'asleep') this.face(this.jerk < 1.4 || n.fright > 0.62 ? (n.fright > 0.62 ? 3 : 2) : n.fright > 0.34 ? 2 : calm > 0.72 ? 0 : 1); else if (n.state === 'asleep') this.face(0);
    this.wordFor -= dt; if (this.wordFor <= 0 && this.wordIs) this.tell(null);
    this.puffs = this.puffs.filter((v) => { v.t += dt; v.a.scaleX = 1 + v.t * 9; v.a.scaleY = 0.7 + v.t * 3; v.a.alpha = 0.55 * (1 - v.t / 0.45); if (v.t < 0.45) return true; v.a.kill(); return false; }); this.zs = this.zs.filter((v) => { v.t += dt; v.a.x += dt * (14 + Math.sin(v.t * 3) * 20); v.a.y += dt * 62; v.a.alpha = Math.min(1, v.t * 5) * (1 - ease((v.t - 1.6) / 1)); if (v.t < 2.6) return true; v.a.kill(); return false; });
    if (this.finger) { const f = this.half % 1; this.finger.y = -262 + (f < 0.12 || f > 0.9 ? -16 : 10); this.finger.alpha = 0.95; }
    if (this.sign) { const s = this.heard; if (s > 2.6) { this.sign.kill(); this.sign = null; } else { this.sign.alpha = Math.min(1, s * 6) * (1 - ease((s - 1.9) / 0.7)); const z = 1.25 + (this.pulse < 1 ? 0.14 * Math.max(0, Math.sin((s / this.pulse) * Math.PI * 2)) : 0.3 * Math.max(0, 1 - s * 3)); this.sign.scaleX = this.sign.scaleY = z; } }
    if (this.strap) { const f = Math.min(1, this.wheelT / this.wheelH); this.strap.angle = Math.cos(f * Math.PI) * 15 * this.wheelSide * (n.state === 'wait' && !free ? 0.3 : 1); this.strap.x = 262 + this.strap.angle * 1.4; if (this.hop > 0.45 && this.hop - dt <= 0.45) this.strap.setImage(pic(ctx, 'strap')); }
  }
  private fists(jump: number): void { const f = this.n.fingers; if (f !== this.seen) { const less = f < this.seen; this.seen = f; this.fist.setImage(pic(this.ctx, 'fist.' + f)); this.hop = less ? 9 : this.hop; this.start = this.age; this.fist.scaleX = FIST.k * (less ? 0.86 : 1.1); } const t = Math.min(1, (this.age - this.start) * 5); this.fist.scaleX = this.fist.scaleY = FIST.k + (this.fist.scaleX - FIST.k) * (1 - t); this.fist.y = FIST.y + jump * 16 + this.breath * 4; this.fist.angle = Math.sin(this.age * 0.9) * 1.6 - jump * 6; }
  private rings(b: number, wait: boolean): void { const { n } = this, on = this.ring1 && !this.done; this.ring.visible = on; const s = 0.93 + 0.17 * b; this.ring.scaleX = s; this.ring.scaleY = s; const ph = n.phase(), ok = !wait && this.help > 0 && ph >= 0.97 && ph <= 1 + n.bear; this.ring.alpha = ok ? 1 : wait ? 0.5 : 0.42; this.lit.alpha += ((ok ? 0.42 : 0) - this.lit.alpha) * 0.35; if (wait && this.no === 0 && !this.waiting && n.state === 'wait') this.lit.alpha = Math.max(0, 0.5 - b * 2); }
  private window(dt: number, calm: number): void {
    const { n, def } = this, [wx, wy, , wh] = WINDOW[def.place], p = this.free ? 0 : Math.min(1, n.t / def.dawn), g = this.done === 'dawn' ? 1 : p; this.sky.alpha = ease((g - 0.18) / 0.82) * 0.95; this.moon.y = -wy + 80 - g * (wh * 0.5 + 70); this.moon.x = wx + 70 + g * 40; this.wash.alpha = 0.2 * g * g; this.light.alpha = 0.55 - 0.3 * calm - 0.1 * g; this.lost = Math.max(0, this.lost - dt); const want = this.blind || (this.lost > 0 ? 0.62 : 0); this.black.alpha += (want + (this.free ? 0.95 * ease((n.t - FREE + 40) / 40) + 0.35 * calm : 0) - this.black.alpha) * Math.min(1, dt * 2.5); this.shade.alpha = 0.75 + 0.25 * calm;
    if (this.land.length > 1) { const v = (this.lost > 0 ? 0 : 260) * (n.start / (this.free ? n.h : n.wheel)) ** 2 * (n.state === 'wait' ? 0.8 : 1); for (const a of this.land) { a.x -= v * dt; if (a.x < wx - 655) a.x += 1310; a.visible = this.lost <= 0; } }
  }
  /** The hand must be drawn out slowly: held down, it comes. */
  private leaving(dt: number): void { const { input } = this.ctx; this.ended += dt; const held = this.ended > 0.7 && (input.down('pat') || input.down('left') || input.down('right') || input.pointer.down); if (this.ended > 1.6 && !held && this.drawOut < 0.05) this.tell(T.outT, 999); if (held || this.ended > 9 || this.drawOut > 0.55) this.drawOut = Math.min(1, this.drawOut + dt / 1.5); else this.drawOut = Math.max(0, this.drawOut - dt * 0.4); if (this.drawOut >= 1) { this.done = 'asleep'; this.tell(null); this.ctx.audio.play('door', { volume: 0.7 }); } }
  private over(): void {
    const { ctx } = this; if (this.done === 'awake') { ctx.audio.play('wake', { volume: 0.7 }); for (const a of [this.head, this.body, this.fist, this.ring, this.hand]) a.visible = false; const u = ctx.world.spawn({ x: 20, y: -70, image: pic(ctx, 'up'), layer: 17 }); this.all.push(u); u.scaleX = u.scaleY = 0.9; void u.tween({ scaleX: 1.12, scaleY: 1.12 }, 0.5); } else { this.face(0); ctx.audio.play('door', { volume: 0.7 }); }
  }
  /** Just patting: the breath goes its own way down from the player's beat; every pat is right. */
  private easy(dt: number): void {
    const { n } = this; if (n.state === 'wait') return; n.t += dt; n.h = this.freeFrom * (n.goal / this.freeFrom) ** ease(n.t / 300); while (n.t - n.last >= n.h) n.last += n.h; if (this.strap && this.wheelT >= n.h * 2) { this.wheelT = 0; this.wheelH = n.h * 2; this.wheelSide *= -1; } if (n.t >= FREE) this.done = 'rest';
  }
  dispose(): void { this.hum.stop(); this.word?.kill(); this.plate?.kill(); this.sign?.kill(); for (const v of [...this.puffs, ...this.zs]) v.a.kill(); for (const a of this.all) if (a.alive) a.kill(); }
}
