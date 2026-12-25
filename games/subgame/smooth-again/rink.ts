// One evening on the ice, without any picture: 20 by 12 places, each smooth or rough, people who drift to the smoothest place
// near them, and one machine that makes it smooth again. All lengths are in places, y points to the front board.

export const W = 20, H = 12, F = 2, GW = W * F, GH = H * F;
export type Kind = 'guest' | 'kid' | 'chain' | 'spin' | 'puck' | 'pair';
export interface Zone { call: 'blue' | 'red'; from: number; to: number; box?: [number, number, number, number]; ring?: [number, number, number] }
export interface Evening { time: number; need: number; people: Partial<Record<Kind, number>>; zones: Zone[]; lamps?: boolean; sun?: boolean; cake?: boolean }
/** What the machine is like after what has been bought. */
export interface Gear { motor: number; brush: number; tank: number; bell: number }
export const PLAIN: Gear = { motor: 0, brush: 0, tank: 0, bell: 0 };
export const speedOf = (g: Gear): number => 4 + 0.5 * g.motor, brushOf = (g: Gear): number => 2 + 0.4 * g.brush, tankOf = (g: Gear): number => 34 + 12 * g.tank, grazeOf = (g: Gear): number => 0.75 ** g.bell;
export interface Person { kind: Kind; x: number; y: number; vx: number; vy: number; tx: number; ty: number; keep: number; joy: number; seen: number; down: number; aside: number; shy: number; lead: number; spin: number; mood: number; gone: boolean; inAt: number }
const WEAR: Record<Kind, number> = { guest: 0.32, kid: 0.16, chain: 0.32, spin: 0.32, puck: 0.64, pair: 0.2 };
export const inside = (z: Zone, x: number, y: number): boolean => (z.box ? x >= z.box[0] && x <= z.box[2] && y >= z.box[1] && y <= z.box[3] : Math.hypot(x - z.ring![0], y - z.ring![1]) <= z.ring![2]);
export function dice(seed: number): () => number { let s = seed >>> 0 || 1; return () => { s = (s + 0x6d2b79f5) >>> 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const lim = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v));
export type Note = 'bump' | 'ring' | 'filled' | 'dry' | 'low' | 'pair' | 'zone' | 'lamps' | 'puddle' | 'come';

