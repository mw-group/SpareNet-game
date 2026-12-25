// One corner of the Weighing Gate in the real engine, to be laid beside the chosen concept picture (soulwork/art/concepts/ink-a.jpg).
// Not a game and not listed: open /play/inkcorner/. The buttons stand still at the picture's place, walk through the gate, or turn on the spot: walking and turning show whether paint flickers.
import { defineGame } from '../../../engine/api/core';
import { stage3d, type Stage3D } from '../../../engine/api/stage3d';

/** One of four quarter turns, the same for the same place. */
const turnOf = (x: number, z: number): number => (((x * 7 + z * 13) / 2 % 4 + 4) % 4 | 0) * 90;
const PAPER = '#e2ddd3', NEAR = 48;
let s: { stage: Stage3D; time: number; mode: string; held: { x: number; y: number } | null; yaw: number; pitch: number; back: { it: { x: number; z: number }; x: number; z: number }[]; swap: { x: number; z: number; near: { visible: boolean }; far: { visible: boolean } }[] } | null = null;

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape' },
  assets: {
    models: Object.fromEntries(['road', 'steps', 'wall', 'pier', 'arch', 'lamp'].flatMap((n) => [[n, `sw-${n}.glb`], ...(n === 'road' ? [] : [[n + 'Far', `sw-${n}-far.glb`]])])),
    images: { balance: 'balance.png', hills: 'hills.png', lit: 'lit.png', mist: 'mist.png' },
  },
  actions: {},
  start: 'corner',
  scenes: {
    corner: {
      enter(ctx) {
        const stage = stage3d(ctx, { sky: { top: '#d8d3c8', horizon: PAPER, bottom: PAPER }, fog: { color: PAPER, near: 9, far: 230 }, tint: '#cfccc6', light: { dir: [0.4, -1, 0.3], sun: 0, ambient: 1 } });
        const swap: NonNullable<typeof s>['swap'] = [];
        const put = (n: string, x: number, z: number, y = 0, ry = 0): void => {
          const near = stage.add(n, { x, y, z, ry }); if (n === 'road') return;
          const far = stage.add(n + 'Far', { x, y, z, ry }); far.visible = false; swap.push({ x, z, near, far });
        };
        // The road runs away from the viewer (+z), rises by one flight, passes the gate and rises again.
        for (let z = -10; z <= 18; z += 4) for (const x of [-4, 0, 4]) put('road', x, z, 0, turnOf(x, z));
        for (const x of [-4, 0, 4]) put('steps', x, 22, 0, 180);
        for (let z = 26; z <= 42; z += 4) for (const x of [-4, 0, 4]) put('road', x, z, 2, turnOf(x, z));
        put('arch', 0, 29, 2, 180); for (const x of [-2, 2]) put('steps', x, 46, 2, 180); for (let z = 50; z <= 62; z += 4) for (const x of [-4, 0, 4]) put('road', x, z, 4, turnOf(x, z));
        for (let z = -10; z <= 42; z += 4) { const y = z > 22 ? 2 : 0; put('wall', 6.3, z, y, 90); put('pier', 6.3, z + 2, y, 90); put('wall', -6.3, z, y - 2.9, 90); if (z % 8 === 2) put('pier', -6.3, z + 2, y - 2.7, 90); }
        put('lamp', 4.3, -1.2, 0, 180);
        stage.card('hills', { image: 'hills', height: 44, width: 176, paint: 'clear' });
        stage.card('balance', { image: 'balance', height: 38, width: 57, paint: 'clear' });
        // Mist lies between the near and the far: soft cards of paper colour, few and large.
        stage.card('mist', { image: 'mist', height: 1, width: 1, origin: 'middle', paint: 'clear' });
        for (const [x, y, z, w, h] of [[-26, 2, 26, 44, 16], [24, 6, 52, 50, 18], [-16, 5, 66, 60, 20], [6, 3.4, 74, 60, 14]]) stage.add('mist', { x, y, z, face: 'upright' }).scale(w, h, 1);
        // Backdrops stand inside the haze and are as pale as painted: they move along with the viewer, so the haze on them never changes.
        stage.card('lit', { image: 'lit', height: 6, width: 6, origin: 'middle', paint: 'glow' });
        stage.add('lit', { x: 4.3, y: 0.05, z: -1.6, rx: -90 });
        const hills = [-2, -1, 0, 1, 2].map((i) => stage.add('hills', { x: i * 176, y: -15, z: 116 })), balance = stage.add('balance', { x: 9, y: -2, z: 118 });
        s = { stage, time: 0, mode: 'stand', held: null, yaw: 0, pitch: 7, back: [...hills, balance].map((it) => ({ it, x: it.x, z: it.z })), swap };
        const set = (mode: string) => () => { s!.mode = mode; s!.time = 0; s!.yaw = 0; };
        ([['站着', 'stand'], ['往前走', 'walk'], ['原地转', 'turn']] as const).forEach(([label, mode], i) => ctx.ui.button({ anchor: 'bottom', dx: (i - 1) * 204, dy: 44, label, onTap: set(mode) }));
        (globalThis as { __corner?: (mode: string, time: number) => void }).__corner = (mode, time) => { s!.mode = mode; s!.time = time; };
      },
      update(ctx, dt) {
        const v = s!, now = ctx.input.pointer, look = now.down && v.held ? { x: (v.held.x - now.x) * 0.12, y: (now.y - v.held.y) * -0.12 } : { x: 0, y: 0 }; v.held = now.down ? { x: now.x, y: now.y } : null; v.time += v.mode.endsWith('!') ? 0 : dt; const mode = v.mode.replace('!', '');
        if (look.x || look.y) { v.yaw += look.x; v.pitch = Math.max(-20, Math.min(40, v.pitch + look.y)); }
        const go = mode === 'walk' ? (v.time * 3.2) % 52 : 0, z = -9 + go, ground = Math.max(0, Math.min(2, (z + 4 - 20) / 2)), yaw = v.yaw + (mode === 'turn' ? Math.sin(v.time * 0.5) * 40 : 0);
        const a = (yaw * Math.PI) / 180, p = (v.pitch * Math.PI) / 180, eye = { x: 0.6, y: 2.7 + ground, z };
        v.stage.view.fov = 45;
        v.stage.view.look(eye, { x: eye.x + Math.sin(a) * Math.cos(p), y: eye.y - Math.sin(p) + 0.1, z: eye.z + Math.cos(a) * Math.cos(p) });
        for (const b of v.back) { b.it.x = b.x + eye.x; b.it.z = b.z + eye.z; }
        for (const t of v.swap) { const far = Math.hypot(t.x - eye.x, t.z - eye.z) > NEAR; t.near.visible = !far; t.far.visible = far; }
      },
    },
  },
});
