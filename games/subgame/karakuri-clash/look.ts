// What everything looks like: the pictures, how the puppets are put together, colours, fonts and panels.

import type { SkinStyle } from '../../../engine/api/skin';
import type { FighterId } from './fighters';
import { CUTS } from './parts';
import { BUTTONS } from './words';

/** Pictures by name. A name that is missing is drawn from plain shapes. */
const DRAWN: string[] = ['sao', 'tsubame', 'iwao', 'hibana', 'stage_theatre', 'stage_sao', 'stage_tsubame', 'stage_iwao', 'stage_hibana', 'spark_ball', 'btn', 'btn_main', 'panel', 'sao_face', 'tsubame_face', 'iwao_face', 'hibana_face', 'one_device', 'two_devices'];
export const PICTURES: Record<string, string> = Object.fromEntries([...DRAWN, ...Object.keys(CUTS).flatMap((n) => [n, `${n}_x`, ...(/_(arm|fore|thigh|shin|foot|wing)$/.test(n) ? [`${n}_b`] : [])])].map((n) => [n, `${n}.png`]));
export const IMAGES = PICTURES;

export const COLORS = { paper: '#fbf0d8', ink: '#2a1018', gold: '#ffcf5a' };
/** The colour of each puppet, for its name and its light. */
export const TINT: Record<string, string> = { sao: '#8fe0a8', tsubame: '#ff9a74', iwao: '#ffc07a', hibana: '#d9a2ff' };

export type StageId = FighterId | 'theatre';
export function stageOf(id: StageId): { image: string; sky: string; moon: string; hill: string; floor: string } {
  const c = {
    theatre: ['#2a1f4e', '#f6e9c0', '#3a2d63', '#a8693c'], sao: ['#173a44', '#f2efcf', '#1f5148', '#8a7a4c'], tsubame: ['#7a3b52', '#ffd9a0', '#5a2c48', '#6d6a78'],
    iwao: ['#4a2c22', '#ffcf86', '#6a3f2a', '#b37a48'], hibana: ['#1b2350', '#ffd0e4', '#28356d', '#7d5a48'],
  }[id];
  return { image: `stage_${id}`, sky: c[0], moon: c[1], hill: c[2], floor: c[3] };
}

/** A drawn board, stretched between its corners. Files are three times the size on the screen. */
const board = (image: string, inset: [number, number, number, number]) => (PICTURES[image] ? { image, scale: 1 / 3, inset: inset.map((v) => v * 3) as [number, number, number, number], edge: 0, gloss: 0 } : {});
const own = { image: undefined, edge: 0, gloss: 0 };
const icons = Object.fromEntries((['light', 'kick', 'heavy', 'special'] as const).map((k) => [k, { label: { ...BUTTONS[k] } }]));