export class Rink {
  readonly ice = new Float32Array(GW * GH); readonly people: Person[] = []; readonly ev: Evening; readonly gear: Gear; t = 0; x = 2.2; y = 6; angle = 0; speed = 0; water: number; halt = 0; bell = 0; bumps = 0; used = 0; polished = 0;
  /** Sums for the points: how glad everybody is, how well the lines are kept. */
  private joy = 0; private joyT = 0; private line = 0; private lineT = 0; extra = 0; notes: { what: Note; who?: Person }[] = []; dark = -1; pool = -9; free = false; private rnd: () => number; private due: { at: number; kind: Kind; lead: number }[] = []; private zoneNow = -1; private lowTold = false; pairT = 0;
  constructor(ev: Evening, gear: Gear, seed: number, help = false) {
    this.ev = ev; this.gear = gear; this.water = tankOf(gear); const r = (this.rnd = dice(seed)); for (let i = 0; i < this.ice.length; i++) this.ice[i] = r() * 0.35; const list: Kind[] = []; for (const [k, n] of Object.entries(ev.people) as [Kind, number][]) for (let i = 0; i < n; i++) list.push(k);
    if (help) { const z = ev.zones[0], x = z ? (z.call === 'blue' ? (z.box ? (z.box[0] + z.box[2]) / 2 : z.ring![0]) : z.box ? W - (z.box[0] + z.box[2]) / 2 : 4) : 10; for (let gy = 2; gy < GH - 2; gy++) for (let gx = 0; gx < GW; gx++) if (Math.abs((gx + 0.5) / F - x) < 1) this.ice[gy * GW + gx] = 1; }
    // Whoever belongs together comes together; the others one after the other, most of them in the first half.
    let at = 0.2, chain = -1; list.sort((a, b) => 'guest kid chain spin puck pair'.indexOf(a) - 'guest kid chain spin puck pair'.indexOf(b)); const n = list.length, firsts = Math.min(n, 4), free = list.map((k, i) => ({ k, i })); for (const q of free) { const late = q.i < firsts ? 0 : ((q.i - firsts) / Math.max(1, n - firsts)) * ev.time * 0.4; let lead = -1; if (q.k === 'chain') { lead = chain; chain = q.i; } if (q.k === 'pair' && list[q.i - 1] === 'pair' && list.slice(0, q.i).filter((k) => k === 'pair').length % 2 === 1) lead = q.i - 1; if (lead < 0) at = late; this.due.push({ at: lead < 0 ? at : at + 0.01, kind: q.k, lead }); }
  }
  smooth(x: number, y: number): number { const i = lim(Math.floor(x * F), 0, GW - 1), j = lim(Math.floor(y * F), 0, GH - 1); return this.ice[j * GW + i]; }
  /** A little neighbourhood, as somebody on skates sees it. */
  private around(x: number, y: number): number { return (this.smooth(x, y) * 2 + this.smooth(x - 0.9, y) + this.smooth(x + 0.9, y) + this.smooth(x, y - 0.9) + this.smooth(x, y + 0.9)) / 6; }
  isDark(x: number): boolean { return this.dark >= 0 && (this.dark === 0 ? x < W / 2 : x >= W / 2); }
  wet(x: number): boolean { return x >= this.pool && x < this.pool + 2; }
  private cake(x: number, y: number): boolean { return !!this.ev.cake && Math.abs(x - W / 2) < 1.8 && Math.abs(y - H / 2) < 1.8; }
  zone(): Zone | null { return this.ev.zones.find((z) => this.t >= z.from && this.t < z.to) ?? null; }
  get avg(): number { let s = 0; for (const v of this.ice) s += v; return s / this.ice.length; }
  get joyPart(): number { return this.joyT ? this.joy / this.joyT : 0; }
  get linePart(): number { return this.lineT ? this.line / this.lineT : 0; }
  get points(): number { const j = this.joyPart * 100; return Math.max(0, Math.min(100, Math.round((this.ev.zones.length ? (this.lineT > 0 ? j * 0.5 + this.linePart * 50 : j) : j) - this.bumps + this.extra))); }
  /** A new evening guest; the endless night asks for them one by one. */
  come(kind: Kind, lead = -1): Person { const r = this.rnd, p: Person = { kind, x: lead >= 0 ? this.people[lead].x - 0.5 : W - 1.2 - r() * 0.6, y: lead >= 0 ? this.people[lead].y : 1.2 + r() * 1.6, vx: 0, vy: 0, tx: 0, ty: 0, keep: 0, joy: 0, seen: 0, down: 0, aside: 0, shy: 0, lead, spin: 0, mood: 1, gone: false, inAt: this.t }; this.people.push(p); if (kind === 'puck') { p.x = W - 3; p.y = 3 + r() * 6; } this.choose(p); this.notes.push({ what: 'come', who: p }); return p; }
  private open(p: Person, x: number, y: number): boolean { if (this.cake(x, y) || x < 0.5 || y < 0.5 || x > W - 0.5 || y > H - 0.5) return false; if (p.kind === 'puck' && x < W / 2 + 0.5) return false; return !(p.kind === 'kid' && Math.min(x, y, W - x, H - y) > 1.4); }
  private choose(p: Person): void {
    const r = this.rnd; let best = -1e9; for (let i = 0; i < (p.kind === 'pair' ? 22 : 14); i++) {
      let x = 0.6 + r() * (W - 1.2), y = 0.6 + r() * (H - 1.2); if (p.kind === 'puck') x = W / 2 + 0.6 + r() * (W / 2 - 1.2); if (p.kind === 'kid') { const s = Math.floor(r() * 4); if (s === 0) x = 0.8; else if (s === 1) x = W - 0.8; else if (s === 2) y = 0.8; else y = H - 0.8; } if (!this.open(p, x, y)) continue;
      const d = Math.hypot(x - p.x, y - p.y); let v = this.around(x, y) - d * (p.kind === 'kid' ? 0.09 : 0.055) - (d < 1 ? 0.5 : 0); if (this.isDark(x)) v -= 0.6; if (this.wet(x)) v -= 0.8; if (p.kind === 'pair') { let near = 0; for (const q of this.people) if (q.kind !== 'pair' && Math.hypot(q.x - x, q.y - y) < 2.2) near++; v -= near * 0.25; } if (v > best) { best = v; p.tx = x; p.ty = y; }
    } p.keep = 3.4;
  }
  /** Rings the bell: whoever is before the machine goes to the nearer side. */
  ring(): boolean { if (this.bell > 0) return false; this.bell = 5; this.notes.push({ what: 'ring' }); const c = Math.cos(this.angle), s = Math.sin(this.angle); for (const p of this.people) { const dx = p.x - this.x, dy = p.y - this.y, a = dx * c + dy * s, b = -dx * s + dy * c; if (a > -0.5 && a < 4 && Math.abs(b) < 1.8) this.side(p, b >= 0 ? 1 : -1, 0.9); } return true; }
  private side(p: Person, dir: number, sec: number): void { p.aside = sec; const c = Math.cos(this.angle), s = Math.sin(this.angle); p.vx = -s * dir * 3.4; p.vy = c * dir * 3.4; }
  get homeZone(): boolean { return this.x < 1.9 && Math.abs(this.y - H / 2) < 1.7; }
  /** `dir` is where the machine shall go, null to let it roll out. */
  step(dt: number, dir: [number, number] | null): void {
    const { ev, rnd } = this; this.t += dt; this.bell = Math.max(0, this.bell - dt); while (this.due.length && this.due[0].at <= this.t) { const d = this.due.shift()!; this.come(d.kind, d.lead); } if (ev.lamps) { const d = this.t < ev.time * 0.08 ? -1 : this.t < ev.time / 2 ? 1 : 0; if (d !== this.dark) { this.dark = d; if (d >= 0) this.notes.push({ what: 'lamps' }); } } if (ev.sun) { const x = 1 + Math.floor(this.t / 20); if (x !== this.pool) { this.pool = x; this.notes.push({ what: 'puddle' }); } for (let j = 0; j < GH; j++) for (let i = this.pool * F; i < (this.pool + 2) * F; i++) this.ice[j * GW + i] = 0; }
    const z = this.zone(), zi = z ? ev.zones.indexOf(z) : -1; if (zi !== this.zoneNow) { this.zoneNow = zi; if (z) this.notes.push({ what: 'zone' }); } this.drive(dt, dir); this.skate(dt);
    if (this.free) return; let sum = 0, n = 0, inn = 0, all = 0; for (const p of this.people) { const s = p.down > 0 ? 0 : this.isDark(p.x) ? this.smooth(p.x, p.y) * 0.6 : this.smooth(p.x, p.y); sum += s; n++; p.joy += s * dt; p.seen += dt; const m = p.joy / p.seen; p.mood = m > 0.55 ? 2 : m > 0.32 ? 1 : 0; if (z) { if (z.call === 'red' && p.kind === 'pair') continue; all++; if (inside(z, p.x, p.y)) inn++; } }
    if (n) { this.joy += (sum / n) * dt; this.joyT += dt; } if (z && all && this.t > z.from + 5) { const f = inn / all; this.line += (z.call === 'blue' ? Math.min(1, f / 0.6) : 1 - Math.min(1, f / 0.2)) * dt; this.lineT += dt; } this.part = z && all ? inn / all : -1; void rnd;
  }
  /** Which part of the people stands inside the line now, -1 without a line. */
  part = -1;
  private drive(dt: number, dir: [number, number] | null): void {
    const top = speedOf(this.gear) * (this.free ? 1.25 : 1); if (this.halt > 0) { this.halt -= dt; this.speed = 0; return; } const l = dir ? Math.hypot(dir[0], dir[1]) : 0; if (dir && l > 0.05) { const want = Math.atan2(dir[1], dir[0]); let d = want - this.angle; d = Math.atan2(Math.sin(d), Math.cos(d)); const turn = (Math.max(1.6, this.speed) / 0.6) * dt; this.angle += lim(d, -turn, turn); this.speed = Math.min(top * (Math.abs(d) > 1.6 ? 0.55 : 1), this.speed + 11 * dt); } else this.speed = Math.max(0, this.speed - 7 * dt);
    const c = Math.cos(this.angle), s = Math.sin(this.angle); let nx = this.x + c * this.speed * dt, ny = this.y + s * this.speed * dt; nx = lim(nx, 0.9, W - 0.9); ny = lim(ny, 0.9, H - 0.9); if (!(ev(this).cake && Math.abs(nx - W / 2) < 2.4 && Math.abs(ny - H / 2) < 2.4)) { this.x = nx; this.y = ny; } else if (!(Math.abs(this.x - W / 2) < 2.4 && Math.abs(ny - H / 2) < 2.4)) this.y = ny; else if (!(Math.abs(nx - W / 2) < 2.4 && Math.abs(this.y - H / 2) < 2.4)) this.x = nx;
    const cap = tankOf(this.gear); if (this.homeZone && this.water < cap && !this.free) { this.water = Math.min(cap, this.water + (cap / 2.5) * dt); if (this.water === cap) { this.notes.push({ what: 'filled' }); this.lowTold = false; } }
    if (this.speed > 0.5) this.polish(c, s); if (!this.free) { if (this.water < cap * 0.18 && !this.lowTold) { this.lowTold = true; this.notes.push({ what: 'low' }); } }
    if (this.free) return; for (const p of this.people) { if (p.down > 0) continue; const dx = p.x - this.x, dy = p.y - this.y, a = dx * c + dy * s, b = -dx * s + dy * c, d = Math.hypot(dx, dy); if (this.speed > 1 && a > 0 && a < 2.4 && Math.abs(b) < 1.1 && p.shy <= 0) { p.shy = 1.4; if (this.rnd() < 1 - 0.3 * grazeOf(this.gear)) this.side(p, b >= 0 ? 1 : -1, 0.55); } if (d < 0.86 && a > 0.2 && this.speed > 1) { this.bumps++; this.halt = 0.6; p.down = 1.1; p.vx = p.vy = 0; const k = 0.5 / Math.max(0.2, d); p.x = lim(p.x + dx * k, 0.5, W - 0.5); p.y = lim(p.y + dy * k, 0.5, H - 0.5); this.notes.push({ what: 'bump', who: p }); break; } }
  }
  private polish(c: number, s: number): void { const r = brushOf(this.gear) / 2 + (this.free ? 0.6 : 0); if (!this.free && this.water <= 0) return; const bx = this.x - c * 0.55, by = this.y - s * 0.55; for (let j = Math.max(0, Math.floor((by - r) * F)); j <= Math.min(GH - 1, Math.floor((by + r) * F)); j++) for (let i = Math.max(0, Math.floor((bx - r) * F)); i <= Math.min(GW - 1, Math.floor((bx + r) * F)); i++) { const dx = (i + 0.5) / F - bx, dy = (j + 0.5) / F - by, a = dx * c + dy * s, b = -dx * s + dy * c; if (Math.abs(b) > r || Math.abs(a) > 0.55) continue; const k = j * GW + i; if (this.wet((i + 0.5) / F)) continue; const need = 1 - this.ice[k]; if (need < 0.02) continue; this.ice[k] = 1; this.polished += need; if (!this.free) { const u = (need * 0.6) / F / F; this.water = Math.max(0, this.water - u); this.used += u; if (!this.water) { this.notes.push({ what: 'dry' }); return; } } } }
  private skate(dt: number): void {
    for (let i = 0; i < this.people.length; i++) {
      const p = this.people[i]; p.shy -= dt; if (p.gone) continue; if (p.down > 0) { p.down -= dt; continue; } const s = this.smooth(p.x, p.y), top = (p.kind === 'kid' ? 0.6 : 1) * (1.2 + 2.3 * s) * (this.wet(p.x) ? 0.5 : 1); let wx = p.tx - p.x, wy = p.ty - p.y;
      if (p.aside > 0) { p.aside -= dt; } else {
        if (p.lead >= 0) { const q = this.people[p.lead], d = Math.hypot(q.x - p.x, q.y - p.y) || 1, gap = p.kind === 'pair' ? 0.62 : 0.72; wx = (q.x - p.x) * (d > gap ? 1 : 0); wy = (q.y - p.y) * (d > gap ? 1 : 0); const k = d > gap ? Math.min(6, (d - gap) * 7) : 0, l = Math.hypot(wx, wy) || 1; p.vx = (wx / l) * k; p.vy = (wy / l) * k; }
        else {
          if (p.spin > 0) { p.spin -= dt; p.vx *= 1 - 5 * dt; p.vy *= 1 - 5 * dt; if (p.spin <= 0) this.choose(p); } else {
            p.keep -= dt; const d = Math.hypot(wx, wy); if (d < 0.6 || p.keep <= 0) { if (p.kind === 'spin' && d < 0.8) p.spin = 8; this.choose(p); wx = p.tx - p.x; wy = p.ty - p.y; } const l = Math.hypot(wx, wy) || 1, a = Math.min(1, dt * 2.6); p.vx += ((wx / l) * top - p.vx) * a; p.vy += ((wy / l) * top - p.vy) * a;
          }
        }
      }
      if (p.lead < 0) for (let j = 0; j < this.people.length; j++) if (j !== i) { const q = this.people[j], dx = p.x - q.x, dy = p.y - q.y, d = Math.hypot(dx, dy); if (d < 0.6 && d > 0.01 && q.lead !== i) { p.vx += (dx / d) * 5 * dt; p.vy += (dy / d) * 5 * dt; } }
      const nx = p.x + p.vx * dt, ny = p.y + p.vy * dt; if (this.open(p, nx, ny) || p.lead >= 0) { p.x = lim(nx, 0.4, W - 0.4); p.y = lim(ny, 0.4, H - 0.4); } else if (this.open(p, nx, p.y)) p.x = nx; else if (this.open(p, p.x, ny)) p.y = ny; else { p.vx *= 0.4; p.vy *= 0.4; if (p.kind === 'kid' && Math.min(p.x, p.y, W - p.x, H - p.y) > 1.4) { const m = [p.x, W - p.x, p.y, H - p.y], k = m.indexOf(Math.min(...m)); if (k === 0) p.x -= dt; else if (k === 1) p.x += dt; else if (k === 2) p.y -= dt; else p.y += dt; } if (this.cake(p.x, p.y)) p.y += 2 * dt; if (p.keep > 0.3) p.keep = 0.3; }
      const w = (p.spin > 0 ? 0.8 : WEAR[p.kind]) * dt, gx = Math.floor(p.x * F - 0.5), gy = Math.floor(p.y * F - 0.5); for (let a = 0; a < 2; a++) for (let b = 0; b < 2; b++) { const X = gx + a, Y = gy + b; if (X >= 0 && Y >= 0 && X < GW && Y < GH) { const k = Y * GW + X; this.ice[k] = Math.max(0, this.ice[k] - w); } }
      if (p.kind === 'pair' && p.lead >= 0) { let near = 9; for (const q of this.people) if (q.kind !== 'pair') near = Math.min(near, Math.hypot(q.x - p.x, q.y - p.y)); if (near > 1.6 && s > 0.6) { this.pairT += dt; if (this.pairT > 3) { this.pairT = -6; this.extra += 3; this.notes.push({ what: 'pair', who: p }); } } else this.pairT = Math.min(0, this.pairT + dt); }
    }
  }
}
const ev = (r: Rink): Evening => r.ev;
