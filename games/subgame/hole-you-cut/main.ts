// The Hole You Cut: whatever fits through can come through.
import { defineGame, type Ctx, type SceneDef } from '../../../engine/api/core';
import { PICTURES } from './art';
import { book, door, dusk, ending, how, more, morning, title, type Go, type View } from './pages';
import { Play, type Kind, type Result } from './play';
import { DOORS, NIGHTS } from './rules';
import { Screen } from './screen';
import { SOUNDS } from './sounds';
import { Menu } from './ui';
import { T, langOf, say } from './words';

let screen: Screen, view: View | null = null, play: Play | null = null, pause: Menu | null = null, help: View | null = null, corner: Menu | null = null, age = 0;
const LONG = { len: 300, ice: 0.08, guests: [], need: 0 };
const go = (ctx: Ctx): Go => (scene, data) => ctx.goto(scene, data);
const page = (make: (ctx: Ctx, data: { no: number; kind: Kind; r: Result }) => View): SceneDef => ({
  controls: 'none', enter(ctx: Ctx, data: unknown) { screen = new Screen(ctx); view = make(ctx, (data ?? {}) as { no: number; kind: Kind; r: Result }); view.draw(screen, age); },
  update(_c: Ctx, dt: number) { age += dt; view?.menu.update(dt); if (view && screen.due(dt)) view.draw(screen, age); }, leave() { view?.menu.kill(); view = null; },
});
function stop(ctx: Ctx): void {
  const lang = langOf(ctx), m = (pause = new Menu(ctx, 50)); ctx.platform.mayLeave(true); const on = (): void => { m.kill(); pause = null; ctx.platform.mayLeave(false); };
  m.plate(20, 92, 140, 142, 'dull'); m.text(90, 110, say(T.paused, lang), 38, '#fff1bd', { font: 'title', room: 520 }); m.button(34, 126, 112, 30, say(T.resume, lang), on, 'main', 38); m.button(34, 164, 112, 26, say(T.how, lang), () => { m.kill(); help = how(ctx, () => { help?.menu.kill(); help = null; stop(ctx); }); }, 'side', 30); m.button(34, 198, 112, 26, say(T.quit, lang), () => ctx.goto('title'), 'side', 30); m.back = on;
}

export default defineGame({
  screen: { width: 720, height: 1280, orientation: 'portrait' },
  assets: { images: PICTURES, sounds: SOUNDS, fonts: { title: { ja: 'fonts/title.ttf', en: 'fonts/title-en.ttf', zh: 'fonts/title-zh.ttf' }, text: { ja: 'fonts/text.ttf', en: 'fonts/text.ttf', zh: 'fonts/text-zh.ttf' } } },
  // In this order a gamepad has them on A, X, B, Y, RB, LB.
  actions: {
    move: { kind: 'stick', label: 'Water', keys: 'arrows' }, go: { kind: 'button', label: 'Line', keys: ['Space'] }, saw: { kind: 'button', label: 'Saw', keys: ['KeyA'] }, cut: { kind: 'button', label: 'Cut', keys: ['KeyS'] }, fill: { kind: 'button', label: 'Fill', keys: ['KeyD'] }, store: { kind: 'button', label: 'Store', keys: ['KeyF'] }, shovel: { kind: 'button', label: 'Shovel', keys: ['KeyG'] },
    ok: { kind: 'button', label: 'OK', keys: ['Enter', 'NumpadEnter'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] }, l1: { kind: 'button', label: '1', keys: ['Digit1', 'Numpad1'] }, l2: { kind: 'button', label: '2', keys: ['Digit2', 'Numpad2'] }, l3: { kind: 'button', label: '3', keys: ['Digit3', 'Numpad3'] }, l4: { kind: 'button', label: '4', keys: ['Digit4', 'Numpad4'] },
  },
  start: 'title',
  scenes: {
    title: page((ctx) => title(ctx, go(ctx))), how: page((ctx) => how(ctx, () => ctx.goto('title'))), dusk: page((ctx, d) => dusk(ctx, go(ctx), d.no)), morning: page((ctx, d) => morning(ctx, go(ctx), d.kind, d.no, d.r)), book: page((ctx) => book(ctx, go(ctx))), more: page((ctx) => more(ctx, go(ctx))), door: page((ctx, d) => door(ctx, go(ctx), d.no)), end: page((ctx) => ending(ctx, go(ctx))),
    night: {
      controls: 'none',
      enter(ctx, data) {
        const { kind, no } = data as { kind: Kind; no: number }; screen = new Screen(ctx); ctx.platform.event('level_start', { kind, night: no + 1 }); play = new Play(ctx, kind, no, kind === 'night' ? NIGHTS[no] : kind === 'door' ? DOORS[no] : LONG, (r) => ctx.goto('morning', { kind, no, r }));
        corner = new Menu(ctx, 22); corner.button(159, 2, 19, 17, 'II', () => stop(ctx), 'side', 26); play.draw(screen);
      },
      update(ctx, dt) {
        age += dt; if (help) help.menu.update(dt); else if (pause) pause.update(dt); else { const [x, y] = [ctx.input.pointer.x / 4 + 90, 160 - ctx.input.pointer.y / 4]; if (ctx.input.pressed('pause') || (ctx.input.pointer.pressed && x > 154 && y < 24)) { stop(ctx); ctx.audio.play('tap', { volume: 0.6 }); } else play?.update(dt); }
        if (!play || !screen.due(dt)) return; if (help) help.draw(screen, age); else { play.draw(screen, corner, pause); }
      },
      leave() { play?.dispose(); play = null; pause?.kill(); pause = null; help?.menu.kill(); help = null; corner?.kill(); corner = null; },
    },
  },
});
