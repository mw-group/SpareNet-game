// Ice to Share: one trip. The ice melts, a guest asks, a line is drawn, the ice parts, everybody hops over.
import type { Actor, Ctx } from '../../../engine/api/core';
import { BODY, C, FOLK, Floe, need, sizeOf } from './art';
import { HERO, NAME, T, TALK, langOf, say } from './words';
import { H, LAYER, Notes, W, write, type Store } from './ui';
import { JUST, KINDS, SIZE, TRIPS, along, area, crackOf, cutFor, cutThrough, dayTrip, enough, even, fits, floe, freeze, looks, melt, melting, middle, part, rimOf, rng, tripIce, type Cut, type Guest, type Look, type P, type Poly, type Tool, type Trip } from './ice';

export type Mode = { kind: 'trip'; n: number } | { kind: 'day'; day: string } | { kind: 'far' };
export interface End { won: boolean; served: number; all: number; gives: { poly: Poly; off: number; ok: boolean }[]; left: Poly; fish: number; right: boolean; fresh: Look[] }
const CX = 0, CY = -62, ROOM = 212, RAFT: P = [0, 262], NEXT: P = [204, 292];
/** Picture widths that stand for the body, so that animals take up the room they ask for. */
const BODYW: Record<string, number> = { egg: 34, seal: 132, pup: 96, walrus: 122, bear: 100 };
interface Beast { a: Actor; name: string; units: number; s: number; from: P; to: P; t: number; wait: number; up: number; sound: number }
const lerp = (a: number, b: number, t: number): number => a + (b - a) * t;

export class Play {
  readonly mode: Mode; private ctx: Ctx; private s: Store; private on: { pause: () => void; end: (e: End) => void }; private trip: Trip; private tools: Tool[];
  private ice: Poly; private at: P = [0, 0]; private u = 40; private to: { at: P; u: number } = { at: [0, 0], u: 40 };
  private one: Floe; private two: Floe; private crack: Cut | null = null;
  private i = -1; private phase: 'melt' | 'aim' | 'split' | 'hop' | 'leave' | 'crumble' | 'end' = 'melt'; private t = 0; private was: Poly | null = null; private now: Poly | null = null; private painted = -1;
  private cut: Cut | null = null; private side: 1 | -1 = 1; private from: P | null = null; private finger = -1; private hand = { a: 0.4, d: 0, on: false };
  private give: Poly = []; private keep: Poly = []; private ratio = 0; private good = false; private again = false; private run = 0; private grace = 1; private snapped = false;
  private beasts: Beast[] = []; private hero: Actor; private spot: Actor; private heroAt: P = [0, 0]; private heroTo: P = [0, 0]; private heroT = 1; private raft: Actor; private bubble: Actor; private num: Actor; private name: Actor; private coming: Actor[] = []; private marks: Actor[] = []; private line: Actor; private ghosts: Actor[] = []; private bits: { a: Actor; vx: number; vy: number; t: number }[] = []; private dots: Actor[] = []; private lift: Actor | null = null; private warm: Actor | null = null; private hint: Actor | null = null; private hintT = 0;
  private notes: Notes; private gives: End['gives'] = []; private fish = 0; private fishText: Actor; private right = true; private fresh: Look[] = []; private rnd: () => number; private clock = 0; private said = new Set<string>(); private readonly ok: number;
  served = 0;

