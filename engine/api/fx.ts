// Middle engine API: effects module (version 0, under review)
//
// Particle effects with soft, glowing particles instead of plain dots: hits, explosions, sparks, smoke,
// dust, pick-ups, magic, splashes, leaves, confetti. A game uses a ready-made effect by name, changes
// its colour and size, or describes its own. Particles are reused, so phones stay fast.
//
// Call fx(ctx) once in a scene's `enter` and keep the result.

import type { Actor, Color, Ctx } from './core';

/** Start the module for the current scene. */
export function fx(ctx: Ctx, opts?: FxOpts): Fx {
  return ctx.use<Fx>('fx', opts);
}

export interface FxOpts {
  /** Most particles alive at once; when full, the oldest make room. Default 500. */
  limit?: number;
  /** Draw order of effects that do not say their own. Default 50, above ordinary actors. */
  layer?: number;
}

/** Shapes the engine draws itself. All are white and take the colour of the effect. */
export type Look = 'soft' | 'dot' | 'spark' | 'smoke' | 'star' | 'ring' | 'shard' | 'leaf' | 'drop' | 'paper';

/** One kind of particle. An effect is one of these or several together. */
export interface ParticleDef {
  /** A built-in shape. Default 'soft'. */
  look?: Look;
  /** The game's own particle picture (a name in assets.images) instead of a built-in shape. */
  image?: string;
  /** How many a burst makes: a number, or [least, most]. Default 12. An emitter ignores it and uses its rate. */
  count?: number | [number, number];
  /** Seconds a particle lives: a number, or [shortest, longest]. Default [0.4, 0.8]. */
  life?: number | [number, number];
  /** Starting speed in pixels per second: a number, or [slowest, fastest]. Default 0. */
  speed?: number | [number, number];
  /** Direction of flight in degrees (0 is right, 90 is up) and how wide the fan around it is. Default 90 and 360 (all round). */
  angle?: number;
  spread?: number;
  /** Particles start anywhere within this many pixels of the point. Default 0. */
  area?: number;
  /** Pull downwards in pixels per second squared; negative lets smoke rise. Default 0. */
  gravity?: number;
  /** How quickly a particle loses speed; 0 never, 3 is strong. Default 0. */
  drag?: number;
  /** Size in pixels from birth to death: a number, or [at birth, at death]. Default [24, 0]. */
  size?: number | [number, number];
  /** Each particle's size differs by up to this share, 0 to 1. Default 0.3. */
  sizeVary?: number;
  /** Sizes change evenly ('linear') or fast at first ('out', good for shock waves). Default 'linear'. */
  grow?: 'linear' | 'out';
  /** Colour, or the colours a particle goes through during its life. Default white. */
  color?: Color | Color[];
  /** Each particle takes one of the colours for its whole life instead of going through them (confetti, leaves). */
  pickColor?: boolean;
  /** How visible a particle is during its life, 0 to 1 each, evenly spaced. Default [1, 1, 0]. */
  alpha?: number[];
  /** Turning speed in degrees per second: a number, or [least, most]; the direction is random. Default 0. */
  spin?: number | [number, number];
  /** Starting angle: 'random', or 'flight' to point where the particle flies (sparks, drops). Default 'random' when it spins, else 0. */
  face?: 'random' | 'flight';
  /** Glow: particles add their light to what is behind them. Good for fire, sparks and magic on dark scenes. */
  glow?: boolean;
  /** Seconds before this kind appears, for effects in several steps. Default 0. */
  delay?: number;
}

/** Ready-made effects. */
export type EffectName =
  | 'hit' | 'explosion' | 'sparks' | 'smoke' | 'dust' | 'pickup' | 'magic' | 'splash' | 'leaves' | 'confetti' | 'win' | 'shockwave' | 'trail';

export type Effect = EffectName | ParticleDef | ParticleDef[];

