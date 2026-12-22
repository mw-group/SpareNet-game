// Middle engine API: skin module (version 0, under review)
//
// Buttons, panels and bars that look made, not flat: a colour running from light to dark, a thick lower
// edge the button sinks into when pressed, a soft gloss, a border and a shadow. They are drawn by the
// engine from a few numbers, or come from the game's own pictures cut in nine parts so corners never stretch.
// One style set per game: change it in one place and every button changes.
//
// Call skin(ctx, style) once in a scene's `enter` and keep the result.

import type { Actor, Color, Ctx, TextDef } from './core';

/** Start the module for the current scene. `style` is a ready-made set (SKINS.candy ...) or the game's own. */
export function skin(ctx: Ctx, style?: SkinStyle): Skin {
  return ctx.use<Skin>('skin', style);
}

/** How the body of a button, a panel or a bar is drawn. */
export interface Face {
  /** Main colour. With `color2` the body runs from `color` at the top to `color2` at the bottom; without it the lower colour is a little darker by itself. */
  color?: Color;
  color2?: Color;
  /** Corner radius in pixels. Default 14. A radius of half the height gives a pill. */
  radius?: number;
  border?: { color: Color; width: number };
  /** Height of the thick lower edge in pixels. A button sinks into it when pressed. Default 0 for panels, 6 for buttons. */
  edge?: number;
  /** Colour of the lower edge. By default a darker shade of the main colour. */
  edgeColor?: Color;
  /** Light on the upper half, 0 (none) to 1 (strong). Default 0.25 for buttons, 0 for panels. */
  gloss?: number;
  /** A fine light line inside the top, 0 to 1. Default 0.5. */
  highlight?: number;
  /** Shadow under the whole thing. `dy` is how far below in pixels. */
  shadow?: { color: Color; dy?: number; blur?: number };
  /**
   * The game's own picture instead (a name in assets.images), cut in nine parts: the corners keep their size,
   * the sides stretch one way, the middle both ways. `inset` is how far the corners reach into the picture,
   * in picture pixels: one number, or [left, top, right, bottom]. `scale` shows a picture made larger for sharp
   * screens at its intended size (0.5 for a picture drawn at double size).
   */
  image?: string;
  inset?: number | [number, number, number, number];
  scale?: number;
}

export interface ButtonStyle extends Face {
  /** The label: font, size, colour, outline, shadow, gradient. `text` itself comes from the button. */
  text?: Partial<Omit<TextDef, 'text'>>;
  /** What a press looks like. 'sink' (default with an edge) moves the button down into its edge, 'shrink' makes it a little smaller, 'none' nothing. */
  press?: 'sink' | 'shrink' | 'none';
  /** Pictures for the pressed and the disabled button when `image` is used. Without them the normal picture is darkened or greyed. */
  pressedImage?: string;
  disabledImage?: string;
  /** A sound (a name in assets.sounds) played on every tap. */
  sound?: string;
}

/** The look of one game. */
export interface SkinStyle {
  /** Font for all labels (a name in assets.fonts) unless a style names its own. */
  font?: string;
  /** The ordinary button, and other kinds by name ('primary', 'danger', 'small' ...). A named kind starts from the ordinary one. */
  button?: ButtonStyle;
  buttons?: Record<string, ButtonStyle>;
  panel?: Face;
  panels?: Record<string, Face>;
  /**
   * The engine's own dialog (ctx.ui.dialog, used for pause and confirm windows) wears the skin by itself: `panel`
   * (or the panel kind named 'dialog' if there is one), its first button as the kind 'primary' if there is one,
   * the other buttons ordinary, all in `font`. Here the title and the message get their text style.
   */
  dialog?: { title?: Partial<Omit<TextDef, 'text'>>; text?: Partial<Omit<TextDef, 'text'>> };
  /**
   * The on-screen touch controls of phones (the stick and the round buttons the engine draws for the game's actions).
   * With a skin they are dressed by themselves from the ordinary button; here they get a look of their own.
   */
  controls?: TouchStyle;
  /** A progress or health bar: the trough and what fills it. */
  bar?: { back?: Face; fill?: Face; padding?: number };
}

/** One round touch button. Drawn as a circle from the numbers of `Face` (`radius` is not used), or from `image`, stretched to the circle's square. */
export interface TouchButtonStyle extends ButtonStyle {
  /** A picture (a name in assets.images) in the middle instead of the label. `iconSize` is its height in pixels; default 55% of the button. */
  icon?: string;
  iconSize?: number;
  /** The word on the button instead of the action's own label: one text, or one per language ({ ja, en, zh }; falls back to en, then the first). */
  label?: string | Record<string, string>;
}

export interface TouchStyle {
  /** Every round button, and changes per action name ('jump', 'fire' ...). */
  button?: TouchButtonStyle;
  buttons?: Record<string, TouchButtonStyle>;
  /** The stick: the ring it moves in and the knob under the thumb. */
  stick?: { base?: Face; knob?: Face };
  /** How solid the controls are, 0 to 1. Default 0.9. */
  alpha?: number;
}