  constructor(ctx: Ctx, s: Store, mode: Mode, on: { pause: () => void; end: (e: End) => void }) {
    this.ctx = ctx; this.s = s; this.mode = mode; this.on = on; this.tools = mode.kind === 'day' ? [] : s.own; this.ok = enough(this.tools); this.rnd = rng(Math.floor(Math.random() * 1e9));
    if (mode.kind === 'trip') { this.trip = { ...TRIPS[mode.n], guests: [...TRIPS[mode.n].guests] }; this.ice = tripIce(mode.n); }
    else if (mode.kind === 'day') { const d = dayTrip(mode.day); this.trip = { guests: d.guests, slack: 1.5 }; this.ice = d.ice; }
    else { this.trip = { guests: [], slack: 1 }; this.ice = floe(30, Math.floor(this.rnd() * 1000)); for (let i = 0; i < 3; i++) this.more(); }
    if (this.trip.crack) this.crack = crackOf(this.ice, this.trip.guests.length);
    need(ctx, ['sea', 'hero', 'hero-glad', 'spot', 'raft', 'bubble', 'b-pause', 'fish', 'cut', 'shadow', 'shard', 'print', 'hand', 'bag', 'star', 'ring', 'dot', 'dot-on', 'plate']);
    const put = (image: string, x: number, y: number, w: number, h: number, layer: number): Actor => ctx.world.spawn({ x, y, image, size: { width: w, height: h }, layer });
    put('sea', 0, 0, 600, 1000, LAYER.back); if (this.trip.warm) { need(ctx, ['warm']); this.warm = put('warm', 0, 0, 600, 1000, LAYER.back + 1); this.warm.alpha = 0; } if (this.trip.fog) { need(ctx, ['fog']); put('fog', 272, 296, 440, 290, LAYER.fog); }
    this.one = new Floe(ctx, LAYER.ice); this.two = new Floe(ctx, LAYER.ice + 1); this.two.p.actor.visible = false;
    this.spot = put('spot', 0, 0, 100, 80, LAYER.ice + 3); this.spot.alpha = 0.55; this.hero = put('hero', 0, 0, BODY.width, BODY.height, LAYER.stand);
    this.line = put('cut', 0, 0, 520, 18, LAYER.line); this.line.visible = false;
    for (let k = 0; k < (this.tools.includes('steps') ? 4 : this.tools.includes('step') ? 1 : 0); k++) { const g = put('shadow', 0, 0, 80, 80, LAYER.line); g.visible = false; this.ghosts.push(g); }
    this.raft = put('raft', RAFT[0], RAFT[1], 270, 87, LAYER.raft); this.bubble = put('bubble', 0, 424, 150, 76, LAYER.hud); this.num = write(ctx, 0, 430, '', 46, C.ink, LAYER.hud + 1, { font: 'num' }); this.name = write(ctx, 0, 196, '', 20, C.pale, LAYER.hud + 1);
    const b = put('b-pause', 226, 432, 70, 70, LAYER.hud); b.onTap(() => { if (this.phase !== 'end') on.pause(); });
    put('fish', -222, 434, 66, 38, LAYER.hud); this.fishText = write(ctx, -180, 434, '0', 28, C.pale, LAYER.hud, { align: 'left', font: 'num' });
    put('plate', 0, -436, 520, 50, LAYER.hud); if (mode.kind === 'far') this.name.y = 196; else this.trip.guests.forEach((_, i) => { const n = this.trip.guests.length; this.dots.push(put('dot', -216 + (i * 432) / (n - 1), -436, 30, 24, LAYER.hud + 1)); });
    this.notes = new Notes(ctx); this.aim(); this.at = this.to.at; this.u = this.to.u; this.heroAt = this.heroTo = this.stand(this.ice); this.paint(); ctx.platform.event('start', { kind: mode.kind, trip: mode.kind === 'trip' ? mode.n + 1 : 0 });
    this.next(true); this.place();
  }
  private more(): void { let k = Math.floor(this.rnd() * 7); const l = this.trip.guests; if (l.length && KINDS[k] === l[l.length - 1].kind) k = (k + 3) % 7; l.push({ kind: KINDS[k] }); }
  private get lang(): ReturnType<typeof langOf> { return langOf(this.ctx); }
  private get guest(): Guest { return this.trip.guests[this.i]; }
  /** Where the view wants to be so that the whole ice is seen large. */
  private aim(p = this.ice): void { let a = 1e9, b = -1e9, c = 1e9, d = -1e9; for (const [x, y] of p) { a = Math.min(a, x); b = Math.max(b, x); c = Math.min(c, y); d = Math.max(d, y); } this.to = { at: [(a + b) / 2, (c + d) / 2], u: Math.min(78, (ROOM * 2) / Math.max(b - a, d - c, 1)) }; }
  private x(p: P): number { return CX + (p[0] - this.at[0]) * this.u; }
  private y(p: P): number { return CY + (p[1] - this.at[1]) * this.u; }
  private back(x: number, y: number): P { return [(x - CX) / this.u + this.at[0], (y - CY) / this.u + this.at[1]]; }
  /** Good places to stand on a piece, far from each other and from the rim. */
  private places(p: Poly, n: number): P[] {
    const m = middle(p), step = Math.sqrt(area(p)) / 11, all: { v: P; d: number }[] = []; let a = 1e9, b = -1e9, c = 1e9, d = -1e9; for (const [x, y] of p) { a = Math.min(a, x); b = Math.max(b, x); c = Math.min(c, y); d = Math.max(d, y); }
    for (let y = c + step / 2; y < d; y += step) { const xs: number[] = []; for (let i = 0; i < p.length; i++) { const s = p[i], e = p[(i + 1) % p.length]; if (s[1] > y !== e[1] > y) xs.push(((e[0] - s[0]) * (y - s[1])) / (e[1] - s[1]) + s[0]); } xs.sort((s, e) => s - e); for (let i = 0; i + 1 < xs.length; i += 2) for (let x = xs[i] + step / 2; x < xs[i + 1]; x += step) { let near = 1e9; for (let k = 0; k < p.length; k++) { const s = p[k], e = p[(k + 1) % p.length], ex = e[0] - s[0], ey = e[1] - s[1], t = Math.max(0, Math.min(1, ((x - s[0]) * ex + (y - s[1]) * ey) / (ex * ex + ey * ey || 1))); near = Math.min(near, Math.hypot(x - s[0] - ex * t, y - s[1] - ey * t)); } all.push({ v: [x, y], d: near }); } }
    void a; void b; if (!all.length) return Array.from({ length: n }, () => m); if (n === 1) { let best = all[0]; for (const v of all) if (v.d > best.d) best = v; return [best.v]; }
    const out: P[] = []; let first = all[0]; for (const v of all) if (v.d - Math.hypot(v.v[0] - m[0], v.v[1] - m[1]) * 0.05 > first.d) first = v; out.push(first.v);
    while (out.length < n) { let best = all[0], top = -1; for (const v of all) { const w = Math.min(v.d * 2.1, ...out.map((o) => Math.hypot(o[0] - v.v[0], o[1] - v.v[1]))); if (w > top) { top = w; best = v; } } out.push(best.v); }
    return out.sort((s, e) => e[1] - s[1]);
  }
  private stand(p: Poly): P { const m = this.places(p, 1)[0]; return m; }
  private size(name: string, units: number): number { return (Math.sqrt(units) * this.u * 1.02) / (BODYW[name] ?? 74); }

