// Mind the Ladder: one run down the street. Things stand at a distance and grow; the two men stay where they are and only change lanes.
import type { Actor, Ctx } from '../../../engine/api/core';
import { need, sizeOf } from './art';
import { C, LAYER, V, Z0, rowY, store, wide, type Store } from './look';
import { Notes, sk, write } from './sheet';
import { DUO, HELPS, JOBS, LEAD, SPARE, STEP, first, fits, lanes, lenAt, near, pulls, rush, settle, sort, start, type Job, type Run, type Stand, type Thing } from './street';
import { BUMP, CHAT, JOB, NICE, T, langOf, say, type Lang } from './words';

export type Mode = { kind: 'job'; i: number; off: number[] } | { kind: 'rush'; n: number } | { kind: 'drill'; i: number; off: number[] };
export interface End { ok: boolean; hits: number; moved: number; spot: { thing: Thing; at: Stand; to: Stand; need: number } | null; reached: number }
interface Piece { a: Actor; x: number; dz: number; up: number; decal: boolean; s: number; img: string; base: number }
interface Prop { s: number; x: number; img: string; k: number; up: number; a: Actor | null }
/** How far a thumb slides for one lane. */
const GRID = 42, ONE = 0.2, PADX = 132, PADY = -404;
const street = (m: Mode): Job => {
  if (m.kind === 'rush') return rush(m.n); const j = JOBS[m.i]; if (m.kind === 'job') return j;
  // The three hardest things, each with the one before it, twice.
  const p = pulls(j, m.off), top = p.map((v, i) => [v, i]).filter((x) => x[1] > 0).sort((a, b) => b[0] - a[0]).slice(0, 3).map((x) => x[1]).sort((a, b) => a - b), one = top.flatMap((i) => [j.list[i - 1], j.list[i]]);
  return { len: j.len, gap: j.gap, list: [...one, ...one] };
};

export class Play {
  readonly mode: Mode; readonly j: Job; readonly r: Run; over = false; readonly T: number[]; readonly off: number[]; len: number; frozen = false;
  private ctx: Ctx; private s: Store; private l: Lang; private on: { pause: () => void; end: (e: End) => void }; private notes: Notes; private look: number; private one: boolean; private end: number;
  private wish: Stand; private last: 0 | 1 = 0; private idle: [number, number] = [9, 9]; private fingers = new Map<number, { side: 0 | 1; x: number; y: number; a: number; b: number; t: number; far: number }>(); private held: [number, number, number, number] = [0, 0, 0, 0];
  private men: Actor[] = []; private shades: Actor[] = []; private arms: Actor[] = []; private hands: Actor[] = []; private wood: Actor; private things = new Map<number, Piece[]>(); private lit: Actor[][] = []; private seams: Actor[] = []; private props: Prop[] = []; private free = new Map<string, Actor[]>(); private puffs: { a: Actor; vx: number; vy: number; t: number }[] = [];
  private hurt = 0; private wob = 0; private legs = 0; private endT = 0; private lives: Actor[] = []; private dot: Actor; private pads: Actor[] = []; private hand: Actor; private taught = ''; private said = 0; private stepT = 0; private creak = 0; private late = 9; private cheer: Actor[] = [];

