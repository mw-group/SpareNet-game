// Two Dogs, One Whistle: both hear everything. To make them do different things, tell one of them to lie down.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { PICTURES, forget, hillside, pic } from './art';
import { Ending, Farm, courseOf, nameOf, open, result, type Going } from './farm';
import { INK } from './look';
import { Run } from './run';
import { SOUNDS } from './sounds';
import { Page, dress, langOf, say, store, type Line } from './ui';
import { T } from './words';

let page: Page | null = null, sheet: Page | null = null, corner: Page | null = null, farm: Farm | null = null, run: Run | null = null, ending: Ending | null = null, age = 0, held = 0, pets: { a: ReturnType<Ctx['world']['spawn']>; x: number }[] = [];

function how(ctx: Ctx, back: () => void): Page {
  const p = new Page(ctx, 220), lang = langOf(ctx), d = ctx.input.device; p.shade(0.55); p.panel(0, 6, 1120, 676); p.text(0, 296, say(T.how, lang), 42, INK, { font: 'title' }); let y = 250;
  ([[d === 'keys' ? T.h1k : T.h1, 'knob'], [d === 'keys' ? T.h2k : d === 'pad' ? T.h2p : T.h2, 'dog.0.0.0'], [T.h3, 'dog.0.3.1'], [T.h4, 'sheep.0.2'], [T.rules, 'whistle']] as [Line, string][]).forEach(([l, im]) => { const a = p.text(50, 0, say(l, lang), 28, INK, { align: 'left', wrap: 880 }), h = Math.max(a.height, 76); a.y = y - h / 2; p.image(-478, a.y, pic(ctx, im), im === 'whistle' ? 0.7 : 0.85); y -= h + 10; });
  p.text(0, y - 16, say(d === 'touch' ? T.keysT : d === 'pad' ? T.keysP : T.keysK, lang), 25, '#4a5674', { room: 1040 }); p.button(0, -276, 280, 72, say(T.back, lang), back, 'main', 30); p.back = back; return p;
}
function pause(ctx: Ctx, g: Going): void {
  if (sheet) return; const lang = langOf(ctx), p = (sheet = new Page(ctx, 200)), go = (): void => { p.kill(); sheet = null; ctx.platform.mayLeave(false); }; ctx.platform.mayLeave(true); p.shade(); p.panel(0, 0, 580, 540); p.text(0, 206, say(T.paused, lang), 42, INK, { font: 'title', room: 520 });
  p.button(0, 112, 420, 86, say(T.resume, lang), go, 'main', 34); p.button(0, 10, 420, 78, say(T.restart, lang), () => ctx.goto('run', g), 'side', 29); p.button(0, -86, 420, 78, say(T.how, lang), () => { p.kill(); sheet = how(ctx, () => { sheet?.kill(); sheet = null; pause(ctx, g); }); }, 'side', 29); p.button(0, -182, 420, 78, say(T.map, lang), () => ctx.goto('farm'), 'side', 29); p.back = go; p.point();
}
const shut = (): void => { sheet?.kill(); page?.kill(); corner?.kill(); sheet = page = corner = null; };

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: { images: PICTURES, sounds: SOUNDS, fonts: { title: { ja: 'fonts/title.ttf', en: 'fonts/title.ttf', zh: 'fonts/title-zh.ttf' }, text: { ja: 'fonts/text.ttf', zh: 'fonts/text-zh.ttf', en: 'fonts/text.ttf' } } },
  // In this order a gamepad has them on A, X, B, Y, RB, LB.
  actions: { move: { kind: 'stick', label: 'Lever', keys: 'both' }, ok: { kind: 'button', label: 'Walk up', keys: ['Space', 'Enter', 'NumpadEnter'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] }, both: { kind: 'button', label: 'Both up', keys: ['KeyK'] }, restart: { kind: 'button', label: 'Again', keys: ['KeyR'] }, right: { kind: 'button', label: 'Right dog', keys: ['KeyL'] }, left: { kind: 'button', label: 'Left dog', keys: ['KeyJ'] }, back: { kind: 'button', label: 'Back', keys: ['Backspace'] } },
  start: 'title',
  scenes: {
    title: {
      controls: 'none',
      enter(ctx) {
        dress(ctx); ctx.audio.loop('meadow', { volume: 0.4 }); forget(ctx, '3'); hillside(ctx, 3); const lang = langOf(ctx), k = open(ctx), p = (page = new Page(ctx, 60).awake()); age = 0; pets = []; for (let i = 0; i < 6; i++) { const a = ctx.world.spawn({ x: -90 + i * 46 - 20 * (i % 2), y: -30 + (i % 3) * 18, image: pic(ctx, `sheep.${i === 4 ? 1 : 0}.2`), layer: 8 - (i % 3) }); a.scaleX = a.scaleY = 0.95; pets.push({ a, x: a.x }); } [0, 1].forEach((s) => { const a = ctx.world.spawn({ x: s ? 330 : -330, y: -40, image: pic(ctx, `dog.${s}.4.${s}`), layer: 9 }); a.scaleX = s ? 1.7 : -1.7; a.scaleY = 1.7; pets.push({ a, x: a.x }); }); const w = ctx.world.spawn({ x: 0, y: 92, image: pic(ctx, 'whistle'), layer: 9 }); w.scaleX = w.scaleY = 1.05; w.angle = 8;
        p.text(0, 246, say(T.title, lang), lang === 2 ? 108 : lang === 1 ? 84 : 82, '#fff6dc', { font: 'title', room: 1160, outline: { color: '#1f3f78', width: 13 } }); p.panel(0, 160, 760, 56, 'note', 1); p.text(0, 160, say(T.under, lang), 27, INK, { room: 720 });
        p.button(0, -178, 480, 108, say(k.begun ? T.go : T.start, lang), () => { const first = !k.begun; k.begun = true; store(ctx, k); if (first) ctx.goto('run', { field: 0, race: false }); else ctx.goto('farm'); }, 'main', 42); p.button(0, -290, 330, 78, say(T.how, lang), () => { sheet = how(ctx, () => { sheet?.kill(); sheet = null; }); }, 'side', 30); p.point();
      },
      update(_c, dt) { age += dt; pets.forEach((q, i) => { q.a.y += Math.cos(age * 1.6 + i * 1.3) * dt * 3; }); if (sheet) sheet.update(dt); else page?.update(dt); }, leave() { shut(); pets = []; },
    },
    farm: { controls: 'none', enter(ctx) { dress(ctx); ctx.audio.loop('meadow', { volume: 0.3 }); farm = new Farm(ctx, (g) => (g === 'title' ? ctx.goto('title') : ctx.goto('run', g))); }, update(_c, dt) { farm?.update(dt); }, leave() { farm?.kill(); farm = null; } },
    run: {
      controls: 'none',
      enter(ctx, data) {
        dress(ctx); const g = (data ?? { field: 0, race: false }) as Going, k = open(ctx); held = 0; ctx.platform.event('level_start', { field: g.field + 1, race: g.race ? 1 : 0 });
        run = new Run(ctx, { course: courseOf(g), field: g.field < 0 ? 3 : g.field, race: g.race, level: k.level, pair: k.pair, name: nameOf(g), lesson: k.outing === 0 && g.field === 0 ? 1 : k.outing <= 2 && g.field === 1 ? 2 : 0 }, (t) => { corner?.kill(); corner = null; page = result(ctx, g, t, (w) => { const on = (): void => { if (w === 'again') ctx.goto('run', g); else if (typeof w === 'string') ctx.goto(w); else ctx.goto('run', w); }; if (k.runs % 5 === 4 && w !== 'end') void ctx.platform.ads.break().then(on); else on(); }); }); corner = new Page(ctx, 90).awake(); corner.button(584, 320, 84, 62, 'II', () => { if (!page) pause(ctx, g); }, 'side', 28); held = -0.001; ctx.input.controls('none'); (run as Run & { g?: Going }).g = g;
      },
      update(ctx, dt) { const g = (run as (Run & { g?: Going }) | null)?.g; if (sheet) { sheet.update(dt); return; } if (page) { run?.update(dt); page.update(dt); return; } if (g && ctx.input.pressed('pause')) { pause(ctx, g); return; } held = ctx.input.down('restart') ? Math.max(0, held) + dt : 0; if (g && held > 0.5) { ctx.goto('run', g); return; } run?.update(dt); }, leave() { shut(); run?.kill(); run = null; },
    },
    end: { controls: 'none', enter(ctx) { dress(ctx); ctx.audio.loop('meadow', { volume: 0.35 }); ctx.platform.event('game_over', { ended: 1 }); ending = new Ending(ctx, () => ctx.goto('farm')); }, update(_c, dt) { ending?.update(dt); }, leave() { ending?.kill(); ending = null; } },
  },
});
