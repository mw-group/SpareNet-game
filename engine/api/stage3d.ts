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
  | (PartBase & { kind: 'plate'; points: [number, number][]; depth: number })
  /**
   * A model made in Blender (a name in assets.models) worked into this model as it stands in its rest pose:
   * furniture, rocks, props. It takes the sun and the lamps of the model like every other part, so a room with a
   * hundred pieces is still one draw call. Its colours are the corner colours of the file times its materials'
   * base colours, times `color` if given. Parts whose material name ends in _shine are not lit, like `bright`.
   * Pictures and bones of the file are not used here; place a model that needs them with stage.add(name).
   */
  | {
      kind: 'glb'; name: string;
      at?: [number, number, number];
      turn?: [number, number, number];
      /** Size: one number, or each axis on its own. Default 1. */
      scale?: number | [number, number, number];
      color?: Color;
      bright?: boolean;
    };

/** How a model is painted. */
export type Paint =
  /** Solid. The default. */
  | 'solid'
  /** Solid, but not changed by the tint of the mood: things that give light. */
  | 'shine'
  /** See-through where the colour has an alpha below ff ('#rrggbbaa'). */
  | 'clear'
  /** Adds light to what is behind it: beams, sparks, halos. */
  | 'glow'
  /** Solid, with the see-through parts of its picture cut out sharply: cards, fences, leaves. Unlike 'clear' it hides what is behind it correctly. */
  | 'cut';

/** A lamp that is part of a model: its light is worked out once, at the corners, when the model is built. */
export interface Lamp {
  /** Where it hangs, in the model's own space (the same as the parts' `at`). */
  at: [number, number, number];
  color: Color;
  /** How far the light reaches, in units. */
  radius: number;
  /** Strength next to the lamp. Default 1. */
  power?: number;
}

/** How a model looks, beyond its parts. */
export interface ModelLook {
  paint?: Paint;
  /**
   * Draw the back of every face too. For thin things made of single sheets (cloth, leaves, a broken wall seen from
   * both sides) whose backs would otherwise be holes. The back is lit as the front is. Costs no extra draws or
   * triangles, but closed shapes gain nothing from it: leave it off for them. Default false.
   */
  twoSided?: boolean;
  /**
   * A picture (a name in assets.images) laid over every face and repeated. It is multiplied by the part's colour
   * and its light, so a white part shows the picture as it is. Flat faces carry it without stretching; faces that
   * touch continue each other's pattern. Use one model per picture.
   */
  image?: string;
  /** Size in units of one repeat of the picture: one number, or [across, up]. Default 1. */
  tile?: number | [number, number];
  /**
   * How the picture gets onto the faces. 'lay' (default): laid flat over every face, as described above. 'file': the
   * picture is a sheet the glb parts are painted for, and their corners keep the picture coordinates of the file, so
   * that many different things with one sheet are still one model and one draw. Corners that have none (files with
   * corner colours only, built shapes) take the sheet's upper left corner: leave 8 x 8 white pixels there. Such a
   * sheet may be up to 2048 pixels wide and high (powers of two), and `tile` means nothing for it. Pictures inside
   * the glb files themselves are still not used by built models.
   */
  fit?: 'lay' | 'file';
  /**
   * Open ground painted with four repeating pictures that run into each other, in one draw. Needs effects: ['ground']
   * in the game's assets. `images` are names in assets.images for grass, earth, rock and sand (or whatever a land has
   * instead), square, powers of two, with a middle tone of 128 grey: they only make the corner colours lighter and
   * darker. `tile` is the size of one repeat in units, one number or one for each picture; a size that divides the
   * distance between neighbouring pieces of ground. How much of each lies on a corner comes from the glb file:
   * earth and rock in its picture coordinates, sand in the fourth number of its corner colour, grass is the rest.
   * Its normals must be the real ones: steep faces take the picture from the side.
   */
  ground?: { images: [string, string, string, string]; tile?: number | [number, number, number, number] };
  /**
   * Makes the flat faces of this model look carved, without one more triangle (parallax occlusion mapping). Needs
   * effects: ['relief'] in the game's assets, an `image` laid flat ('lay', the default) and a square `tile`.
   * `height` is a name in assets.images: a grey picture as large as `image` that repeats with it, white where the
   * surface is highest, black where it is deepest. `depth` is how deep black lies, in units (default 0.05); keep it
   * small, a few centimetres of joints and dents, not steps. `reach` is the distance in units at which the face is
   * flat again; it is fully carved up to half of it (default 12). `steps` is the longest walk along the line of sight
   * per pixel, 4 to 32 (default 16): more is smoother at flat angles and costs more; 0 draws the face flat.
   * `shade` darkens what lies deep, 0 to 1 (default 0): it is what lets the eye read the dents of a worn face. The light stays the one worked out when the model was
   * built. Edges do not change: where a carved floor meets a wall or ends, it still ends in a straight line.
   * Costs a good deal more per pixel than a plain picture: use it for ground near the viewer, not for everything.
   */
  relief?: {
    height: string; depth?: number; reach?: number; steps?: number; shade?: number;
    /**
     * A sample, not yet for games: the stage's light is reckoned anew for every dot from the way the carved land
     * looks there (taken from `height`, no further picture), so dents and joints catch the sun and the torches.
     * `strength` exaggerates the slopes (default 1), `bands` lays the light in that many flat tones (0: smooth),
     * `soften` takes out the picture's own broad light and dark, 0 to 1. No gleam, no shadows.
     * `lamps: true` does all this only where a torch reaches (the stage needs `torches`); the rest is painted as without `bump`.
     */
    bump?: { strength?: number; bands?: number; soften?: number; lamps?: boolean };
  };
  lamps?: Lamp[];
  /**
   * Cut large faces into pieces no longer than this many units. Lamp light and haze are worked out at the
   * corners only, so a long wall needs corners where the light falls: 1 to 2 is usual with lamps.
   */
  cut?: number;
}

