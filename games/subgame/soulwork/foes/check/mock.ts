// A stand-in for fight/ and the walk on an endless flat floor, only to try the rhythm of the foes while fight/ is being
// written. It is not part of the game. Numbers of the hero: docs/NUMBERS.md, first sword, the "steady" load.
import type { Body, HeroBody, Order } from '../../types';
import type { Move, Sort } from '../types';
import { angle, bearing } from '../pack';

const DEG = 180 / Math.PI;
export const H = { hp: 100, stamina: 100, cut: 18, roll: 22, rollT: 0.62, safe: 0.32, rollM: 3.6, swing: [0.3, 0.42, 0.72], reach: 2.0, arc: 55, damage: 20, push: 12, regen: 42, rest: 0.5, speed: 4.4, drink: 1.1, heal: 45, drinks: 4, parry: [0.05, 0.25, 0.7] };
export interface Want { x: number; z: number; cut?: boolean; roll?: boolean; guard?: boolean; parry?: boolean; drink?: boolean }
interface Part { pace: number; done: boolean; heavy: number }
export interface Event { what: string; foe?: string; move?: string; damage?: number; at: number }

export class Mock {
  now = 0; hero: HeroBody; foes: Body[] = []; news: Event[] = [];
  private part = new Map<number, Part>(); private rest = 9; private act = ''; private at = 0; private dx = 0; private dz = 0; private hit = false; private cuts = 0;
  drinks = H.drinks;
  sorts: Record<string, Sort>;
  constructor(sorts: Record<string, Sort>, place: { sort: string; x: number; z: number }[], power = 1) {
    this.sorts = sorts; this.power = power;
    this.hero = { ...body(0, 'hero', 0, 0, 0, H.hp, 0.35), stamina: H.stamina, staminaMax: H.stamina, drinks: H.drinks, busy: 'free' } as HeroBody;
    place.forEach((p, i) => { this.foes.push(body(i + 1, p.sort, p.x, p.z, 180, sorts[p.sort].hp, sorts[p.sort].radius, sorts[p.sort].poise)); this.part.set(i + 1, { pace: 1, done: false, heavy: 0 }); });
  }
  power: number;
  move(f: Body): Move | null { return f.stance === 'act' ? this.sorts[f.sort].moves[f.move] : null; }
  pace(f: Body): number { return (this.part.get(f.id) as Part).pace; }

  step(dt: number, w: Want, orders: Map<number, Order>, target: Body | null): void {
    this.now += dt; this.heroStep(dt, w, target);
    for (const f of this.foes) this.foeStep(dt, f, orders.get(f.id) as Order);
    const all: Body[] = [this.hero, ...this.foes].filter((b) => b.stance !== 'dead');
    for (let i = 0; i < all.length; i++) for (let j = i + 1; j < all.length; j++) {
      const a = all[i], b = all[j], d = Math.hypot(b.x - a.x, b.z - a.z) || 0.01, o = a.r + b.r - d;
      if (o <= 0 || (a === this.hero && this.act === 'roll')) continue;
      const k = b.r > 1 ? 1 : 0.5, nx = (b.x - a.x) / d, nz = (b.z - a.z) / d;
      a.x -= nx * o * k; a.z -= nz * o * k; b.x += nx * o * (1 - k); b.z += nz * o * (1 - k);
    }
  }

