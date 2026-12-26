// The Household. First a house that walks: one file. When it has come apart, its floor stays where it fell, and round the table stand those who
// lived in it, hand in hand, faces outwards: one file, worn by all of them. How they stand and turn is reckoned here, after the notes of 07
// (art-tool/models/sw-moves-kin/notes.md); their clips never move them. Used like Figure and BoxFoe.

import type { Stage3D, Thing } from '../../../engine/api/stage3d';
import type { Mood } from './boxfoe';
import type { Cut } from './puppet';
import { DEG, type Body } from './types';

/** The files it is made of. */
export const FAMILY = ['household', 'kin', 'kin-table'];
/** Metres from hand to hand; files come in with left and right changed over, so the ring runs the other way than in the notes. */
const APART = 1.5, OVER = -1;
/** Seconds of the loops, metres a second of the walks. */
const COUNT = 6, IDLE = 4, WALK = 1.6, LIMP = 2, HOUSE = 1.9, RIDLE = 2.4, RWALK = 0.8, RING = 2.7;
/** How long it lies open, and how long it takes to get up again: the house, those round the table. */
const LIES = 3.2, UP = [1.4, 1.2];
const LEGS = ['F1', 'F2', 'M1'], HEADS = ['headA', 'headB', 'headC'];
/** From here on the walls are down and one sees who is inside. */
const SHOWN = 1.6;
/** Then only its floor is left. */
const FLAT = 3.78;

const wide = (n: number): number => APART / 2 / Math.sin(Math.PI / n);
const way = (from: number, to: number): number => ((((to - from) % 360) + 540) % 360) - 180;
const ease = (t: number, a: number, b: number): number => { const u = Math.max(0, Math.min(1, (t - a) / (b - a))); return u * u * (3 - 2 * u); };
const line = (t: number, a: number, b: number): number => Math.max(0, Math.min(1, (t - a) / (b - a)));
const round = (t: number, long: number): number => ((t % long) + long) % long;

interface One { it: Thing; /** Gone from the ring since so many seconds. */ gone: number; x: number; z: number; yaw: number; clip: string }

export class Family {
  root: Thing; body: Body | null = null; readonly sort: string; readonly high = 0;
  private house: Thing; private table: Thing; private ring: One[] = []; private shadow: Thing;
  private clock = 0; private face = 0; private y = 0; private spin = 0; private apart = false; private lost = 0; private size = wide(6); private told = ''; private toldT = 0; private from = 0; private nod = 0; private nodTo = 0; private bent = 0; private on = true; private since = 9;

  constructor(stage: Stage3D, sort: string) {
    this.sort = sort; this.root = stage.add(null); this.house = stage.add('household'); this.table = stage.add('kin-table', { visible: false });
    for (let i = 0; i < 6; i++) { const it = stage.add('kin', { visible: false }); HEADS.forEach((h, k) => it.show(h, k === i % 3)); it.show('skirt', i % 2 === 0); it.show('stumpL', false); it.show('stumpR', false); this.ring.push({ it, gone: 0, x: 0, z: 0, yaw: 0, clip: '' }); }
    stage.model('shadow', [{ kind: 'cylinder', radius: 1, height: 0.01, sides: 20, color: '#24211e58', bright: true }], 'clear'); this.shadow = stage.add('shadow');
  }
  get visible(): boolean { return this.on; }
  set visible(v: boolean) { if (this.on === v) return; this.on = v; this.house.visible = v; this.shadow.visible = v; this.people(v && this.apart); }
  private people(v: boolean): void { this.table.visible = v; for (const o of this.ring) { const s = v && o.gone < 7; if (o.it.visible !== s) o.it.visible = s; } }
  wear(b: Body): void { this.body = b; this.face = b.face; this.y = b.y; this.clock = b.id * 0.7; this.whole(); }
  /** The house stands again, and all of them are in it. */
  private whole(): void {
    this.apart = false; this.lost = 0; this.spin = 0; this.told = ''; this.since = 9; for (const o of this.ring) { o.gone = 0; o.clip = ''; } this.people(false);
    for (const l of LEGS) { this.house.show('leg' + l, true); this.house.show('stub' + l, false); } this.house.show('stubM2', false); this.legs = 0;
  }
  private legs = 0;
  /** How fast it turns, degrees a second. */
  private turns = 0;
  nudge(to: number, by: number): void { this.nod = by; this.nodTo = to; }
  /** What lies on the ground is no higher than this. */
  get flat(): boolean { return false; }
  remove(): void { this.root.remove(); this.house.remove(); this.table.remove(); for (const o of this.ring) o.it.remove(); this.shadow.remove(); }

