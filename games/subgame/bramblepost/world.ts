// Bramblepost, everything that happens: blows and wounds, letters, chests, bells, hearts, stray letters, the story so far.
// No drawing; the check scripts play this file. play.ts asks for the news after every step.

import { Foe, SORTS, type FoeNews } from './foes';
import { apart, BLOWS, Hero, Place, STEP, still, type HeroEvent, type Wish } from './hero';
import { Ground, hash } from './land';
import { built, nature, NESTS, Solids, solidsOf, SPOTS, type Piece, type Spot } from './things';

/** What a player has done; this is what is kept. */
export interface Deeds {
  v: 1; x: number; y: number; z: number; yaw: number; seals: number; horn: boolean; blade: number; stamps: number; ribbons: number; clock: number; time: number;
  /** Everything done once: letters handed over, chests opened, hearts broken, people met. */
  done: string[];
  /** Letters in the bag, by the person they are for. */
  bag: string[];
  /** Places seen from near. */
  seen: string[];
}
export const fresh = (): Deeds => ({ v: 1, x: -129.5, y: 23, z: -128, yaw: 65, seals: 5, horn: false, blade: 0, stamps: 0, ribbons: 0, clock: 0.3, time: 0, done: [], bag: [], seen: ['box-station'] });
export const PRICE = [12, 30, 55];
/** Length of a day in seconds. */
export const DAY = 900;
export const LETTERS = ['tobit', 'runa', 'maren', 'ansgar'];
/** What each of them asks for: a broken heart. */
const FAVOUR: Record<string, string> = { tobit: 'heart-hill', maren: 'heart-shore', runa: 'heart-wood' };

export type News = HeroEvent | FoeNews
  | { t: 'hit'; foe: Foe; heavy: boolean; bark: boolean; x: number; y: number; z: number } | { t: 'straw'; spot: Spot; heavy: boolean } | { t: 'bark'; foe: Foe } | { t: 'killed'; foe: Foe } | { t: 'wound'; hurt: number } | { t: 'fine' } | { t: 'died' }
  | { t: 'near'; spot: Spot | null } | { t: 'talk'; spot: Spot } | { t: 'rested'; spot: Spot } | { t: 'chest'; spot: Spot; what: string; n: number } | { t: 'gothorn' }
  | { t: 'bell'; spot: Spot; n: number } | { t: 'bells-out' } | { t: 'opened'; id: string } | { t: 'heart'; spot: Spot; left: number } | { t: 'healed'; spot: Spot } | { t: 'flit'; id: string } | { t: 'caught'; id: string; n: number } | { t: 'seal' } | { t: 'found'; id: string };

export interface Stray { spot: Spot; x: number; y: number; z: number; fx: number; fy: number; fz: number; tx: number; ty: number; tz: number; t: number; hops: number; gone: boolean }
const DEG = 180 / Math.PI;
export const BELL_TIME = 40;
/** The high brambles of a heart: place, turn and size. */
export const briarOf = (s: Spot, g: Ground): [x: number, y: number, z: number, ry: number, size: number] => { const [x, z, ry] = ({ 'heart-wood': [-118, 132, 30], 'heart-hill': [80, -23, 120], 'heart-shore': [20, -155, 75] } as Record<string, [number, number, number]>)[s.id]; return [x, g.at(x, z) - 0.5, z, ry, 0.95]; };

export class World {
  ground: Ground; place: Place; hero: Hero; trees: Piece[]; houses: Piece[];
  foes: Foe[] = []; strays: Stray[] = []; deeds: Deeds; clock: number;
  bells: Record<string, number> = {}; hearts: Record<string, number> = {}; near: Spot | null = null;
  /** Time stands almost still for a moment after a blow; foes are slow after a dodge in the last moment. */
  stop = 0; slow = 0;
  private news: News[] = []; private blows = 0; private blowT = 0; private strawAt = 0; private seed = 1; private wasNear = ''; private lookT = 0; private spotY: Record<string, number> = {}; private foeSteps = 0;