  constructor(ctx: Ctx, s: Store, mode: Mode, on: Play['on']) {
    this.ctx = ctx; this.s = s; this.mode = mode; this.on = on; this.l = langOf(ctx); this.j = street(mode); this.r = start(this.j); this.len = this.j.len; this.off = mode.kind === 'job' ? mode.off : []; this.one = s.one; const { l, j } = this, slow = (s.duo ? DUO : 0) + (s.one ? ONE : 0); this.T = j.list.map((_, i) => LEAD + i * (j.gap + slow)); this.end = this.T[this.T.length - 1] + 2; this.wish = [this.r.a, this.r.b]; const n = mode.kind === 'rush' ? mode.n % 4 : mode.i; this.look = mode.kind === 'rush' ? n : n < 5 ? 0 : n < 9 ? 1 : n < 13 ? 2 : 3;
    need(ctx, ['far-' + this.look, 'road-' + this.look, 'seam', 'shade', 'arm', 'glove', 'puff', 'chip', 'film', 'brick', 'post', 'solo', 'pit', 'board', 'cover-board', 'lamp-post', 'stall', 'lit-a0', 'lit-a1', 'lit-b0', 'lit-b1', 'lit-n', 'lit-ab0', 'lit-ab1', 'life', 'life-0', 'dot', 'b-pause', 'finger', 'pad-a', 'pad-b', 'pad-one', 'ladder-' + j.len, ...(j.len2 ? ['ladder-' + j.len2] : []), ...['a', 'b'].flatMap((c) => [0, 1, 2, 3, 'hit', 'face'].map((x) => `${c}-${x}`))]);
    const full = Math.max(760, ctx.screen.full.width + 20) / 760, put = (image: string, x: number, y: number, w: number, h: number, layer: number): Actor => ctx.world.spawn({ x, y, image, size: { width: w, height: h }, layer });
    put('far-' + this.look, 0, 285 + 230 - 26, 760 * full, 460, LAYER.back); put('road-' + this.look, 0, 285 - 450, 760, 900, LAYER.road); const film = put('film', 0, 0, 760 * full, 1240, LAYER.film); film.alpha = 0.8;
    for (let i = 0; i < 16; i++) this.seams.push(put('seam', 0, 0, 730, 20, LAYER.mark - 20)); for (let k = 0; k < 2; k++) this.lit.push(Array.from({ length: 14 }, (_, i) => { const a = put(i < 7 ? 'lit-a0' : 'lit-b0', 0, 0, 100, 100, LAYER.mark - k); a.visible = false; return a; }));
    this.side(); for (const c of ['a', 'b']) { this.shades.push(put('shade', 0, 0, 120, 40, 92)); this.men.push(put(c + '-face', 0, 0, 170, 220, 93)); } this.wood = put('ladder-' + j.len, 0, 0, j.len * 100 + 40, 60, 95); for (let i = 0; i < 4; i++) { this.arms.push(put('arm', 0, 0, 24, 100, 94.6)); this.hands.push(put('glove', 0, 0, 40, 40, 95.4)); }
    // Above: the job, the way as a line, three plasters.
    sk.panel({ x: 34, y: 428, width: 440, height: 76, style: 'bar', layer: LAYER.hud }); const name = mode.kind === 'rush' ? say(T.rushN, l, mode.n + 1) : say(JOB[mode.i].name, l); write(ctx, -172, 446, name, 22, C.ink, LAYER.hud + 1, { align: 'left', room: 300 }); sk.panel({ x: -22, y: 413, width: 300, height: 10, style: 'track', layer: LAYER.hud + 1 }); this.dot = put('dot', -172, 413, 30, 30, LAYER.hud + 2);
    for (let i = 0; i < SPARE; i++) this.lives.push(put('life', 156 + i * 38, 428, 42, 42, LAYER.hud + 1)); const b = put('b-pause', -228, 428, 68, 68, LAYER.hud + 2); b.onTap(() => { if (!this.over) this.on.pause(); });
    if (this.one) this.pads = [put('pad-one', 0, PADY, 380, 116, LAYER.hud)]; else this.pads = [put('pad-a', -PADX, PADY, 250, 116, LAYER.hud), put('pad-b', PADX, PADY, 250, 116, LAYER.hud)]; this.hand = put('finger', 0, PADY - 6, 80, 110, LAYER.note + 4); this.hand.visible = false;
    this.notes = new Notes(ctx); if (mode.kind === 'job') this.notes.say(say(JOB[mode.i].go, l), 3); ctx.audio.play('off', { volume: 0.5 }); this.draw(0);
  }
  /** Houses, trees, neighbours and strings of flags along the way; the same street always looks the same. */
  private side(): void {
    let q = 0; const m = this.mode, seed = m.kind === 'rush' ? 50 + m.n : m.i, r = (): number => { q++; const v = Math.sin(q * 91.7 + seed * 17.3) * 43758.5; return v - Math.floor(v); }, names = new Set<string>(), put = (s: number, x: number, img: string, k: number, up = 0): void => { names.add(img); this.props.push({ s, x, img, k, up, a: null }); };
    const SETS = [[0, 1, 2], [4, 2, 0], [2, 3, 5], [3, 4, 5]][this.look], long = this.end * V; for (let s = 6; s < long + 60; s += 6.6) for (const d of [-1, 1]) { const v = r(); if (v < 0.24) put(s, d * (5.6 + r()), 'tree', 1 / 60); else { const img = 'house-' + SETS[Math.floor(r() * 3)]; put(s, d * (3.95 + sizeOf(img).width / 120), img, 1 / 60); } if (r() < 0.3) put(s - 2.6, d * 4.6, 'hydrant', 1 / 90); }
    for (let s = 22; s < long; s += 26) put(s, (r() < 0.5 ? -1 : 1) * 4.5, 'stand-' + (seed >= 15 || m.kind === 'rush' ? Math.floor(r() * 15) : r() < 0.4 || seed === 0 ? 'qing' : Math.floor(r() * seed)), 1 / 105);
    if (this.look === 3 || seed === 4 || seed === 7) for (let s = 15; s < long + 10; s += 21) put(s, 0, this.look === 3 ? 'lights' : 'flags', 1 / 100, 5.6);
    if (m.kind === 'job') for (const i of m.off) { const t = this.j.list[i], w = this.helper(i), at = this.T[i] * V; put(at, (t.x > 2 ? 1 : -1) * 4.35, 'stand-' + w, 1 / 95); } need(this.ctx, [...names]);
  }
  /** Which neighbour clears thing i. */
  private helper(i: number): number { const m = this.mode as { i: number; off: number[] }, k = sort(this.j.list[i].k), n = m.off.filter((x) => sort(this.j.list[x].k) === k).indexOf(i); return HELPS.map((h, w) => [h, w] as const).filter(([h, w]) => h === k && w < 15 && (w < m.i || this.s.done[w]))[n]?.[1] ?? 0; }

