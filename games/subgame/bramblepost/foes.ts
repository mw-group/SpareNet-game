// Bramblepost, the brambles that walk: what each kind sees, wants and does. They warn before every blow, and never more than
// two of them strike at the same time.

import { apart, STEP, turnTo, type Hero, type Place } from './hero';
import type { FoeKind } from './things';

export interface Sort { wide: number; tall: number; hp: number; bark: number; pace: number; sight: number; stamps: number; /** Slow and strong, with bark or slate before it. */ heavy?: boolean; /** Hangs in the air a little above ground and water. */ floats?: boolean }
export const SORTS: Record<FoeKind, Sort> = {
  thornling: { wide: 0.45, tall: 0.9, hp: 3, bark: 0, pace: 4.1, sight: 13, stamps: 1 },
  stump: { wide: 0.85, tall: 2.1, hp: 9, bark: 4, pace: 1.7, sight: 14, stamps: 4, heavy: true },
  crab: { wide: 0.95, tall: 1.5, hp: 8, bark: 5, pace: 2.4, sight: 14, stamps: 4, heavy: true },
  lantern: { wide: 0.42, tall: 1.8, hp: 3, bark: 0, pace: 3.3, sight: 17, stamps: 2, floats: true },
  pincer: { wide: 0.95, tall: 1.6, hp: 8, bark: 5, pace: 2.7, sight: 12, stamps: 4, heavy: true },
  gull: { wide: 0.55, tall: 1.3, hp: 3, bark: 0, pace: 4.6, sight: 18, stamps: 2, floats: true },
  boar: { wide: 0.9, tall: 1.7, hp: 9, bark: 4, pace: 3.4, sight: 16, stamps: 4, heavy: true },
  owl: { wide: 0.6, tall: 1.4, hp: 4, bark: 0, pace: 4.4, sight: 20, stamps: 3, floats: true },
};
/** Metres a second of a charging boar. */
const CHARGE = 10.5;
export type FoeState = 'idle' | 'stroll' | 'notice' | 'seek' | 'wind' | 'leap' | 'sweep' | 'stomp' | 'throw' | 'dive' | 'charge' | 'rest' | 'hit' | 'dazed' | 'home' | 'dead';
export type FoeNews = { t: 'notice' | 'wind' | 'pounce' | 'sweep' | 'stomp' | 'throw' | 'dive' | 'charge' | 'crash' | 'thud'; foe: Foe } | { t: 'strike'; foe: Foe; hurt: number };

const DEG = 180 / Math.PI;
export class Foe {
  x: number; y = 0; z: number; vx = 0; vy = 0; vz = 0; yaw: number; hp: number; bark: number; state: FoeState = 'idle'; t = 0; wait: number; air = false; act: 'leap' | 'sweep' | 'stomp' | 'throw' | 'dive' | 'charge' = 'leap'; struck = false; walked = 0; side = 1; blowId = -1; goneFor = 0;
  /** How high it flies over the ground; shut in its box under water. */ lift = 0; hid = false;
  id: number; kind: FoeKind; nest: string; home: { x: number; z: number };
  constructor(id: number, kind: FoeKind, nest: string, x: number, z: number) { this.id = id; this.kind = kind; this.nest = nest; this.x = x; this.z = z; this.home = { x, z }; this.yaw = (id * 97) % 360; this.hp = SORTS[kind].hp; this.bark = SORTS[kind].bark; this.wait = 1 + (id % 5) * 0.7; this.side = id % 2 ? 1 : -1; }
  get alive(): boolean { return this.state !== 'dead'; }
  get awake(): boolean { return this.alive && this.state !== 'idle' && this.state !== 'stroll' && this.state !== 'home'; }
  to(s: FoeState): void { this.state = s; this.t = 0; }
  /** Seconds of warning before the blow. */
  get warn(): number { return this.act === 'leap' ? 0.6 : this.act === 'sweep' ? 0.85 : this.act === 'throw' ? 0.9 : this.act === 'dive' ? 0.8 : this.act === 'charge' ? 1 : 1.05; }

