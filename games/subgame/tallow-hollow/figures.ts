// The Last Night of Tallow Hollow, how the dead stand, walk, reach out, melt and rise again: which motion made in
// Blender belongs to which state of the rules. Their motion is slow and heavy and nothing jitters.

import type { Stage3D, Thing } from '../../../engine/api/stage3d';
import { FOES, type Foe, type Gun, type Kind } from './rules';
import type { Mate } from './together';

/** Metres a second at which the feet of the walking motion stay on the ground. */
const PACE: Record<Kind, number> = { walker: 1, drip: 3.3, wick: 1, crust: 0.75, chandler: 1.3 };
/** Seconds the melting motion takes. */
const MELT = 1.15;

export class Figure3D {
  private root: Thing;
  private flame: Thing;
  private halo: Thing;
  private puddle: Thing;
  private size: number;
  private state: Foe['state'] | '' = '';
  /** How far it has melted, from 0 to 1. */
  private melt: number;
  private gone = 0;
  private walked: number;
  private speed = 0;
  private waxed: boolean;
  /** Pushed back by a hit, and which way the body gives. */
  private lean = 0;
  private way = -1;

  constructor(stage: Stage3D, readonly foe: Foe) {
    const down = foe.state === 'puddle' || foe.state === 'dead';
    this.size = foe.kind === 'wick' ? 2.2 : foe.kind === 'chandler' ? 2 : 1;
    this.root = stage.add(foe.kind === 'walker' ? 'walker' + (foe.id % 4) : foe.kind, { x: foe.x, z: foe.z, ry: foe.yaw, visible: !down });
    const top = this.root.joint('flame');
    this.flame = stage.add('flame', { parent: top, y: -0.03, scale: this.size, face: 'upright' });
    this.halo = stage.add('halo', { face: 'viewer', parent: top, y: 0.07, scale: this.size });
    this.puddle = stage.add('puddle', { x: foe.x, z: foe.z, ry: foe.yaw, scale: FOES[foe.kind].radius * 2.4, visible: false });
    this.melt = down ? 1 : 0;
    this.walked = foe.walked;
    this.waxed = FOES[foe.kind].wax > 0;
    if (foe.state === 'dead') this.gone = 9;
    if (down) this.state = foe.state;
  }

  /** Its state was put back to an earlier one. */
  renew(): void {
    const f = this.foe, down = f.state === 'puddle' || f.state === 'dead';
    this.melt = down ? 1 : 0; this.gone = f.state === 'dead' ? 9 : 0; this.state = down ? f.state : ''; this.walked = f.walked; this.lean = 0;
    this.waxed = f.wax > 0;
    if (FOES[f.kind].wax) this.root.show('shell', this.waxed);
  }

  /** A hit goes through the body, also through one too heavy to stagger. */
  jolt(from: { x: number; z: number }): void {
    const f = this.foe, a = f.yaw * Math.PI / 180;
    this.way = Math.sin(a) * (from.x - f.x) + Math.cos(a) * (from.z - f.z) > 0 ? -1 : 1;
    this.lean = 1;
  }

  update(dt: number, far: number): void {
    const f = this.foe, { root } = this, dead = f.state === 'dead', down = dead || f.state === 'puddle';
    this.melt = down ? Math.min(1, this.melt + dt / MELT) : Math.max(0, this.melt - dt / 1.2);
    if (dead) this.gone += dt;
    const near = far < 44, up = near && !(down && this.melt >= 1);
    root.visible = up;
    this.puddle.visible = near && this.melt > 0.35 && this.gone < 9;
    if (this.puddle.visible) {
      this.puddle.x = f.x; this.puddle.z = f.z;
      const r = FOES[f.kind].radius * 2.6 * Math.min(1, (this.melt - 0.35) * 1.8) * (this.gone > 7 ? Math.max(0.01, (9 - this.gone) / 2) : 1);
      this.puddle.scale(r, 1, r);
    }
    const step = f.walked - this.walked;
    this.walked = f.walked;
    if (dt > 0) this.speed += (step / dt - this.speed) * Math.min(1, dt * 6);
    if (f.state !== this.state) { this.enter(this.state === ''); this.state = f.state; }
    if (!up) return;
    root.x = f.x; root.z = f.z; root.ry = f.yaw;
    // Back quickly, up again slowly, once and without swinging.
    this.lean = Math.max(0, this.lean - dt * 2.6);
    root.rx = down ? 0 : this.way * 9 * Math.sin(Math.PI * Math.pow(1 - this.lean, 0.5)) * (f.kind === 'chandler' ? 0.5 : 1);
    if (f.state === 'chase') {
      // Who waits for his turn stands still instead of walking on the spot.
      if (this.speed > 0.15) { root.play('walk', { fade: 0.25 }); root.speed = Math.min(2.4, Math.max(0.5, this.speed / PACE[f.kind])); } else root.play('idle', { fade: 0.3 });
    } else if (f.state === 'rest' && !root.playing) root.play('idle', { fade: 0.35 });
    if (this.waxed && f.wax <= 0) { this.waxed = false; root.show('shell', false); }
    // The flame goes out first. That of a wick grows before it bursts.
    const k = this.size * (f.kind === 'wick' && f.state === 'wind' ? 1 + (FOES.wick.wind - f.t) * 0.8 : 1) * (down ? Math.max(0.01, 1 - this.melt * 3) : 1 - this.melt * 0.9);
    this.flame.scale(k); this.halo.scale(k);
  }