/** Black and red lacquer with gold lines. */
export const LACQUER: SkinStyle = {
  font: 'sign',
  button: { color: '#5b2a3c', color2: '#3a1626', edge: 6, edgeColor: '#210a16', radius: 12, gloss: 0.22, border: { color: '#d9a441', width: 2 }, shadow: { color: '#00000066', dy: 5, blur: 7 }, ...board('btn', [20, 18, 20, 22]), text: { size: 25, color: '#fdf1d8', outline: { color: '#210a16', width: 3 } }, sound: 'tap' },
  buttons: {
    primary: { color: '#e0452f', color2: '#a31f22', edgeColor: '#5d0f18', border: { color: '#ffd36a', width: 3 }, ...board('btn_main', [20, 18, 20, 22]), text: { size: 28, color: '#fff8e2', outline: { color: '#5d0f18', width: 4 } } },
    side: { text: { size: 21, color: '#fdf1d8', outline: { color: '#210a16', width: 3 } } },
    small: { edge: 4, radius: 10, text: { size: 17, color: '#fdf1d8', outline: { color: '#210a16', width: 3 } } },
  },
  panel: { color: '#3a1b2bee', color2: '#1f0d18ee', radius: 14, border: { color: '#d9a441', width: 3 }, shadow: { color: '#00000077', dy: 6, blur: 10 }, ...board('panel', [30, 30, 30, 30]) },
  panels: {
    card: {},
    plate: { ...own, color: '#6b4329', color2: '#4d2d1a', radius: 8, border: { color: '#2a140c', width: 2 }, shadow: undefined },
    mine: { ...own, color: '#e0452f', color2: '#a31f22', radius: 8, border: { color: '#ffd36a', width: 3 } },
    trough: { ...own, color: '#1a0a12', color2: '#2c141f', radius: 8, border: { color: '#d9a441', width: 2 }, highlight: 0, shadow: { color: '#00000066', dy: 3, blur: 4 } },
    health: { ...own, color: '#ffb648', color2: '#e2502c', radius: 4, border: undefined, gloss: 0.35, shadow: undefined },
    meter: { ...own, color: '#8ff0ff', color2: '#3aa0e0', radius: 3, border: undefined, gloss: 0.3, shadow: undefined },
    seal: { ...own, color: '#a92a2a', color2: '#6e151d', radius: 14, border: { color: '#ffd36a', width: 3 } },
  },
  dialog: { title: { size: 34, color: '#ffcf5a', outline: { color: '#210a16', width: 4 } }, text: { size: 22, color: '#fbf0d8' } },
  controls: {
    button: { color: '#7a2f3f', color2: '#451727', border: { color: '#ffd36a', width: 3 }, text: { size: 30, color: '#fff3d6', outline: { color: '#210a16', width: 4 } } },
    buttons: { ...icons, special: { ...icons.special, color: '#e0452f', color2: '#a31f22', ...board('btn_main', [20, 18, 20, 22]) } },
    stick: { base: { color: '#2a101a88', color2: '#1a0a1288', border: { color: '#ffd36a99', width: 3 } }, knob: { color: '#a5394a', color2: '#5b1f30', border: { color: '#ffd36a', width: 3 } } },
    alpha: 0.72,
  },
};

export type PartName =
  | 'body' | 'head' | 'tail' | 'belt' | 'pole' | 'ball' | 'armF' | 'armB' | 'foreF' | 'foreB' | 'wingF' | 'wingB'
  | 'thighF' | 'thighB' | 'shinF' | 'shinB' | 'footF' | 'footB';

export interface Part {
  image: string;
  /** Size in the units of poses.ts (a puppet is about 200 tall). */
  w: number; h: number;
  /** Where in the picture its joint is: 0, 0 is the upper left corner, 1, 1 the lower right one. */
  at: [number, number];
  /** Degrees by which the picture itself is turned away from hanging straight down. */
  rest: number;
  /** Drawn as a plain shape until there is a picture. */
  color: string; round?: number;
}

export interface Build {
  scale: number;
  torso: number; neck: number; shoulder: number; hips: number; ankle: number; stride: number; shade: number;
  arm: [number, number]; leg: [number, number];
  /** Where the hair is tied, from the neck. */
  knot?: [number, number];
  parts: Partial<Record<PartName, Part>>;
}

/** A piece with its height given; a drawn one brings its own width. */
const part = (image: string, w: number, h: number, at: [number, number], color: string, x: Partial<Part> = {}): Part => {
  const c = CUTS[image];
  return { image, w: c ? (h * c.w) / c.h : w, h, at: c && x.at === undefined ? c.a : at, rest: 0, color, ...x };
};

/** A limb: its two joints lie `length` apart, whatever the picture looks like. */
function limb(image: string, w: number, length: number, color: string): Part {
  const c = CUTS[image], a = 6;
  if (!c) return { image, w, h: length + a * 2, at: [0.5, a / (length + a * 2)], rest: 0, color };
  const dx = (c.b[0] - c.a[0]) * c.w, dy = (c.b[1] - c.a[1]) * c.h, k = length / Math.hypot(dx, dy);
  return { image, w: c.w * k, h: c.h * k, at: c.a, rest: (Math.atan2(dx, dy) * 180) / Math.PI, color };
}