  // ───────── Every frame ─────────
  update(dt: number, active: boolean): void {
    this.notes.update(active ? dt : 0); if (!active) return; const { input } = this.ctx, { r } = this; if (input.pressed('pause') && !this.over) { this.on.pause(); return; }
    if (!r.done && !r.out) this.steer(dt); const speed = (dt / STEP) * (this.hurt > 0 ? 1.6 : 1), was = [Math.round(r.a), Math.round(r.b)]; r.a += Math.max(-speed, Math.min(speed, r.ta - r.a)); r.b += Math.max(-speed, Math.min(speed, r.tb - r.b)); r.moved += Math.abs(Math.round(r.a) - was[0]) + Math.abs(Math.round(r.b) - was[1]); this.hurt -= dt; this.wob = Math.max(0, this.wob - dt); this.late += dt; if (Math.round(r.a) !== was[0] || Math.round(r.b) !== was[1]) this.late = 0;
    const t = this.j.list[r.i], left = this.T[r.i] - r.t; this.frozen = false; if (t && !this.off.includes(r.i) && left < 3.4) this.teach(t, left); if (!this.frozen && !r.done && !r.out) { r.t += dt; if (t && r.t >= this.T[r.i]) this.arrive(t); if (r.t >= this.end) { r.done = true; this.finish(); } }
    if ((r.done || r.out) && !this.over) { this.endT += dt; if (this.endT > (r.done ? 2.2 : 1.7)) { this.over = true; const q = r.spots[r.spots.length - 1]; let spot: End['spot'] = null; if (q) { const th = this.j.list[q.i], to = near(th, lenAt(this.j, q.i), q.at); spot = { thing: th, at: q.at, to, need: Math.abs(q.at[0] - to[0]) + Math.abs(q.at[1] - to[1]) }; } this.on.end({ ok: r.done, hits: r.hits, moved: r.moved, spot, reached: r.i }); } }
    this.draw(dt);
  }
  private steer(dt: number): void {
    const { input } = this.ctx, { r } = this, now: Stand = [r.ta, r.tb];
    for (const f of input.pointers) {
      if (f.pressed && f.y < 385) { const side: 0 | 1 = f.x < 0 ? 0 : 1; this.fingers.set(f.id, { side, x: f.x, y: f.y, a: r.ta, b: r.tb, t: r.t, far: 0 }); }
      const g = this.fingers.get(f.id); if (!g) continue; const dx = f.x - g.x, dy = f.y - g.y; g.far = Math.max(g.far, Math.hypot(dx, dy)); const n = Math.round(dx / GRID);
      if (this.one) { if (g.far > 14) this.whole(g.a, g.b, n, Math.round(-dy / GRID)); } else if (g.far > 14) { this.wish[g.side] = (g.side ? g.b : g.a) + n; if (n) this.last = g.side; this.idle[g.side] = 0; }
      if (!f.down) { this.fingers.delete(f.id); if (g.far <= 14) { if (this.one) { const h = Math.abs(f.x) > 70; this.whole(r.ta, r.tb, h ? Math.sign(f.x) : 0, h ? 0 : f.y > PADY ? -1 : 1); } else { const c = g.side ? PADX : -PADX; this.bump1(g.side, f.x < c ? -1 : 1); } } }
    }
    const L = input.stick('move'), Q = input.stick('right'), axes = [L.x, Q.x, L.y || Q.y, 0]; if (this.one) { axes[0] = L.x || Q.x; axes[1] = 0; } else axes[2] = 0;
    axes.forEach((v, i) => { const s = Math.abs(v) > 0.45 ? Math.sign(v) : 0; if (!s) { this.held[i] = 0; return; } const h = this.held[i]; this.held[i] = s * (Math.abs(h) + dt); if (h * s > 0) { const k = Math.abs(h); if (k < 0.26 || Math.floor((k - 0.26) / STEP) === Math.floor((k + dt - 0.26) / STEP)) return; } if (this.one) this.whole(r.ta, r.tb, i === 0 ? s : 0, i === 2 ? -s : 0); else this.bump1(i as 0 | 1, s); });
    for (const e of [0, 1] as const) { this.idle[e] += dt; if (![...this.fingers.values()].some((g) => g.side === e) && this.idle[e] > 0.5) this.wish[e] = now[e]; }
    if (this.hurt > 0.35) return; const [a, b] = this.one ? this.wish : settle(this.wish[0], this.wish[1], this.last, this.len); if (a !== r.ta || b !== r.tb) { this.ctx.audio.play('slide', { volume: 0.22, rate: 0.9 + (b - a) * 0.05 }); if (Math.abs(b - a - (r.tb - r.ta)) > 1) this.creak = 0.12; r.ta = a; r.tb = b; }
  }
  /** One lane further for one end. */
  private bump1(e: 0 | 1, d: number): void { const { r } = this; const base = this.idle[e] < 0.4 ? this.wish[e] : e ? r.tb : r.ta; this.wish[e] = Math.max(0, Math.min(6, base + d)); this.last = e; this.idle[e] = 0; }
  /** One hand: the whole ladder by `n` lanes, wider by `w`. */
  private whole(a: number, b: number, n: number, w: number): void { const wide2 = Math.max(0, Math.min(this.len, b - a + w)), grow = wide2 - (b - a); let x = a + n - Math.trunc(grow / 2) - (grow % 2 && a > 6 - b ? Math.sign(grow) : 0); x = Math.max(0, Math.min(6 - wide2, x)); this.wish = [x, x + wide2]; this.idle = [0, 0]; }