export interface ButtonDef {
  x: number;
  y: number;
  width: number;
  height: number;
  label?: string;
  /** A picture (a name in assets.images) left of the label, or alone in the middle. `iconSize` is its height in pixels; default 55% of the button. */
  icon?: string;
  iconSize?: number;
  /** A named kind from the style set, or changes to the ordinary button for this one. */
  style?: string | ButtonStyle;
  layer?: number;
  tags?: string[];
  /** Called when the finger or mouse is let go on the button. */
  onTap: () => void;
  disabled?: boolean;
}

export interface Button {
  readonly actor: Actor;
  label: string;
  /** A disabled button is grey and does not react. */
  disabled: boolean;
  visible: boolean;
  remove(): void;
}

export interface Bar {
  readonly actor: Actor;
  /** 0 to 1. */
  value: number;
  remove(): void;
}

export interface Skin {
  button(def: ButtonDef): Button;
  /** A panel is an ordinary actor: move it, fade it, kill it. */
  panel(def: { x: number; y: number; width: number; height: number; style?: string | Face; layer?: number; tags?: string[] }): Actor;
  bar(def: { x: number; y: number; width: number; height: number; value: number; color?: Color; layer?: number }): Bar;
  /** The style set in use. */
  readonly style: SkinStyle;
}

const INK = '#2a2433';

