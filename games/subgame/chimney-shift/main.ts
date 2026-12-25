// Chimney Shift: one stork sits, one flies, then they swap. Thirty days, five chimneys, fifteen children.
import { defineGame, type Actor, type Ctx } from '../../../engine/api/core';
import { PICTURES, pic } from './art';
import { First, South } from './first';
import { INK } from './look';
import { Album, Ending, Morning, Pairs, evening, open, roof, today, type Save } from './pages';
import { Play } from './play';
import { Day, pairRules } from './rules';
import { SOUNDS } from './sounds';
import { Page, dress, langOf, say, store, type Line } from './ui';
import { T } from './words';

interface View { update(dt: number): void; kill(): void }
let page: Page | null = null, sheet: Page | null = null, corner: Page | null = null, view: View | null = null, play: Play | null = null, save: Save, birds: Actor[] = [], age = 0;

function how(ctx: Ctx, back: () => void): Page {
  const p = new Page(ctx, 220), lang = langOf(ctx), d = ctx.input.device; p.shade(0.55); p.panel(0, 6, 1140, 690); p.text(0, 304, say(T.how, lang), 42, INK, { font: 'title' }); let y = 262;
  ([[T.r1, 'fly.0.1.1', 0.42], [T.r2, 'chick.1.1', 0.8], [T.r3, 'food.3', 0.9], [T.r4, 'crow.0', 0.7], [T.r5, 'food.0', 1]] as [Line, string, number][]).forEach(([l, im, s]) => { const a = p.text(60, 0, say(l, lang), 28, INK, { align: 'left', wrap: 900 }), h = Math.max(a.height, 66); a.y = y - h / 2; p.image(-478, a.y, pic(ctx, im), s); y -= h + 10; });
  const k = p.text(0, 0, say(d === 'touch' ? T.keysT : d === 'pad' ? T.keysP : T.keysK, lang), 25, '#5d5874', { wrap: 1040 }); k.y = y - k.height / 2 - 4; p.button(0, -284, 280, 74, say(T.back, lang), back, 'main', 30); p.back = back; return p;
}
function pause(ctx: Ctx): void {
  if (sheet) return; const lang = langOf(ctx), p = (sheet = new Page(ctx, 200)), go = (): void => { p.kill(); sheet = null; ctx.platform.mayLeave(false); }; ctx.platform.mayLeave(true); p.shade(); p.panel(0, 0, 580, 540); p.text(0, 206, say(T.paused, lang), 42, INK, { font: 'title', room: 520 });
  p.button(0, 112, 420, 86, say(T.resume, lang), go, 'main', 34); p.button(0, 10, 420, 78, say(T.restart, lang), () => { const k = open(ctx); k.snap = null; store(ctx, k); ctx.goto('day'); }, 'side', 29); p.button(0, -86, 420, 78, say(T.how, lang), () => { p.kill(); sheet = how(ctx, () => { sheet?.kill(); sheet = null; pause(ctx); }); }, 'side', 29); p.button(0, -182, 420, 78, say(T.leave, lang), () => ctx.goto(open(ctx).pair ? 'pairs' : 'morning'), 'side', 29); p.back = go; p.point();
}
const shut = (): void => { sheet?.kill(); page?.kill(); corner?.kill(); view?.kill(); play?.kill(); sheet = page = corner = null; view = play = null; birds = []; };
/** Where somebody who comes back goes on. */
const onward = (k: Save): string => (k.flight === 4 ? 'south' : k.flight >= 0 ? 'first' : k.ended ? 'pairs' : 'morning');
const simple = (make: (ctx: Ctx) => View): { controls: 'none'; enter(ctx: Ctx): void; update(ctx: Ctx, dt: number): void; leave(): void } => ({ controls: 'none', enter(ctx) { dress(ctx); view = make(ctx); }, update(_c, dt) { view?.update(dt); }, leave: shut });

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: { images: PICTURES, sounds: SOUNDS, fonts: { title: { ja: 'fonts/title.ttf', en: 'fonts/title.ttf', zh: 'fonts/title-zh.ttf' }, text: { ja: 'fonts/text.ttf', zh: 'fonts/text-zh.ttf', en: 'fonts/text.ttf' } } },
  // The first four in this order lie on A, X, B, Y of a gamepad. For two people each side has its own keys.
  actions: {
    move: { kind: 'stick', label: 'Fly', keys: 'both' }, move2: { kind: 'stick', label: 'Fly', keys: 'none', player: 2 }, ok: { kind: 'button', label: 'Beak', keys: ['Space', 'Enter', 'NumpadEnter'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] }, turn: { kind: 'button', label: 'Turn back', keys: ['KeyG'] }, change: { kind: 'button', label: 'Change', keys: ['Tab', 'KeyE'] }, back: { kind: 'button', label: 'Back', keys: ['Backspace'] },
    lact: { kind: 'button', label: 'Left beak', keys: ['KeyF'] }, lturn: { kind: 'button', label: 'Left back', keys: ['KeyG'] }, lup: { kind: 'button', label: 'Left up', keys: ['KeyW'] }, ldown: { kind: 'button', label: 'Left down', keys: ['KeyS'] }, lleft: { kind: 'button', label: 'Left left', keys: ['KeyA'] }, lright: { kind: 'button', label: 'Left right', keys: ['KeyD'] },
    act2: { kind: 'button', label: 'Beak', player: 2 }, hold2: { kind: 'button', label: 'Hold', player: 2 }, turn2: { kind: 'button', label: 'Turn back', player: 2 }, ract: { kind: 'button', label: 'Right beak', keys: ['Enter', 'NumpadEnter'], player: 2 }, rturn: { kind: 'button', label: 'Right back', keys: ['ShiftRight'], player: 2 }, rup: { kind: 'button', label: 'Right up', keys: ['ArrowUp'], player: 2 }, rdown: { kind: 'button', label: 'Right down', keys: ['ArrowDown'], player: 2 }, rleft: { kind: 'button', label: 'Right left', keys: ['ArrowLeft'], player: 2 }, rright: { kind: 'button', label: 'Right right', keys: ['ArrowRight'], player: 2 },
  },
  start: 'title',
  scenes: {
    title: {
      controls: 'none',
      enter(ctx) {
        dress(ctx); ctx.audio.loop('village', { volume: 0.4 }); const lang = langOf(ctx), k = open(ctx); age = 0; birds = roof(ctx, k.ended ? 4 : today(k).nest, 'fair', -330, 1.12, 4); const fly = ctx.world.spawn({ x: 420, y: 60, image: pic(ctx, 'fly.1.0.1'), layer: 9 }); fly.scaleX = -1.3; fly.scaleY = 1.3; birds[1].kill(); birds = [birds[0], fly]; const p = (page = new Page(ctx, 60).awake());
        p.text(0, 262, say(T.title, lang), lang === 1 ? 84 : 104, '#fff8e8', { font: 'title', room: 1160, outline: { color: '#1f3a6b', width: 14 } }); p.panel(0, 172, 860, 56, 'note', 1); p.text(0, 172, say(T.under, lang), 27, INK, { room: 820 }); const go = (duo: boolean) => (): void => { const s = open(ctx), first = !s.begun; s.begun = true; if (s.duo !== duo) s.snap = null; s.duo = duo; store(ctx, s); ctx.goto(first ? 'day' : onward(s)); };
        p.button(300, -92, 420, 104, say(T.one, lang), go(false), 'main', 40); p.button(300, -206, 420, 88, say(T.two, lang), go(true), k.duo ? 'gold' : 'side', 34); p.button(300, -304, 280, 70, say(T.how, lang), () => { sheet = how(ctx, () => { sheet?.kill(); sheet = null; }); }, 'side', 28); p.first(k.duo ? 1 : 0).point();
      },
      update(ctx, dt) { age += dt; birds.forEach((b, i) => { b.y += Math.cos(age * 1.5 + i * 1.3) * dt * (i ? 26 : 4); }); birds[1]?.setImage(pic(ctx, `fly.1.${[0, 1, 2, 1][Math.floor(age * 5) % 4]}.1`)); if (sheet) sheet.update(dt); else page?.update(dt); }, leave: shut,
    },
    morning: simple((ctx) => new Morning(ctx, (s) => ctx.goto(s))),
    album: simple((ctx) => new Album(ctx, () => { const k = open(ctx); ctx.goto(k.ended ? 'pairs' : 'morning'); })),
    pairs: simple((ctx) => new Pairs(ctx, (s) => ctx.goto(s))),
    first: { controls: 'none', enter(ctx) { dress(ctx); const k = open(ctx); view = new First(ctx, Math.max(0, Math.min(3, k.flight)), k.duo, () => { const s = open(ctx); s.flight = -1; store(ctx, s); ctx.platform.event('nest_flown', { nest: k.flight + 1 }); void ctx.platform.ads.break().then(() => ctx.goto('morning')); }); }, update(_c, dt) { view?.update(dt); }, leave: shut },
    south: { controls: 'none', enter(ctx) { dress(ctx); view = new South(ctx, open(ctx).duo, () => { const s = open(ctx); s.flight = -1; s.ended = true; store(ctx, s); ctx.platform.event('game_over', { ended: 1, days: s.days }); ctx.goto('end'); }); }, update(_c, dt) { view?.update(dt); }, leave: shut },
    end: simple((ctx) => new Ending(ctx, () => ctx.goto('pairs'))),
    day: {
      controls: 'none',
      enter(ctx) {
        dress(ctx); save = open(ctx); const k = save, r = k.pair ? pairRules(k.pair.i, k.pair.d) : today(k), day = new Day(r, k.kit, () => ctx.random.next(), k.pair ? 0 : k.left); if (k.snap) Object.assign(day, k.snap, { notes: [] }); ctx.platform.event('level_start', { day: k.pair ? 100 + k.pair.i : k.day, two: k.duo ? 1 : 0 });
        play = new Play(ctx, day, { duo: k.duo, seen: k.seen, lesson: k.day === 1 && !k.pair, onSeen: () => store(ctx, k), onChoice: () => { if (day.trips.length) { const { r: _r, kit: _k, rnd: _f, long: _l, ...rest } = day as unknown as Record<string, unknown>; k.snap = JSON.parse(JSON.stringify(rest)) as object; store(ctx, k); } }, onOver: () => { corner?.kill(); corner = null; ctx.platform.event('level_end', { day: k.pair ? 100 + k.pair.i : k.day, fed: day.fed, need: r.need }); ctx.audio.play(day.enough ? 'done' : 'sleep', { volume: 0.5 }); page = evening(ctx, day, k, (s) => ctx.goto(s)); if (ctx.input.device !== 'touch') page.point(); } });
        corner = new Page(ctx, 90).awake(); corner.button(584, 322, 84, 62, 'II', () => { if (!page) pause(ctx); }, 'side', 28);
      },
      update(ctx, dt) { if (sheet) { sheet.update(dt); return; } if (page) { page.update(dt); return; } if (ctx.input.pressed('pause')) { pause(ctx); return; } play?.update(dt); }, leave: shut,
    },
  },
});