  // ───────── The next guest ─────────
  private next(first = false): void {
    this.i++; this.again = false; if (this.mode.kind === 'far') while (this.trip.guests.length < this.i + 3) this.more();
    if (this.i >= this.trip.guests.length) { this.finish(true); return; }
    const g = this.guest, l = this.lang, k = this.trip.warm === this.i ? 2 : 1; this.was = even(this.ice, Math.max(0.12, rimOf(this.ice) / 90)); this.now = melt(this.ice, melting(this.tools) * k); if (this.now.length !== this.was.length) this.was = this.now;
    this.phase = 'melt'; this.t = 0; this.painted = -1; this.arrive(g, first); if (!first) this.ctx.audio.play('drip', { volume: 0.35 });
    if (this.warm) { const d = this.trip.warm! - this.i; void this.warm.tween({ alpha: d > 2 || d < 0 ? 0 : 1 - d * 0.3 }, 1); if (d === 2) this.notes.say(say(T.warm, l), 4.4); }
    if (this.mode.kind === 'trip') { const n = this.mode.n; if (!n && !this.i) this.notes.say(say(T.prints, l), 60); else if (!n && this.i === 1) this.notes.say(say(T.me, l), 5); else if (!n && this.i === 2) this.notes.say(say(T.melts, l), 4.4); else if (n === 1 && !this.i) this.notes.say(say(T.bright, l), 5); else if (this.trip.fog && !this.i && n === 4) this.notes.say(say(T.fog, l), 4); else if (this.trip.crack && !this.i) this.notes.say(say(T.crack, l), 5); else if (g.bags && n < 12 && !this.said.has('bags')) { this.said.add('bags'); this.notes.say(say(T.bags, l), 5); } else this.talk(g); }
    else if (this.mode.kind === 'far' && first) this.notes.say(say(T.farHow, l), 4.4); else this.talk(g);
  }
  private talk(g: Guest): void { if (this.said.has(g.kind)) { if (this.rnd() < 0.14) this.notes.say(say(HERO[Math.floor(this.rnd() * 3)], this.lang), 2.6); return; } this.said.add(g.kind); this.notes.say(say(TALK[g.kind][0], this.lang), 3.4); }
  private arrive(g: Guest, first: boolean): void {
    const { ctx } = this; for (const b of this.beasts) b.a.kill(); this.beasts = []; for (const a of this.coming) a.kill(); this.coming = []; const folk = FOLK[g.kind], n = folk.length, big = n < 3 && g.kind !== 'emperor'; need(ctx, folk.flatMap((f) => (f.name === 'egg' ? ['egg'] : [f.name, f.name + '-glad'])));
    folk.forEach((f, k) => { const s = f.name === 'egg' ? 0.7 : big ? 0.92 : n > 5 ? 0.66 : 0.74, row = n > 4 ? k % 2 : 0, x = n === 1 ? 0 : g.kind === 'emperor' ? [-46, 46, 0][k] : g.kind === 'seal' ? [-34, 72][k] : (k - (n - 1) / 2) * (n > 5 ? 38 : n > 4 ? 44 : 56), d = sizeOf(f.name), a = ctx.world.spawn({ x, y: 0, image: f.name, size: d, layer: LAYER.beast + row + (f.name === 'egg' ? 2 : 0) }); a.scaleX = a.scaleY = s; const p: P = [x, RAFT[1] + 8 - row * 16 + (d.height === 66 ? 30 : 56) * s]; this.beasts.push({ a, name: f.name, units: f.units, s, from: p, to: p, t: 1, wait: 0, up: 0, sound: 0 }); });
    if (g.bags) for (const x of [-104, 104]) { const a = ctx.world.spawn({ x, y: RAFT[1] + 16, image: 'bag', size: { width: 46, height: 46 }, layer: LAYER.beast + 3 }); this.coming.push(a); }
    this.num.setText(String(SIZE[g.kind])); this.name.setText(say(NAME[g.kind], this.lang)); const all = [this.raft, this.bubble, this.num, this.name, ...this.coming, ...this.beasts.map((b) => b.a)]; for (const a of all) { a.visible = true; a.alpha = first ? 1 : 0; if (!first) void a.tween({ alpha: 1 }, 0.45); }
    this.num.y = 430; const nx = this.trip.guests[this.i + 1]; if (nx && !this.trip.fog) { const f = FOLK[nx.kind][0]; need(ctx, [f.name]); const a = ctx.world.spawn({ x: NEXT[0], y: NEXT[1], image: f.name, size: sizeOf(f.name), layer: LAYER.raft + 1 }); a.scaleX = a.scaleY = 0.42; const r = ctx.world.spawn({ x: NEXT[0], y: NEXT[1] - 24, image: 'raft', size: { width: 92, height: 32 }, layer: LAYER.raft }); this.coming.push(a, r, write(ctx, NEXT[0], NEXT[1] + 50, String(SIZE[nx.kind]) + (nx.bags ? ' =' : ''), 24, C.pale, LAYER.hud, { font: 'num' })); }
    this.dots.forEach((a, i) => { a.setImage(i <= this.i ? 'dot-on' : 'dot'); a.scaleX = a.scaleY = i === this.i ? 1.3 : 1; });
  }
  private ready(): void {
    this.ice = this.now!; this.phase = 'aim'; this.t = 0; this.aim(); this.at = this.to.at; this.u = this.to.u; this.heroTo = this.stand(this.ice); if (Math.hypot(this.heroTo[0] - this.heroAt[0], this.heroTo[1] - this.heroAt[1]) > 0.8) this.heroT = 0; else this.heroAt = this.heroTo; this.cut = null; this.from = null; this.hand = { a: 0.4, d: 0, on: false }; this.paint();
    if (area(this.ice) < SIZE[this.guest.kind] * this.ok) { this.finish(false); return; }
    if (this.mode.kind === 'trip' && !this.mode.n && !this.i && !this.again) this.prints();
  }
  /** The very first cut: footprints where four can stand, and a hand that shows the way. */
  private prints(): void {
    const { ctx } = this, q = cutFor(this.ice, 0.12, 4.15), p = part(this.ice, q, 1), m = middle(p); for (const v of this.places(p, 4)) { const a = ctx.world.spawn({ x: this.x(v), y: this.y(v), image: 'print', size: { width: this.u * 0.86, height: this.u * 0.86 }, layer: LAYER.ice + 3 }); this.marks.push(a); }
    this.heroTo = [m[0] - 3.4, m[1]]; this.heroAt = this.heroTo; this.hint = ctx.world.spawn({ x: 0, y: 0, image: 'hand', size: { width: 84, height: 96 }, layer: LAYER.fly }); this.guide = q; this.hintT = 0;
  }
  private guide: Cut | null = null;

