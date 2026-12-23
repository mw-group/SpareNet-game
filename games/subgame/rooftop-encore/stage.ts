// The roof, the city round it and the light: everything that stands still or drifts, and the camera.
// Light answers the beat by swelling and sinking, never by flashing.
import type { Ctx } from '../../../engine/api/core';
import { stage3d, type Part, type Stage3D, type Thing, type ThingDef } from '../../../engine/api/stage3d';
import { dice } from './judge';

const STEPS = 8;
const hex = (n: number): string => Math.max(0, Math.min(255, Math.round(n))).toString(16).padStart(2, '0');
/** A colour made darker: for things that add light this is their brightness. */
const dim = (color: string, k: number): string => '#' + [1, 3, 5].map((i) => hex(parseInt(color.slice(i, i + 2), 16) * k)).join('');
const flat = (w: number, d: number, x: number, z: number, y: number, color: string): Part => ({ kind: 'box', size: [w, 0.01, d], at: [x, y, z], color, bright: true });

/** A light whose strength can change: the same shape in eight strengths. */
class Glow {
  private shown = -1;
  private level = 0;
  private thing: Thing;
  constructor(private stage: Stage3D, private name: string, make: (color: (c: string) => string) => Part[], at: ThingDef) {
    for (let i = 0; i < STEPS; i++) stage.model(name + i, make((c) => dim(c, (i / (STEPS - 1)) ** 1.4)), 'glow');
    this.thing = stage.add(name + 0, at);
    this.set(0);
  }
  /** Goes towards `want`, quicker up than down. */
  to(want: number, dt: number): void { this.level += (want - this.level) * Math.min(1, dt * (want > this.level ? 9 : 3.2)); this.set(this.level); }
  set(v: number): void { this.level = v; const i = Math.max(0, Math.min(STEPS - 1, Math.round(v * (STEPS - 1)))); if (i !== this.shown) { this.shown = i; this.thing.model(this.name + i); this.thing.visible = i > 0; } }
}

export class Roof {
  readonly stage: Stage3D;
  private rings: Glow[] = [];
  private arch: Glow;
  private lamps: { thing: Thing; x: number; speed: number }[] = [];
  private holos: { thing: Thing; y: number; phase: number }[] = [];
  private t = 0;
  /** Where the camera is (angle round the dancer, distance, height) and where it is going. */
  private cam = { a: 0, d: 6.2, h: 1.5 };
  private goal = { a: 0, d: 6.2, h: 1.5 };
  /** Height of the point the camera looks at: lower brings the dancer up in the picture. */
  look = 0.72;

  constructor(private ctx: Ctx) {
    const s = (this.stage = stage3d(ctx, { sky: { top: '#0a0826', horizon: '#4a2a78', bottom: '#1a1040' }, fog: { color: '#2c1a5a', near: 24, far: 260 }, light: { dir: [0.4, -0.8, 0.5], sun: 0.35, ambient: 0.75 } }));
    s.view.fov = 34;
    this.city(s);
    this.floor(s);
    for (let i = 0; i < 3; i++) {
      const inner = [0, 1, 2][i], colour = ['#35f0ff', '#8a5cff', '#ff3da5'][i];
      this.rings.push(new Glow(s, 'ring' + i + '-', (c) => {
        const out: Part[] = [];
        for (let x = -2; x <= 2; x++) for (let z = -2; z <= 2; z++) if (Math.max(Math.abs(x), Math.abs(z)) === inner) out.push(flat(0.9, 0.9, x, z, 0, c(dim(colour, 0.36))), flat(0.6, 0.6, x, z, 0.004, c(dim(colour, 0.2))));
        return out;
      }, { y: 0.004 }));
    }
    this.arch = new Glow(s, 'arch-', (c) => [
      { kind: 'ring', radius: 2.35, thick: 0.07, sides: 48, at: [0, 0, 0], turn: [90, 0, 0], color: c('#ff5cb8'), bright: true },
      { kind: 'ring', radius: 2.62, thick: 0.03, sides: 48, at: [0, 0, 0.1], turn: [90, 0, 0], color: c('#35d8ff'), bright: true },
    ], { x: 0, y: 1.7, z: 3.3 });
  }