  private heroStep(dt: number, w: Want, target: Body | null): void {
    const h = this.hero; if (h.stance === 'dead') return;
    this.at += dt; this.rest += dt; h.t += dt;
    if (this.rest > H.rest && (this.act === '' || this.act === 'guard' || this.act === 'hurt')) h.stamina = Math.min(H.stamina, h.stamina + H.regen * (this.act === 'guard' ? 0.4 : 1) * dt);
    const go = (v: number, x = w.x, z = w.z): void => { h.x += x * v * dt; h.z += z * v * dt; };
    const start = (a: string, cost = 0): void => { this.act = a; this.at = 0; this.hit = false; if (cost) { h.stamina -= cost; this.rest = 0; } };
    if (this.act === 'guard') this.act = '';
    if (this.act === '') {
      if (target) h.face = bearing(h, target);
      if (w.roll && h.stamina > 0) { const n = Math.hypot(w.x, w.z); this.dx = n ? w.x / n : -Math.sin(h.face / DEG); this.dz = n ? w.z / n : -Math.cos(h.face / DEG); start('roll', H.roll); }
      else if (w.parry && h.stamina > 0) start('parry', 10);
      else if (w.cut && h.stamina > 0) start('swing', H.cut);
      else if (w.drink && this.drinks > 0) { this.drinks--; start('drink'); }
      else if (w.guard) { this.act = 'guard'; go(H.speed * 0.45); } else go(H.speed);
    } else if (this.act === 'roll') { go(H.rollM / H.rollT, this.dx, this.dz); if (this.at >= H.rollT) this.act = ''; }
    else if (this.act === 'swing') {
      if (!this.hit && this.at >= H.swing[0]) { this.hit = true; this.cut(); }
      if (this.at < H.swing[0]) go(1.6, Math.sin(h.face / DEG), Math.cos(h.face / DEG));
      if (this.at >= H.swing[2]) this.act = '';
    } else if (this.act === 'parry') { if (this.at >= H.parry[2]) this.act = ''; }
    else if (this.act === 'drink') { go(1.2); if (!this.hit && this.at > 0.6) { this.hit = true; h.hp = Math.min(H.hp, h.hp + H.heal); } if (this.at >= H.drink) this.act = ''; }
    else if (this.act === 'hurt') { if (this.at >= 0.55) this.act = ''; }
    h.busy = (this.act || 'free') as HeroBody['busy'];
  }

  private cut(): void {
    const h = this.hero;
    for (const f of this.foes) {
      if (f.stance === 'dead') continue;
      const d = Math.hypot(f.x - h.x, f.z - h.z) - f.r; if (d > H.reach || Math.abs(angle(bearing(h, f) - h.face)) > H.arc) continue;
      const s = this.sorts[f.sort], m = this.move(f);
      if (m?.aloft && f.t >= m.aloft[0] && f.t <= m.aloft[1]) continue;
      let k = m && f.t >= (m.soft ?? 0) ? m.taken ?? 1 : s.taken ?? 1;
      const finish = f.stance === 'open' || (m?.open && f.t >= (m.soft ?? 0) && !(this.part.get(f.id) as Part).done);
      if (finish) { k = 3; (this.part.get(f.id) as Part).done = true; }
      const back = s.plate && !finish && Math.abs(angle(bearing(f, h) - f.face)) > 180 - s.plate.back;
      if (back && f.stance !== 'down' && !m?.open) { k *= (s.plate as { taken: number }).taken; this.news.push({ what: 'plate', foe: f.sort, at: this.now }); }
      f.hp -= H.damage * this.power * k; f.poise -= back ? 0 : H.push * Math.min(1, k);
      this.news.push({ what: finish ? 'finish' : 'cut', foe: f.sort, damage: H.damage * k, at: this.now });
      if ((s.mass ?? 1) > 2 && !(m && f.t >= (m.soft ?? 0) && m.taken)) { const a = bearing(h, f) / DEG; f.x += Math.sin(a) * 1.4; f.z += Math.cos(a) * 1.4; }
      if (f.stance === 'open') set(f, 'hurt');
      if (f.hp <= 0) { f.hp = 0; set(f, 'dead'); this.news.push({ what: 'killed', foe: f.sort, at: this.now }); }
      else if (f.poise <= 0) { f.poise = f.poiseMax; f.move = ''; set(f, s.boss ? 'open' : 'hurt'); }
    }
  }

  private foeStep(dt: number, f: Body, o: Order): void {
    const p = this.part.get(f.id) as Part, h = this.hero, s = this.sorts[f.sort];
    if (f.stance === 'dead') return;
    f.t += dt * (f.stance === 'act' ? p.pace : 1); f.poise = Math.min(f.poiseMax, f.poise + 4 * dt);
    const begin = (id: string): void => { f.move = id; f.landed = ''; p.pace = o.pace ?? 1; p.done = false; set(f, 'act'); this.news.push({ what: 'begin', foe: f.sort, move: id, at: this.now }); };
    if (f.stance === 'hurt') { if (f.t > 0.6) set(f, 'idle'); return; }
    if (f.stance === 'open') { if (f.t > 2.2) set(f, 'idle'); return; }
    if (f.stance === 'idle') { f.face = turn(f.face, o.face, o.turn * dt); f.x += o.vx * dt; f.z += o.vz * dt; if (o.begin) begin(o.begin); return; }
    const m = s.moves[f.move];
    if (o.begin && f.t >= m.hit) { begin(o.begin); return; }
    if (f.t < m.lock) f.face = turn(f.face, bearing(f, h), m.turn * dt * p.pace);
    if (m.step && f.t >= (m.from as number) && f.t < (m.to as number)) {
      const d = Math.hypot(h.x - f.x, h.z - f.z) - f.r - h.r;
      if (d > 0.1 || m.step > 5) { const v = m.step / ((m.to as number) - (m.from as number)) * p.pace * dt; f.x += Math.sin(f.face / DEG) * v; f.z += Math.cos(f.face / DEG) * v; }
    }
    if (f.t >= m.hit && f.t < m.miss && f.landed === '' && m.damage) this.meets(f, m);
    if (f.t >= m.free) { f.move = ''; set(f, 'idle'); }
  }