/** Ready-made style sets, as a start. Pure data: copy one and change it. */
export const SKINS: Record<'candy' | 'wood' | 'paper' | 'night' | 'neon' | 'stone', SkinStyle> = {
  // Round, glossy, bright: casual and puzzle games.
  candy: {
    button: { color: '#ff8a5c', color2: '#f0563f', radius: 22, edge: 7, edgeColor: '#b93a2c', gloss: 0.35, border: { color: '#ffffff', width: 3 }, shadow: { color: '#00000040', dy: 5, blur: 8 }, text: { size: 28, color: '#ffffff', bold: true, outline: { color: '#a8321f', width: 3 } } },
    buttons: {
      primary: { color: '#5cc8ff', color2: '#2f8fe8', edgeColor: '#1f62ad', text: { outline: { color: '#1b5a9e', width: 3 } } },
      ok: { color: '#7ddc5a', color2: '#3fae3c', edgeColor: '#2b7d2e', text: { outline: { color: '#27732a', width: 3 } } },
      quiet: { color: '#ffffff', color2: '#e6e2f0', edgeColor: '#b6b0c8', border: { color: '#ffffff', width: 3 }, text: { color: '#5a5470', outline: undefined } },
    },
    panel: { color: '#fffaf2', color2: '#ffeeda', radius: 28, border: { color: '#ffffff', width: 5 }, edge: 8, edgeColor: '#e2c49c', shadow: { color: '#00000050', dy: 8, blur: 16 } },
    dialog: { title: { color: '#b93a2c', bold: true }, text: { color: '#7a6a5c' } },
    bar: { back: { color: '#00000055', radius: 12 }, fill: { color: '#ffd84a', color2: '#ff9d2e', radius: 10, gloss: 0.4 }, padding: 3 },
  },
  // Warm boards and brass: card, board and craft games.
  wood: {
    button: { color: '#c98a4b', color2: '#a5652f', radius: 12, edge: 6, edgeColor: '#6f3f1c', gloss: 0.15, border: { color: '#5a3216', width: 3 }, shadow: { color: '#00000050', dy: 4, blur: 6 }, text: { size: 26, color: '#fff3d6', bold: true, shadow: { color: '#5a321680', dy: -2 } } },
    buttons: {
      primary: { color: '#e0b04a', color2: '#c48a26', edgeColor: '#7d5512', border: { color: '#6a470f', width: 3 }, text: { color: '#4a2f08', shadow: { color: '#fff3d680', dy: -1 } } },
      danger: { color: '#d8553f', color2: '#b03a2a', edgeColor: '#742218', border: { color: '#5c1a12', width: 3 } },
    },
    panel: { color: '#f3e3c3', color2: '#e6cfa3', radius: 16, border: { color: '#8a5a2b', width: 5 }, edge: 6, edgeColor: '#6f451f', shadow: { color: '#00000060', dy: 8, blur: 14 } },
    dialog: { title: { color: '#5a3216', bold: true }, text: { color: '#7a5a3a' } },
    bar: { back: { color: '#5a3216', radius: 8 }, fill: { color: '#e9c356', color2: '#c9902a', radius: 6, gloss: 0.3 }, padding: 3 },
  },
  // Flat ink on paper with a hand-cut feel: story, origami, quiet games.
  paper: {
    button: { color: '#fffdf6', color2: '#f3eddc', radius: 10, edge: 5, edgeColor: '#cfc4a6', gloss: 0, border: { color: INK, width: 3 }, shadow: { color: '#00000030', dy: 3, blur: 0 }, text: { size: 26, color: INK, bold: true } },
    buttons: {
      primary: { color: '#e8503a', color2: '#d8402c', edgeColor: '#9c2a1c', text: { color: '#fffdf6' } },
      quiet: { color: '#efe8d4', color2: '#e6dcc2' },
    },
    panel: { color: '#fffdf6', radius: 12, border: { color: INK, width: 3 }, edge: 6, edgeColor: '#cfc4a6', shadow: { color: '#00000030', dy: 5, blur: 0 } },
    dialog: { title: { color: '#2a2433', bold: true }, text: { color: '#6a6478' } },
    bar: { back: { color: '#fffdf6', radius: 8, border: { color: INK, width: 3 } }, fill: { color: '#e8503a', radius: 4 }, padding: 5 },
  },
  // Deep blue lacquer with gold: night, festival and spirit games.
  night: {
    button: { color: '#3b3f7a', color2: '#23264f', radius: 14, edge: 6, edgeColor: '#12142e', gloss: 0.2, border: { color: '#e9c46a', width: 2 }, shadow: { color: '#00000070', dy: 5, blur: 10 }, text: { size: 26, gradient: ['#fff6d2', '#e9c46a'], bold: true, shadow: { color: '#0b0c20', dy: -2 } } },
    buttons: {
      primary: { color: '#d9483b', color2: '#a12a2a', edgeColor: '#5e1418', border: { color: '#ffd98a', width: 2 }, text: { gradient: ['#ffffff', '#ffe3a0'] } },
      quiet: { color: '#2a2d57', color2: '#1b1d3d', border: { color: '#6f74b8', width: 2 }, text: { gradient: ['#e6e8ff', '#a9aee6'] } },
    },
    panel: { color: '#262a59', color2: '#161838', radius: 18, border: { color: '#e9c46a', width: 3 }, edge: 0, gloss: 0.08, shadow: { color: '#00000080', dy: 8, blur: 18 } },
    dialog: { title: { gradient: ['#fff6d2', '#e9c46a'], bold: true } },
    bar: { back: { color: '#0e1026', radius: 9, border: { color: '#e9c46a', width: 2 } }, fill: { color: '#ffdf8a', color2: '#e0902e', radius: 6, gloss: 0.35 }, padding: 4 },
  },
  // Dark glass with bright rims: shooters, arcade, space.
  neon: {
    button: { color: '#1d2440', color2: '#10152b', radius: 10, edge: 4, edgeColor: '#070a18', gloss: 0.12, border: { color: '#4de3ff', width: 2 }, shadow: { color: '#4de3ff55', dy: 0, blur: 14 }, text: { size: 26, color: '#dffaff', bold: true, shadow: { color: '#4de3ff', dy: 0, blur: 8 } } },
    buttons: {
      primary: { color: '#ff3d8b', color2: '#b81f66', edgeColor: '#6e0f3c', border: { color: '#ffd0e4', width: 2 }, shadow: { color: '#ff3d8b66', dy: 0, blur: 16 }, text: { color: '#ffffff', shadow: { color: '#6e0f3c', dy: -2 } } },
      quiet: { border: { color: '#5b6696', width: 2 }, shadow: { color: '#00000060', dy: 4, blur: 8 }, text: { color: '#aab4dc', shadow: undefined } },
    },
    panel: { color: '#161c36e8', color2: '#0b0f22e8', radius: 14, border: { color: '#4de3ff', width: 2 }, shadow: { color: '#4de3ff40', dy: 0, blur: 20 } },
    dialog: { title: { color: '#dffaff', bold: true, shadow: { color: '#4de3ff', dy: 0, blur: 8 } } },
    bar: { back: { color: '#070a18', radius: 6, border: { color: '#4de3ff', width: 2 } }, fill: { color: '#7af7ff', color2: '#2aa8ff', radius: 3, gloss: 0.3 }, padding: 4 },
  },
  // Carved grey stone with moss green: adventure, ruins, tower defence.
  stone: {
    button: { color: '#9aa3a0', color2: '#6f7a78', radius: 8, edge: 7, edgeColor: '#3f4847', gloss: 0.1, border: { color: '#2f3635', width: 3 }, shadow: { color: '#00000060', dy: 5, blur: 6 }, text: { size: 26, color: '#ffffff', bold: true, outline: { color: '#2f3635', width: 3 } } },
    buttons: {
      primary: { color: '#8fc45a', color2: '#5a9638', edgeColor: '#2f5a1e', text: { outline: { color: '#27501a', width: 3 } } },
      danger: { color: '#d9644a', color2: '#a8402e', edgeColor: '#5e2015', text: { outline: { color: '#571c12', width: 3 } } },
    },
    panel: { color: '#d9dcd2', color2: '#b9beb2', radius: 10, border: { color: '#2f3635', width: 4 }, edge: 8, edgeColor: '#5a6361', shadow: { color: '#00000070', dy: 8, blur: 12 } },
    dialog: { title: { color: '#2f3635', bold: true }, text: { color: '#5a6361' } },
    bar: { back: { color: '#2f3635', radius: 6 }, fill: { color: '#a6e06a', color2: '#5aa838', radius: 4, gloss: 0.3 }, padding: 3 },
  },
};