  private floor(s: Stage3D): void {
    s.model('plates', [{ kind: 'box', size: [9, 0.3, 9], at: [0, -0.15, 0], color: '#9a98d8', bright: true }], { image: 'floor', tile: 7 });
    s.add('plates');
    const deck: Part[] = [
      { kind: 'box', size: [26, 0.6, 15], at: [0, -0.62, 1.5], color: '#191638' },
      { kind: 'box', size: [26, 1.0, 0.3], at: [0, 0, 8.6], color: '#26214e' }, { kind: 'box', size: [0.3, 1.0, 15], at: [-12.8, 0, 1.5], color: '#26214e' }, { kind: 'box', size: [0.3, 1.0, 15], at: [12.8, 0, 1.5], color: '#26214e' },
    ];
    // Towers of loudspeakers and the frame that carries the great ring.
    for (const x of [-4.4, 4.4]) {
      for (let i = 0; i < 3; i++) deck.push({ kind: 'box', size: [1.1, 0.95, 0.9], bevel: 0.05, at: [x, 0.18 + i, 3.6], turn: [0, x > 0 ? -14 : 14, 0], color: '#23204a' }, { kind: 'cylinder', radius: 0.36, height: 0.06, sides: 20, at: [x, 0.18 + i, 3.13], turn: [90, x > 0 ? -14 : 14, 0], color: '#0f0d28' }, { kind: 'cylinder', radius: 0.15, height: 0.1, sides: 14, at: [x, 0.18 + i, 3.11], turn: [90, x > 0 ? -14 : 14, 0], color: '#3a3570' });
      deck.push({ kind: 'cylinder', radius: 0.09, height: 5.2, at: [x * 0.7, 2.3, 3.9], color: '#3b3670' });
    }
    deck.push({ kind: 'box', size: [6.4, 0.14, 0.14], at: [0, 4.8, 3.9], color: '#3b3670' });
    s.model('deck', deck, { cut: 3 });
    s.add('deck');
    const trim: Part[] = [];
    for (const k of [-1, 1]) trim.push({ kind: 'box', size: [0.05, 0.06, 9.1], at: [k * 4.55, 0.02, 0], color: '#35f0ff', bright: true }, { kind: 'box', size: [9.1, 0.06, 0.05], at: [0, 0.02, k * 4.55], color: '#ff4fae', bright: true }, { kind: 'box', size: [0.06, 2.9, 0.05], at: [k * 3.78, 1.15, 3.22], color: '#8a5cff', bright: true });
    trim.push({ kind: 'box', size: [25.6, 0.05, 0.05], at: [0, 0.52, 8.4], color: '#ff4fae', bright: true });
    s.model('trim', trim, 'shine');
    s.add('trim');
    // The dancer's shadow: soft, in four steps.
    s.model('shadow', [0.62, 0.5, 0.37, 0.24].map((r, i) => ({ kind: 'cylinder', radius: r, height: 0.001, sides: 24, at: [0, i * 0.0012, 0], color: '#0605182e', bright: true }) as Part), 'clear');
  }