  constructor(deeds: Deeds, ground = new Ground()) {
    this.ground = ground; this.deeds = deeds; this.clock = deeds.clock;
    const solids = new Solids();
    this.trees = nature(ground); this.houses = built(ground);
    for (const p of [...this.trees, ...this.houses]) solids.add(solidsOf(p.model, p.x, p.y, p.z, p.ry, p.size));
    this.place = new Place(ground, solids);
    for (const s of SPOTS) {
      const y = this.yOf(s);
      if (s.kind === 'letterbox') solids.add(solidsOf('letterbox', s.x, y, s.z, s.ry ?? 0));
      if (s.kind === 'vent') this.place.vents.push({ x: s.x, z: s.z, y });
      if (s.kind === 'chest') solids.add([{ round: false, x: s.x, z: s.z, a: 0.55, b: 0.4, ry: s.ry ?? 0, y0: y - 0.5, y1: y + 0.7 }]);
      if (s.kind === 'person') solids.add([{ round: true, x: s.x, z: s.z, a: 0.4, b: 0.4, ry: 0, y0: y - 0.5, y1: y + 1.7, slick: true }]);
      if (s.kind === 'dummy') solids.add([{ round: true, x: s.x, z: s.z, a: 0.32, b: 0.32, ry: 0, y0: y - 0.5, y1: y + 1.8, slick: true }]);
      // High brambles stand behind every heart, and fall with it.
      if (s.kind === 'heart' && !this.did(s.id)) solids.add(solidsOf('briar', ...briarOf(s, ground), s.id));
      if (s.kind === 'heart' && !this.did(s.id)) { solids.add([{ round: true, x: s.x, z: s.z, a: 0.8, b: 0.8, ry: 0, y0: y - 1, y1: y + 2.2, slick: true, id: s.id }]); this.hearts[s.id] = 5; }
      if (s.kind === 'door' && !this.did(s.id)) solids.add([{ round: false, x: s.x, z: s.z, a: 1.3, b: 0.35, ry: s.ry ?? 0, y0: y - 1, y1: y + 5, slick: true, id: s.id }]);
      if (s.kind === 'gate' && !this.did(s.id)) solids.add([{ round: false, x: s.x, z: s.z, a: 13, b: 2, ry: s.ry ?? 0, y0: y - 6, y1: y + 14, slick: true, id: s.id }]);
      if (s.kind === 'stray' && !this.did(s.id)) this.strays.push({ spot: s, x: s.x, y: y + 0.9, z: s.z, fx: 0, fy: 0, fz: 0, tx: s.x, ty: y + 0.9, tz: s.z, t: 1, hops: 0, gone: false });
    }
    const h = (this.hero = new Hero(this.place));
    this.outfit(); h.put(deeds.x, deeds.z, deeds.y); h.yaw = deeds.yaw; h.seals = Math.min(h.most, Math.max(1, deeds.seals)); h.breath = h.lungs;
    this.wake();
  }
  did(id: string): boolean { return this.deeds.done.includes(id); }
  mark(id: string): void { if (!this.did(id)) this.deeds.done.push(id); }
  get caught(): number { return this.deeds.done.filter((d) => /^stray/.test(d)).length; }
  /** What the hero owes to finds and presents. */
  private outfit(): void { const h = this.hero, d = this.deeds; h.most = 5 + Math.floor(this.caught / 4); h.lungs = 100 + 20 * d.ribbons; h.blade = d.blade; h.horn = d.horn; }
  yOf(s: Spot): number { return (this.spotY[s.id] ??= s.y ?? this.ground.at(s.x, s.z)); }
  private rnd = (): number => hash(this.seed++, 7, 3);
  private wake(): void {
    this.foes = []; let id = 1;
    for (const n of NESTS) { if (this.did(n.id)) continue; for (const [kind, dx, dz] of n.foes) { const f = new Foe(id++, kind, n.id, n.x + dx, n.z + dz); f.y = this.place.floor(f.x, f.z, 999).y; this.foes.push(f); } }
  }
  keep(): Deeds { const h = this.hero, d = this.deeds; return { ...d, x: h.dry.x, y: h.dry.y, z: h.dry.z, yaw: h.yaw, seals: Math.max(1, h.seals), clock: this.clock }; }
  take(): News[] { const n = this.news; this.news = []; return n; }

  /** The line that leads on: a key of words.ts. */
  get goal(): { key: string; spot: string | null } {
    if (!this.did('odila')) return { key: 'goal-odila', spot: 'odila' };
    if (!this.deeds.horn) return { key: 'goal-horn', spot: 'horn' };
    if (!this.did('door-hall')) return { key: 'goal-bells', spot: 'door-hall' };
    if (!this.did('chest-hall')) return { key: 'goal-hall', spot: 'chest-hall' };
    if (!this.did('gate-north')) return { key: 'goal-gate', spot: 'gate-north' };
    return { key: this.deeds.bag.length ? 'goal-letters' : 'goal-free', spot: null };
  }