  /** A clip at this moment of it. */
  private pose(it: Thing, clip: string, t: number, loop: boolean, fade: number, anew = false): void { it.play(clip, { loop, fade, restart: anew, flow: false }); it.speed = 0; it.time = t; }

  update(dt: number, _cut: Cut | null, mood: Mood): void {
    const b = this.body; if (!b) return; const go = b.stop <= 0, v = Math.hypot(b.vx, b.vz); if (go) this.clock += dt;
    if (go) { const by = way(this.face, b.face) * (1 - Math.exp(-22 * dt)); this.face += by; if (dt > 0) this.turns += (Math.abs(by) / dt - this.turns) * (1 - Math.exp(-8 * dt)); const dy = b.y - this.y; this.y += Math.abs(dy) > 0.8 ? dy : dy * (1 - Math.exp(-18 * dt)); }
    const now = b.stance === 'idle' ? '' : `${b.stance}-${b.move}`, anew = now !== this.told || b.t < this.toldT - 0.05; if (now !== this.told) { this.told = now; this.from = this.spin; } this.toldT = b.t;
    const falls = b.stance === 'act' && b.move === 'collapse'; if (!mood.phase && this.apart) this.whole();
    if (!this.apart) this.walks(dt, b, mood, v, falls, anew);
    if (falls && b.t >= SHOWN && !this.apart) { this.apart = true; this.spin = this.from = this.face; this.size = wide(6) * 0.8; this.people(this.on); }
    // Whoever was not looking while it came apart finds it so.
    if (mood.phase && !falls && !this.apart) { this.house.x = b.x; this.house.z = b.z; this.house.y = this.y; this.apart = true; this.spin = this.face; this.people(this.on); }
    if (this.apart) { this.pose(this.house, 'collapse', falls ? Math.min(b.t, FLAT) : FLAT, false, 0.2); this.stand(dt, b, v, anew, go); }
    const q = this.shadow, r = this.apart ? this.size + 0.5 : b.r * 1.3; q.x = b.x; q.z = b.z; q.y = this.y + 0.03; q.scale(r, 1, r);
  }

