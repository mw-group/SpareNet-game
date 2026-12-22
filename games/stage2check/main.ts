// Check game for the second batch of the 3D stage: repeating pictures on walls and floor, lamps worked
// into a model, flat picture cards that turn to the viewer, and a thing held in front of the eye.
// The view turns with the mouse, a finger or the right stick; the left stick or WASD walks.

import { defineGame } from '../../engine/api/core';
import { stage3d, type Stage3D, type Thing } from '../../engine/api/stage3d';

let s: { stage: Stage3D; x: number; z: number; yaw: number; pitch: number; gun: Thing; told: boolean; t: number } | null = null;

export default defineGame({
  screen: { width: 960, height: 540, orientation: 'landscape' },
  assets: { images: { brick: 'brick.png', plank: 'plank.png', figure: 'figure.png' } },
  actions: { move: { kind: 'stick', label: 'Move', keys: 'wasd' } },
  start: 'hall',
  scenes: {
    hall: {
      enter(ctx) {
        const stage = stage3d(ctx, { sky: { top: '#05060a', horizon: '#0b0d14', bottom: '#05060a' }, fog: { color: '#05060a', near: 6, far: 26 }, light: { dir: [0.3, -1, 0.5], sun: 0.1, ambient: 0.16 } });
        const lamps = [
          { at: [0, 2.6, 4] as [number, number, number], color: '#ffb060', radius: 7, power: 2.6 },
          { at: [0, 2.6, 16] as [number, number, number], color: '#60a0ff', radius: 7, power: 2.6 },
        ];
        // One long hall, 6 wide, 3 high, 24 long: the walls in brick, floor and ceiling in planks.
        stage.model('walls', [
          { kind: 'box', size: [0.4, 3, 24], at: [-3.2, 1.5, 10], color: '#b9a48f' },
          { kind: 'box', size: [0.4, 3, 24], at: [3.2, 1.5, 10], color: '#b9a48f' },
          { kind: 'box', size: [6.8, 3, 0.4], at: [0, 1.5, 22.2], color: '#b9a48f' },
        ], { image: 'brick', tile: 1.5, lamps, cut: 1 });
        stage.model('floor', [
          { kind: 'box', size: [6, 0.2, 24], at: [0, -0.1, 10], color: '#8a6f55' },
          { kind: 'box', size: [6, 0.2, 24], at: [0, 3.1, 10], color: '#5a5a66' },
        ], { image: 'plank', tile: 2, lamps, cut: 1 });
        stage.model('plain', [{ kind: 'box', size: [1, 1, 1], at: [0, 0.5, 0], color: '#c0c0c8', bevel: 0.08 }], { lamps: lamps.map((l) => ({ ...l, at: [l.at[0] - 1.6, l.at[1], l.at[2] - 6] as [number, number, number] })), cut: 0.3 });
        stage.model('bulb', [{ kind: 'sphere', radius: 0.12, color: '#fff4d0', bright: true }], 'shine');
        stage.add('walls'); stage.add('floor');
        stage.add('plain', { x: 1.6, z: 6 });
        for (const l of lamps) stage.add('bulb', { x: l.at[0], y: l.at[1] + 0.2, z: l.at[2] });
        stage.card('figure', { image: 'figure', height: 1.8 });
        stage.add('figure', { x: -1.4, z: 7, face: 'upright' });
        stage.add('figure', { x: 0.6, z: 13, face: 'upright' });
        stage.add('figure', { x: 2.2, z: 18, face: 'upright' });
        stage.model('gun', [
          { kind: 'box', size: [0.07, 0.09, 0.5], at: [0, 0, 0.1], color: '#3a3f4a', bevel: 0.01 },
          { kind: 'box', size: [0.06, 0.16, 0.08], at: [0, -0.1, -0.08], turn: [-15, 0, 0], color: '#5a4636' },
        ]);
        const gun = stage.add('gun', { held: true, x: 0.22, y: -0.2, z: 0.45 });
        ctx.input.capture(true);
        s = { stage, x: 0, z: 0, yaw: 0, pitch: 0, gun, told: false, t: 0 };
      },
      update(ctx, dt) {
        const v = s!;
        v.yaw += ctx.input.look.x; v.pitch = Math.max(-70, Math.min(70, v.pitch + ctx.input.look.y));
        const m = ctx.input.stick('move'), a = (v.yaw * Math.PI) / 180;
        v.x = Math.max(-2.6, Math.min(2.6, v.x + (Math.cos(a) * m.x + Math.sin(a) * m.y) * 3 * dt));
        v.z = Math.max(-1, Math.min(21, v.z + (Math.cos(a) * m.y - Math.sin(a) * m.x) * 3 * dt));
        const p = (v.pitch * Math.PI) / 180;
        v.stage.view.look({ x: v.x, y: 1.6, z: v.z }, { x: v.x + Math.sin(a) * Math.cos(p), y: 1.6 + Math.sin(p), z: v.z + Math.cos(a) * Math.cos(p) });
        v.t += dt;
        if (v.t > 0.5 && !v.told) { v.told = true; ctx.platform.event('ready'); }
      },
    },
  },
});