  step(wish: Wish): void {
    const h = this.hero; let dt = STEP;
    this.deeds.time += STEP; this.clock = (this.clock + STEP / DAY) % 1;
    if (this.stop > 0) { this.stop -= STEP; dt = STEP * 0.06; }
    this.slow = Math.max(0, this.slow - STEP);
    this.aim(wish);
    h.step(dt, wish);
    for (const e of h.news) this.heard(e);
    h.news = [];
    // Foes go in whole steps; while time is slow or stopped they leave some out.
    this.foeSteps += (dt / STEP) * (this.slow > 0 ? 0.3 : 1);
    if (this.foeSteps >= 1) { this.foeSteps -= 1; this.brambles(); }
    if (h.state === 'swing') this.cut();
    this.flutter(dt);
    for (const id of Object.keys(this.bells)) if (this.bells[id] > 0) { this.bells[id] -= dt; if (this.bells[id] <= 0 && !this.did('door-hall')) this.news.push({ t: 'bells-out' }); }
    if ((this.lookT -= STEP) <= 0) { this.lookT = 0.12; this.around(); }
  }

  /** Somebody to aim at: near, and rather where the stick points. */
  private aim(w: Wish): void {
    const h = this.hero; if (h.state === 'swing' && h.t > 0.05 && h.aim) return;
    const pushes = Math.hypot(w.x, w.z) > 0.3, way = pushes ? Math.atan2(w.x, w.z) * DEG : h.yaw, far = h.state === 'horn' ? 9 : 5; let best = 7.5; h.aim = null;
    for (const f of this.foes) { if (!f.alive || Math.abs(f.y - h.y) > 2.2) continue; const d = Math.hypot(f.x - h.x, f.z - h.z); if (d > far) continue; const a = apart(Math.atan2(f.x - h.x, f.z - h.z) * DEG, way); if (a > (pushes ? 80 : 150)) continue; const s = d + a / 40; if (s < best) { best = s; h.aim = f; } }
    if (!h.aim) for (const s of SPOTS) if ((s.kind === 'dummy' || (s.kind === 'heart' && this.hearts[s.id])) && Math.hypot(s.x - h.x, s.z - h.z) < 3) h.aim = s;
  }

  private heard(e: HeroEvent): void {
    this.news.push(e); const h = this.hero;
    if (e.t === 'blow') this.blows++;
    if (e.t === 'fell') this.wound(e.hurt, h.x, h.z + 0.1, 0, true);
    if (e.t === 'sank') this.wound(1, h.x, h.z + 0.1, 0, true);
    if (e.t === 'horn') this.blowHorn();
  }
  private wound(n: number, x: number, z: number, push = 7, always = false): void {
    const h = this.hero; if (always) h.safe = 0;
    if (!h.hurt(n, x, z, push)) return;
    this.stop = 0.07; this.news.push({ t: 'wound', hurt: n }); if (h.state === 'down') this.news.push({ t: 'died' });
  }

