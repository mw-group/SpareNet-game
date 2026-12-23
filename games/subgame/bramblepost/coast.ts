// Bramblepost, the rules of the drowned coast: the sea that comes and goes, the bell that masters it, the rooms of the toll
// house, the boat. No drawing; the pictures are in look3.ts. `rules` at the end ties it to the world (see `Rules` in things.ts).

import type { Wish } from './hero';
import { soft } from './land';
import type { Foe } from './foes';
import { solidsOf, SPOTS, type Rules, type Spot } from './things';
import type { World } from './world';

/** How high the sea stands when it is full; low is 0. */
export const HIGH = 1.6;
/** Where the sea-mark, the rooms of the toll house and the places for the boat are; land3.ts puts them there. */
export const MARK = { x: 34, z: -4, y: 0.01 };
export interface Room { id: string; x: number; z: number; y: number; ry: number; /** Opens at low water, at high water, or when both wheels have turned. */ when: 'low' | 'high' | 'wheels' }
export const ROOMS: Room[] = [
  { id: 'room-ebb', x: -71.5, z: 1, y: 0.1, ry: 90, when: 'low' }, { id: 'room-flood', x: -92, z: 15, y: 2.2, ry: 180, when: 'high' }, { id: 'room-vault', x: -101, z: 3, y: 2.2, ry: 90, when: 'wheels' },
];
/** Where a boat lies: water at high tide; the last three also when the sea is low. */
export const MOORINGS: { x: number; z: number; ry: number }[] = [{ x: -40.5, z: -68.4, ry: 90 }, { x: -92, z: 27.5, ry: 90 }, { x: 92, z: -11, ry: 0 }, { x: -58, z: 82, ry: 90 }, { x: 48, z: 141, ry: 90 }, { x: 18, z: 85, ry: 90 }];

/** Until the bell has rung the sea follows its own clock: seconds low, seconds high, seconds between; 300 in all, as Mirre counts. */
const LOW_FOR = 140, HIGH_FOR = 80, SLOW = 40, QUICK = 6;
const DEG = 180 / Math.PI, ROW = 7.4;
export const WHEELS = ['wheel-ebb', 'wheel-flood'];
export interface Door { room: Room; x: number; z: number; /** 0 shut, 1 rolled aside. */ open: number; wide: boolean }

export class Coast {
  /** 0 low, 1 full, and where it is going. */
  tide: number; up: boolean; private clock = 0; private quick = false;
  doors: Door[];
  boat: { x: number; y: number; z: number; yaw: number; v: number }; aboard = false; /** 0 to 1.15, one stroke of the oars. */ dip = 0; private stuck = 0;
  private spot: Spot = { id: 'boat', kind: 'boat', x: 0, z: 0, y: 0 };
  private w: World;
  constructor(w: World, tide: number) {
    this.w = w; this.tide = w.did('tide-bell') ? (tide > 0.5 ? 1 : 0) : 0; this.up = this.tide > 0.5; w.place.sea = this.tide * HIGH;
    this.doors = ROOMS.map((room) => { const a = room.ry / DEG; return { room, x: room.x + Math.sin(a) * 2.95, z: room.z + Math.cos(a) * 2.95, open: 0, wide: false }; });
    for (const d of this.doors) { w.place.solids.add([{ round: false, x: d.x, z: d.z, a: 1.4, b: 0.25, ry: d.room.ry, y0: d.room.y - 0.5, y1: d.room.y + 2.9, slick: true, id: d.room.id }]); if (this.wants(d.room)) { d.open = 1; d.wide = true; w.place.solids.open(d.room.id); } }
    const m = this.nearest(w.deeds.x, w.deeds.z); this.boat = { x: m.x, y: 0, z: m.z, yaw: m.ry, v: 0 };
  }
  get floats(): boolean { return this.w.did('thanks-joost'); }
  /** Whether the sea does what the posts say. */
  get mastered(): boolean { return this.w.did('tide-bell'); }
  private wants(r: Room): boolean { return r.when === 'low' ? this.tide < 0.2 : r.when === 'high' ? this.tide > 0.8 : WHEELS.every((k) => this.w.did(k)); }