  /** The first thing of every kind waits until both stand right. */
  private teach(t: Thing, left: number): void {
    const { l, s, r } = this, first0 = this.mode.kind === 'job' && this.mode.i === 0 && r.i < 2 && !s.done[0], id = t.k; if (!first0 && s.seen.includes(id)) return; const ok = fits(t, r.ta, r.tb), to = near(t, this.len, [r.ta, r.tb]), d = this.ctx.input.device;
    if (first0) { const e = to[0] !== r.ta ? 0 : to[1] !== r.tb ? 1 : 2, key = `${r.i}-${e}`; if (key !== this.taught && e < 2 && left < 2.6) { this.taught = key; this.notes.say(say(this.one ? (d === 'touch' ? T.hand : T.handK) : e ? (d === 'touch' ? T.right : d === 'pad' ? T.rightP : T.rightK) : d === 'touch' ? T.left : d === 'pad' ? T.leftP : T.leftK, l), 30); } } else if (this.taught !== id) { this.taught = id; this.notes.say(say({ g: T.gate, s: T.single, p: T.hole, l: T.post, w: T.wall }[t.k], l), 30); }
    if (left < 0.75 && !ok) this.frozen = true; this.hand.visible = !ok && d === 'touch' && left < 1.6; if (this.hand.visible) { const e = to[0] !== r.ta ? 0 : 1, dir = Math.sign(e ? to[1] - r.tb : to[0] - r.ta), k = (this.ctx.time.now * 0.8) % 1; this.hand.x = (this.one ? 0 : e ? PADX : -PADX) + dir * (k * 90 - 40); this.hand.alpha = Math.min(1, (1 - k) * 4); }
    if (ok && left < 0.75) { this.hand.visible = false; if (this.taught && first0 && r.i === 1 && this.said === 0) { this.said = 1; this.notes.say(say(T.good, l), 2.6); } else if (first0) { this.notes.clear(); this.taught = ''; } if (!first0) { this.notes.clear(); s.seen.push(id); store(this.ctx, s); } }
  }
  private arrive(t: Thing): void {
    const { r, ctx, l, j } = this, a = Math.round(r.a), b = Math.round(r.b), i = r.i, gone = this.off.includes(i); r.i++; this.hand.visible = false;
    if (!gone && !fits(t, a, b)) {
      const n = lenAt(j, i), to = near(t, n, [a, b]); r.spots.push({ i, at: [a, b], was: r.was }); r.hits++; ctx.audio.play('bump', { volume: 0.6 }); this.hurt = 0.7; this.wob = 0.7; this.burst(5, a, b); if (this.mode.kind !== 'drill') { this.lives[r.hits - 1]?.setImage('life-0'); if (r.hits > SPARE) { r.out = true; ctx.audio.play('drop', { volume: 0.6 }); this.notes.say(say(T.fail, l), 3); return; } }
      r.ta = to[0]; r.tb = to[1]; this.wish = [...to]; this.fingers.clear(); this.notes.say(say(BUMP[(r.hits - 1) % BUMP.length], l), 1.3); r.was = to;
    } else { r.was = [a, b]; if (!gone) { ctx.audio.play(t.k === 'g' || t.k === 's' ? 'pass' : 'over', { volume: 0.3 }); if (this.late < 0.28 && this.said < 40) { this.said += 10; ctx.audio.play('nice', { volume: 0.4 }); this.shout(say(NICE[(i * 7) % 3], l)); } } }
    const n2 = lenAt(j, r.i); if (n2 !== this.len && r.i < j.list.length) { this.len = n2; this.wood.setImage('ladder-' + n2); ctx.audio.play('swap', { volume: 0.5 }); this.notes.say(say(T.swap, l, n2), 2); const [x, y] = settle(r.ta, r.tb, 1, n2); r.ta = x; r.tb = y; this.wish = [x, y]; }
    const m = this.mode; if (m.kind === 'job' && r.i === Math.floor(j.list.length / 2) && r.hits === 0 && m.i % 3 === 2) this.notes.say('“' + say(CHAT[(m.i / 3) | 0] ?? CHAT[0], l) + '”', 3, true);
  }
  private shout(t: string): void { const d = this.r.a + this.r.b > 6 ? -1 : 1, p = sk.panel({ x: d * 196, y: 96, width: 118, height: 50, style: 'side', layer: LAYER.note }), w = write(this.ctx, d * 196, 96, t, 24, C.ink, LAYER.note + 1, { room: 100 }); this.cheer.forEach((a) => a.kill()); this.cheer = [p, w]; for (const a of this.cheer) { a.alpha = 0; void a.tween({ alpha: 1 }, 0.12).then(() => a.tween({ alpha: 0 }, 0.5)).catch(() => undefined); } }
  private burst(n: number, a: number, b: number): void { for (let i = 0; i < n; i++) for (const img of ['puff', 'chip']) { const x = (i % 2 ? b : a) - 3, z = this.ctx.world.spawn({ x: x * wide(Z0) + (i - 2) * 16, y: rowY(Z0) + 60 + (i * 23) % 60, image: img, size: sizeOf(img), layer: 97 }); this.puffs.push({ a: z, vx: (i - 2) * 60, vy: img === 'chip' ? 240 + i * 30 : 60, t: 0.7 }); } }
  private finish(): void { const { ctx, l, r } = this; ctx.audio.play('up', { volume: 0.6 }); this.notes.say(this.mode.kind === 'drill' ? say(T.drilled, l) : say(T.up, l), 2.4); r.ta = Math.min(2, r.ta); r.tb = Math.min(6, r.ta + this.len); }

