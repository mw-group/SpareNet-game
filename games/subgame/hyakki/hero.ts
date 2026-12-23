// One hero of the night: where they are, what they have learnt, and what belongs to them on the screen.
import type { Actor, Ctx } from '../../../engine/api/core';
import type { Bar } from '../../../engine/api/skin';
import { Figure, HIDDEN, LAYER, PAL, picture, small, type UpId } from './kit';

export class Hero {
  x = 0; y = 0; vx = 0; vy = 0;
  flip = 1;
  walk = 0;
  hp = 100;
  safe = 0;
  up: Record<UpId, number> = { ofuda: 1, haste: 0, power: 0, pierce: 0, barrier: 0, shiki: 0, thunder: 0, bell: 0, sandal: 0, sake: 0, peach: 0 };
  /** The throw: where the arm points now, seconds since the last charm left the hand, and the way it was thrown. */
  arm = -40;
  thrown = 9;
  aim = 0;
  boost = 0;
  away = false;
  stepTimer = 0;
  shotTimer = 0.4;
  auraTimer = 0;
  boltTimer = 1;
  bellTimer = 1;
  tailTimer = 0;
  shikis: Figure[] = [];
  fig: Figure;
  shade: Actor;
  aura: Actor;
  glow: Actor;
  guard: Actor;
  hpBar: Bar;
  padRing: Actor;
  padKnob: Actor;
  /** Where the finger came down, and where it is now, from the middle of the screen. */
  pad: { x: number; y: number } | null = null;
  tip = { x: 0, y: 0 };
  finger = -1;
  // For two only.
  kills = 0;
  down = false;
  /** Out of the night for good, or silent for a while. */
  gone = false;
  asleep = false;
  /** How far a fallen hero has been helped up, 0 to 1. */
  help = 0;
  /** What the other page told last. */
  told: { x: number; y: number; vx: number; vy: number; age: number } | null = null;

  /** `mine` is false for a hero whose player sits at another machine. */
  constructor(ctx: Ctx, readonly seat: number, readonly mine: boolean) {
    const w = ctx.world;
    this.shade = w.spawn({ x: 0, y: 0, ...picture('shadow', 0.86), layer: LAYER.shadow });
    // Drawn at radius 100 and scaled to the real size.
    this.aura = w.spawn({ x: 0, y: 0, ...picture('sigil'), layer: LAYER.aura });
    this.aura.visible = false;
    this.fig = new Figure(ctx, seat ? 'hero2' : 'hero', LAYER.hero + seat * 0.1, 'hero');
    this.glow = w.spawn({ x: 0, y: 0, ...picture('fire'), layer: LAYER.hero + 0.5 });
    this.guard = w.spawn({ x: 0, y: 0, ...picture('jade', 0.62), layer: LAYER.shadow + 0.6 });
    this.guard.alpha = 0;
    this.hpBar = small.bar({ x: 0, y: 0, width: 62, height: 11, value: 1, color: seat ? '#4fc3d9' : PAL.hp, layer: LAYER.hero + 1 });
    this.padRing = w.spawn({ x: HIDDEN, y: 0, ...picture('w-enso'), layer: LAYER.hud - 2 });
    this.padKnob = w.spawn({ x: HIDDEN, y: 0, shape: { kind: 'circle', radius: 22, color: '#fff2d266' }, layer: LAYER.hud - 1 });
    this.padRing.alpha = 0.35;
  }

  get maxHp(): number { return 100 + this.up.sake * 20; }
  get power(): number { return 1 + this.up.power * 0.22; }
  get speed(): number { return 185 * (1 + this.up.sandal * 0.1) * (this.boost > 0 ? 1.35 : 1); }
  get reach(): number { return 78 + this.up.bell * 48; }
  get auraSize(): number { return 82 + this.up.barrier * 13; }
  /** Can fight, be chased and help the other up. */
  get stands(): boolean { return !this.down && !this.gone && !this.asleep; }
  showPad(on: boolean): void { this.padRing.visible = this.padKnob.visible = on; }
  hide(): void {
    this.fig.show(false);
    this.shade.x = this.glow.x = this.guard.x = this.aura.x = HIDDEN;
    this.hpBar.actor.visible = false;
    for (const s of this.shikis) s.show(false);
    this.showPad(false);
  }
}