  // ───────── Drawing the line ─────────
  private see(q: Cut | null): void {
    if (q) { const v = along(q, this.crack, this.ice), a = area(part(this.ice, v, 1)), b = area(part(this.ice, v, -1)); if (Math.min(a, b) < 0.25) q = null; else { const near = (p: Poly): number => Math.abs(fits(p, this.guest) - 1), s = near(part(this.ice, v, 1)) <= near(part(this.ice, v, -1)) ? 1 : -1; if (this.snapped !== (v !== q)) { this.snapped = v !== q; if (this.snapped) this.ctx.audio.play('snap', { volume: 0.4 }); } this.side = s; q = v; } }
    this.cut = q; this.paint(); this.line.visible = !!q; for (const g of this.ghosts) g.visible = !!q; if (!q) return;
    // The line lies over the ice and a little further.
    const t: P = [-q.ny, q.nx], along2 = this.ice.map((p) => ({ v: p[0] * t[0] + p[1] * t[1], d: p[0] * q!.nx + p[1] * q!.ny - q!.c })); let lo = 1e9, hi = -1e9; for (let i = 0; i < along2.length; i++) { const a = along2[i], b = along2[(i + 1) % along2.length]; if (a.d >= 0 !== b.d >= 0) { const v = a.v + ((b.v - a.v) * a.d) / (a.d - b.d); lo = Math.min(lo, v); hi = Math.max(hi, v); } }
    const mid = (lo + hi) / 2, p: P = [q.nx * q.c + t[0] * mid, q.ny * q.c + t[1] * mid]; this.line.x = this.x(p); this.line.y = this.y(p); this.line.angle = (Math.atan2(t[1], t[0]) * 180) / Math.PI; this.line.scaleX = ((hi - lo) * this.u + 60) / 520;
    const n = this.ghosts.length; this.ghosts.forEach((g, k) => { const s = n === 1 ? 0 : (k % 2) - 0.5, o = 0.56 + (k > 1 ? 1 : 0), v: P = [p[0] + q!.nx * this.side * o + t[0] * s, p[1] + q!.ny * this.side * o + t[1] * s]; g.x = this.x(v); g.y = this.y(v); g.angle = this.line.angle; g.scaleX = g.scaleY = this.u / 76; });
  }
  private fingers(): void {
    for (const f of this.ctx.input.pointers) {
      if (this.phase === 'split' && f.pressed) { const v = this.back(f.x, f.y), on = v[0] * this.cut!.nx + v[1] * this.cut!.ny - this.cut!.c > 0 ? 1 : -1; if (f.y < 190 && f.y > -390 && on !== this.side) this.swap(); else if (f.y < 190 && f.y > -390) this.t = 9; continue; }
      if (this.phase !== 'aim') continue;
      if (f.pressed && this.finger < 0 && f.y < 200 && f.y > -330) { this.finger = f.id; this.from = [f.x, f.y]; this.hand.on = false; if (this.hint) this.hint.visible = false; }
      if (f.id !== this.finger || !this.from) continue;
      const far = Math.hypot(f.x - this.from[0], f.y - this.from[1]); if (far > 26) { const q = cutThrough(this.back(...this.from), this.back(f.x, f.y)); if (!this.cut || Math.abs(q.c - this.cut.c) > 1e-4 || Math.abs(q.nx - this.cut.nx) > 1e-4) this.see(q); }
      if (!f.down) { this.finger = -1; this.from = null; if (this.cut && far > 26) this.part(); else { this.see(null); if (this.hint) this.hint.visible = true; } }
    }
  }
  private keys(dt: number): void {
    const { input } = this.ctx; if (input.pressed('pause')) { this.on.pause(); return; }
    if (this.phase === 'split') { if (input.pressed('swap')) this.swap(); else if (input.pressed('ok')) this.t = 9; return; }
    if (this.phase !== 'aim' || this.finger >= 0) return;
    const v = input.stick('move'), h = this.hand, turn = (input.down('left') ? 1 : 0) - (input.down('right') ? 1 : 0), any = Math.hypot(v.x, v.y) > 0.25 || turn;
    if (any) { if (!h.on) { h.on = true; h.d = 0; h.a = this.guide ? 0.12 : h.a; if (this.hint) this.hint.visible = false; } h.a += turn * dt * 0.85; h.d += (v.x * Math.cos(h.a) + v.y * Math.sin(h.a)) * dt * 2.1; const R = Math.sqrt(area(this.ice)); h.d = Math.max(-R, Math.min(R, h.d)); const m = middle(this.ice), nx = Math.cos(h.a), ny = Math.sin(h.a); this.see({ nx, ny, c: m[0] * nx + m[1] * ny + h.d }); }
    if (input.pressed('ok') && h.on && this.cut) this.part();
  }