  /** What the running blow meets; each thing once. */
  private cut(): void {
    const h = this.hero, b = BLOWS[h.blow]; if (!b || h.t < b.from || h.t > b.to) return;
    const power = b.hurt * (1 + 0.5 * h.blade);
    for (const f of this.foes) {
      if (!f.alive || f.blowId === this.blows) continue;
      const dx = f.x - h.x, dz = f.z - h.z, d = Math.hypot(dx, dz);
      if (d > b.reach + SORTS[f.kind].wide || Math.abs(f.y - h.y) > 1.9 || (d > 0.9 && apart(Math.atan2(dx, dz) * DEG, h.yaw) > b.arc)) continue;
      f.blowId = this.blows; this.hit(f, power, !!b.heavy, b.push);
    }
    for (const s of SPOTS) {
      if (s.kind === 'heart' && this.hearts[s.id] && this.blowT !== this.blows && Math.hypot(s.x - h.x, s.z - h.z) < b.reach + 0.8 && Math.abs(this.yOf(s) - h.y) < 2 && apart(Math.atan2(s.x - h.x, s.z - h.z) * DEG, h.yaw) < b.arc) {
        // The heart is safe as long as somebody guards it.
        this.blowT = this.blows;
        const left = this.foes.filter((f) => f.alive && f.nest === s.id).length;
        if (!left) this.hearts[s.id] = Math.max(0, this.hearts[s.id] - b.hurt);
        this.stop = 0.05; this.news.push({ t: 'heart', spot: s, left: left ? -left : this.hearts[s.id] });
        if (!this.hearts[s.id]) { this.mark(s.id); this.place.solids.open(s.id); this.news.push({ t: 'healed', spot: s }); }
      }
      if (s.kind === 'dummy' && this.strawAt !== this.blows * 9 + +s.id.slice(-1) && Math.hypot(s.x - h.x, s.z - h.z) < b.reach + 0.3 && Math.abs(this.yOf(s) - h.y) < 2 && apart(Math.atan2(s.x - h.x, s.z - h.z) * DEG, h.yaw) < b.arc) { this.strawAt = this.blows * 9 + +s.id.slice(-1); this.stop = b.heavy ? 0.085 : 0.05; this.news.push({ t: 'straw', spot: s, heavy: !!b.heavy }); }
      if (s.kind === 'bell' && Math.hypot(s.x - h.x, s.z - h.z) < b.reach && Math.abs(this.yOf(s) - h.y) < 2) this.ring(s);
    }
    for (const s of this.strays) if (!s.gone && Math.hypot(s.x - h.x, s.z - h.z) < b.reach && Math.abs(s.y - h.y - 0.9) < 1.8) this.catch(s);
  }
  private hit(f: Foe, power: number, heavy: boolean, push: number): void {
    const h = this.hero, wide = SORTS[f.kind].wide, dx = f.x - h.x, dz = f.z - h.z, d = Math.hypot(dx, dz) || 1, front = f.kind === 'stump' && f.bark > 0 && f.state !== 'dazed' && apart(Math.atan2(-dx, -dz) * DEG, f.yaw) < 75;
    this.stop = heavy ? 0.085 : 0.05;
    const at = { x: f.x - (dx / d) * wide * 0.7, y: f.y + SORTS[f.kind].tall * 0.55, z: f.z - (dz / d) * wide * 0.7 };
    if (f.state === 'idle' || f.state === 'stroll') { f.to('seek'); f.wait = 0.4; }
    if (front) {
      f.bark -= heavy ? (2 * power) / 3 : power * 0.5; this.news.push({ t: 'hit', foe: f, heavy, bark: true, ...at });
      if (f.bark <= 0) { f.bark = 0; f.to('dazed'); f.wait = 2.6; this.news.push({ t: 'bark', foe: f }); }
      return;
    }
    f.hp -= power; this.news.push({ t: 'hit', foe: f, heavy, bark: false, ...at });
    const k = f.kind === 'stump' ? 0.2 : 1; f.vx = (dx / d) * push * k; f.vz = (dz / d) * push * k;
    if (f.hp <= 0) { f.to('dead'); this.deeds.stamps += SORTS[f.kind].stamps; this.news.push({ t: 'killed', foe: f }); return; }
    // A stump goes on with its blow unless it is hit hard.
    if (f.kind === 'thornling' || (heavy && f.state !== 'dazed')) { f.to('hit'); if (heavy && !f.air) { f.vy = 3.6; f.air = true; } }
  }
  private blowHorn(): void {
    const h = this.hero, before = (x: number, z: number, far: number, wide: number): boolean => { const d = Math.hypot(x - h.x, z - h.z); return d < far && (d < 1.2 || apart(Math.atan2(x - h.x, z - h.z) * DEG, h.yaw) < wide); };
    for (const f of this.foes) {
      if (!f.alive || !before(f.x, f.z, 9.5, 48) || Math.abs(f.y - h.y) > 4) continue;
      const dx = f.x - h.x, dz = f.z - h.z, d = Math.hypot(dx, dz) || 1, k = f.kind === 'stump' ? 2 : 13;
      f.vx = (dx / d) * k; f.vz = (dz / d) * k; if (f.kind === 'thornling') { f.vy = 4.5; f.air = true; } else { if (f.bark > 0) this.news.push({ t: 'bark', foe: f }); f.bark = 0; }
      f.to('dazed'); f.wait = f.kind === 'stump' ? 3.6 : 1.5;
    }
    for (const s of SPOTS) {
      if (s.kind === 'bell' && before(s.x, s.z, 13, 40)) this.ring(s);
      if (s.kind === 'gate' && !this.did(s.id) && before(s.x, s.z, 18, 70) && this.did('chest-hall')) { this.mark(s.id); this.place.solids.open(s.id); this.news.push({ t: 'opened', id: s.id }); }
    }
    for (const s of this.strays) if (!s.gone && before(s.x, s.z, 11, 45)) this.catch(s);
  }
  private ring(s: Spot): void {
    if (this.did('door-hall') || this.bells[s.id] > BELL_TIME - 0.5) return;
    this.bells[s.id] = BELL_TIME; const n = Object.values(this.bells).filter((v) => v > 0).length;
    this.news.push({ t: 'bell', spot: s, n });
    if (n === 3) { this.mark('door-hall'); this.place.solids.open('door-hall'); this.news.push({ t: 'opened', id: 'door-hall' }); }
  }