/** A flat picture standing in the stage: a character, a plant, a sign, a puff of smoke. */
export interface CardDef {
  /** A name in assets.images, or in assets.sheets together with `frame`. */
  image: string;
  /** Which frame of the sheet, counted from 0. Make one card per frame and switch with thing.model(name). */
  frame?: number;
  /** Height in units. The width follows from the picture unless given. */
  height: number;
  width?: number;
  /** Where the thing's position is on the card: at its foot (default, for things that stand) or in its middle. */
  origin?: 'foot' | 'middle';
  /** 'cut' (default): sharp outline, hides and is hidden correctly. 'clear': soft see-through. 'glow': adds light. */
  paint?: 'cut' | 'clear' | 'glow';
  /** Multiplies the picture. Default white. */
  color?: Color;
}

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
  /**
   * Let this stage carry torches (see `torch`). It needs `effects: ['lit']` in the game's assets. Without it nothing
   * changes: a stage that does not ask is painted exactly as before, at the same cost.
   * With `'near'` only the models a torch reaches are painted the torches' way and the others as on a stage without
   * torches, which is cheaper where the land is built of many pieces; figures from files are always painted the torches' way.
   */
  torches?: boolean | 'near';
  /**
   * How many of the screen's dots the 3D picture is painted with along each side, 0.3 to 1 (default 1: all of them).
   * Less is painted smaller and stretched over the same place, which spares the graphics card on screens with very
   * many dots; texts, buttons and everything of the 2D world stay as sharp as ever. Not while the picture is split.
   */
  dots?: number;
}

/** A small light that falls on the surfaces near it. */
export interface TorchDef {
  at: Vec3;
  /** How far it reaches, in units: full at the torch, nothing from here on, soft in between. */
  radius: number;
  /** Its colour, default white. Surfaces are multiplied by one plus colour times power, so ink stays ink. */
  color?: Color;
  /** Its strength, default 1: a white torch of power 1 doubles the brightness right at it. */
  power?: number;
}

export interface Torch {
  /** Carry it somewhere else, every frame if need be. */
  move(at: Vec3): void;
  /** Change its reach, colour or strength. */
  set(next: { radius?: number; color?: Color; power?: number }): void;
  remove(): void;
}

