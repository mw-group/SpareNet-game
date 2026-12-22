// Middle engine API: a 3D stage behind the flat picture (type module)
//
// For games seen in depth: endless runners, flights, tunnels. The stage draws solid models built
// from simple parts; actors, texts and touch controls of the core are drawn on top of it, so the
// score, menus and dialogs stay on ctx.ui and ctx.world as in every other game.
//
// Units are free (one unit is about one metre). x is right, y is up, z is forward, away from the
// player. Angles are in degrees: rx tips forward (the top goes away from the player), ry turns right,
// rz leans left (counter-clockwise on the screen, like the core's angles). They are applied in the
// order rx, rz, ry.
//
// Light is computed once when a model is made and stored in its corners, so any number of parts
// costs one draw call per placed model. A turning model keeps its light side; that suits the flat
// toy look this module is meant for, and it runs on old phones. Haze is worked out at the corners
// too: build long floors and seas from several parts, or the haze of the far end colours all of it.

import type { Color, Ctx, Vec2 } from './core';

export interface Vec3 { x: number; y: number; z: number }

/** Common to all parts of a model. */
interface PartBase {
  /** Centre of the part. Default 0, 0, 0. */
  at?: [number, number, number];
  /** Rotation in degrees around x, y and z, with the directions and the order given above. */
  turn?: [number, number, number];
  color: Color;
  /** Not lit: keeps its full colour, for lamps, windows and signs. */
  bright?: boolean;
}
export type Part =
  | (PartBase & {
      kind: 'box'; size: [number, number, number];
      /** Cut the edges by this much, for a softer toy look. */
      bevel?: number;
      /** Second colour at the bottom; the sides fade between the two. */
      bottom?: Color;
    })
  /** Stands along y. Different radii make a cone or a truncated cone. `sides` defaults to 12. */
  | (PartBase & { kind: 'cylinder'; radius: number; top?: number; height: number; sides?: number; smooth?: boolean })
  /** `scale` squeezes it along the axes. `detail` is the number of rings, default 8. */
  | (PartBase & { kind: 'sphere'; radius: number; scale?: [number, number, number]; detail?: number; smooth?: boolean })
  /** Lies flat around y. */
  | (PartBase & { kind: 'ring'; radius: number; thick: number; sides?: number; /** Degrees of the circle that are drawn, default 360. */ arc?: number })
  /** A flat outline in x and y (corners in order, any direction, no holes) made `depth` thick along z. */
  | (PartBase & { kind: 'plate'; points: [number, number][]; depth: number });

/** How a model is painted. */
export type Paint =
  /** Solid. The default. */
  | 'solid'
  /** Solid, but not changed by the tint of the mood: things that give light. */
  | 'shine'
  /** See-through where the colour has an alpha below ff ('#rrggbbaa'). */
  | 'clear'
  /** Adds light to what is behind it: beams, sparks, halos. */
  | 'glow';

/** The look of the surroundings. It can change while the game runs. */
export interface Mood {
  /** Colours of the sky: overhead, at the horizon and below it. */
  sky: { top: Color; horizon: Color; bottom: Color };
  /** Distance haze in one colour, from `near` (none) to `far` (full). Things beyond `far` can come and go unseen. */
  fog?: { color: Color; near: number; far: number };
  /** Colour that every 'solid' and 'clear' model is multiplied by, for dusk or night. Default white, no change. */
  tint?: Color;
}

export interface Stage3DOptions extends Mood {
  /** Direction the light travels, its strength on the lit side and the strength everywhere (0 to 1). */
  light?: { dir: [number, number, number]; sun?: number; ambient?: number };
}

export interface Stage3D {
  readonly view: View3D;
  /** Change the surroundings, at once or fading over some seconds. Haze can fade but not be added or taken away. */
  mood(next: Mood, seconds?: number): void;
  /** Build a model and give it a name. A name that already exists in this scene is left as it is. */
  model(name: string, parts: Part[], paint?: Paint): void;
  /** Place a model. Without a name the thing is an empty joint that carries others. */
  add(model: string | null, def?: ThingDef): Thing;
  /** Where a point of the stage appears on the screen, in the core's coordinates; null when it is behind the viewer. */
  toScreen(x: number, y: number, z: number): Vec2 | null;
}

/** The viewer. */
export interface View3D {
  /** Stand at `eye` and look at `target`. */
  look(eye: Vec3, target: Vec3): void;
  /** Vertical angle of view in degrees, default 60. */
  fov: number;
  /** Lean of the picture in degrees. */
  roll: number;
  shake(strength: number, seconds: number): void;
}

export interface ThingDef {
  x?: number; y?: number; z?: number;
  rx?: number; ry?: number; rz?: number;
  scale?: number;
  /** Moves, turns and hides together with this thing; its own position is then relative to it. */
  parent?: Thing;
  visible?: boolean;
}
export interface Thing {
  x: number; y: number; z: number;
  rx: number; ry: number; rz: number;
  /** Set the size: one number, or each axis on its own. */
  scale(x: number, y?: number, z?: number): void;
  visible: boolean;
  /** Show another model in the same place. */
  model(name: string): void;
  /** Take it off the stage, with everything it carries. Reuse things that come and go often instead. */
  remove(): void;
}

/** Entry: call once in a scene's enter, `const stage = stage3d(ctx, { sky: ... })`. It is removed with the scene. */
export function stage3d(ctx: Ctx, opts: Stage3DOptions): Stage3D {
  return ctx.use<Stage3D>('stage3d', opts);
}