  // ───────── The cut ─────────
  private part(): void {
    const q = this.cut!; this.phase = 'split'; this.t = 0; for (const a of this.marks) void a.tween({ alpha: 0 }, 0.4); this.hint?.kill(); this.hint = null; this.guide = null; this.line.visible = false; for (const g of this.ghosts) g.visible = false; this.notes.clear(); this.ctx.audio.play('crack', { volume: 0.6 }); this.choose();
    const a = part(this.ice, q, 1), b = part(this.ice, q, -1), want = SIZE[this.guest.kind], x = Math.abs(area(a) / want - 1), y = Math.abs(area(b) / want - 1); this.grace = Math.max(x, y) < 0.3 ? 1.7 : 0.85;
    this.two.shape(a, this.at, this.u); this.one.shape(b, this.at, this.u); this.two.p.actor.visible = true; this.halves();
  }
  private choose(): void { const q = this.cut!; this.give = part(this.ice, q, this.side); this.keep = part(this.ice, q, this.side === 1 ? -1 : 1); this.heroAt = [...this.heroNow()] as P; this.heroTo = this.stand(this.keep); this.heroT = 0; }
  private halves(): void { this.two.paint(null, 1, null, this.side === 1 ? 0.75 : 0); this.one.paint(null, 1, null, this.side === -1 ? 0.75 : 0); }
  private swap(): void { this.side = this.side === 1 ? -1 : 1; this.t = 0.1; this.grace = 1.2; this.choose(); this.halves(); this.ctx.audio.play('tap', { volume: 0.5 }); }
  private get given(): Actor { return (this.side === 1 ? this.two : this.one).p.actor; }
  private get kept(): Actor { return (this.side === 1 ? this.one : this.two).p.actor; }
  private hop(): void {
    this.phase = 'hop'; this.t = 0; const g = this.guest; this.ratio = fits(this.give, g); this.good = this.ratio >= this.ok; const l = this.places(this.give, this.beasts.length), q = this.cut!, k = 26 * this.side;
    this.beasts.forEach((b, i) => { b.from = [b.a.x, b.from[1]]; const s = this.size(b.name, b.units); b.to = [this.x(l[i]) + q.nx * k, this.y(l[i]) + q.ny * k]; b.t = 0; b.wait = i * 0.2; b.up = 60; b.sound = 1; b.a.layer = LAYER.fly + i * 0.1; void b.a.tween({ scaleX: s, scaleY: s }, 0.4 + i * 0.2); });
    for (const a of this.coming.slice(0, g.bags ? 2 : 0)) void a.tween({ x: this.x(l[0]) + q.nx * k, y: this.y(l[0]) + q.ny * k, scaleX: 0.7, scaleY: 0.7 }, 0.5); for (const a of [this.bubble, this.num, this.name]) void a.tween({ alpha: 0 }, 0.3);
  }
  private judged = false;
  private judge(): void {
    this.judged = true; const { ctx } = this, g = this.guest, l = this.lang, off = this.ratio - 1, just = this.good && Math.abs(off) <= JUST, m = middle(this.give), q = this.cut!, x = this.x(m) + q.nx * 26 * this.side, y = this.y(m) + q.ny * 26 * this.side; if (just) this.run++; else { this.run = 0; this.right = false; }
    const found = looks({ give: this.give, keep: this.keep, guest: g, ratio: this.ratio, ok: this.good, bigger: area(this.give) > area(this.keep), crack: this.snapped, warm: this.trip.warm === this.i, run: this.run, again: this.again }); for (const v of found) this.meet(v, this.give);
    this.gives.push({ poly: this.give, off, ok: this.good });
    if (this.good) {
      this.served++; for (const b of this.beasts) if (b.name !== 'egg') { b.a.setImage(b.name + '-glad'); b.up = 16; } const pct = Math.round(off * 100), t = write(ctx, Math.max(-150, Math.min(150, x)), Math.min(170, y + 74), just ? say(T.just, l) : off > 0 ? say(T.more, l, pct) : say(T.less, l, -pct), just ? 46 : 36, just ? C.glow : C.pale, LAYER.note + 4, { font: 'title', outline: { color: C.ink, width: 9 } }); t.scaleX = t.scaleY = 0.6; void t.tween({ scaleX: 1, scaleY: 1 }, 0.25, 'back'); void t.tween({ y: t.y + 40 }, 1.3); ctx.time.after(1.1, () => { void t.tween({ alpha: 0 }, 0.3); }); ctx.time.after(1.5, () => t.kill());
      if (just) { this.fish++; ctx.audio.play('just', { volume: 0.6 }); const f = ctx.world.spawn({ x, y, image: 'fish', size: { width: 86, height: 50 }, layer: LAYER.note + 3 }); ctx.time.after(0.4, () => { void f.tween({ x: -222, y: 434, scaleX: 0.76, scaleY: 0.76 }, 0.7, 'in-out'); }); ctx.time.after(1.1, () => { f.kill(); this.fishText.setText(String(this.fish)); }); for (let k = 0; k < 7; k++) this.bit('star', x, y, k, 26); if (g.kind === 'choir') ctx.audio.play('choir', { volume: 0.5 }); this.notes.say(say(TALK[g.kind][1], l), 2.4); } else ctx.audio.play('land', { volume: 0.5 });
    } else { ctx.audio.play('crumble', { volume: 0.55 }); this.notes.say(say(this.again || this.said.has('small') ? TALK[g.kind][2] : T.small, l), 3.2); this.said.add('small'); }
  }
  private meet(v: Look, p: Poly): void { if (this.s.album[v]) return; const m = middle(p), q = p.length > 40 ? even(p, rimOf(p) / 38) : p; this.s.album[v] = q.map(([x, y]) => [Math.round((x - m[0]) * 50) / 50, Math.round((y - m[1]) * 50) / 50]); this.fresh.push(v); }
  private bit(image: string, x: number, y: number, k: number, w: number): void { const a = this.ctx.world.spawn({ x, y, image, size: { width: w, height: w }, layer: LAYER.fly + 2 }), t = k * 2.4; this.bits.push({ a, vx: Math.cos(t) * (60 + (k % 3) * 34), vy: Math.sin(t) * 80 + 60, t: 0 }); }
  private crumble(): void {
    this.phase = 'crumble'; this.t = 0; this.given.visible = false; const l = this.places(this.give, 9), q = this.cut!; l.forEach((v, k) => this.bit('shard', this.x(v) + q.nx * 26 * this.side, this.y(v) + q.ny * 26 * this.side, k, 34)); this.again = true;
    const g = this.guest; void g; this.beasts.forEach((b, i) => { const home = this.home(i); b.from = [b.a.x, b.to[1]]; b.to = home; b.t = 0; b.wait = i * 0.07; b.up = 70; b.sound = 0; b.a.angle = 0; void b.a.tween({ scaleX: b.s, scaleY: b.s }, 0.5); });
  }
  private home(i: number): P { const g = this.guest, n = this.beasts.length, row = n > 4 ? i % 2 : 0, x = n === 1 ? 0 : g.kind === 'emperor' ? [-46, 46, 0][i] : g.kind === 'seal' ? [-34, 72][i] : (i - (n - 1) / 2) * (n > 5 ? 38 : n > 4 ? 44 : 56); return [x, RAFT[1] + 8 - row * 16 + (this.beasts[i].name === 'egg' ? 30 : 56) * this.beasts[i].s]; }
  private leave(): void { this.phase = 'leave'; this.t = 0; const up = [this.given, ...this.beasts.map((b) => b.a), ...(this.guest.bags ? this.coming.slice(0, 2) : [])]; this.lift = this.given; for (const a of up) void a.tween({ x: a.x + (this.given.x + 60 * Math.sign(this.cut!.nx * this.side || 1)) * 3, y: a.y + 320, alpha: 0 }, 1, 'in'); for (const a of [this.raft, ...this.coming]) void a.tween({ alpha: 0 }, 0.5); this.ctx.audio.play('float', { volume: 0.3 }); }
  /** What is left becomes the whole ice again. */
  private settle(): void {
    const q = this.cut!; if (this.crack && (this.snapped || Math.min(area(part(this.keep, this.crack, 1)), area(part(this.keep, this.crack, -1))) < 0.4)) this.crack = null; this.snapped = false; this.ice = this.keep; void q; if (this.mode.kind === 'far' && this.good && Math.abs(this.ratio - 1) <= JUST) { this.ice = freeze(this.ice, 6); this.ctx.audio.play('freeze', { volume: 0.5 }); }
    this.one.p.actor.visible = true; this.one.p.actor.alpha = 1; this.one.p.actor.x = this.one.p.actor.y = 0; this.two.p.actor.visible = false; this.two.p.actor.alpha = 1; this.two.p.actor.x = this.two.p.actor.y = 0; this.one.p.actor.x = CX; this.one.p.actor.y = CY; this.lift = null; this.cut = null; this.paint(); this.judged = false;
    if (this.good) this.next(); else { this.now = this.ice; this.was = this.ice; this.phase = 'melt'; this.t = 0; this.painted = -1; for (const a of [this.bubble, this.num, this.name, ...this.coming]) void a.tween({ alpha: 1 }, 0.3); this.beasts.forEach((b) => { b.a.layer = LAYER.beast; b.from = b.to; b.t = 1; }); }
  }
  private paint(): void { this.one.shape(this.ice, this.at, this.u); this.one.paint(this.cut, this.side, this.crack); this.one.p.actor.x = CX; this.one.p.actor.y = CY; this.two.p.actor.x = CX; this.two.p.actor.y = CY; }