  private brambles(): void {
    const h = this.hero, news: FoeNews[] = [], tokens = { n: 2 }, close: Foe[] = [], first = (f: Foe): number => (f.state === 'wind' || f.state === f.act ? 0 : 1);
    for (const f of this.foes) if (f.alive ? Math.hypot(f.x - h.x, f.z - h.z) < 60 : f.goneFor < 3) close.push(f);
    // Those who are already striking take their turns first.
    close.sort((a, b) => first(a) - first(b));
    const quiet = !this.did('looked') && this.deeds.time < 60;
    for (const f of close) { f.asleep = quiet; f.step(this.place, h, close, tokens, news, this.rnd); }
    for (const n of news) {
      this.news.push(n);
      if (n.t !== 'strike') continue;
      if (h.state === 'dodge' && h.safe > 0) { if (this.slow <= 0) { this.slow = 1.1; h.safe = Math.max(h.safe, 0.5); this.news.push({ t: 'fine' }); } } else this.wound(n.hurt, n.foe.x, n.foe.z);
    }
    for (const f of close) if (f.alive && f.state !== 'leap') { const dx = h.x - f.x, dz = h.z - f.z, d = Math.hypot(dx, dz), min = SORTS[f.kind].wide + 0.4; if (d < min && d > 0.01 && Math.abs(h.y - f.y) < 1.5 && h.state !== 'vault' && h.state !== 'climb') { h.x += (dx / d) * (min - d) * 0.5; h.z += (dz / d) * (min - d) * 0.5; } }
  }

  private flutter(dt: number): void {
    const h = this.hero;
    for (const s of this.strays) {
      if (s.gone) continue;
      const d = Math.hypot(s.x - h.x, s.z - h.z), up = Math.abs(s.y - 0.9 - h.y);
      if (s.t < 1) { s.t = Math.min(1, s.t + dt / 1.25); const k = s.t * s.t * (3 - 2 * s.t); s.x = s.fx + (s.tx - s.fx) * k; s.z = s.fz + (s.tz - s.fz) * k; s.y = s.fy + (s.ty - s.fy) * k + Math.sin(k * Math.PI) * 2.2; }
      if (d < 1.35 && up < 1.7) { this.catch(s); continue; }
      if (s.t >= 1 && s.hops < 2 && d < 4.6 && up < 3) {
        // Away from the visitor, to some place that is neither water nor wall.
        const a = Math.atan2(s.x - h.x, s.z - h.z);
        for (const turn of [0, 0.6, -0.6, 1.2, -1.2, 1.9, -1.9, 3.1]) {
          const x = s.x + Math.sin(a + turn) * 7.5, z = s.z + Math.cos(a + turn) * 7.5, y = this.place.floor(x, z, s.y + 1).y, g = this.ground.slope(x, z);
          if (y < 0.3 || Math.hypot(g.x, g.z) > 0.9 || Math.abs(y + 0.9 - s.y) > 3 || Math.max(Math.abs(x), Math.abs(z)) > 190) continue;
          Object.assign(s, { fx: s.x, fy: s.y, fz: s.z, tx: x, ty: y + 0.9, tz: z, t: 0, hops: s.hops + 1 }); this.news.push({ t: 'flit', id: s.spot.id }); break;
        }
        if (s.t >= 1) s.hops = 2;
      }
    }
  }
  private catch(s: Stray): void {
    s.gone = true; this.mark(s.spot.id); const n = this.caught; this.deeds.stamps += 2; this.news.push({ t: 'caught', id: s.spot.id, n });
    if (n % 4 === 0) { this.outfit(); this.hero.seals = this.hero.most; this.news.push({ t: 'seal' }); }
  }

