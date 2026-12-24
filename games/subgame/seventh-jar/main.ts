// The Seventh Jar: feed living dough by the spoon, watch its top, and bake it the moment it lies flat.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { PAL, PICTURES, pic } from './art';
import { Kitchen } from './kitchen';
import { Ending, Shelf, backdrop, book, evening, letters, onTurn, split, still } from './pages';
import { load, type Shown } from './state';
import { Page, dress } from './ui';
import { T, langOf, say, type Line } from './words';

let page: Page | null = null, kitchen: Kitchen | null = null, sheet: Page | null = null, corner: Page | null = null, shelf: Shelf | null = null, ending: Ending | null = null;

function how(ctx: Ctx, back: () => void): Page {
  const p = new Page(ctx, 220), lang = langOf(ctx), d = ctx.input.device; p.shade(0.6); p.panel(0, 10, 680, 1080); p.text(0, 490, say(T.how, lang), 44, PAL.brick, { font: 'title' }); p.image(0, 398, pic(ctx, 'lbl.flat'), 2, 4);
  let y = 318; const lines: Line[] = [T.how1, T.how2, T.how3, T.how4, d === 'touch' ? T.keysT : d === 'pad' ? T.keysP : T.keysK];
  lines.forEach((l, i) => { const a = p.text(0, 0, say(l, lang), lang === 'en' ? 27 : 29, i === 4 ? PAL.brick : PAL.ink, { align: 'left', wrap: 600 }); a.y = y - a.height / 2; y -= a.height + 20; });
  p.button(0, -462, 300, 78, say(T.back, lang), back, 'main', 32); p.back = back; return p;
}
function rooms(ctx: Ctx, what: string, focus?: number): void {
  page?.kill(); page = null; const home = (): void => rooms(ctx, 'evening');
  if (what === 'morning') { ctx.goto('morning'); return; } if (what === 'title') { ctx.goto('title'); return; }
  page = what === 'book' ? book(ctx, home) : what === 'letters' ? letters(ctx, home) : what === 'split' ? split(ctx, home) : evening(ctx, (w, f) => (w === 'evening' ? ctx.goto('evening', { focus: f }) : rooms(ctx, w)), focus);
}
function pause(ctx: Ctx): void {
  if (sheet || !kitchen) return;
  const lang = langOf(ctx), p = (sheet = new Page(ctx, 200)); ctx.platform.mayLeave(true); ctx.time.scale = 1;
  const go = (): void => { p.kill(); sheet = null; ctx.platform.mayLeave(false); };
  p.shade(); p.panel(0, 40, 520, 430); p.text(0, 190, say(T.paused, lang), 42, PAL.brick, { font: 'title', room: 480 });
  p.button(0, 90, 380, 88, say(T.resume, lang), go, 'main', 36); p.button(0, -12, 380, 76, say(T.how, lang), () => { p.kill(); sheet = how(ctx, () => { sheet?.kill(); sheet = null; pause(ctx); }); }, 'side', 30); p.button(0, -108, 380, 76, say(T.quit, lang), () => ctx.goto('title'), 'side', 30); p.back = go;
}
const SOUNDS = Object.fromEntries(['tap', 'pour', 'water', 'door', 'oven', 'crust1', 'crust2', 'crust3', 'dry', 'bell', 'set', 'page', 'crack', 'woke', 'done', 'soon', 'buy', 'feast', 'rain', ...[1, 2, 3, 4, 5, 6, 7].map((n) => 'puff' + n)].map((n) => [n, `sfx/${n}.wav`]));