  // ───────── The picture ─────────
  private build(i: number): Piece[] {
    const t = this.j.list[i], out: Piece[] = [], put = (img: string, x: number, o: { dz?: number; up?: number; decal?: boolean; s?: number } = {}): void => { const z = sizeOf(img), a = this.free.get(img)?.pop() ?? this.ctx.world.spawn({ x: 0, y: 0, image: img, size: z, layer: 0 }); a.visible = true; a.alpha = 1; out.push({ a, x, dz: o.dz ?? 0, up: o.up ?? 0, decal: o.decal ?? false, s: (o.s ?? 1) / 100, img, base: z.height }); }, gone = this.off.includes(i);
    if (t.k === 'g' || t.k === 's') { const n = t.k === 'g' ? 2 : 1; if (!gone) for (let c = 0; c < 7; c++) if (c < t.x || c >= t.x + n) put('brick', c - 3); put('post', t.x - 3.5, { s: gone ? 0.7 : 1, dz: -0.02 }); put('post', t.x + n - 3.5, { s: gone ? 0.7 : 1, dz: -0.02 }); if (n === 1 && !gone) put('solo', t.x - 3, { up: 1.75, dz: -0.03, s: 0.9 }); }
    else if (t.k === 'p') { put(gone ? 'cover-board' : 'pit', t.x - 2.5, { decal: true }); if (!gone) for (let c = 0; c < 7; c++) if (c !== t.x && c !== t.x + 1) put('board', c - 3, { decal: true }); } else if (t.k === 'l') put('lamp-post', gone ? (t.x > 2 ? 4.2 : -4.2) : t.x - 3); else if (!gone) put('stall', t.x ? 1.5 : -1.5);
    return out;
  }
  private draw(dt: number): void {
    const { r, j } = this, S = r.t * V, u = wide(Z0), run = !this.frozen && !r.done && !r.out;
    // The ground: joints between the stones, then the marks.
    this.seams.forEach((a, i) => { const z = 4.6 + ((((i * 2.4 - S) % 38.4) + 38.4) % 38.4), k = wide(z) / 100; a.y = rowY(z); a.scaleX = k; a.scaleY = Math.max(0.25, k); a.alpha = Math.min(1, (43 - z) / 12); });
    for (let i = Math.max(0, r.i - 2); i < j.list.length; i++) { const z = Z0 + this.T[i] * V - S; let q = this.things.get(i); if (z > 42) break; if (z < 4.7) { if (q) { for (const p of q) { p.a.visible = false; (this.free.get(p.img) ?? this.free.set(p.img, []).get(p.img)!).push(p.a); } this.things.delete(i); } continue; } if (!q) this.things.set(i, (q = this.build(i))); for (const p of q) { const zz = z + p.dz, k = wide(zz), s = k * p.s; p.a.x = p.x * k; p.a.scaleX = s; if (p.decal) { p.a.scaleY = s * (7.65 / zz) * 1.05; p.a.y = rowY(zz); p.a.layer = LAYER.mark - 5; } else { p.a.scaleY = s; p.a.y = rowY(zz) + p.up * k + (p.base * s) / 2 - 6 * s; p.a.layer = 100 - zz; } p.a.alpha = z > 34 ? (42 - z) / 8 : z < 5.6 && !p.decal ? Math.max(0.25, (z - 4.5) / 1.1) : 1; } }
    // Where the ends may stand: for the next two things.
    let n = 0; for (let i = r.i; i < j.list.length && n < 2; i++) { if (this.off.includes(i)) continue; const z = Z0 + this.T[i] * V - S; if (z > 27) break; this.mark(this.lit[n], j.list[i], z - (j.list[i].k === 'p' ? 1.35 : 0.95), lenAt(j, i), n); n++; } for (; n < 2; n++) for (const a of this.lit[n]) a.visible = false;
    for (const p of this.props) { const z = Z0 + p.s - S; if (z < 4.4 || z > 46) { if (p.a) { p.a.visible = false; (this.free.get(p.img) ?? this.free.set(p.img, []).get(p.img)!).push(p.a); p.a = null; } continue; } const q = sizeOf(p.img), k = wide(z), s = k * p.k; if (Math.abs(p.x) * k - (q.width * s) / 2 > 390) { if (p.a) p.a.visible = false; continue; } if (!p.a) p.a = this.free.get(p.img)?.pop() ?? this.ctx.world.spawn({ x: 0, y: 0, image: p.img, size: q, layer: 0 }); p.a.visible = true; const bob = p.up ? 1 : 1 + Math.sin(this.ctx.time.now * 5.2 + p.s) * 0.008; p.a.x = p.x * k; p.a.scaleX = s; p.a.scaleY = s * bob; p.a.y = rowY(z) + p.up * k + (p.up ? 0 : (q.height * s * bob) / 2 - 6 * s); p.a.layer = 100 - z - 0.01; p.a.alpha = z > 38 ? (46 - z) / 8 : z < 5.6 ? Math.max(0, (z - 4.4) / 1.2) : 1; }
    // The pair.
    if (run) this.legs += dt * 9.5; const f = Math.floor(this.legs) % 4, hit = this.hurt > 0.1 || r.out, idle = r.done || (r.t < 0.9 && !this.frozen); if (run) { this.stepT -= dt; if (this.stepT <= 0) { this.stepT = 0.21; this.ctx.audio.play('step', { volume: 0.13, rate: f & 1 ? 1.1 : 0.95 }); } if (this.creak > 0) { this.creak -= dt; if (this.creak <= 0) this.ctx.audio.play('creak', { volume: 0.2 }); } }
    const gap = r.b - r.a, deep = 1.5 * (1 - Math.min(1, gap)), jump = hit && !r.out ? Math.sin(Math.min(1, (0.7 - this.hurt) / 0.6) * Math.PI) * 26 : 0, pos: [number, number][] = [[(r.a - 3) * u, rowY(Z0) + jump], [(r.b - 3) * u, rowY(Z0 + deep) + jump]];
    this.men.forEach((m, e) => { const c = e ? 'b' : 'a', img = hit ? c + '-hit' : idle ? c + '-face' : `${c}-${(f + e * 2) % 4}`, big = hit || idle, s = u / 100; m.setImage(img); const z = sizeOf(img); m.scaleX = (s * z.width) / 170; m.scaleY = (s * z.height) / 220; m.x = pos[e][0]; m.y = pos[e][1] + (big ? 104 : 92) * s; m.layer = 93 - (e ? deep : 0); const q = this.shades[e]; q.x = pos[e][0]; q.y = rowY(Z0 + (e ? deep : 0)); q.scaleX = q.scaleY = s; q.layer = 91.5; });
    const rise = Math.sqrt(Math.max(0, this.len ** 2 - gap ** 2)) * u * 0.5, w = Math.sin(this.wob * 26) * this.wob * 0.16, drop = r.out ? Math.min(1, this.endT * 3) : 0, base = 2.0 * u * (1 - drop * 0.82), P: [number, number] = [pos[0][0], pos[0][1] + base], Q: [number, number] = [pos[1][0], pos[1][1] + base + rise * (1 - drop * 0.9)], dx = Q[0] - P[0], dy = Q[1] - P[1], d = Math.max(20, Math.hypot(dx, dy)), an = Math.atan2(dy, dx) + w, cx = (P[0] + Q[0]) / 2, cy = (P[1] + Q[1]) / 2; this.wood.x = cx; this.wood.y = cy; this.wood.angle = (an * 180) / Math.PI; this.wood.scaleX = (d + u * 0.2) / (this.len * 100 + 10); this.wood.scaleY = u / 100; this.wood.layer = r.out ? 96 : 95;
    const ux = Math.cos(an), uy = Math.sin(an), H = d / 2; for (let i = 0; i < 4; i++) { const e = i >> 1, near1 = i & 1, m = pos[e], sx = m[0] + (near1 ? 0.2 : -0.2) * u, sy = m[1] + 1.05 * u, along = e ? H - (near1 ? 0.02 : 0.42) * u : -H + (near1 ? 0.42 : 0.02) * u, hx = cx + ux * along, hy = cy + uy * along, l = Math.hypot(hx - sx, hy - sy), A = this.arms[i], G = this.hands[i], show = !hit && !idle; A.visible = show; G.visible = show || (idle && !hit); A.x = (sx + hx) / 2; A.y = (sy + hy) / 2; A.scaleY = l / 96; A.scaleX = u / 100; A.angle = (-Math.atan2(hx - sx, hy - sy) * 180) / Math.PI; A.layer = 92.9 - (e ? deep : 0); G.x = hx; G.y = hy; G.scaleX = G.scaleY = u / 100; G.angle = 0; if (idle) G.visible = false; }
    for (const p of this.puffs) { p.t -= dt; p.vy -= dt * 700 * (p.vy > 100 ? 1 : 0.2); p.a.x += p.vx * dt; p.a.y += p.vy * dt; p.a.alpha = Math.max(0, p.t / 0.7); if (p.t <= 0) p.a.kill(); } this.puffs = this.puffs.filter((p) => p.t > 0); this.dot.x = -172 + 300 * Math.min(1, r.t / this.end);
    if (!this.one) this.pads.forEach((p, e) => { const on = [...this.fingers.values()].some((g) => g.side === e); p.scaleX = p.scaleY = on ? 0.95 : 1; p.alpha = on ? 1 : 0.88; });
  }
  private mark(row: Actor[], t: Thing, z: number, len: number, far: number): void {
    const { r } = this, [A, B] = lanes(t, len), k = wide(z), sy = (7.65 / z) * 1.02, plain = t.k === 'l'; row.forEach((a, n) => { const e = n < 7 ? 0 : 1, c = n % 7, ok = (e ? B : A)[c]; a.visible = ok && !(plain && e); if (!a.visible) return; const both = !plain && A[c] && B[c], here = Math.round(e ? r.tb : r.ta) === c || (both && r.ta === c); if (both && e) { a.visible = false; return; } const img = plain ? 'lit-n' : `lit-${both ? 'ab' : e ? 'b' : 'a'}${here || (both && r.tb === c) ? 1 : 0}`; a.setImage(img); a.x = (c - 3) * k; a.y = rowY(z); a.scaleX = (k / 100) * 0.98; a.scaleY = (k / 100) * sy * (plain ? 0.8 : 1.1); a.alpha = far ? 0.6 : 1; });
  }
}
void first;
