// Star Catcher, the look: every picture with its size on screen.
// How each one was asked for: ../subgame/art-tool/manifests/meteor.json. What the game should feel like: style.md.
import type { SheetDef } from '../../engine/api/core';

/** Pictures by name: width and height on screen. */
export const SIZES: Record<string, [width: number, height: number]> = {
  'bg-meadow': [760, 1400], 'bg-harbour': [760, 1400], 'bg-snow': [760, 1400], 'bg-cloud': [760, 1400],
  'ground-meadow': [780, 300], 'ground-harbour': [780, 300], 'ground-snow': [780, 300], 'ground-cloud': [780, 300],
  star: [74, 74], comet: [74, 74], 'plum-star': [74, 74], rock: [90, 90], 'rock-big': [150, 150], 'rock-fire': [96, 96], 'rock-ice': [96, 96], pebble: [46, 46],
  heart: [62, 58], umbrella: [84, 84], lodestone: [80, 80], clock: [80, 80], bubble: [104, 104],
  'btn-coral': [270, 92], 'btn-teal': [270, 92], 'btn-gold': [270, 92], panel: [360, 360], banner: [460, 104], plate: [300, 92],
  'btn-pause': [84, 84], 'icon-dash': [96, 96], medal: [124, 124],
};

/** How much of each edge stays as it is when a picture is stretched: left, top, right, bottom. */
export const EDGES: Record<string, [number, number, number, number]> = {
  btn: [46, 42, 46, 44], panel: [56, 56, 56, 56], banner: [84, 44, 84, 44], plate: [36, 36, 36, 36],
};

export const IMAGES: Record<string, string> = {};
for (const name of Object.keys(SIZES)) IMAGES[name] = name + '.png';

/** One frame of the bear on screen; its feet stand 6 above the lower edge. */
export const BEAR = { width: 170, height: 200, feet: 6 };
export const SHEETS: Record<string, SheetDef> = {
  bear: {
    file: 'bear.png', frameWidth: 340, frameHeight: 400,
    anims: {
      stand: { frames: [0], fps: 1 }, breathe: { frames: [1], fps: 1 }, blink: { frames: [2], fps: 1 }, glad: { frames: [3], fps: 1 },
      run: { frames: [4, 5, 6, 7], fps: 9, loop: true }, dash: { frames: [8], fps: 1 }, hurt: { frames: [9], fps: 1 }, cheer: { frames: [10], fps: 1 }, sit: { frames: [11], fps: 1 },
    },
  },
};

/** One part of a group: a picture [name, x, y, width, height], a circle [x, y, radius, colour] or a box [x, y, width, height, colour, corner radius, angle]. */
export type Part =
  | ['c', number, number, number, string]
  | ['r', number, number, number, number, string, number?, number?]
  | ['i', string, number?, number?, number?, number?];
export const look = (name: string): Part[] => [['i', name]];

export const PLACES = ['meadow', 'harbour', 'snow', 'cloud'] as const;
/** Colours of each place: dust of a landing, and the falling air. */
export const DUST = [['#8fb8a0', '#5e7f6c'], ['#d9b48a', '#8a6b52'], ['#ffffff', '#bfd8ea'], ['#e6d3ea', '#a48cb8']];