  /** Before the courier moves. */
  step(dt: number): void {
    const { place, hero } = this.w;
    if (!this.mastered && (this.clock += dt) > (this.up ? HIGH_FOR : LOW_FOR)) { this.clock = 0; this.call(!this.up, false); }
    const pace = dt / (this.quick ? QUICK : SLOW); this.tide = this.up ? Math.min(1, this.tide + pace) : Math.max(0, this.tide - pace);
    place.sea = soft(0, 1, this.tide) * HIGH;
    for (const d of this.doors) {
      // Nobody is ever shut in: as long as somebody stands inside, or in the door, it stays open.
      const inside = Math.hypot(hero.x - d.room.x, hero.z - d.room.z) < 4.6, want = this.wants(d.room) || (d.wide && inside);
      if (want !== d.wide) { d.wide = want; if (!want) place.solids.open(d.room.id, false); this.w.say({ t: 'own', name: 'shutter', x: d.x, z: d.z }); }
      const was = d.open; d.open = want ? Math.min(1, d.open + dt / 1.4) : Math.max(0, d.open - dt / 1.4); if (want && was < 0.6 && d.open >= 0.6) place.solids.open(d.room.id);
    }
    if (!this.aboard) this.moor(dt);
  }
  /** The sea is told to come or to go. */
  call(up: boolean, quick = true): void { this.up = up; this.quick = quick; this.w.say({ t: 'own', name: up ? 'tideHigh' : 'tideLow' }); }
  bell(s: Spot): void { const first = !this.mastered; this.w.mark('tide-bell'); this.w.say({ t: 'own', name: 'tidebell', spot: s, n: first ? 1 : 0 }); this.call(!this.up); }

  // ───────── what the hand and the horn do ─────────
  /** The boat, wherever it floats, as a thing for the hand. */
  also(): Spot[] { const b = this.boat; if (this.aboard || !this.floats || this.w.place.sea - this.w.place.ground.at(b.x, b.z) < 0.4) return []; Object.assign(this.spot, { x: b.x, y: b.y + 0.6, z: b.z }); return [this.spot]; }
  /** One gets into the boat from a jetty or out of the water. */
  reach(s: Spot): boolean | number { const st = this.w.hero.state; return this.aboard ? false : s.kind === 'boat' ? (st === 'walk' || st === 'swim') && 4.5 : st === 'walk' && (s.kind === 'tidepost' || s.kind === 'tidebell' || (s.kind === 'wheel' && !this.w.did(s.id))); }
  /** The word for the hand: a key of words.ts. */
  handOf(s: Spot): string | null { return s.kind === 'tidepost' ? (!this.mastered ? 'tideDumb' : this.up ? 'callLow' : 'callHigh') : s.kind === 'tidebell' ? 'bell3' : s.kind === 'boat' ? 'ferry' : s.kind === 'wheel' ? 'wheel' : null; }
  /** Not there yet, or not there any more: the occupant is a person first and a letterbox later, Joost's board comes with his boat. */
  hides(s: Spot): boolean { const did = (id: string): boolean => this.w.did(id); return s.id === 'box3-tenant' ? !did('swept') : s.id === 'tenant' ? did('swept') : s.id === 'read3-times' ? !this.floats : false; }
  /** Which words somebody has now, where it is not the common order of things. */
  says(id: string): string | null {
    const did = (k: string): boolean => this.w.did(k); if (this.w.deeds.bag.includes(id)) return null;
    if (id === 'joost' && !did('letter-joost')) return did('met-joost') ? 'joost-2' : 'joost-1';
    if (id === 'femke' && did('thanks-femke') && did('thanks-ebba')) return 'femke-after-ebba';
    if (id === 'mirre' && did('thanks-mirre') && did('thanks-maren')) return 'mirre-after-maren';
    if (id === 'tenant') return did('letter-tenant') ? 'tenant-after' : 'tenant-early';
    return null;
  }
  /** The line that leads on. */
  goal(): { key: string; spot: string | null } | null {
    const did = (k: string): boolean => this.w.did(k);
    if (!did('met-joost') && !did('tide-bell')) return { key: 'goal3-joost', spot: 'joost' };
    if (!did('tide-bell')) return { key: 'goal3-bell', spot: 'tide-bell' };
    if (!did('chest-toll')) { const left = WHEELS.filter((k) => !did(k)), h = this.w.hero, inside = left.length < 2 || Math.hypot(h.x + 86, h.z - 5) < 32; return { key: inside ? 'goal3-wheels' : 'goal3-toll', spot: left.length === 2 ? (this.up ? WHEELS[1] : WHEELS[0]) : left[0] ?? 'chest-toll' }; }
    if (this.w.deeds.bag.length) return { key: 'goal3-letters', spot: null };
    if (!did('gate-stairs')) return { key: 'goal3-stairs', spot: 'gate-stairs' };
    return null;
  }
  ashore(): void { this.aboard = false; }
  /** False: not a thing of the coast. */
  use(s: Spot): boolean {
    if (s.kind === 'boat') { this.aboard = true; this.dip = this.stuck = 0; this.w.hero.state = 'walk'; this.w.hero.t = 0; this.w.say({ t: 'own', name: 'aboard' }); }
    else if (s.kind === 'tidebell') this.bell(s);
    else if (s.kind === 'tidepost' && this.mastered) this.call(!this.up);
    else if (s.kind === 'wheel' && !this.w.did(s.id)) { this.w.mark(s.id); this.w.say({ t: 'own', name: 'wheel', spot: s, n: WHEELS.filter((k) => !this.w.did(k)).length }); }
    else return s.kind === 'tidepost' || s.kind === 'wheel';
    return true;
  }
  /** The horn sounds: the bell of the sea-mark answers from near, a post from a few steps away. */
  horn(before: (x: number, z: number, far: number, wide: number) => boolean): void {
    const h = this.w.hero;
    for (const s of SPOTS) {
      if (s.kind === 'tidebell' && Math.abs(this.w.yOf(s) - h.y) < 6 && before(s.x, s.z, 9, 180)) this.bell(s);
      if (s.kind === 'tidepost' && this.mastered && before(s.x, s.z, 7, 60)) { this.call(!this.up); break; }
    }
  }