  /** What is within reach of the hand. */
  private around(): void {
    const h = this.hero; let best = 2.3; this.near = null;
    for (const s of SPOTS) {
      if (Math.hypot(s.x - h.x, s.z - h.z) < 17 && s.kind !== 'stray' && !this.deeds.seen.includes(s.id)) { this.deeds.seen.push(s.id); if (s.kind === 'letterbox') this.news.push({ t: 'found', id: s.id }); }
      if (!(s.kind === 'letterbox' || s.kind === 'person' || (s.kind === 'chest' && !this.did(s.id)) || (s.kind === 'horn' && !this.deeds.horn))) continue;
      const d = Math.hypot(s.x - h.x, s.z - h.z); if (d < best && Math.abs(this.yOf(s) - h.y) < 1.8) { best = d; this.near = s; }
    }
    if (h.state !== 'walk' || this.foes.some((f) => f.awake && Math.hypot(f.x - h.x, f.z - h.z) < 9)) this.near = null;
    const id = this.near?.id ?? ''; if (id !== this.wasNear) { this.wasNear = id; this.news.push({ t: 'near', spot: this.near }); }
  }
  /** The hand does what lies near. */
  use(): boolean {
    const s = this.near, h = this.hero, d = this.deeds; if (!s) return false;
    h.yaw = Math.atan2(s.x - h.x, s.z - h.z) * DEG; h.vx = h.vz = 0;
    if (s.kind === 'person') this.news.push({ t: 'talk', spot: s });
    else if (s.kind === 'letterbox') { h.seals = h.most; h.breath = h.lungs; this.wake(); this.news.push({ t: 'rested', spot: s }); }
    else if (s.kind === 'horn') { d.horn = true; this.outfit(); this.news.push({ t: 'gothorn' }); }
    else { this.mark(s.id); const n = s.what === 'stamps' ? 15 : 1; if (s.what === 'stamps') d.stamps += n; if (s.what === 'ribbon') d.ribbons++; if (s.what === 'blade') d.blade = Math.min(3, d.blade + 1); this.outfit(); h.breath = h.lungs; this.news.push({ t: 'chest', spot: s, what: s.what!, n }); }
    this.near = null; this.wasNear = '';
    return true;
  }
  /** The words with somebody are over: letters change hands, presents are given. Returns the stamps the player got. */
  talked(id: string): number {
    const d = this.deeds, f = FAVOUR[id]; let stamps = 0;
    if (id === 'odila' && !this.did('odila')) { this.mark('odila'); d.bag = [...LETTERS]; }
    if (d.bag.includes(id)) { d.bag = d.bag.filter((b) => b !== id); this.mark('letter-' + id); stamps = 10; }
    else if (f && this.did(f) && !this.did('thanks-' + id)) { this.mark('thanks-' + id); stamps = 15; }
    this.mark('met-' + id); d.stamps += stamps;
    return stamps;
  }
  /** Which words somebody has for the courier now: a key of words.ts. */
  says(id: string): string {
    const d = this.deeds, f = FAVOUR[id];
    if (id === 'odila') return !this.did('odila') ? 'odila-1' : !d.horn ? 'odila-2' : !this.did('chest-hall') ? 'odila-3' : this.did('gate-north') ? 'odila-5' : 'odila-4';
    if (d.bag.includes(id)) return id + '-letter';
    if (f) return !this.did('letter-' + id) ? id + '-early' : !this.did(f) ? id + '-ask' : !this.did('thanks-' + id) ? id + '-thanks' : id + '-after';
    if (id === 'ansgar') return !this.did('letter-ansgar') ? 'ansgar-early' : this.did('door-hall') ? 'ansgar-after' : 'ansgar-ask';
    return id;
  }
  sharpen(): boolean { const d = this.deeds, p = PRICE[d.blade]; if (p === undefined || d.stamps < p) return false; d.stamps -= p; d.blade++; this.outfit(); return true; }
  /** Up again at a letterbox that was seen, the nearest one. */
  again(): void {
    const h = this.hero; let best = SPOTS.find((s) => s.kind === 'letterbox')!, far = 1e9;
    for (const s of SPOTS) if (s.kind === 'letterbox' && this.deeds.seen.includes(s.id)) { const d = Math.hypot(s.x - h.x, s.z - h.z); if (d < far) { far = d; best = s; } }
    this.post(best.id); this.wake();
  }
  /** Stand before a letterbox: after a fall, or by post from the map. */
  post(id: string): void { const s = SPOTS.find((q) => q.id === id)!, h = this.hero, a = (s.ry ?? 0) / DEG; h.seals = h.most; h.breath = h.lungs; h.put(s.x + Math.sin(a) * 1.5, s.z + Math.cos(a) * 1.5, this.yOf(s)); h.yaw = a * DEG + 180; h.safe = 1.5; }
}
export { still };