export interface Stage3D {
  /** The first viewer; the same as views[0]. */
  readonly view: View3D;
  /**
   * Two players at one device: the screen is cut in two and each half shows the same stage through its own viewer.
   * 'columns' puts views[0] left and views[1] right, 'rows' puts views[0] on top; 'none' goes back to one picture.
   * Everything is drawn twice, so keep the stage lighter than for one viewer.
   */
  split(how: 'none' | 'rows' | 'columns'): void;
  /** One viewer, or two while the screen is split. */
  readonly views: readonly View3D[];
  /** Change the surroundings, at once or fading over some seconds. Haze can fade but not be added or taken away. */
  mood(next: Mood, seconds?: number): void;
  /** Build a model and give it a name. A name that already exists in this scene is left as it is. */
  model(name: string, parts: Part[], look?: Paint | ModelLook): void;
  /**
   * Give a model's memory back while the scene goes on: a name built with model() or card(), or a file of
   * assets.models (what its placed copies share). For large lands that are built and left piece by piece.
   * Remove every thing that shows the model first; with one still standing this throws. The name is free again
   * afterwards: model() may build it anew, a file is prepared again when it is next placed.
   * The file's own data stays loaded; `ctx.release([name])` lets that go as well.
   */
  drop(name: string): void;
  /** Make a flat picture a model. Place it with add(name, { face: 'upright' }) to have it turn towards the viewer. */
  card(name: string, def: CardDef): void;
  /**
   * Place a model: one built with model() or card(), or one made in Blender (a name in assets.models).
   * Without a name the thing is an empty joint that carries others.
   */
  add(model: string | null, def?: ThingDef): Thing;
  /**
   * Where a point of the stage appears on the screen, in the core's coordinates; null when it is behind the viewer.
   * With a split screen `view` says through which viewer (0 or 1); the point lies in that viewer's half.
   */
  toScreen(x: number, y: number, z: number, view?: number): Vec2 | null;
  /**
   * A light that lies on walls, floors and figures themselves, worked out for every dot from its distance to the
   * torch: a lamp on a wall, a faint light the hero carries. Nothing shining stands in the room, so nothing is cut
   * in half by a wall. At most four at a time; the stage must have been made with `torches: true`.
   * There are no shadows: a torch also lights what stands behind a thin wall, except faces that look away from it
   * (built models; figures and cards take the light from every side). 'shine' and 'glow' models and painted
   * `ground` are not changed by torches; `relief` is.
   */
  torch(def: TorchDef): Torch;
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
  /**
   * (With a split screen there are two viewers: the thing then turns towards the middle between them.)
   * Keeps turning towards the viewer: 'upright' only round its own upright axis (characters, trees), 'viewer'
   * fully (sparks, halos). Its own rx, ry and rz are then not used.
   */
  face?: 'upright' | 'viewer';
  /**
   * Hangs on the viewer, like a weapon in the hand: x is to the right of the view, y up, z ahead of the eye.
   * It is drawn over everything else of the stage, so it never sinks into a wall however close the viewer stands.
   */
  held?: boolean;
  /**
   * Clothes: a model from a file whose parts hang on bones, put on a figure from another file that has bones of the same
   * names, standing alike at rest. It hangs on that figure's bones and so goes with every clip, fade and `feet` of it, in the
   * same picture; it moves, hides and leaves the stage with the figure (`parent` is not used), and can be taken off alone with
   * remove(). It has no clips and no bones of its own: only show() of its parts, and `visible`. Whoever changes clothes shows
   * the new ones and hides the old ones in the same frame.
   */
  on?: Thing;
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

  // The rest is for models made in Blender (assets.models). On other things `clips` is empty and the calls throw.