  // ───────── the boat ─────────
  private nearest(x: number, z: number): (typeof MOORINGS)[number] { return MOORINGS.reduce((a, m) => (Math.hypot(m.x - x, m.z - z) < Math.hypot(a.x - x, a.z - z) ? m : a)); }
  /** Left alone the boat floats or lies on the sand; far out of sight it goes to the jetty next to the courier, so nobody is ever without it. */
  private moor(dt: number): void {
    const b = this.boat, h = this.w.hero, m = this.nearest(h.x, h.z), far = Math.hypot(b.x - h.x, b.z - h.z);
    if ((far > 70 || (far > 14 && this.w.place.sea - this.w.place.ground.at(b.x, b.z) < 0.4)) && Math.hypot(m.x - b.x, m.z - b.z) > 1 && Math.hypot(m.x - h.x, m.z - h.z) > 9) { b.x = m.x; b.z = m.z; b.yaw = m.ry; }
    b.v = 0; b.y += (this.rest(b.x, b.z) - b.y) * Math.min(1, dt * 4);
  }
  private rest(x: number, z: number): number { return Math.max(this.w.place.sea - 0.12, this.w.place.ground.at(x, z) + 0.1); }
  /** One step in the boat instead of a step on foot. False: the courier has left it. */
  row(dt: number, w: Wish): boolean {
    if (!this.aboard) return false;
    const h = this.w.hero, b = this.boat, place = this.w.place;
    const leave = (): boolean => { this.aboard = false; h.vx = Math.sin(b.yaw / DEG) * b.v; h.vz = Math.cos(b.yaw / DEG) * b.v; this.w.say({ t: 'own', name: 'ashore' }); return false; };
    if (h.state === 'down') return leave();
    // The jump goes where the stick points, high enough for a jetty.
    if (w.jump && h.state === 'walk') { const l = Math.hypot(w.x, w.z); leave(); if (l > 0.2) { h.vx = (w.x / l) * 5.4; h.vz = (w.z / l) * 5.4; h.yaw = Math.atan2(w.x, w.z) * DEG; } return false; }
    const len = Math.min(1, Math.hypot(w.x, w.z)), way = Math.atan2(w.x, w.z) * DEG;
    let turn = 0; if (len > 0.1) { const d = ((((way - b.yaw + 180) % 360) + 360) % 360) - 180; turn = Math.max(-105 * dt, Math.min(105 * dt, d)); b.yaw += turn; }
    const ahead = len > 0.1 ? Math.max(0, Math.cos((way - b.yaw) / DEG)) : 0; b.v += (ROW * len * (0.25 + 0.75 * ahead) - b.v) * Math.min(1, dt * 1.6);
    const nx = b.x + Math.sin(b.yaw / DEG) * b.v * dt, nz = b.z + Math.cos(b.yaw / DEG) * b.v * dt, deep = (x: number, z: number): number => place.sea - place.ground.at(x, z), p = { x: nx, z: nz };
    place.push(p, place.sea - 0.1, 1.15, 1.2, 0.1);
    const bow = (r: number): boolean => deep(p.x + Math.sin(b.yaw / DEG) * r, p.z + Math.cos(b.yaw / DEG) * r) > 0.32;
    if ((bow(1.7) && bow(0)) || deep(p.x, p.z) > deep(b.x, b.z) + 0.001) { b.x = p.x; b.z = p.z; this.stuck = 0; } else { b.v *= 0.86; if (len > 0.3 && (this.stuck += dt) > 0.7) { this.stuck = -6; this.w.say({ t: 'own', name: 'aground' }); } }
    const m = 194; b.x = Math.max(-m, Math.min(m, b.x)); b.z = Math.max(-m, Math.min(m, b.z));
    b.y += (this.rest(b.x, b.z) - b.y) * Math.min(1, dt * 6);
    if (b.v > 1.5 && (this.dip += dt * (0.5 + b.v / ROW)) > 1.15) { this.dip = 0; this.w.say({ t: 'own', name: 'row' }); }
    // The courier stands in it.
    h.t += dt; h.safe = Math.max(0, h.safe - dt); if (h.state === 'hurt' && h.t > 0.36) { h.state = 'walk'; h.t = 0; }
    h.x = b.x; h.z = b.z; h.y = b.y + 0.32; h.yaw = b.yaw; h.vx = h.vy = h.vz = 0; h.grounded = true; h.breath = Math.min(h.lungs, h.breath + 30 * dt);
    return true;
  }