  private city(s: Stage3D): void {
    const roll = dice(41);
    s.card('far', { image: 'skyline', height: 84, width: 252, origin: 'middle', paint: 'clear' });
    for (const [x, z, ry] of [[0, 170, 0], [-205, 62, -62], [205, 62, 62]]) s.add('far', { x, y: 6, z, ry });
    for (const [face, color] of [['facade-a', '#d8d0ff'], ['facade-b', '#c0c8ff']] as const) for (let deep = 0; deep < 2; deep++) {
      const parts: Part[] = [], n = deep ? 14 : 7;
      for (let i = 0; i < n; i++) {
        const a = ((i + (face === 'facade-a' ? 0.25 : 0.75)) / n - 0.5) * 2.5, d = (deep ? 78 : 40) + roll() * (deep ? 40 : 20), w = (deep ? 8 : 7) + roll() * 6, top = (deep ? -14 : -12) + roll() ** 1.6 * (deep ? 34 : 17) + Math.abs(a) * (deep ? 7 : 9);
        parts.push({ kind: 'box', size: [w, top + 60, w * (0.7 + roll() * 0.5)], at: [Math.sin(a) * d, (top - 60) / 2, Math.cos(a) * d], turn: [0, (a * 180) / Math.PI + (roll() - 0.5) * 24, 0], color, bright: true });
      }
      s.model(face + deep, parts, { image: face, tile: deep ? 22 : 17, cut: 14 });
      s.add(face + deep);
    }
    // Advertising of light, drifting slowly up and down.
    s.card('sign-a', { image: 'holo-a', height: 11, origin: 'middle', paint: 'glow' });
    s.card('sign-b', { image: 'holo-b', height: 9, origin: 'middle', paint: 'glow' });
    s.card('sign-c', { image: 'holo-c', height: 6.5, origin: 'middle', paint: 'glow' });
    for (const [name, x, y, z, ry] of [['sign-a', -13.5, 4.4, 27, -22], ['sign-b', 13.5, 4.2, 28, 24], ['sign-c', 24, 10.5, 60, 20]] as const) this.holos.push({ thing: s.add(name, { x, y, z, ry }), y, phase: x });
    // Traffic: rows of small lamps on their way between the towers.
    for (let i = 0; i < 4; i++) {
      const c = ['#ffd27a', '#ff6fb8', '#8feeff', '#ffb060'][i], parts: Part[] = [], three = [0, 1, 2].map((k) => [k * 15 + roll() * 8, roll() * 0.8, roll() * 2]);
      for (let k = 0; k < 15; k++) parts.push({ kind: 'box', size: [0.9, 0.12, 0.12], at: [three[k % 3][0] + Math.floor(k / 3) * 45, three[k % 3][1], three[k % 3][2]], color: c, bright: true });
      s.model('cars' + i, parts, 'shine');
      this.lamps.push({ thing: s.add('cars' + i, { x: -140, y: [-3, 6.5, 1.5, 11][i], z: [24, 46, 38, 58][i] }), x: -70 - i * 9, speed: [3.2, -2.4, -3.6, 2][i] });
    }
  }

  /** Sends the camera to a new place; it takes some seconds to get there. */
  view(a: number, d: number, h: number, now = false): void { this.goal = { a, d, h }; if (now) this.cam = { ...this.goal }; }

  /** `beat` of the song (or null without a song), `power` 0 to 1: how much light the dance has earned. */
  update(dt: number, beat: number | null, power: number): void {
    this.t += dt;
    const k = 1 - Math.exp(-dt * 0.9), c = this.cam;
    for (const n of ['a', 'd', 'h'] as const) c[n] += (this.goal[n] - c[n]) * k;
    const a = ((c.a + Math.sin(this.t * 0.16) * 3) * Math.PI) / 180;
    this.stage.view.look({ x: Math.sin(a) * c.d, y: c.h, z: -Math.cos(a) * c.d }, { x: 0, y: this.look, z: 0 });
    const at = beat ?? this.t * 0.7;
    this.rings.forEach((r, i) => { const p = (((at - i * 0.16) % 1) + 1) % 1, swell = Math.exp(-p * 2.4), all = i === 0 ? 1 : Math.max(0, Math.min(1, power * 3 - i + 0.8)); r.to((0.22 + 0.62 * swell * (beat === null ? 0.4 : 1)) * (0.35 + 0.65 * all), dt); });
    this.arch.to(0.35 + 0.65 * power * (0.75 + 0.25 * Math.cos((at / 4) * 2 * Math.PI)), dt);
    for (const h of this.holos) h.thing.y = h.y + Math.sin(this.t * 0.35 + h.phase) * 0.35;
    for (const l of this.lamps) { l.x += l.speed * dt; const w = 45; l.thing.x = -140 + ((((l.x + 140) % w) + w) % w); }
  }
}