/** The parts every puppet has. Far limbs use the same pictures, a little darker ones when there are any. */
function limbs(id: FighterId, c: { arm: string; fore: string; thigh: string; shin: string; foot: string }, k: { arm: number; leg: number; foot: [number, number] }, arm: [number, number], leg: [number, number]): Partial<Record<PartName, Part>> {
  const out: Partial<Record<PartName, Part>> = {}, shin = CUTS[`${id}_shin`], foot = CUTS[`${id}_foot`];
  for (const s of ['F', 'B'] as const) {
    out[`arm${s}`] = limb(`${id}_arm`, k.arm, arm[0], c.arm);
    out[`fore${s}`] = limb(`${id}_fore`, k.arm, arm[1], c.fore);
    out[`thigh${s}`] = limb(`${id}_thigh`, k.leg, leg[0], c.thigh);
    const low = out[`shin${s}`] = limb(`${id}_shin`, k.leg * 0.86, leg[1], c.shin);
    // The foot was cut off the lower leg, so it keeps that scale.
    out[`foot${s}`] = part(`${id}_foot`, k.foot[0], shin && foot ? (low.h * foot.h) / shin.h : k.foot[1], foot ? foot.a : [0.32, 0.12], c.foot);
  }
  return out;
}

export const BUILD: Record<FighterId, Build> = {
  sao: {
    scale: 1, torso: 60, neck: 12, shoulder: 15, hips: 7, ankle: 11, stride: 116, shade: 1, arm: [36, 38], leg: [42, 40], knot: [-9, 36],
    parts: {
      ...limbs('sao', { arm: '#e2c49a', fore: '#e2c49a', thigh: '#22343a', shin: '#22343a', foot: '#c9a469' }, { arm: 15, leg: 21, foot: [32, 13] }, [36, 38], [42, 40]),
      body: part('sao_body', 46, 132, [0.5, 0.88], '#3f8f6a', { round: 0.25 }),
      head: part('sao_head', 40, 52, [0.45, 0.94], '#ecd3ab'),
      tail: part('sao_tail', 18, 66, [0.5, 0.06], '#1f4a3c'),
      pole: part('sao_pole', 9, 230, [0.5, 0.5], '#c9a14e', { at: [0.5, 0.5] }),
    },
  },
  tsubame: {
    scale: 0.82, torso: 56, neck: 8, shoulder: 9, hips: 6, ankle: 10, stride: 124, shade: 0.8, arm: [36, 38], leg: [44, 42],
    parts: {
      ...limbs('tsubame', { arm: '#27407c', fore: '#27407c', thigh: '#1d2f5e', shin: '#1d2f5e', foot: '#f4efe4' }, { arm: 14, leg: 18, foot: [30, 12] }, [36, 38], [44, 42]),
      body: part('tsubame_body', 40, 72, [0.5, 0.88], '#27407c', { round: 0.3 }),
      head: part('tsubame_head', 44, 46, [0.45, 0.94], '#f3dcc0'),
      wingF: part('tsubame_wing', 28, 66, [0.5, 0.05], '#e8542f', { round: 0.3 }),
      wingB: part('tsubame_wing', 28, 66, [0.5, 0.05], '#f0ede2', { round: 0.3 }),
    },
  },
  iwao: {
    scale: 1.03, torso: 64, neck: 10, shoulder: 22, hips: 13, ankle: 13, stride: 112, shade: 1.45, arm: [40, 44], leg: [38, 36],
    parts: {
      ...limbs('iwao', { arm: '#b5713c', fore: '#a86432', thigh: '#2c3f6b', shin: '#b5713c', foot: '#a86432' }, { arm: 28, leg: 31, foot: [44, 16] }, [40, 44], [38, 36]),
      body: part('iwao_body', 84, 92, [0.5, 0.86], '#b5713c', { round: 0.4 }),
      head: part('iwao_head', 50, 50, [0.45, 0.92], '#c07a44'),
      belt: part('iwao_belt', 72, 50, [0.5, 0.35], '#c8402f'),
    },
  },
  hibana: {
    scale: 0.87, torso: 58, neck: 10, shoulder: 14, hips: 7, ankle: 11, stride: 114, shade: 0.9, arm: [35, 37], leg: [42, 40],
    parts: {
      ...limbs('hibana', { arm: '#6b3a86', fore: '#ecc79c', thigh: '#2b2433', shin: '#2b2433', foot: '#7a4a2c' }, { arm: 16, leg: 20, foot: [32, 14] }, [35, 37], [42, 40]),
      body: part('hibana_body', 48, 78, [0.5, 0.86], '#6b3a86', { round: 0.3 }),
      head: part('hibana_head', 52, 60, [0.45, 0.94], '#f0c79a'),
      belt: part('hibana_belt', 44, 34, [0.5, 0.4], '#a5712f'),
      ball: part('hibana_ball', 24, 26, [0.5, 0.5], '#b4722f'),
    },
  },
};