  /** Crabs shut themselves in when the water stands over them; nobody minds somebody in a boat. */
  quiet(f: Foe): boolean { f.hid = f.kind === 'pincer' && this.w.place.sea - f.y > 0.7; return this.aboard || f.hid; }
}
export const coast = (w: World): Coast => w.own as Coast;

export const rules: Rules = {
  letters: ['femke', 'joost', 'mirre', 'tenant'],
  favours: { femke: 'heart-bank', joost: 'heart-slip', mirre: 'heart-rocks' },
  needs: { 'gate-stairs': 'chest-toll' },
  songs: [['toll', 28, 'ruin'], ['stilts', 30, 'village'], ['dune', 30, 'village']],
  goal: (w) => coast(w).goal(),
  says: (w, id) => coast(w).says(id),
  // The occupant has opened the lid: from now on a letterbox like any other.
  told(w, _id, key) { if (key === 'tenant-after') w.mark('swept'); },
  begin(w) {
    for (const s of SPOTS) if (s.kind === 'tidepost' || s.kind === 'wheel') w.place.solids.add(solidsOf('m3-' + s.kind, s.x, w.yOf(s), s.z, s.ry ?? 0));
    w.own = new Coast(w, w.deeds.tide);
  },
  move(w, dt, wish) { const c = coast(w); c.step(dt); w.deeds.tide = c.tide; return c.row(dt, wish); },
  moved: (w) => coast(w).ashore(),
  quiet: (w, f) => coast(w).quiet(f),
  hides: (w, s) => coast(w).hides(s),
  also: (w) => coast(w).also(),
  reach: (w, s) => coast(w).reach(s),
  hand: (w, s) => coast(w).handOf(s),
  use: (w, s) => coast(w).use(s),
  horn: (w, before) => coast(w).horn(before),
};