/** Changes to an effect for one use. */
export interface Tune {
  /** Sizes, speeds and areas times this. Default 1. */
  scale?: number;
  /** Numbers of particles times this. Default 1. */
  amount?: number;
  /** Replaces the effect's colours (white parts such as a flash core keep theirs). */
  color?: Color | Color[];
  /** Turns the whole effect by this many degrees (a hit that sprays away from a wall). */
  angle?: number;
  /** Draw order for this use. */
  layer?: number;
  /** Turn the glow on or off for every part. Glow washes out on a bright background, so turn it off there. */
  glow?: boolean;
}

export interface Fx {
  /** Play an effect once at a point. */
  burst(effect: Effect, x: number, y: number, tune?: Tune): void;
  /** Keep making particles at a point, or behind an actor, until stopped. */
  emitter(effect: Effect, opts: EmitterOpts): Emitter;
  /** A trail behind an actor: emitter('trail', { follow: actor, ... }) in one call. It ends when the actor dies. */
  trail(actor: Actor, tune?: Tune & { effect?: Effect; rate?: number }): Emitter;
  /** The ready-made effect as data, to copy and change. */
  preset(name: EffectName): ParticleDef[];
  /** Particles alive now. */
  readonly count: number;
  /** Remove every particle and emitter at once. */
  clear(): void;
}

export interface EmitterOpts extends Tune {
  x?: number;
  y?: number;
  /** Stay on this actor; particles are left behind as it moves. The emitter ends when the actor dies. */
  follow?: Actor;
  /** Offset from the actor. */
  dx?: number;
  dy?: number;
  /** Particles per second for each kind in the effect. Default 30. */
  rate?: number;
}

export interface Emitter {
  x: number;
  y: number;
  /** Pause and resume without removing the emitter. */
  on: boolean;
  rate: number;
  /** Stop for good. Particles already flying finish their life. */
  stop(): void;
}

const FIRE = ['#fff6c8', '#ffd866', '#ff9838', '#d8452a', '#55353080'];