  private walks(dt: number, b: Body, mood: Mood, v: number, falls: boolean, anew: boolean): void {
    const h = this.house, legs = Math.min(3, mood.shed); if (legs !== this.legs) { this.legs = legs; LEGS.forEach((l, i) => { h.show('leg' + l, i >= legs); h.show('stub' + l, i < legs); }); }
    h.x = b.x; h.z = b.z; h.y = this.y; h.ry = this.face; this.nod *= Math.exp(-14 * dt); this.bent += (this.nod - this.bent) * (1 - Math.exp(-45 * dt)); const push = (this.nodTo - this.face) / DEG; h.rx = this.bent * Math.cos(push) * 0.5; h.rz = -this.bent * Math.sin(push) * 0.5;
    const lame = legs ? 'limp' + Math.min(2, legs) : '';
    if (falls) return this.pose(h, 'collapse', b.t, false, 0.3, anew);
    if (b.stance === 'act') return b.move === 'grab' && b.t > 1.46 && b.t < 2.5 && this.holds ? this.pose(h, 'grab-hold', (b.t - 1.46) / 1.04 * 1.2, false, 0.05) : this.pose(h, h.clips.includes(b.move) ? b.move : 'idle', b.t, false, 0.12, anew);
    if (b.stance === 'open' || b.stance === 'dead') { const up = b.t - (LIES - UP[0]); return b.stance === 'open' && up > 0 ? this.pose(h, 'rise', up, false, 0.12) : this.pose(h, 'open', b.t, false, 0.12, anew); }
    if (b.stance === 'hurt' || b.stance === 'down') { const c = b.move === 'rise' ? 'rise' : b.move === 'killed' || b.move === 'stabbed' ? 'killed' : 'hurt'; return this.pose(h, c, b.t, false, 0.08, anew); }
    // A house that turns on the spot has to step round too, as fast as its rim goes.
    const rim = Math.max(v, this.turns > 15 ? this.turns / DEG * b.r : 0); if (rim > 0.3) { this.clock += (Math.max(0.35, Math.min(1.2, rim / HOUSE)) - 1) * dt; return this.pose(h, lame || 'walk', round(this.clock, lame ? LIMP : WALK), true, 0.25); }
    this.pose(h, lame ? lame + '-idle' : mood.awake ? 'idle' : 'count', round(this.clock, lame || mood.awake ? IDLE : COUNT), true, 0.35);
  }
  /** It has got hold of somebody. */
  holds = false;