  /** The names of the model's clips, as its actions are named in Blender. */
  readonly clips: string[];
  /**
   * Run a clip. Asking for the clip that is already running changes nothing (unless `restart`), so a game can
   * simply say every frame what the figure does.
   */
  play(clip: string, opts?: PlayOptions): void;
  /**
   * Take the clips of another loaded model (assets.models) as well, so that a figure's motions can come in more
   * than one file: the first small, the rest once the game runs. Both files must have the same objects and bones
   * in the same order, else it throws and says which one differs. A clip whose name is known already is replaced;
   * the one that is running runs on. All figures placed from the same model share their clips, those placed later too.
   * Afterwards the other file may be released.
   */
  learn(model: string): void;
  /** The clip that is running or ran last; '' before the first. */
  readonly clip: string;
  /** False once a clip that does not repeat has reached its end; the figure keeps its last pose. */
  readonly playing: boolean;
  /** Seconds into the clip. */
  time: number;
  /** Speed of the clip: 1 as made in Blender, 2 twice as fast, 0 stands still. */
  speed: number;
  /**
   * An empty thing that follows a bone (or any other object of the file), to carry what the figure holds or
   * wears: `stage.add('torch', { parent: figure.joint('handR') })`.
   *
   * `axes` says which way x, y and z of what hangs there point. 'bone' (the default) takes the bone's own
   * directions: in Blender a bone's y runs along the bone, so on a slanted arm everything hangs slanted.
   * 'figure' takes the figure's directions while it stands in its resting pose (up is up, forward is
   * forward, whatever way the bone lies) and from there follows every turn of the bone: a sword made
   * upright is placed with plain numbers, `stage.add('sword', { parent: figure.joint('handR', 'figure') })`.
   * The size of a bone is passed on in both.
   */
  joint(bone: string, axes?: 'bone' | 'figure'): Thing;
  /** Show or hide one mesh object of the file by its Blender name: a helmet, a shell, a second weapon. */
  show(part: string, on: boolean): void;
  /**
   * Feet that stand on what is really under them: on stairs and slopes the legs are bent after every pose, so that no
   * foot goes into a step or hangs beside it. Clips are made for flat ground, and there nothing changes. Off until it is
   * called; null switches it off again. Costs a few turns of bones a figure and picture: for the hero, not for a crowd.
   */
  feet(plan: FeetPlan | null): void;
}

/** Thing.feet: which bones the legs are and where the ground is. */
export interface FeetPlan {
  /** The bones of each leg from above: thigh, shin, foot, as they are named in Blender. */
  legs: [thigh: string, shin: string, foot: string][];
  /** The bone that carries the whole body. It goes down a little when one foot stands lower than the figure. */
  hips: string;
  /**
   * How high the ground is at this place, asked for each foot in every picture. null: no ground that counts (in the air,
   * on a ladder, lying): the leg eases back to what the clip says.
   */
  floor(x: number, z: number): number | null;
  /** How high the foot bone stands over the sole, default 0.08. */
  sole?: number;
  /** A foot is moved up or down at most so far, default 0.45. Who runs up steep slopes with long steps needs more, about 0.8. */
  reach?: number;
  /** The hips go down at most so far, default 0.08. */
  sink?: number;
}

export interface PlayOptions {
  /** Start again at the end. Default true; say false for a blow, a fall, a death. */
  loop?: boolean;
  /** Seconds to pass from the pose the figure is in to the new clip. Default 0.15; 0 changes at once. */
  fade?: number;
  /**
   * With true the clip that was playing runs on while the fade lasts, and the fade is eased at both ends: for figures
   * that change clips in full motion (dance steps, walk to run), which otherwise stand still for the moment of the fade.
   * Default false: the fade starts from the pose the figure is frozen in.
   */
  flow?: boolean;
  /** Speed of the clip, see Thing.speed. Default 1. */
  speed?: number;
  /** Called once when a clip that does not repeat reaches its end. */
  then?: () => void;
  /** Start from the beginning even when this clip is already running. */
  restart?: boolean;
}

/** Entry: call once in a scene's enter, `const stage = stage3d(ctx, { sky: ... })`. It is removed with the scene. */
export function stage3d(ctx: Ctx, opts: Stage3DOptions): Stage3D {
  return ctx.use<Stage3D>('stage3d', opts);
}
