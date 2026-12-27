// Not a game: it uses every part of the middle engine, so that a build of it holds the whole engine.
// `node tools/build.mjs --engine-pack` builds it and keeps only the engine (tools/split.mjs).
import { defineGame } from '../engine/api/core';
import { kit } from '../engine/api/kit';
import { physics3d } from '../engine/api/physics3d';
import { stage3d } from '../engine/api/stage3d';

export const parts = [kit, physics3d, stage3d];

export default defineGame({
  screen: { width: 960, height: 540, orientation: 'landscape' },
  assets: {},
  actions: {},
  start: 'none',
  scenes: { none: { controls: 'none', enter() {} } },
});
