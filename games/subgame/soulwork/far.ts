// What stands on the horizon: the great scale with its two towns, the pillar that carries it, and hills in the mist, all painted
// (art/far). The haze would swallow them where they really are. So they are drawn smaller and nearer by the same share, seen from the
// eye: they appear exactly where they stand, and turn a little as one walks. art/far.py has taken the haze out of the pictures
// that will lie before them there.

import type { Part, Stage3D, Thing } from '../../../engine/api/stage3d';
import { DEG } from './types';

type V = [x: number, y: number, z: number];
/** The bottoms of the two pans for the four states of the scale (docs/MAP.md): it comes back to level. Lower than the map has them, so that they stand in the picture and not above it. */
const PANS: [white: number, lead: number][] = [[40, -58], [34, -50], [16, -30], [-12, -12]];
const WHITE: V = [-400, 0, -172], LEAD: V = [190, 0, 170], TALL = 125, WIDE = 104;
/** For one who stands on the beam: both towns hang from it at the same height, so many metres below; and the lead town as far to the one side as the white one to the other, so far out that the boards under his feet do not hide them. */
const UNDER = 254 - TALL, EAST: V = [400, 0, 270], WEST: V = [-400, 0, -270];
/** In the low pan, where the mist is thinner (BOWL in scene.ts), the clouds hang so much further off: they look as they do everywhere. */
const THIN = 1.9;
/** Where the mist is thicker (GORGE) they hang so much nearer, and keep their strength. Coming closer takes so many seconds, like the mist. */
const THICK = 0.78, SETTLE = 4;
/** From there they are drawn nearer still, with less mist before them, and deeper: they are what one has come from. */
const CLOSE = 0.24, DEEP = { white: '#c9c4ba', lead: '#a39d94' };
/** So many seconds the scale takes to come to another state while one looks on. */
const TURNS = 6;
/** The share, and how far off the hills stand. */
const SHARE = 0.42, HILLS = 138, ROUND = 6;
/** The mist round the pillar as one sees it from the plain: half as wide as this, in the colour of the sky. */
const VEIL = 35.8, RISE = [150, 300], MIST = '#fffcf4';
/** Metres that are kept free between the eye and the painted beam. */
const CLEAR = 14;
/** Degrees a second by which the clouds go round. */
const DRIFT = 0.12;
/** The endings: how far each end of the beam goes, the one down to the white town and the other up; from which height on the chains of the town are drawn anew, slack, and where they lie there (white.png). */
const TILT = 56, LOOSE = 0.414, CHAINS = [-0.31, -0.02, 0.02, 0.31];
/** The Weighing Gate as one sees it from the balcony on the rim of the High Pan, no larger than a palm. Really it lies further to the left and deeper, where the balustrade would hide it: here it hangs where he looks who reads there. */
const BELOW: V = [-162, 88, -316], PALM = 78;
/** The pictures it needs, in assets/far. */
export const PICTURES = ['white', 'lead', 'beam', 'pillar', 'hills', 'below'].map((n) => 'far-' + n);