  // ───────── The end ─────────
  private finish(won: boolean): void {
    this.phase = 'end'; this.t = 0; const { ctx } = this, l = this.lang; this.right = this.right && won; for (const a of [this.bubble, this.num]) a.alpha = 0; this.name.alpha = 0; const left = area(this.ice);
    if (won) { need(ctx, ['shore']); if (this.right) this.meet('all', this.ice); if (left < 1) this.meet('crumb', this.ice); if (this.trip.guests.length && left > SIZE[this.trip.guests[0].kind]) this.meet('home', this.ice); this.raft.visible = false; const a = ctx.world.spawn({ x: 0, y: 640, image: 'shore', size: { width: 600, height: 260 }, layer: LAYER.raft - 2 }); void a.tween({ y: 352 }, 1.7, 'out'); this.hero.setImage('hero-glad'); this.notes.say(say(T.land, l), 3); ctx.audio.play('shore', { volume: 0.6 }); }
    else { need(ctx, ['whale']); const a = ctx.world.spawn({ x: 520, y: 236, image: 'whale', size: { width: 380, height: 226 }, layer: LAYER.raft + 0.5 }); void a.tween({ x: 0 }, 1.3, 'out'); ctx.time.after(1.2, () => { void this.raft.tween({ alpha: 0 }, 0.3); for (const b of this.beasts) if (b.name !== 'egg') b.a.setImage(b.name + '-glad'); }); ctx.time.after(1.9, () => { for (const v of [a, ...this.beasts.map((b) => b.a), ...this.coming.slice(0, this.guest.bags ? 2 : 0)]) void v.tween({ x: v.x - 620 }, 1.5, 'in'); }); this.notes.say(say(T.whale, l), 3); ctx.audio.play('whale', { volume: 0.5 }); }
  }
  private ended = false;