  private meets(f: Body, m: Move): void {
    const h = this.hero, q = f.face / DEG, at = m.at ?? [0, 0], x = f.x + Math.sin(q) * at[1] + Math.cos(q) * at[0], z = f.z + Math.cos(q) * at[1] - Math.sin(q) * at[0];
    const d = Math.hypot(h.x - x, h.z - z), off = angle(bearing({ x, z }, h) - f.face), k = (f.t - m.hit) / (m.miss - m.hit);
    if (h.stance === 'dead' || d - h.r > m.reach || (m.inner && d < m.inner)) return;
    if (m.shape === 'thrust') { if (Math.abs(Math.sin(off / DEG) * d) > (m.wide ?? 0.2) + h.r || Math.abs(off) > 90 || d - h.r > m.reach * Math.max(0.3, k)) return; }
    else if (m.shape === 'sweep') { const e = (m.path as [number, number])[0] + ((m.path as [number, number])[1] - (m.path as [number, number])[0]) * k; if (Math.abs(angle(off - e)) > 22) return; }
    else if (m.shape !== 'burst' && Math.abs(off) > (m.arc as number) && d > f.r + h.r) return;
    if (this.act === 'roll' && this.at < H.safe) { f.landed = 'dodged'; this.news.push({ what: 'dodged', foe: f.sort, move: m.id, at: this.now }); return; }
    const front = Math.abs(angle(bearing(h, f) - h.face)) < 75;
    if (this.act === 'parry' && front && m.parry && this.at >= H.parry[0] && this.at <= H.parry[1]) { f.landed = 'parried'; f.move = ''; this.act = ''; set(f, 'open'); this.news.push({ what: 'parried', foe: f.sort, move: m.id, at: this.now }); return; }
    if (this.act === 'guard' && front && !m.grab) {
      f.landed = 'guarded'; h.stamina -= m.guard; this.rest = 0; this.news.push({ what: 'guarded', foe: f.sort, move: m.id, at: this.now });
      if (h.stamina > 0) return;
    }
    f.landed = 'hit'; h.hp -= m.damage; this.act = 'hurt'; this.at = 0; h.busy = 'hurt';
    this.news.push({ what: 'hurt', foe: f.sort, move: m.id, damage: m.damage, at: this.now });
    if (m.pull) { const a = bearing(f, h) / DEG; h.x = f.x + Math.sin(a) * m.pull; h.z = f.z + Math.cos(a) * m.pull; }
    if (m.carry) h.z -= 5;
    else if (!m.pull) { const a = bearing(f, h) / DEG; h.x += Math.sin(a) * m.shove; h.z += Math.cos(a) * m.shove; }
    if (h.hp <= 0) { h.hp = 0; h.stance = 'dead'; }
  }
}
function set(b: Body, s: Body['stance']): void { b.stance = s; b.t = 0; if (s !== 'act') b.move = ''; }
const turn = (a: number, b: number, k: number): number => { const d = angle(b - a); return Math.abs(d) <= k ? b : a + Math.sign(d) * k; };
function body(id: number, sort: string, x: number, z: number, face: number, hp: number, r: number, poise = 40): Body {
  return { id, sort, key: '', x, y: 0, z, face, r, tall: 1.8, stance: 'idle', t: 0, way: 'ground', wayT: 0, move: '', landed: '', vx: 0, vz: 0, vy: 0, from: 0, hp, hpMax: hp, poise, poiseMax: poise, load: 1, running: false, guard: false, target: null };
}
