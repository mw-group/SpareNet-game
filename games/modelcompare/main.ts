// Shows a present model of bramblepost (left) beside the one made anew by Codex with Blender (right), in the real engine:
// art-tool/model.mjs makes the new ones, and pictures cannot show whether something flickers when the view moves.
// Not a game and not listed: open /play/modelcompare/. Drag turns the models; the view itself sways slowly, which is what shows a flicker. The buttons change place and motion.
import { defineGame } from '../../engine/api/core';
import { stage3d, type Stage3D, type Thing } from '../../engine/api/stage3d';

type View = { at: [number, number, number]; far: number; pitch: number };
const VIEWS: Record<string, View> = {
  person: { at: [0, 0.85, 0], far: 3.6, pitch: 6 },
  face: { at: [0, 1.15, 0], far: 2, pitch: 2 },
  house: { at: [0, 2.6, 240], far: 19, pitch: 12 },
  away: { at: [0, 3, 360], far: 45, pitch: 5 },
};
const MOVES = ['idle', 'walk', 'run', 'cut2', 'glide', 'climb'];
let s: { stage: Stage3D; people: Thing[]; turning: Thing[]; time: number; view: string; yaw: number; pitch: number; far: number; at: [number, number, number]; free: number; move: number } | null = null;

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape' },
  assets: { models: { heroOld: 'hero-old.glb', heroNew: 'hero-new.glb', houseOld: 'house-old.glb', houseNew: 'house-new.glb', farOld: 'far-old.glb', farNew: 'far-new.glb' } },
  actions: {},
  start: 'hall',
  scenes: {
    hall: {
      enter(ctx) {
        const stage = stage3d(ctx, { sky: { top: '#6db3e8', horizon: '#dcecf0', bottom: '#dcecf0' }, fog: { color: '#dcecf0', near: 110, far: 860 }, light: { dir: [0.3, -1, 0.5], sun: 0.3, ambient: 0.75 } });
        stage.model('ground', [{ kind: 'box', size: [600, 0.2, 700], at: [0, -0.1, 250], color: '#8fb553' }]);
        stage.add('ground');
        const people = [stage.add('heroOld', { x: -0.75, ry: 180 }), stage.add('heroNew', { x: 0.75, ry: 180 })];
        const wrap = (n: string): string => { stage.model('+' + n, [{ kind: 'glb', name: n, bright: true }]); return '+' + n; };
        const homes = [stage.add(wrap('houseOld'), { x: -5.4, z: 240, ry: 180 }), stage.add('houseNew', { x: 5.4, z: 240, ry: 180 })];
        // A village far off: the models for near by up to 60 m from the viewer, behind them those for far away.
        for (let i = 0; i < 3; i++) {
          const z = 360 + i * 30, far = i > 0;
          stage.add(far ? wrap('farOld') : '+houseOld', { x: -9 - i * 5, z, ry: 200 }); stage.add(far ? 'farNew' : 'houseNew', { x: 9 + i * 5, z, ry: 160 });
        }
        const show = (v: string): void => { s!.view = v; s!.free = 0; s!.yaw = 180; };
        const play = (): void => { for (const p of s!.people) p.play(MOVES[s!.move], { loop: true }); };
        const labels: [string, () => void][] = [['人物', () => show('person')], ['脸', () => show('face')], ['房子', () => show('house')], ['远处', () => show('away')], ['换动作', () => { s!.move = (s!.move + 1) % MOVES.length; play(); }]];
        labels.forEach(([label, onTap], i) => ctx.ui.button({ anchor: 'bottom', dx: (i - 2) * 204, dy: 60, label, onTap }));
        ctx.ui.text({ anchor: 'top', dx: -300, dy: -40, text: '现在的', size: 34, color: '#20304a' });
        ctx.ui.text({ anchor: 'top', dx: 300, dy: -40, text: '新做的', size: 34, color: '#20304a' });
        const v = VIEWS.person;
        s = { stage, people, turning: [...people, ...homes], time: 0, view: 'person', yaw: 180, pitch: v.pitch, far: v.far, at: [...v.at], free: 0, move: 0 };
        play();
        (globalThis as { __show?: (view: string, yaw: number, move?: number) => void }).__show = (view, yaw, move) => { show(view); s!.yaw = 180 + yaw; if (move !== undefined) { s!.move = move; play(); } };
      },
      update(ctx, dt) {
        const v = s!, want = VIEWS[v.view], ease = 1 - Math.exp(-4 * dt);
        const look = ctx.input.look;
        v.time += dt;
        if (look.x || look.y) { v.yaw -= look.x; v.pitch = Math.max(-5, Math.min(70, v.pitch + look.y)); v.free = 1; }
        // Left alone, the models turn slowly.
        else if (!v.free) { v.yaw += 9 * dt; v.pitch += (want.pitch - v.pitch) * ease; }
        for (const t of v.turning) t.ry = v.yaw;
        for (let i = 0; i < 3; i++) v.at[i] += (want.at[i] - v.at[i]) * ease;
        v.far += (want.far - v.far) * ease;
        const a = Math.sin(v.time * 0.35) * 0.09, p = (v.pitch * Math.PI) / 180, [x, y, z] = v.at;
        v.stage.view.look({ x: x - Math.sin(a) * Math.cos(p) * v.far, y: Math.max(0.3, y + Math.sin(p) * v.far), z: z - Math.cos(a) * Math.cos(p) * v.far }, { x, y, z });
      },
    },
  },
});