export default defineGame({
  screen: { width: 720, height: 1280, orientation: 'portrait' },
  assets: { images: PICTURES, sounds: SOUNDS, fonts: { title: { ja: 'fonts/title.ttf', en: 'fonts/title.ttf', zh: 'fonts/title-zh.ttf' }, text: 'fonts/text.ttf' } },
  // In this order a gamepad has them on A, X, B, Y, RB, LB, RT, LT.
  actions: {
    move: { kind: 'stick', label: 'Choose', keys: 'arrows' },
    bake: { kind: 'button', label: 'Bake', keys: ['Space'] }, tray: { kind: 'button', label: 'Flour', keys: ['KeyE'] }, back: { kind: 'button', label: 'Back', keys: ['Backspace'] }, go: { kind: 'button', label: 'Open', keys: ['Enter', 'NumpadEnter'] },
    spare1: { kind: 'button', label: '', keys: [] }, spare2: { kind: 'button', label: '', keys: [] }, fast: { kind: 'button', label: 'Fast', keys: ['KeyF'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
    k1: { kind: 'button', label: '1', keys: ['Digit1', 'Numpad1'] }, k2: { kind: 'button', label: '2', keys: ['Digit2', 'Numpad2'] }, k3: { kind: 'button', label: '3', keys: ['Digit3', 'Numpad3'] }, k4: { kind: 'button', label: '4', keys: ['Digit4', 'Numpad4'] },
  },
  start: 'title',
  scenes: {
    title: {
      controls: 'none',
      enter(ctx) {
        dress(ctx); backdrop(ctx); const lang = langOf(ctx), k = load(ctx), p = (page = new Page(ctx, 40)), fresh = k.day === 1 && k.chapter === 0;
        // Six jars at their heights, the seventh in front.
        [0.3, 0.98, 0.7, 0.5, 1.05, 0.85].forEach((g, i) => still(ctx, i, (['www', 'wwg', 'rrg', 'ggw', 'wcc', 'rwg'][i].split('') as ('w' | 'r' | 'g' | 'c')[]), g, -282 + i * 113, i % 2 ? 92 : 92, 0.86, 1));
        still(ctx, 6, ['g', 'r', 'g', 'w', 'g', 'r', 'g', 'c'], k.ended ? 0.9 : -1, 0, -196, 1.7, 3); const gl = ctx.world.spawn({ x: 0, y: -60, image: pic(ctx, 'glow'), layer: 2 }); gl.scaleX = gl.scaleY = 3; gl.alpha = 0.7; ctx.time.every(0.05, () => { gl.alpha = 0.65 + 0.15 * Math.sin(ctx.time.now * 1.4); });
        p.panel(0, 506, 660, 200); p.text(0, 536, say(T.title, lang), lang === 'zh' ? 104 : lang === 'ja' ? 74 : 72, PAL.brick, { font: 'title', room: 610 }); p.text(0, 442, say(T.under, lang), 27, PAL.ink, { room: 620 });
        p.button(0, -330, 420, 104, say(fresh ? T.start : T.goOn, lang), () => ctx.goto(fresh ? 'morning' : 'evening'), 'main', 42); p.button(-134, -452, 252, 78, say(T.how, lang), () => { page?.kill(); page = how(ctx, () => ctx.goto('title')); }, 'side', 29); p.button(134, -452, 252, 78, say(T.book, lang), () => { page?.kill(); page = book(ctx, () => ctx.goto('title')); }, 'side', 29);
      },
      update(_c, dt) { page?.update(dt); }, leave() { page?.kill(); page = null; },
    },
    morning: {
      controls: 'none',
      enter(ctx) { dress(ctx); kitchen = new Kitchen(ctx, (s) => ctx.goto('shelf', s)); corner = new Page(ctx, 90).awake(); corner.button(328, 582, 56, 60, 'II', () => pause(ctx), 'side', 24); },
      update(ctx, dt) { if (sheet) { sheet.update(dt); return; } if (ctx.input.pressed('pause')) { pause(ctx); return; } kitchen?.update(dt); },
      leave() { sheet?.kill(); sheet = null; kitchen = null; corner?.kill(); corner = null; },
    },
    shelf: {
      controls: 'none',
      enter(ctx, data) { dress(ctx); const s = data as Shown; shelf = new Shelf(ctx, s, () => { if (s.done && s.chapter === 11) { ctx.goto('end'); return; } const on = (): void => ctx.goto('evening', { letter: s.done }); if (s.done && s.chapter % 3 === 2) void ctx.platform.ads.break().then(on); else on(); }); },
      update(_c, dt) { shelf?.update(dt); }, leave() { shelf?.page.kill(); shelf = null; },
    },
    evening: {
      controls: 'none',
      enter(ctx, data) { dress(ctx); backdrop(ctx); onTurn((p) => { page = p; }); const d = data as { letter?: boolean; focus?: number } | undefined; rooms(ctx, d?.letter || load(ctx).read < 0 ? 'letters' : 'evening', d?.focus); },
      update(_c, dt) { page?.update(dt); }, leave() { page?.kill(); page = null; },
    },
    end: { controls: 'none', enter(ctx) { dress(ctx); const k = load(ctx); k.ended = true; ctx.save.set('shop', k); ending = new Ending(ctx, () => ctx.goto('evening', { letter: true })); }, update(_c, dt) { ending?.update(dt); }, leave() { ending?.page.kill(); ending = null; } },
  },
});