/** The ready-made effects. Pure data: a game may copy one and change it. */
export const EFFECTS: Record<EffectName, ParticleDef[]> = {
  // A blow landing: a short bright core and a few streaks.
  hit: [
    { look: 'soft', count: 1, life: 0.16, size: [46, 78], color: '#ffffff', alpha: [0.9, 0], glow: true },
    { look: 'spark', count: [6, 9], life: [0.16, 0.3], speed: [220, 460], drag: 4, size: [46, 14], color: ['#ffffff', '#ffe08a', '#ff9838'], face: 'flight', glow: true },
  ],
  explosion: [
    { look: 'soft', count: 1, life: 0.22, size: [90, 190], color: ['#ffffff', '#ffd866'], alpha: [1, 0], glow: true },
    { look: 'ring', count: 1, life: 0.42, size: [40, 300], grow: 'out', color: ['#fff0b0', '#ff9838'], alpha: [0.8, 0], sizeVary: 0, glow: true },
    { look: 'soft', count: [14, 18], life: [0.35, 0.7], speed: [60, 300], drag: 3, area: 14, size: [58, 12], color: FIRE, alpha: [1, 0.9, 0], glow: true },
    { look: 'spark', count: [10, 14], life: [0.4, 0.8], speed: [260, 560], drag: 2.2, gravity: 500, size: [40, 10], color: ['#ffffff', '#ffd866', '#ff7a2e'], face: 'flight', glow: true },
    { look: 'smoke', count: [6, 8], life: [0.9, 1.5], speed: [20, 90], drag: 1.5, gravity: -50, area: 22, size: [50, 130], color: ['#6a5a52', '#3c3836'], alpha: [0, 0.5, 0.3, 0], spin: [10, 50], delay: 0.08 },
  ],
  sparks: [
    { look: 'spark', count: [10, 16], life: [0.3, 0.7], speed: [160, 420], drag: 1.6, gravity: 700, size: [38, 9], color: ['#ffffff', '#ffe08a', '#ff8a30'], face: 'flight', glow: true },
  ],
  smoke: [
    { look: 'smoke', count: [5, 7], life: [1, 1.8], speed: [15, 60], angle: 90, spread: 70, drag: 0.8, gravity: -40, area: 10, size: [34, 110], color: ['#8d8d92', '#5b5b62'], alpha: [0, 0.55, 0.35, 0], spin: [8, 40] },
  ],
  // Feet touching the ground: two low puffs to the sides.
  dust: [
    { look: 'smoke', count: [5, 7], life: [0.35, 0.65], speed: [40, 150], angle: 90, spread: 170, drag: 4, gravity: -20, area: 8, size: [18, 46], color: '#d9ceb8', alpha: [0.7, 0.45, 0], spin: [10, 60] },
  ],
  pickup: [
    { look: 'ring', count: 1, life: 0.35, size: [20, 110], grow: 'out', color: '#fff3a8', alpha: [0.8, 0], sizeVary: 0, glow: true },
    { look: 'star', count: [6, 8], life: [0.35, 0.65], speed: [80, 220], drag: 3, gravity: -120, size: [26, 0], color: ['#ffffff', '#ffe46a'], spin: [60, 200], glow: true },
  ],
  magic: [
    { look: 'soft', count: 1, life: 0.3, size: [60, 130], color: '#c9a8ff', alpha: [0.7, 0], glow: true },
    { look: 'star', count: [10, 14], life: [0.6, 1.1], speed: [30, 150], drag: 2, gravity: -90, area: 18, size: [24, 0], color: ['#ffffff', '#c9a8ff', '#7ad7ff'], spin: [40, 160], glow: true },
    { look: 'soft', count: [8, 10], life: [0.5, 0.9], speed: [20, 90], drag: 1.5, gravity: -60, area: 24, size: [16, 0], color: ['#e8dcff', '#9a7cff'], glow: true },
  ],
  splash: [
    { look: 'drop', count: [10, 14], life: [0.4, 0.75], speed: [180, 420], angle: 90, spread: 80, gravity: 1100, size: [16, 8], color: ['#e8f8ff', '#7cc8f0'], alpha: [0.95, 0.9, 0], face: 'flight' },
    { look: 'ring', count: 1, life: 0.45, size: [16, 120], grow: 'out', color: '#d8f2ff', alpha: [0.6, 0], sizeVary: 0 },
  ],
  leaves: [
    { look: 'leaf', count: [6, 9], life: [1.2, 2.2], speed: [40, 140], angle: 90, spread: 200, drag: 1.6, gravity: 110, area: 20, size: [22, 18], color: ['#7fb65a', '#a9c94f', '#e0a83c', '#c9673a'], pickColor: true, alpha: [1, 1, 1, 0], spin: [60, 220] },
  ],
  confetti: [
    { look: 'paper', count: [26, 34], life: [1.4, 2.4], speed: [260, 620], angle: 90, spread: 80, drag: 1.8, gravity: 420, size: [15, 13], color: ['#ff5f6d', '#ffc371', '#47d6a0', '#4fa8ff', '#c77dff', '#ffe66d'], pickColor: true, alpha: [1, 1, 1, 0], spin: [200, 620] },
  ],
  // Level cleared: confetti from below with a few slow stars.
  win: [
    { look: 'paper', count: [40, 50], life: [1.8, 2.8], speed: [320, 760], angle: 90, spread: 100, drag: 1.6, gravity: 420, area: 60, size: [16, 14], color: ['#ff5f6d', '#ffc371', '#47d6a0', '#4fa8ff', '#c77dff', '#ffe66d'], pickColor: true, alpha: [1, 1, 1, 0], spin: [200, 620] },
    { look: 'star', count: [10, 12], life: [1, 1.6], speed: [120, 380], angle: 90, spread: 120, drag: 1.8, gravity: 60, size: [34, 0], color: ['#ffffff', '#ffe46a'], spin: [40, 160], glow: true, delay: 0.1 },
  ],
  shockwave: [
    { look: 'ring', count: 1, life: 0.5, size: [30, 340], grow: 'out', color: '#ffffff', alpha: [0.75, 0], sizeVary: 0, glow: true },
  ],
  // What an emitter leaves behind a moving thing.
  trail: [
    { look: 'soft', count: 1, life: [0.25, 0.45], size: [22, 3], sizeVary: 0.1, color: ['#ffffff', '#9ad8ff'], alpha: [0.8, 0], glow: true },
  ],
};
