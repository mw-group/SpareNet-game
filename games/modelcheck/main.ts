// Check game for models made in Blender (.glb files in assets.models) on the 3D stage:
// placing them, bones and clips (repeat, once with a call at the end, fade, speed, a clip that changes the size
// of a bone), things hanging on a bone, hiding a part, a model held by the viewer, and file models worked into
// a built model so that they take its lamps. The two files are written by make-models.py in this folder.
// The view turns with the mouse, a finger or the right stick; the left stick or WASD walks.

import { defineGame } from '../../engine/api/core';
import { stage3d, type Stage3D, type Thing } from '../../engine/api/stage3d';

let s: { stage: Stage3D; x: number; z: number; yaw: number; pitch: number; t: number; told: boolean; striker: Thing; walker: Thing; crowd: Thing[]; crates: Thing[]; step: number } | null = null;
// The game code knows no browser types, so the console is reached through the global object.
const say = (what: string, data: unknown): void => (globalThis as { console?: { log(line: string): void } }).console?.log('[check] ' + what + ' ' + JSON.stringify(data));

export default defineGame({
  screen: { width: 960, height: 540, orientation: 'landscape' },
  assets: { models: { figure: 'figure.glb', more: 'figure-more.glb', crate: 'crate.glb' } },
  actions: { move: { kind: 'stick', label: 'Move', keys: 'wasd' } },
  start: 'hall',
  scenes: {
    hall: {
      enter(ctx) {
        const stage = stage3d(ctx, { sky: { top: '#0a0c14', horizon: '#1a1e2c', bottom: '#0a0c14' }, fog: { color: '#0a0c14', near: 10, far: 40 }, light: { dir: [0.3, -1, 0.5], sun: 0.25, ambient: 0.3 } });
        const lamps = [{ at: [-3, 2.4, 6] as [number, number, number], color: '#ffb060', radius: 7, power: 2.4 }];
        // One model: the floor, a wall, and three crates from the file. The crate next to the lamp is lit by it.
        stage.model('room', [
          { kind: 'box', size: [16, 0.2, 24], at: [0, -0.1, 8], color: '#6a6f7a' },
          { kind: 'box', size: [16, 3, 0.4], at: [0, 1.5, 14], color: '#8a8f9a' },
          { kind: 'glb', name: 'crate', at: [-3, 0, 6.6] },
          { kind: 'glb', name: 'crate', at: [-1.6, 0, 7], turn: [0, 30, 0], scale: 1.4 },
          { kind: 'glb', name: 'crate', at: [6, 0, 7], color: '#80ff80' },
        ], { lamps, cut: 1 });
        stage.add('room');
        stage.model('bulb', [{ kind: 'sphere', radius: 0.1, color: '#fff4d0', bright: true }], 'shine');
        stage.add('bulb', { x: -3, y: 2.4, z: 6 });

        // Four figures side by side, each showing one thing.
        const idle = stage.add('figure', { x: -1.5, z: 5 });
        idle.play('idle');
        const walker = stage.add('figure', { x: 0, z: 5, ry: 90 });
        walker.play('walk', { speed: 1.5 });
        // Changes clips in full motion, the old one running on during the fade.
        ctx.time.every(0.7, () => walker.play(walker.clip === 'walk' ? 'idle' : 'walk', { fade: 0.3, flow: true }));
        const striker = stage.add('figure', { x: 1.5, z: 5 });
        const strike = (): void => striker.play('attack', { loop: false, fade: 0.1, then: () => { say('attack ended', { clip: striker.clip, playing: striker.playing }); striker.play('idle', { fade: 0.3 }); ctx.time.after(1.2, strike); } });
        strike();
        const swollen = stage.add('figure', { x: 3, z: 5 });
        swollen.play('swell', { loop: false });
        swollen.show('hat', false);

        // A thing on a bone follows it; here a small flag on top of the walker.
        stage.model('flag', [
          { kind: 'box', size: [0.03, 0.5, 0.03], at: [0, 0.25, 0], color: '#d0d0d0' },
          { kind: 'box', size: [0.3, 0.18, 0.02], at: [0.15, 0.4, 0], color: '#e04848', bright: true },
        ]);
        stage.add('flag', { parent: walker.joint('hold_top') });
        // Two more on a slanted holder of a figure that stands still: the blue one takes the holder's own
        // directions and leans with it, the green one takes the figure's and stands upright.
        stage.model('flagBlue', [{ kind: 'box', size: [0.04, 0.6, 0.04], at: [0, 0.3, 0], color: '#d0d0d0' }, { kind: 'box', size: [0.3, 0.18, 0.02], at: [0.15, 0.5, 0], color: '#4878e0', bright: true }]);
        stage.model('flagGreen', [{ kind: 'box', size: [0.04, 0.6, 0.04], at: [0, 0.3, 0], color: '#d0d0d0' }, { kind: 'box', size: [0.3, 0.18, 0.02], at: [0.15, 0.5, 0], color: '#48e070', bright: true }]);
        const still = stage.add('figure', { x: -0.6, z: 3 });
        stage.add('flagBlue', { parent: still.joint('hold_slant') });
        stage.add('flagGreen', { parent: still.joint('hold_slant', 'figure') });

        // A file model placed on its own keeps its colours as they are, and one held by the viewer.
        const crates = [stage.add('crate', { x: 4.5, z: 5 }), stage.add('crate', { held: true, x: 0.35, y: -0.32, z: 0.9, scale: 0.25, ry: 20 })];

        // Twenty more at the back, all walking: the number a horde needs.
        const crowd: Thing[] = [];
        for (let i = 0; i < 20; i++) {
          const f = stage.add('figure', { x: -6 + (i % 10) * 1.3, z: 9 + Math.floor(i / 10) * 1.5, ry: 180 });
          f.play('walk', { speed: 0.8 + (i % 5) * 0.1 });
          f.time = (i % 7) * 0.1;
          crowd.push(f);
        }

        say('placed', { clips: idle.clips, plain: stage.add(null).clips });
        let threw = '';
        try { idle.play('dance'); } catch (e) { threw = (e as Error).message; }
        say('unknown clip', threw);
        ctx.input.capture(true);
        s = { stage, x: 0.8, z: 0, yaw: 0, pitch: -4, t: 0, told: false, striker, walker, crowd, crates, step: 0 };
      },
      update(ctx, dt) {
        const v = s!;
        v.yaw += ctx.input.look.x; v.pitch = Math.max(-70, Math.min(70, v.pitch + ctx.input.look.y));
        const m = ctx.input.stick('move'), a = (v.yaw * Math.PI) / 180;
        v.x += (Math.cos(a) * m.x + Math.sin(a) * m.y) * 3 * dt;
        v.z += (Math.cos(a) * m.y - Math.sin(a) * m.x) * 3 * dt;
        const p = (v.pitch * Math.PI) / 180;
        v.stage.view.look({ x: v.x, y: 1.6, z: v.z }, { x: v.x + Math.sin(a) * Math.cos(p), y: 1.6 + Math.sin(p), z: v.z + Math.cos(a) * Math.cos(p) });
        v.t += dt;
        // Giving memory back while the scene goes on: the crate file and a built model are let go and brought back.
        const tried = (fn: () => void): string => { try { fn(); return 'ok'; } catch (e) { return (e as Error).message; } };
        if (v.t > 2.2 && v.step === 0) {
          v.step = 1;
          say('drop while shown', { file: tried(() => v.stage.drop('crate')), built: tried(() => v.stage.drop('bulb')), release: tried(() => ctx.release(['crate'])) });
          for (const c of v.crates) c.remove();
        }
        if (v.t > 2.4 && v.step === 1) {
          v.step = 2;
          v.stage.model('spare', [{ kind: 'box', size: [0.4, 0.4, 0.4], color: '#40c0ff' }]);
          const spare = v.stage.add('spare', { x: 4.5, y: 0.2, z: 5 });
          spare.remove();
          say('let go', { file: tried(() => ctx.release(['crate'])), built: tried(() => v.stage.drop('spare')), unknown: tried(() => v.stage.drop('nothing')), placing: tried(() => v.stage.add('crate')) });
        }
        if (v.t > 2.8 && v.step === 2) {
          v.step = 3;
          void ctx.load(['crate']).then(() => {
            v.stage.model('spare', [{ kind: 'box', size: [0.4, 0.4, 0.4], color: '#40c0ff' }]);
            say('back', { file: tried(() => { v.crates = [v.stage.add('crate', { x: 4.5, z: 5 })]; }), built: tried(() => { v.stage.add('spare', { x: 5.4, y: 0.2, z: 5 }); }) });
          });
        }
        // Motions out of a second file, while everybody is in full motion.
        if (v.t > 3.2 && v.step === 3) {
          v.step = 4;
          const w = v.crowd[0], was = { clip: w.clip, time: w.time }, wrong = tried(() => w.learn('crate')), none = tried(() => w.learn('nobody')), box = tried(() => v.crates[0].learn('more')), plain = tried(() => v.stage.add(null).learn('more'));
          w.learn('more'); const same = w.clip === was.clip && w.time === was.time && w.playing;
          say('learned', { clips: w.clips, others: v.crowd[5].clips.length, later: v.stage.add('figure', { x: 6, z: 9 }).clips.length, same, wrong, none, box, plain, let: tried(() => ctx.release(['more'])) });
          v.striker.play('tip'); v.crowd[1].play('tip', { flow: true, fade: 0.3 });
        }
        if (v.t > 3.8 && v.step === 4) { v.step = 5; say('plays what it learned', { clip: v.striker.clip, time: v.striker.time > 0, old: tried(() => v.striker.play('attack', { loop: false })) }); }
        if (v.t > 0.5 && !v.told) { v.told = true; ctx.platform.event('ready'); say('running', { walker: v.walker.clip, time: v.walker.time > 0, crowd: v.crowd.length }); }
      },
    },
  },
});
