// The little theatre: the boards that roll to the left, the star who runs on the spot, troubles and flats in their layers.
// It only shows what the rules say; it decides nothing.
import type { Actor } from '../../../engine/api/core';
import { inOut, look, out, type Stage } from './kit';
import { flat, type Scenery, type Show, type Trouble } from './rules';

export const LINE = -62, STAR = -330, REACH = 118;
/** Where the middle of a trouble's picture stands over the line. */
const LIFT: Record<Trouble, number> = { pit: -10, wall: 101, rain: 128, chase: 98, dark: 128, blank: 214 };
/** How he passes a flat: how high, and whether behind it. */
const PASS: Record<string, [number, boolean]> = { bridge: [52, false], ladder: [168, false], umbrella: [0, false], bushes: [0, true], moon: [0, false], birds: [0, false], log: [128, false], lotus: [30, false], eaves: [0, false], campfire: [74, false], ferry: [62, false], slope: [150, false], mist: [0, true], alley: [0, true], lamps: [34, false], balloon: [150, false], drums: [0, true], meteor: [0, false], arch: [116, false], cave: [0, true], gate: [0, true], falls: [0, true], tower: [150, false], whale: [118, false] };

interface Spot { i: number; kind: Trouble; x: number; act: Actor; up: Actor[]; ids: string[]; hard: boolean; past: boolean; fade: number }
export class Theatre {
  readonly spots: Spot[] = []; readonly star: Actor; private drop: Actor; private planks: Actor[] = []; private tie: Actor; private pose = ''; private t = 0; private hop = 0; private up = 0; private going: Actor | null = null; private goingId = '';
  speed = 120;
  constructor(readonly s: Stage, first: Scenery) {
    this.drop = s.pic('drop-' + first, 0, 163, -30); s.pic('floor', 0, -92, -10);
    for (let i = 0; i < 24; i++) this.planks.push(s.pic(i % 3 ? 'plank' : 'nail', -900 + i * 76, -50 - (i % 3) * 12, -9));
    s.pic('behind', 0, -231, 20); this.star = s.pic('star-0', STAR, LINE + 91, 6); this.tie = s.pic('tie', STAR, 0, 7, { w: 30 }); this.tie.visible = false;
  }
  scenery(to: Scenery): void { const n = this.s.pic('drop-' + to, 0, 163, -29), o = this.drop; n.alpha = 0; this.drop = n; void this.s.run(1.1, (k) => { n.alpha = k; }, inOut).then(() => { if (o.alive) o.kill(); n.layer = -30; }); }
  /** Places everything for a show at this moment. `frozen` keeps the boards still. */
  place(sh: Show, dt: number, frozen = false): void {
    const { s } = this, V = this.speed; this.t += dt; const move = frozen ? 0 : V * dt;
    for (const p of this.planks) { p.x -= move; if (p.x < -912) p.x += 1824; }
    // Troubles to come stand where he will meet them in time; those behind him simply roll on.
    let far = sh.left; for (let i = sh.i; i < Math.min(sh.troubles.length, sh.i + 3) && !sh.over_; i++) {
      if (i > sh.i) far += sh.secOf(i) + (sh.actOf(i) !== sh.actOf(i - 1) ? 1.2 : 0); const x = STAR + REACH + V * far; if (x > 990) break;
      let p = this.spots.find((q) => q.i === i && !q.past); if (!p) { const kind = sh.troubles[i], a = s.pic('t-' + kind, x, LINE + LIFT[kind], kind === 'pit' ? -8 : kind === 'dark' ? 9 : kind === 'rain' ? 8 : 0); p = { i, kind, x, act: a, up: [], ids: [], hard: false, past: false, fade: 1 }; this.spots.push(p); } p.x = x;
    }
    for (const p of [...this.spots]) { if (p.past) p.x -= move; const bob = p.kind === 'blank' ? Math.sin(this.t * 3) * 5 : p.kind === 'chase' ? Math.abs(Math.sin(this.t * 7)) * 6 : 0; p.act.x = p.x + (p.kind === 'chase' && p.ids.length ? 40 : 0); p.act.y = LINE + LIFT[p.kind] + bob; const want = p.ids.length ? (p.kind === 'wall' && PASS[p.ids[0]][1] ? 0 : p.kind === 'dark' || p.kind === 'blank' ? 0.12 : p.kind === 'rain' ? 0.8 : 1) : 1; p.fade += (want - p.fade) * Math.min(1, dt * 5); p.act.alpha = p.fade; p.up.forEach((a, k) => { a.x = p.x + (k ? 74 : 0); }); if (p.x < -990) { p.act.kill(); p.up.forEach((a) => a.kill()); this.spots.splice(this.spots.indexOf(p), 1); } }
    // The flat on its way up from behind the boards.
    const g = sh.push, now = this.spots.find((q) => q.i === sh.i && !q.past);
    if (g && now) { if (this.goingId !== g.id || !this.going?.alive) { this.going?.kill(); this.going = s.pic('f-' + g.id, now.x, -300, this.layerOf(g.id)); this.goingId = g.id; } const k = out(Math.min(1, g.done / g.need)), a = this.going!; a.x = now.x + (now.up.length ? 74 : 0); a.y = LINE + 100 - 262 * (1 - k); a.angle = Math.sin(this.t * 14) * 1.2 * (sh.pushing ? 1 : 0); } else if (this.going) { this.going.kill(); this.going = null; }
    this.runner(sh, dt, frozen);
  }
  private layerOf(id: string): number { return PASS[id][1] ? 7.5 : 3; }
  /** A flat stands: it stays with its trouble. */
  stands(i: number, id: string): { x: number; y: number } {
    const p = this.spots.find((q) => q.i === i); if (!p) return { x: STAR, y: LINE + 170 }; this.going?.kill(); this.going = null; const a = this.s.pic('f-' + id, p.x + (p.up.length ? 74 : 0), LINE + 100, this.layerOf(id) - (p.up.length ? 0.5 : 0)); p.up.push(a); p.ids.push(id); void this.s.run(0.22, (k) => { if (a.alive) { a.scaleY = 1 + 0.07 * Math.sin(k * Math.PI); a.scaleX = 1 - 0.05 * Math.sin(k * Math.PI); } }); return { x: a.x, y: LINE + 170 };
  }
  arrive(i: number, hard: boolean): void { const p = this.spots.find((q) => q.i === i); if (!p) return; p.past = true; p.hard = hard; if (hard) this.hop = 1.15; }
  private runner(sh: Show, dt: number, frozen: boolean): void {
    let high = 0, pose = '', behind = false; const p = this.spots.filter((q) => q.past && Math.abs(q.x - STAR) < REACH + 10)[0];
    if (p?.ids.length) { const [h, b] = PASS[p.ids[0]], k = Math.max(0, 1 - ((p.x - STAR) / REACH) ** 2); behind = b; high = p.ids[0] === 'ladder' || flat(p.ids[0]).way === 'climb' ? h * Math.min(1, k * 1.5) : h * Math.sqrt(k); if (flat(p.ids[0]).way === 'climb' && p.x > STAR - 20 && h) pose = 'climb'; }
    if (this.hop > 0) { this.hop -= dt; const k = 1 - Math.max(0, this.hop) / 1.15; high = Math.max(high, 4 * 130 * k * (1 - k)); pose = 'oops'; }
    this.up += (high - this.up) * Math.min(1, dt * 14); if (!pose) pose = frozen ? 'stand' : String(Math.floor(this.t * (this.speed / 15)) % 4);
    this.wear(pose); this.star.x = STAR; this.star.y = LINE + 91 + this.up; this.star.layer = behind ? 7 : 6; void sh;
  }
  wear(pose: string): void { if (this.pose !== pose) { this.pose = pose; this.star.setImage(look(this.s.ctx, 'star-' + pose)); } }
  loseTie(): void { const t = this.tie; t.visible = true; const x0 = STAR, y0 = this.star.y + 40; void this.s.run(0.9, (k) => { t.x = x0 - 120 * k; t.y = y0 + 130 * Math.sin(k * 2.2) - 90 * k; t.angle = -220 * k; t.alpha = 1 - k * k; }).then(() => { t.visible = false; }); }
}
/** Two halves of a curtain; 1 is open. */
export class Curtain {
  private a: Actor[]; open = 0;
  constructor(readonly s: Stage, layer = 56, open = 0) {
    // What hangs beside and above the stage on a wider or taller screen
    for (const d of [-1, 1]) s.pic('curtain', d * 765, 115, layer, { w: 250, h: 500 });
    s.keep(s.ctx.world.spawn({ x: 0, y: 425, layer: layer + 0.1, shape: { kind: 'rect', width: 1760, height: 124, color: '#5e211e' } }));
    this.a = [-1, 1].map((d) => s.pic('curtain', d * 330, 115, layer, { w: 670, h: 500 })); this.to(open); }
  to(k: number): void { this.open = k; this.a.forEach((a, i) => { const d = i ? 1 : -1; a.scaleX = this.w0(i) * (1 - 0.9 * k); a.x = d * (330 + 284 * k); }); }
  private s0: number[] = []; private w0(i: number): number { return (this.s0[i] ??= this.a[i].scaleX); }
  move(k: number, sec: number): Promise<void> { const from = this.open; return this.s.run(sec, (q) => this.to(from + (k - from) * q), inOut); }
}