  /** The motion that begins with a new state. */
  private enter(first: boolean): void {
    const f = this.foe, once = (clip: string, fade = 0.12, speed = 1): void => this.root.play(clip, { loop: false, restart: true, fade: fade, speed: speed });
    if (f.state === 'idle') { this.root.play('idle', { fade: first ? 0 : 0.3 }); this.root.time = (f.id * 0.7) % 2; }
    else if (f.state === 'wind') once(f.kind === 'wick' ? 'burst' : 'attack');
    else if (f.state === 'throw') once('throw');
    else if (f.state === 'charge') this.root.play('charge', { fade: 0.3 });
    else if (f.state === 'stun') { if (f.kind === 'chandler') this.root.play('dazed', { fade: 0.25 }); else once('hit', 0.06); }
    else if (f.state === 'rise') once('rise', 0, 1.3 / Math.max(1.3, f.t));
    else if (f.state === 'dead' || f.state === 'puddle') once('melt', 0.08);
  }
}

/** The friend: walks, holds his gun and a lantern, falls, gets up, kneels down to help. */
export class Friend3D {
  private mate: Mate;
  private root: Thing;
  private guns = {} as Record<Gun, Thing>;
  private flash: Thing;
  private light: Thing;
  private burst = 0;
  private walked = 0;
  private speed = 0;
  private fallen = false;

  constructor(stage: Stage3D, mate: Mate, muzzles: Record<Gun, [number, number, number]>) {
    this.mate = mate;
    this.root = stage.add('friend', { visible: false });
    const hand = this.root.joint('handL');
    // The barrel lies along the hand, as the arm was made: held out to the side and down.
    for (const g of Object.keys(muzzles) as Gun[]) this.guns[g] = stage.add('gun-' + g, { parent: hand, x: 0.055, y: -0.08, z: 0.05, rx: 90, rz: 35, visible: false });
    this.flash = stage.add('halo', { face: 'viewer', parent: this.guns.pistol, y: 0.06, z: 0.5, visible: false });
    this.light = stage.add('halo', { face: 'viewer', parent: this.root.joint('lamp'), y: -0.2, scale: 2.4 });
    this.root.play('idle');
  }
  fired(): void { this.burst = 1; }
  update(dt: number, gun: Gun): void {
    const m = this.mate, { root } = this;
    root.visible = m.here;
    if (!m.here) return;
    root.x = m.x; root.z = m.z; root.ry = m.yaw;
    const step = m.walked - this.walked;
    this.walked = m.walked;
    if (dt > 0) this.speed += (step / dt - this.speed) * Math.min(1, dt * 8);
    const down = m.hp <= 0;
    if (down !== this.fallen) { this.fallen = down; root.speed = 1; root.play(down ? 'fall' : 'up', { loop: false, restart: true, fade: 0.1 }); }
    const busy = (root.clip === 'fall' || root.clip === 'up') && root.playing;
    if (!busy) {
      if (down) root.play('down', { fade: 0.2 });
      else if (m.helps) root.play('help', { fade: 0.3 });
      else if (this.speed > 0.4) { root.play('walk', { fade: 0.2 }); root.speed = Math.min(1.7, Math.max(0.6, this.speed / 3.4)); } else root.play('idle', { fade: 0.25 });
      if (root.clip !== 'walk') root.speed = 1;
    }
    this.burst = Math.max(0, this.burst - dt * 8);
    for (const g of Object.keys(this.guns) as Gun[]) this.guns[g].visible = m.armed && !down && g === gun;
    this.flash.visible = this.burst > 0 && m.armed;
    this.flash.scale(Math.max(0.05, Math.sqrt(this.burst)) * 1.4);
    this.light.visible = true;
  }
}