  step(place: Place, hero: Hero, others: Foe[], tokens: { n: number }, news: FoeNews[], rnd: () => number): void {
    const dt = STEP, sort = SORTS[this.kind];
    this.t += dt;
    if (!this.alive) { this.goneFor += dt; this.vx *= 0.9; this.vz *= 0.9; this.x += this.vx * dt; this.z += this.vz * dt; this.y = place.floor(this.x, this.z, this.y + 1).y; return; }
    const dx = hero.x - this.x, dz = hero.z - this.z, d = Math.hypot(dx, dz), way = Math.atan2(dx, dz) * DEG, off = Math.hypot(this.x - this.home.x, this.z - this.home.z), seen = hero.state !== 'down' && Math.abs(hero.y - this.y) < 4.5 && hero.state !== 'glide' && hero.state !== 'climb' && hero.state !== 'swim';
    let v = 0, face = way, turn = 260;
    switch (this.state) {
      case 'idle': face = this.yaw; if (this.t > this.wait) { this.to('stroll'); this.wait = 1.4 + rnd() * 2; this.yaw = off > 5 ? Math.atan2(this.home.x - this.x, this.home.z - this.z) * DEG : rnd() * 360; } this.look(d, seen, news); break;
      case 'stroll': face = this.yaw; v = sort.pace * 0.3; if (this.t > this.wait) { this.to('idle'); this.wait = 1.5 + rnd() * 3; } this.look(d, seen, news); break;
      case 'notice': if (this.t > 0.55) this.to('seek'); break;
      case 'home': face = Math.atan2(this.home.x - this.x, this.home.z - this.z) * DEG; v = sort.pace * 0.7; if (off < 1.5 || this.t > 12) this.to('idle'); if (d < 5 && seen && off < 14) this.to('seek'); break;
      case 'seek': {
        if (off > 32 || (!seen && this.t > 5) || d > 26) { this.to('home'); break; }
        if (seen && this.t > 5) this.t = 0;
        this.wait -= dt;
        if (this.kind === 'lantern') {
          // It keeps its distance, drifts round and throws light.
          if (seen && d < 13 && this.wait <= 0 && tokens.n > 0) { tokens.n--; this.act = 'throw'; this.to('wind'); news.push({ t: 'wind', foe: this }); break; }
          if (d < 4.8) { face = way + 165 * this.side; v = sort.pace; } else if (d < 8.5) { face = way + 95 * this.side; v = sort.pace * 0.4; } else v = sort.pace;
        } else if (this.kind === 'gull') {
          // It circles overhead and comes down in a straight line.
          if (seen && d < 9.5 && d > 3 && this.wait <= 0 && tokens.n > 0) { tokens.n--; this.act = 'dive'; this.to('wind'); news.push({ t: 'wind', foe: this }); break; }
          if (d < 5) { face = way + 140 * this.side; v = sort.pace; } else if (d < 8) { face = way + 92 * this.side; v = sort.pace * 0.7; } else v = sort.pace;
        } else if (this.kind === 'owl') {
          // From afar it throws pages, from nearer it dives; it never stays right over one's head.
          if (seen && d < 15 && d > 3 && this.wait <= 0 && tokens.n > 0) { tokens.n--; this.act = d > 9 || rnd() < 0.35 ? 'throw' : 'dive'; this.to('wind'); news.push({ t: 'wind', foe: this }); break; }
          if (d < 5.5) { face = way + 140 * this.side; v = sort.pace; } else if (d < 9) { face = way + 92 * this.side; v = sort.pace * 0.7; } else v = sort.pace;
        } else if (this.kind === 'boar') {
          // It takes a run: with room before it it charges, too near it trots off to get some.
          if (d < 15 && d > 4.2 && Math.abs(hero.y - this.y) < 2 && this.wait <= 0 && tokens.n > 0 && apart(way, this.yaw) < 50) { tokens.n--; this.act = 'charge'; this.to('wind'); news.push({ t: 'wind', foe: this }); break; }
          if (d < 5) { face = way + 125 * this.side; v = sort.pace * 1.25; } else if (d < 9) v = sort.pace * 0.35; else v = sort.pace;
        } else if (this.kind === 'thornling') {
          const near = d < 5 && Math.abs(hero.y - this.y) < 1.6;
          if (near && this.wait <= 0 && tokens.n > 0) { tokens.n--; this.act = 'leap'; this.to('wind'); news.push({ t: 'wind', foe: this }); break; }
          // Who waits for a turn walks round at a distance.
          if (d < 4.2) { face = way + 100 * this.side; v = sort.pace * (d < 3 ? 0.75 : 0.45); if (d < 3) face = way + 150 * this.side; } else v = sort.pace;
        } else if (d < (this.kind === 'stump' ? 3.1 : 2.8) && Math.abs(hero.y - this.y) < 1.8) {
          if (this.wait <= 0 && tokens.n > 0) { tokens.n--; this.act = this.kind !== 'pincer' && apart(way, this.yaw) > 70 ? 'stomp' : 'sweep'; this.to('wind'); news.push({ t: 'wind', foe: this }); }
        } else v = sort.pace;
        turn = this.kind === 'stump' ? 95 : this.kind === 'crab' ? 125 : this.kind === 'pincer' ? 160 : this.kind === 'boar' ? 190 : 420;
        break;
      }
      case 'wind':
        tokens.n--; turn = this.act === 'leap' || ((this.act === 'throw' || this.act === 'dive') && this.t < 0.6) ? 300 : this.act === 'charge' && this.t < 0.75 ? 150 : this.t < 0.45 && this.act === 'sweep' ? 90 : 0;
        if (this.t >= this.warn) {
          this.to(this.act); this.struck = false; news.push({ t: this.act === 'leap' ? 'pounce' : this.act, foe: this });
          if (this.act === 'leap') { const far = Math.min(6.2, Math.max(2.5, d + 0.7)); this.vx = Math.sin(this.yaw / DEG) * (far / 0.46); this.vz = Math.cos(this.yaw / DEG) * (far / 0.46); this.vy = 5.2; this.air = true; }
          if (this.act === 'dive') { const far = Math.min(12, Math.max(6, d + 3)); this.vx = Math.sin(this.yaw / DEG) * (far / 0.62); this.vz = Math.cos(this.yaw / DEG) * (far / 0.62); }
        }
        break;
      case 'leap':
        tokens.n--; face = this.yaw;
        if (!this.struck && d < 1.05 && Math.abs(hero.y - this.y) < 1.3) { this.struck = true; news.push({ t: 'strike', foe: this, hurt: 1 }); }
        if (!this.air && this.t > 0.15) { news.push({ t: 'thud', foe: this }); this.rest(0.85, rnd); }
        break;
      case 'dive':
        tokens.n--; face = this.yaw; v = Math.hypot(this.vx, this.vz);
        if (!this.struck && d < 1.15 && Math.abs(hero.y - this.y) < 1.5) { this.struck = true; news.push({ t: 'strike', foe: this, hurt: 1 }); }
        if (this.t > 0.62) { news.push({ t: 'thud', foe: this }); this.rest(1.5, rnd); }
        break;
      case 'charge':
        // Straight on, hardly turning. Whoever stands beside a rock or a wall lets it run its head in.
        tokens.n--; v = CHARGE; turn = 16;
        if (!this.struck && d < 1.55 && Math.abs(hero.y - this.y) < 1.3) { this.struck = true; news.push({ t: 'strike', foe: this, hurt: 1 }); }
        if (this.t > 1.35 || (this.struck && this.t > 0.5)) this.rest(1.7, rnd);
        break;
      case 'throw':
        tokens.n--; face = this.yaw;
        if (!this.struck && this.t > 0.08) { this.struck = true; news.push({ t: 'throw', foe: this }); }
        if (this.t > 0.5) this.rest(1.3, rnd);
        break;
      case 'sweep':
        tokens.n--; face = this.yaw;
        if (!this.struck && this.t > 0.06 && this.t < 0.26 && d < (this.kind === 'stump' ? 3.2 : 2.9) && apart(way, this.yaw) < 72 && Math.abs(hero.y - this.y) < 1.4) { this.struck = true; news.push({ t: 'strike', foe: this, hurt: 1 }); }
        if (this.t > 0.5) this.rest(1.15, rnd);
        break;
      case 'stomp':
        tokens.n--; face = this.yaw;
        if (!this.struck && this.t > 0.04 && this.t < 0.2 && d < 3.7 && hero.y - this.y < 0.7) { this.struck = true; news.push({ t: 'strike', foe: this, hurt: 2 }); }
        if (this.t > 0.5) this.rest(1.4, rnd);
        break;
      case 'rest': turn = 60; if (this.t > this.wait) { this.to('seek'); this.wait = 0.5 + rnd() * (sort.heavy ? 0.6 : 1.3); this.side = rnd() < 0.5 ? -1 : 1; } break;
      case 'hit': face = this.yaw; if (this.t > (sort.heavy ? 0.3 : 0.45)) { this.to('seek'); this.wait = 0.25 + rnd() * 0.5; } break;
      case 'dazed': face = this.yaw; if (this.t > this.wait) { this.to('seek'); this.wait = 0.5; if (sort.heavy) this.bark = Math.max(this.bark, 2); } break;
    }
    this.yaw = turnTo(this.yaw, face, turn * dt);
    // Walking is a wish, being thrown is not.
    if (!this.air) { const loose = this.state === 'hit' || this.state === 'dazed', k = Math.min(1, dt * (loose ? 5 : 9)), way2 = this.state === 'seek' && v ? face : this.yaw; this.vx += (Math.sin(way2 / DEG) * v - this.vx) * k; this.vz += (Math.cos(way2 / DEG) * v - this.vz) * k; }
    for (const o of others) { if (o === this || !o.alive) continue; const ox = this.x - o.x, oz = this.z - o.z, l = Math.hypot(ox, oz), min = sort.wide + SORTS[o.kind].wide + 0.25; if (l < min && l > 0.01) { this.x += (ox / l) * (min - l) * 0.1; this.z += (oz / l) * (min - l) * 0.1; } }
    const px = this.x, pz = this.z;
    this.x += this.vx * dt; this.z += this.vz * dt; this.walked += Math.hypot(this.vx, this.vz) * dt;
    place.push(this, this.y, sort.wide, sort.tall);
    const s = place.ground.slope(this.x, this.z), f = place.floor(this.x, this.z, this.y).y;
    // They do not go into the water and not up walls; boars and dozing owls do not go down a cliff either. An owl that is awake flies over all that.
    if ((f < place.sea + 0.1 && !sort.floats) || ((this.kind === 'boar' || (this.kind === 'owl' && !this.awake)) && Math.hypot(s.x, s.z) > 0.95 && this.vx * s.x + this.vz * s.z < 0) || (!(this.kind === 'owl' && this.awake) && Math.hypot(s.x, s.z) > 1.3 && this.vx * s.x + this.vz * s.z > 0)) { this.x = px; this.z = pz; if (this.state === 'stroll') this.to('idle'); }
    if (this.state === 'charge' && this.t > 0.2 && Math.hypot(this.x - px, this.z - pz) < CHARGE * dt * 0.45) { this.to('dazed'); this.wait = 2.6; this.bark = Math.max(0, this.bark - 3); this.vx = this.vz = 0; news.push({ t: 'crash', foe: this }); }
    if (this.kind === 'gull' || this.kind === 'owl') { const high = this.state === 'notice' || this.state === 'seek' || this.state === 'home' || this.state === 'throw' || (this.state === 'wind' && this.act === 'throw') ? 1.3 : this.state === 'wind' ? 1.7 : 0; this.lift += (high - this.lift) * Math.min(1, dt * (this.state === 'dive' ? 7 : 4)); }
    const g = Math.max(place.floor(this.x, this.z, this.y).y, sort.floats ? place.sea : -99) + this.lift;
    if (this.kind === 'owl') { this.y = Math.max(g - this.lift, this.y + Math.max(-9 * dt, Math.min(12 * dt, g - this.y))); this.air = false; }
    else if (this.air || this.y > g + 0.3) { this.vy -= 22 * dt; this.y += this.vy * dt; this.air = true; if (this.y <= g) { this.y = g; this.vy = 0; this.air = false; this.vx *= 0.35; this.vz *= 0.35; } } else this.y = g;
  }
  /** Asleep they notice nobody: the first steps of a journey are quiet. */
  asleep = false;
  private look(d: number, seen: boolean, news: FoeNews[]): void { if (seen && !this.asleep && d < SORTS[this.kind].sight) { this.to('notice'); this.wait = 0.4; news.push({ t: 'notice', foe: this }); } }
  private rest(seconds: number, rnd: () => number): void { this.to('rest'); this.wait = seconds * (0.85 + rnd() * 0.3); }
}