  /** They stand round the table. */
  private stand(dt: number, b: Body, v: number, anew: boolean, go: boolean): void {
    // How many are gone says the room they take up, content/foes.ts: a little less for each.
    const lost = b.stance === 'act' && b.move === 'collapse' ? 0 : Math.max(0, Math.min(3, Math.round((1.85 - b.r) / 0.2)));
    while (this.lost < lost) { this.lost++; const o = this.ring.filter((q) => !q.gone).pop(); if (o) o.gone = 0.001; this.since = 0; } this.since += dt;
    const here = this.ring.filter((o) => !o.gone), n = here.length, step = 360 / n, near = (face: number): number => { const d = way(this.spin, face); return this.spin + d - Math.round(d / step) * step; };
    this.size += (wide(n) - this.size) * (1 - Math.exp(-3 * dt));
    const act = b.stance === 'act' ? b.move : '', t = b.t, walk = b.stance === 'idle' && v > 0.3; let clip = 'idle', at = 0, loop = false, fade = 0.12;
    if (act === 'collapse') { clip = 'idle'; loop = true; }
    else if (b.stance === 'dead') { clip = 'die'; at = t; fade = 0.3; }
    else if (b.stance === 'open') { const up = t - (LIES - UP[1]); clip = up > 0 ? 'rise' : 'open'; at = up > 0 ? up : Math.min(t, 2.19); }
    else if (b.stance === 'hurt' || b.stance === 'down') { clip = b.move === 'rise' ? 'rise' : b.move === 'killed' || b.move === 'stabbed' ? 'killed' : 'hurt'; at = t; }
    else if (act) { clip = act; at = t; }
    else { loop = true; fade = 0.25; clip = walk ? 'walk' : 'idle'; }
    // Rolling like a wheel their rim goes as fast as the whole of them: then no foot slides.
    if (walk && go) { this.spin += OVER * Math.max(v, 0.6) / this.size * DEG * dt; this.clock += (v / RING - 1) * dt; }
    if (act === 'ring') this.spin = this.from + OVER * 370 * line(t, 0.95, 1.6); if (act === 'ringback') this.spin = this.from - OVER * 370 * line(t, 0.8, 1.35);
    // One of them stands right before him when they lean in, and when three of them fling the first one out.
    if ((act === 'close' && t < 0.75) || (act === 'fling' && t < 0.55)) this.spin += way(this.spin, near(this.face)) * (1 - Math.exp(-9 * dt));
    const base = act === 'fling' ? near(this.face) : this.spin, first = here.reduce((m, _, k) => (Math.abs(way(base + OVER * k * step, this.face)) < Math.abs(way(base + OVER * m * step, this.face)) ? k : m), 0);
    const theta = 64 * (ease(t, 0.772, 1.048) - ease(t, 1.106, 1.5)) / DEG, d = 1.422 + 0.087 * (ease(t, 0.75, 0.92) - ease(t, 1.11, 1.5)), goes = act === 'fling' ? ease(t, 0, 0.5) * (1 - ease(t, 1.5, 1.9)) : 0;
    const board = Math.max(0, Math.min(1, 3.4 - Math.hypot(b.x - this.house.x, b.z - this.house.z))) * 0.12;
    here.forEach((o, k) => {
      const a = (this.spin + OVER * k * step) / DEG; let x = Math.sin(a) * this.size, z = Math.cos(a) * this.size, yaw = a * DEG, c = `${n}-${clip}`, s = at, l = loop;
      if (loop) s = round(this.clock - k / n * (walk ? RWALK : RIDLE), walk ? RWALK : RIDLE);
      if (clip === 'count2') c = `${n}-count2-${k}`; if (clip === 'die') c = '3-die';
      if (clip === 'relink' && k === n - 1) c += '-L'; if (clip === 'relink' && !k) c += '-R';
      if (act === 'fling') {
        // Places in the notes: x to the wearer's left, z before the table, for the one who holds, the link and the one who flies.
        const who = (k - first + n) % n, role = who === 1 ? 0 : who === 0 ? 1 : who === n - 1 ? 2 : -1;
        if (role < 0) { c = `${n}-idle`; s = round(this.clock - k / n * RIDLE, RIDLE); l = true; }
        else { const X = 1.422 - role * d * Math.cos(theta), Z = 1.16 + role * d * Math.sin(theta), f = this.face / DEG, wx = OVER * X, tx = Math.cos(f) * wx + Math.sin(f) * Z, tz = -Math.sin(f) * wx + Math.cos(f) * Z, ty = this.face + (role ? OVER * theta * DEG : 0); c = ['fling-hold', 'fling-link', 'fling-lead'][role]; x += (tx - x) * goes; z += (tz - z) * goes; yaw += way(yaw, ty) * goes; }
      }
      const loose = clip === 'relink' && at < 1.4, left = !(loose && k === n - 1), right = !(loose && !k); o.it.show('knotL', left); o.it.show('stumpL', !left); o.it.show('knotR', right); o.it.show('stumpR', !right);
      // Whoever has lost a neighbour takes a step, he does not jump.
      const soft = this.since < 1.6 ? 1 - Math.exp(-5 * dt) : 1; o.x += (x - o.x) * soft; o.z += (z - o.z) * soft; o.yaw += way(o.yaw, yaw) * soft;
      o.it.x = b.x + o.x; o.it.z = b.z + o.z; o.it.y = this.y + board; o.it.ry = o.yaw; this.pose(o.it, c, s, l, fade, (anew && !l) || c !== o.clip); o.clip = c;
      if (clip === 'die' && t > 7) o.it.y -= Math.min(1.6, (t - 7) * 0.4);
    });
    // Those who are gone sit down where they stood, and the rest goes on without them.
    for (const o of this.ring) if (o.gone && o.gone < 7) { if (o.gone < 0.01) { o.x = o.it.x; o.z = o.it.z; } o.gone += dt; this.pose(o.it, '3-die', Math.min(4, o.gone), false, 0.25, o.clip !== 'gone'); o.clip = 'gone'; if (o.gone > 5) o.it.y -= dt * 0.8; if (o.gone >= 7) o.it.visible = false; }
    const p = this.table; p.x = b.x; p.z = b.z; p.y = this.y + board; p.ry = this.spin * 0.2;
  }
}
