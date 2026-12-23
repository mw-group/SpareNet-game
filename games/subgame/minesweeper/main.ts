// Minesweeper, the pure classic: a tray of glazed tiles over pale stone, numbers that tell how many mines lie beside
// them, and nothing else in the way.
//
// rules.ts holds the field without any picture, solve.ts what can be known for certain (for boards without guessing and
// for hints), view.ts the field as it is seen, play.ts one game, menus.ts the sheets around it, store.ts what is
// remembered, panel.ts and skin.ts buttons and plates, words.ts the texts. check.mjs plays hundreds of boards by itself.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { helpPanel, ownPanel, settingsPanel, statsPanel, toggle } from './menus';
import { Panel, dress } from './panel';
import { H, Play, W, type Setup } from './play';
import { Field, SIZES } from './rules';
import { FONTS, PAL } from './skin';
import { MUSIC, SOUNDS, hear } from './sounds';
import { clock, left, settings, tallies } from './store';
import { PICTURES } from './view';
import { TEXT, langOf } from './words';

let menu: Panel | null = null;
let sheet: Panel | null = null;
let play: Play | null = null;

function home(ctx: Ctx, spot = -2): void {
  const lang = langOf(ctx), w = TEXT[lang], { own } = settings(ctx), all = tallies(ctx), kept = left(ctx), field = Field.from(kept?.field ?? null);
  menu?.close();
  const m = (menu = new Panel(ctx, 20)), over = (p: Panel | null): void => { sheet?.close(); sheet = p; }, tap = (fn: () => void) => (): void => { hear(ctx, 'tap'); fn(); };
  const start = (kind: number): void => { ctx.goto('play', { kind, size: kind < 3 ? SIZES[kind] : settings(ctx).own } satisfies Setup); };
  const back = (): void => { over(null); home(ctx, m.spot); };
  m.light(0, 205, w.title, lang === 'zh' ? 88 : 64, PAL.paper, { font: 'title', gradient: ['#fffaf0', '#f0d9a6'], outline: { color: '#2a1912', width: 5 }, spacing: lang === 'zh' ? 14 : 1 });
  w.sizes.forEach((name, i) => {
    const x = (i - 1.5) * 222, y = 32, size = i < 3 ? SIZES[i] : own;
    const b = m.button(x, y, 208, 214, 'panel', tap(() => { if (i < 3) start(i); else over(ownPanel(ctx, () => start(3), back, (p) => { sheet = p; })); }));
    b.parts.push(m.text(x, y + 66, name, 25, PAL.teal, 'center', undefined, { font: lang === 'en' ? 'text' : 'title' }), m.text(x, y + 24, `${size.w} × ${size.h}`, 27, PAL.ink, 'center', undefined, { font: 'number' }));
    b.parts.push(m.picture(x - 26, y - 20, 'ic-mine', 40), m.text(x + 18, y - 20, String(size.mines), 26, PAL.ink, 'center', undefined, { font: 'number' }));
    if (i < 3) b.parts.push(m.text(x, y - 64, all[i].best ? w.best(clock(all[i].best)) : w.noBest, 16, all[i].best ? PAL.red : PAL.dim));
  });
  const goOn = !!field && !field.result;
  if (goOn) { m.button(-228, -130, 300, 64, 'main', tap(() => { ctx.goto('play', { kind: kept!.kind, size: field.size, field, time: kept!.time } satisfies Setup); }), w.goOn, 23); m.first = 4; }
  const label = m.light(0, -130, w.pure, 21), wide = label.width + 18 + 112, from = (goOn ? 192 : 0) - wide / 2;
  label.x = from + label.width / 2;
  toggle(ctx, m, from + wide - 56, -130, 'pure');
  ([[w.stats, statsPanel], [w.settings, settingsPanel], [w.help, helpPanel]] as const).forEach(([name, panel], i) => m.button((i - 1) * 226, -210, 212, 56, 'side', tap(() => over(panel(ctx, back))), name, 21));
  if (spot > -2) m.resume(spot);
}

export default defineGame({
  screen: { width: W, height: H, orientation: 'landscape' },
  assets: { images: Object.fromEntries([...PICTURES, 'ic-mine', 'ic-flag', 'bg', 'btn-main', 'btn-side', 'panel', 'rail'].map((n) => [n, `img/${n}.png`])), fonts: FONTS, sounds: SOUNDS, music: MUSIC },
  // In the order of a gamepad's buttons: A, X, B, Y, RB, LB.
  actions: {
    move: { kind: 'stick', label: '+', keys: 'both' }, ok: { kind: 'button', label: 'A', keys: ['Space', 'Enter', 'NumpadEnter'] }, flag: { kind: 'button', label: 'X', keys: ['KeyF', 'KeyX'] },
    back: { kind: 'button', label: 'B', keys: ['Backspace'] }, hint: { kind: 'button', label: '?', keys: ['KeyH'] }, larger: { kind: 'button', label: '+', keys: ['WheelUp', 'Equal', 'NumpadAdd'] }, smaller: { kind: 'button', label: '-', keys: ['WheelDown', 'Minus', 'NumpadSubtract'] },
    alt: { kind: 'button', label: 'R', keys: ['Mouse2'] }, mid: { kind: 'button', label: 'M', keys: ['Mouse1'] }, fresh: { kind: 'button', label: 'N', keys: ['KeyN'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
  },
  start: 'title',
  scenes: {
    title: {
      controls: 'none',
      enter(ctx: Ctx) {
        dress(ctx); sheet = menu = null;
        ctx.world.spawn({ x: 0, y: 0, image: 'bg', size: { width: 1720, height: 968 }, layer: -8 });
        ctx.audio.music(settings(ctx).music ? 'quiet' : null, { volume: 0.3 });
        home(ctx);
      },
      update(ctx, dt) {
        const top = sheet ?? menu, p = ctx.input.pointer;
        if (!top) return;
        top.update(dt);
        if (p.pressed) top.press(p.x, p.y); else top.keys();
      },
      leave() { menu = sheet = null; },
    },
    play: {
      controls: 'none',
      enter(ctx: Ctx, data) {
        dress(ctx);
        ctx.audio.music(settings(ctx).music ? 'quiet' : null, { volume: 0.3 });
        play = new Play(ctx, (data as Setup | undefined) ?? { kind: 0, size: SIZES[0] });
      },
      update(_, dt) { play?.update(dt); },
      leave() { play?.leave(); play = null; },
    },
  },
});