  private heroNow(): P { const t = Math.min(1, this.heroT); return [lerp(this.heroAt[0], this.heroTo[0], t), lerp(this.heroAt[1], this.heroTo[1], t)]; }
  /** Puts everybody where they stand now. */
  private place(): void {
    const v = this.heroNow(), split = this.phase === 'split' || this.phase === 'hop' || this.phase === 'leave' || this.phase === 'crumble', q = this.cut, w = split && q ? -26 * this.side * Math.min(1, this.phase === 'split' ? this.t / 0.4 : 1) : 0, x = this.x(v) + (q ? q.nx * w : 0), y = this.y(v) + (q ? q.ny * w : 0), s = this.size('hero', 1), up = this.heroT < 1 ? Math.sin(Math.PI * this.heroT) * 46 : this.phase === 'end' && this.right !== undefined && this.hero.visible && this.t > 1 ? Math.abs(Math.sin((this.t - 1) * 5)) * Math.min(50, 14 + area(this.ice) * 3) : 0;
    this.hero.x = x; this.hero.y = y + 50 * s + up; this.hero.scaleX = s; this.hero.scaleY = s * (1 + Math.sin(this.clock * 2.6) * 0.012); this.hero.layer = LAYER.stand - y / 2000; this.spot.x = x; this.spot.y = y; this.spot.scaleX = (this.u * 1.27) / 100; this.spot.scaleY = this.u / 80;
    for (const b of this.beasts) if (this.phase !== 'leave' && this.phase !== 'end') { const t = Math.min(1, b.t), foot = b.name === 'egg' ? 26 : 52; b.a.x = lerp(b.from[0], b.to[0], t); const base = lerp(b.from[1], b.to[1], t), on = this.phase === 'hop'; b.a.y = base + (on ? foot * b.a.scaleY * t : 0) + Math.sin(Math.PI * t) * (t < 1 ? b.up : 0) + (t >= 1 && this.judged && this.good ? Math.abs(Math.sin(this.t * 9 + b.wait * 9)) * b.up : 0); if (on && t >= 1) b.a.layer = LAYER.stand - b.to[1] / 2000; }
  }
  update(dt: number, open: boolean): void {
    this.clock += dt; if (!open) return; this.t += dt; this.notes.update(dt); if (this.heroT < 1) this.heroT = Math.min(1, this.heroT + dt / 0.4);
    for (const b of this.beasts) { if (b.wait > 0 && b.t < 1) { b.wait -= dt; continue; } if (b.t < 1) { b.t = Math.min(1, b.t + dt / 0.42); if (b.t >= 1 && b.sound) { const i = this.beasts.indexOf(b); this.ctx.audio.play('hop' + (i % 6), { volume: 0.5 }); this.ring(b.a.x, b.to[1]); } } }
    for (const b of this.bits) { b.t += dt; b.vy -= 150 * dt; b.a.x += b.vx * dt; b.a.y += b.vy * dt; b.a.angle += b.vx * dt; b.a.alpha = Math.max(0, Math.min(1, 1.7 - b.t * 1.8)); } if (this.bits.length && this.bits[0].t > 1) { for (const b of this.bits.filter((v) => v.t > 1)) b.a.kill(); this.bits = this.bits.filter((v) => v.t <= 1); }
    if (this.phase === 'melt') {
      const k = Math.min(10, Math.floor((this.t / 0.6) * 10)), first = this.at, u = this.u; if (k !== this.painted) { this.painted = k; const t = k / 10; this.ice = this.was!.map((p, i) => [lerp(p[0], this.now![i][0], t), lerp(p[1], this.now![i][1], t)]); this.aim(this.now!); const e = Math.min(1, 0.25 + t); this.at = [lerp(first[0], this.to.at[0], e), lerp(first[1], this.to.at[1], e)]; this.u = lerp(u, this.to.u, e); this.paint(); }
      if (k >= 10) this.ready();
    } else if (this.phase === 'aim') { this.fingers(); this.keys(dt); if (this.hint?.visible && this.guide) { this.hintT += dt; const q = this.guide, m = (this.hintT % 2.4) / 1.6, R = Math.sqrt(area(this.ice)) * 0.62, t = Math.min(1, m) * 2 - 1, p: P = [q.nx * q.c - q.ny * R * -t, q.ny * q.c + q.nx * R * -t]; this.hint.x = this.x(p) + 6; this.hint.y = this.y(p) - 42; this.hint.alpha = m > 1 ? Math.max(0, 1 - (m - 1) * 3) : Math.min(1, m * 6); } }
    else if (this.phase === 'split') { const k = 26 * Math.min(1, this.t / 0.4), q = this.cut!; this.two.p.actor.x = CX + q.nx * k; this.two.p.actor.y = CY + q.ny * k; this.one.p.actor.x = CX - q.nx * k; this.one.p.actor.y = CY - q.ny * k; this.fingers(); this.keys(dt); if (this.t > this.grace + 0.4) this.hop(); }
    else if (this.phase === 'hop') { const last = this.beasts[this.beasts.length - 1], over = this.beasts.every((b) => b.t >= 1); if (over && !this.judged && this.t > this.beasts.length * 0.2 + 0.35 + 0.5) { last.a.angle = 0; this.judge(); this.t = 0; } else if (over && !this.judged) last.a.angle = Math.sin((this.t - this.beasts.length * 0.2) * 7) * 9; if (this.judged) { if (this.good && this.t > (Math.abs(this.ratio - 1) <= JUST ? 1.3 : 0.85)) this.leave(); else if (!this.good) this.crumble(); } }
    else if (this.phase === 'leave') { if (this.t > 1) this.settle(); }
    else if (this.phase === 'crumble') { if (this.t > 1.2) this.settle(); }
    else if (this.phase === 'end' && !this.ended && (this.t > 3.1 || (this.t > 0.8 && (this.ctx.input.pressed('ok') || this.ctx.input.pointers.some((f) => f.pressed))))) { this.ended = true; this.on.end({ won: this.mode.kind !== 'far' && this.served >= this.trip.guests.length, served: this.served, all: this.mode.kind === 'far' ? 0 : this.trip.guests.length, gives: this.gives, left: this.ice, fish: this.fish, right: this.right, fresh: this.fresh }); }
    this.place();
  }
  private ring(x: number, y: number): void { const a = this.ctx.world.spawn({ x, y, image: 'ring', size: { width: 90, height: 45 }, layer: LAYER.ice + 4 }); a.scaleX = a.scaleY = 0.4; void a.tween({ scaleX: 1, scaleY: 1, alpha: 0 }, 0.4); this.ctx.time.after(0.45, () => a.kill()); }
}
void W; void H;