export class Far {
  private root: Thing; private hills: Thing; private pillar: Thing; private beam: Thing; private white: Thing; private lead: Thing; private at: [number, number]; private to: [number, number]; private from: [number, number]; private k = 1; private puff = 1; private thick = false; private long: number; private sky: Thing; private stage: Stage3D; private ending: { cut: Thing; man: Thing } | null = null; private above = false; private within = false; private close: Thing; private told = false; private rise: Thing; private veil: Thing; private below: Thing;
  /** `state`: 0 to 3, how far the scale has come back to level. */
  constructor(stage: Stage3D, state: number) {
    const s = this.stage = stage, [white, lead] = PANS[state], paint = 'clear' as const; this.at = this.to = this.from = PANS[state]; this.root = s.add(null); this.root.scale(SHARE); this.hills = s.add(null);
    s.card('far-white', { image: 'far-white', height: TALL, width: WIDE, paint }); s.card('far-lead', { image: 'far-lead', height: TALL, width: WIDE, paint });
    this.white = s.add('far-white', { parent: this.root, x: WHITE[0], y: white, z: WHITE[2], face: 'upright' }); this.lead = s.add('far-lead', { parent: this.root, x: LEAD[0], y: lead, z: LEAD[2], face: 'upright' });
    this.close = s.add(null, { visible: false, scale: CLOSE }); for (const [n, at] of [['white', WEST], ['lead', EAST]] as const) { s.card('far-' + n + '-deep', { image: 'far-' + n, height: TALL, width: WIDE, paint, color: DEEP[n] }); s.add('far-' + n + '-deep', { parent: this.close, x: at[0], y: UNDER, z: at[2], face: 'upright' }); }
    // The beam from the top of one pan to the top of the other, and the pillar under its middle.
    const dx = LEAD[0] - WHITE[0], dy = lead - white, dz = LEAD[2] - WHITE[2], flat = Math.hypot(dx, dz), long = Math.hypot(flat, dy), mid: V = [(WHITE[0] + LEAD[0]) / 2, (white + lead) / 2 + TALL, (WHITE[2] + LEAD[2]) / 2];
    s.model('clouds', [{ kind: 'glb', name: 'far-sky', bright: true, color: '#ffffff' }], { paint, image: 'sky', fit: 'file', twoSided: true }); this.sky = s.add('clouds');
    s.card('far-beam', { image: 'far-beam', height: long / 9, width: long, origin: 'middle', paint }); s.card('far-pillar', { image: 'far-pillar', height: 250, width: 104, paint });
    this.long = long; this.beam = s.add('far-beam', { parent: this.root, x: mid[0], y: mid[1], z: mid[2], ry: Math.atan2(-dz, dx) * DEG, rz: Math.atan2(dy, flat) * DEG }); this.pillar = s.add('far-pillar', { parent: this.root, x: mid[0], y: mid[1] - 242, z: mid[2], face: 'upright' });
    // From the plain below one stands at the very foot of the pillar: it goes on above the rock, where it really is, up into the mist.
    // The walls of the area itself up there are plain and end flat: a body of nothing but mist stands round them, and the painting before it.
    // Of the painting only what stands above its lowest band of mist: so it has no foot that would hang over the rock.
    const [w, h] = RISE, foot = h * 0.395; s.model('far-rise', [{ kind: 'plate', points: [[0, foot], [w, foot], [w, h], [0, h]], depth: 0.02, color: '#ffffff', bright: true }], { paint: 'clear', image: 'far-pillar', tile: [w, h], twoSided: true });
    this.rise = s.add(null, { face: 'upright', visible: false }); s.add('far-rise', { parent: this.rise, x: -w / 2, y: -foot });
    s.model('far-veil', [{ kind: 'box', size: [2 * VEIL, 87, 2 * VEIL], at: [0, 68.5, 0], color: MIST, bright: true }, { kind: 'box', size: [2 * VEIL, 25, 0.2], at: [0, 12.6, VEIL - 0.1], color: MIST, bright: true }], { paint: 'shine' }); this.veil = s.add('far-veil', { visible: false });
    s.card('far-below', { image: 'far-below', height: PALM * 0.375, width: PALM, origin: 'middle', paint }); this.below = s.add('far-below', { parent: this.root, x: BELOW[0], y: BELOW[1], z: BELOW[2], face: 'viewer', visible: false });
    const wide = 2 * HILLS * Math.tan(Math.PI / ROUND) * 1.002; s.card('far-hills', { image: 'far-hills', height: wide / 4, width: wide, paint });
    for (let i = 0; i < ROUND; i++) { const a = (i + 0.35) * 2 * Math.PI / ROUND; s.add('far-hills', { parent: this.hills, x: Math.sin(a) * HILLS, y: -14, z: Math.cos(a) * HILLS, ry: a * DEG + 180 }); }
  }
  /** The scale comes to this state: at once, or slowly before the eye. */
  turn(state: number, slow: boolean): void { if (this.to === PANS[state]) return; this.from = this.at; this.to = PANS[state]; this.k = slow ? 0 : 1; if (!slow) this.hang(this.to); }
  /** The looks of the endings: `level` the beam lies level and the low pan is gone; `cut` it leans the other way, further than it ever did, the white town has not moved, its chains are slack and only the rope below it is taut; `stood` all of it level, and somebody very small stands on the middle. null: as it was. */
  last(kind: 'level' | 'cut' | 'stood' | null): void {
    this.told = kind !== null; this.on(this.above);
    const e = this.ending ??= this.endings(); this.lead.visible = kind === null || kind === 'stood'; this.white.visible = kind !== 'cut'; e.cut.visible = kind === 'cut'; e.man.visible = kind === 'stood';
    if (kind === null) { this.hang(this.to); this.k = 1; return; }
    this.k = 1; this.hang(PANS[3]); if (kind !== 'cut') return;
    const flat = Math.hypot(LEAD[0] - WHITE[0], LEAD[2] - WHITE[2]); this.beam.rz = Math.atan2(2 * TILT, flat) * DEG; this.beam.scale(Math.hypot(flat, 2 * TILT) / this.long, 1, 1);
  }
  private endings(): { cut: Thing; man: Thing } {
    const s = this.stage, top = PANS[3][0], ring = TALL - TILT, low = TALL * LOOSE, ink = '#2b2926', parts: Part[] = [];
    // Every chain falls past the place where it is held and comes up to it from below.
    for (const u of CHAINS) { const x1 = u * WIDE, out = Math.sign(u) * (Math.abs(u) > 0.1 ? 9 : 4), at = (t: number): [number, number] => [x1 * t + out * 4 * t * (1 - t), ring + (low - ring) * t - 26 * 4 * t * (1 - t) * (0.6 + 0.4 * t)]; for (let i = 0; i < 10; i++) { const [a, b] = at(i / 10), [c, d] = at((i + 1) / 10); parts.push({ kind: 'box', size: [Math.hypot(c - a, d - b) + 0.3, 0.8, 0.3], at: [(a + c) / 2, (b + d) / 2, 0.4], turn: [0, 0, Math.atan2(d - b, c - a) * DEG], color: ink, bright: true }); } }
    parts.push({ kind: 'box', size: [1.1, 240, 0.3], at: [0, -119, -0.2], color: ink, bright: true });
    s.model('far-slack', parts); s.model('far-town', [{ kind: 'plate', points: [[0, 0], [WIDE, 0], [WIDE, low], [0, low]], depth: 0.02, color: '#ffffff', bright: true }], { paint: 'clear', image: 'far-white', tile: [WIDE, TALL], twoSided: true });
    const cut = s.add(null, { parent: this.root, x: WHITE[0], y: top, z: WHITE[2], face: 'upright', visible: false }); s.add('far-slack', { parent: cut }); s.add('far-town', { parent: cut, x: -WIDE / 2 });
    s.model('far-man', [{ kind: 'box', size: [0.42, 0.95, 0.3], at: [0, 0.48, 0], color: '#171512', bright: true }, { kind: 'box', size: [0.62, 0.75, 0.34], at: [0, 1.25, 0], color: '#171512', bright: true }, { kind: 'box', size: [0.3, 0.32, 0.3], at: [0, 1.8, 0], color: '#171512', bright: true }]);
    return { cut, man: s.add('far-man', { parent: this.root, x: this.beam.x, y: PANS[3][0] + TALL + 32, z: this.beam.z, visible: false }) };
  }
  step(dt: number): void { const to = this.thick ? THICK : 1; if (this.puff !== to) { const by = dt * (1 - THICK) / SETTLE; this.puff = to < this.puff ? Math.max(to, this.puff - by) : Math.min(to, this.puff + by); if (!this.within) this.sky.scale(this.puff); } this.sky.ry = (this.sky.ry + DRIFT * dt) % 360; if (this.k >= 1) return; this.k = Math.min(1, this.k + dt / TURNS); const e = this.k * this.k * (3 - 2 * this.k), [a, b] = this.from, [c, d] = this.to; this.hang([a + (c - a) * e, b + (d - b) * e]); }
  /** Both pans at these heights, and the beam from the one to the other: it was made as long as it was at first, and is drawn out a little. */
  private hang(at: [number, number]): void {
    this.at = at; const flat = Math.hypot(LEAD[0] - WHITE[0], LEAD[2] - WHITE[2]), mid = (at[0] + at[1]) / 2 + TALL, lean = (q: [number, number]): number => Math.hypot(flat, q[1] - q[0]);
    this.white.y = at[0]; this.lead.y = at[1]; this.beam.y = mid; this.beam.rz = Math.atan2(at[1] - at[0], flat) * DEG; const k = lean(at) / this.long; this.beam.scale(k, 1, 1); this.pillar.y = mid - 242;
  }
  /** The eye is on the beam itself, and no ending is being shown. */
  on(beam: boolean): void { const up = beam && !this.told; if (this.above === up) return; this.above = this.close.visible = up; this.white.visible = this.lead.visible = !up; }
  /** Down in the low pan: its own slope stands all round, and the painting of it goes. */
  inside(on: boolean): void { if (this.within === on) return; this.within = on; this.lead.visible = this.hills.visible = !on; this.sky.scale(on ? THIN : this.puff); }
  /** In the thicker mist of the first area, or out of it. */
  hazy(on: boolean): void { this.thick = on; }
  /** Only the hills: the scale itself hangs above. */
  alone(on: boolean): void { if (this.root.visible === on) this.root.visible = !on; }
  /** At its foot: the pillar goes on above the rock. It is drawn as much nearer and smaller as it takes to lie wholly before the mist. */
  rises(on: boolean, eye: { x: number; y: number; z: number }): void {
    if (this.rise.visible !== on) this.rise.visible = this.veil.visible = on; if (!on) return;
    const d = Math.hypot(eye.x, eye.z) || 1, front = d - VEIL * (Math.abs(eye.x) + Math.abs(eye.z)) / d - 0.6, k = Math.max(0.05, front / d), r = this.rise;
    r.x = eye.x * (1 - k); r.z = eye.z * (1 - k); r.y = 22; r.scale(k, k, 1);
  }
  /** The Weighing Gate far below: only where the balcony looks out over it. */
  gate(on: boolean): void { if (this.below.visible !== on) this.below.visible = on; }
  /** Under the ground there is no land far off and no cloud either. */
  buried(on: boolean): void { if (this.sky.visible === on) this.sky.visible = this.hills.visible = !on; }
  /** The painted beam hangs so near before the eye that it would lie on what stands here: on the street round the pillar. */
  private through(eye: { x: number; y: number; z: number }): boolean {
    const b = this.beam, a = b.ry / DEG, dx = eye.x - b.x, dy = eye.y - b.y, dz = eye.z - b.z, along = dx * Math.cos(a) - dz * Math.sin(a), off = dx * Math.sin(a) + dz * Math.cos(a);
    return Math.abs(off) * SHARE < CLEAR && Math.abs(along) < this.long / 2 && Math.abs(dy - along * Math.tan(b.rz / DEG)) < this.long / 18 + CLEAR;
  }
  /** `there`: the real pillar stands before the eye, and the painted one is left out. `within`: the eye is inside it, and the beam would go right through its walls. */
  update(eye: { x: number; y: number; z: number }, there: boolean, within = false): void {
    if (this.pillar.visible === there) this.pillar.visible = !there; const beam = !within && !this.above && !this.through(eye); if (this.beam.visible !== beam) this.beam.visible = beam;
    const k = 1 - SHARE; this.root.x = eye.x * k; this.root.y = eye.y * k; this.root.z = eye.z * k; this.sky.x = eye.x; this.sky.y = eye.y; this.sky.z = eye.z; const c = 1 - CLOSE; this.close.x = eye.x * c; this.close.y = eye.y * c; this.close.z = eye.z * c; this.hills.x = eye.x; this.hills.y = eye.y * 0.8; this.hills.z = eye.z;
  }
}
