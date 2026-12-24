// One Spoonful: how many spoons until you know the pot?
import { defineGame, type Actor, type Ctx } from '../../../engine/api/core';
import { PAL, PICTURES, pic } from './art';
import { Cook } from './cook';
import { back, book, ending, shelf, shop, survey, type Go } from './pages';
import { SOUNDS } from './sounds';
import { load, store } from './state';
import { Page, dress } from './ui';
import { T, langOf, say, type Line } from './words';

let page: Page | null = null, cook: Cook | null = null, sheet: Page | null = null, corner: Page | null = null, buy: Page | null = null, swing: { a: Actor; t: number } | null = null;

function how(ctx: Ctx, done: () => void): Page {
  const p = new Page(ctx, 220), lang = langOf(ctx), d = ctx.input.device; p.shade(0.6); p.panel(0, 10, 680, 1040); p.text(0, 470, say(T.how, lang), 46, PAL.ink, { font: 'title' }); let y = 400;
  ([T.how1, T.how2, T.how3, T.how4, d === 'touch' ? T.keysT : d === 'pad' ? T.keysP : T.keysK] as Line[]).forEach((l, i) => { const a = p.text(0, 0, say(l, lang), 29, i === 4 ? '#c0432f' : PAL.ink, { align: 'left', wrap: 590 }); a.y = y - a.height / 2; y -= a.height + 28; }); p.button(0, -440, 300, 84, say(T.back, lang), done, 'main', 32); p.back = done; return p;
}
function pause(ctx: Ctx): void {
  if (sheet || !cook) return; const lang = langOf(ctx), p = (sheet = new Page(ctx, 200)); ctx.platform.mayLeave(true); const go = (): void => { p.kill(); sheet = null; ctx.platform.mayLeave(false); };
  p.shade(); p.panel(0, 40, 560, 450); p.text(0, 196, say(T.paused, lang), 36, PAL.ink, { font: 'title', room: 510 }); p.button(0, 92, 400, 90, say(T.resume, lang), go, 'main', 36); p.button(0, -16, 400, 80, say(T.how, lang), () => { p.kill(); sheet = how(ctx, () => { sheet?.kill(); sheet = null; pause(ctx); }); }, 'side', 30); p.button(0, -118, 400, 80, say(T.quit, lang), () => ctx.goto('shelf'), 'side', 30); p.back = go;
}

export default defineGame({
  screen: { width: 720, height: 1280, orientation: 'portrait' },
  assets: { images: PICTURES, sounds: SOUNDS, fonts: { title: { ja: 'fonts/title.ttf', en: 'fonts/title-en.ttf', zh: 'fonts/title-zh.ttf' }, text: { ja: 'fonts/text.ttf', en: 'fonts/text.ttf', zh: 'fonts/text-zh.ttf' } } },
  // In this order a gamepad has them on A, X, B, Y, RB, LB, RT, LT.
  actions: {
    move: { kind: 'stick', label: 'Stone', keys: 'arrows' }, scoop: { kind: 'button', label: 'Scoop', keys: ['Space'] }, stir: { kind: 'button', label: 'Stir', keys: ['KeyS'] }, scrape: { kind: 'button', label: 'Scrape', keys: ['KeyW'] }, ok: { kind: 'button', label: 'OK', keys: ['Enter', 'NumpadEnter'] },
    right: { kind: 'button', label: '2', keys: ['Digit2', 'Numpad2'] }, left: { kind: 'button', label: '1', keys: ['Digit1', 'Numpad1'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] }, turn: { kind: 'button', label: 'Time', keys: ['KeyT'] },
    t0: { kind: 'button', label: 'Morning', keys: ['KeyZ'] }, t1: { kind: 'button', label: 'Noon', keys: ['KeyX'] }, t2: { kind: 'button', label: 'Night', keys: ['KeyC'] },
  },
  start: 'title',
  scenes: {
    title: {
      controls: 'none',
      enter(ctx) {
        dress(ctx); back(ctx, 0); const lang = langOf(ctx), k = load(ctx), p = (page = new Page(ctx, 40).awake()); const pot = ctx.world.spawn({ x: 0, y: -56, image: pic(ctx, 'pot.0'), layer: 1 }), a = ctx.world.spawn({ x: 60, y: 230, image: pic(ctx, 'spoon.2'), layer: 2 }), b = ctx.world.spawn({ x: 0, y: -56, image: pic(ctx, 'front.0'), layer: 3 }); void pot; void b; swing = { a, t: 0 };
        p.text(0, 512, say(T.title, lang), lang === 1 ? 74 : lang === 2 ? 100 : 96, PAL.ink, { font: 'title', room: 670 }); p.text(0, 420, say(T.under, lang), 27, PAL.ink, { wrap: 620 });
        p.button(0, -372, 440, 112, say(T.start, lang), () => { if (!k.done) ctx.goto('cook', { no: 0 }); else ctx.goto('shelf'); }, 'main', 42); p.button(0, -506, 300, 82, say(T.how, lang), () => { page?.kill(); page = how(ctx, () => ctx.goto('title')); }, 'side', 30); if (ctx.input.device !== 'touch') p.point();
      },
      update(_c, dt) { page?.update(dt); if (swing) { swing.t += dt; const t = swing.t * 1.6; swing.a.x = Math.cos(t) * 130; swing.a.y = 150 + Math.sin(t) * 14; swing.a.angle = Math.cos(t) * -10; } }, leave() { page?.kill(); page = null; swing = null; },
    },
    shelf: {
      controls: 'none',
      enter(ctx, data) {
        dress(ctx); const go: Go = (what, n) => { if (what === 'cook') ctx.goto('cook', { no: n }); else if (what === 'title') ctx.goto('title'); else ctx.goto('shelf', { what, n }); }, d = data as { what?: string; n?: number } | undefined; page = d?.what === 'book' ? book(ctx, go) : d?.what === 'ask' ? survey(ctx, go, d.n ?? 0) : shelf(ctx, go); if (!d?.what || d.what === 'shelf') buy = shop(ctx, () => { buy = null; ctx.goto('shelf', { what: 'none' }); });
      },
      update(_c, dt) { if (buy) buy.update(dt); else page?.update(dt); }, leave() { page?.kill(); page = null; buy?.kill(); buy = null; },
    },
    cook: {
      controls: 'none',
      enter(ctx, data) {
        dress(ctx); const { no } = data as { no: number }, k = load(ctx), ask = (no * 2 + 1 === k.done ? 1 : no * 2 < k.done ? (ctx.random.next() < 0.5 ? 0 : 1) : 0) as 0 | 1; ctx.platform.event('level_start', { pot: no + 1, ask });
        cook = new Cook(ctx, no, ask, () => { const q = load(ctx), i = no * 2 + ask, fresh = i === q.done; if (fresh) q.done++; const end = q.done === 24 && !q.ended; if (end) q.ended = true; store(ctx, q); if (end) ctx.goto('end'); else if (fresh && ask === 0) ctx.goto('cook', { no }); else if (fresh) void ctx.platform.ads.break().then(() => ctx.goto('shelf')); else ctx.goto('cook', { no }); });
        corner = new Page(ctx, 90).awake(); corner.button(314, 604, 72, 62, 'II', () => pause(ctx), 'side', 26);
      },
      update(ctx, dt) { if (sheet) { sheet.update(dt); return; } if (ctx.input.pressed('pause')) { pause(ctx); return; } cook?.update(dt); },
      leave() { sheet?.kill(); sheet = null; cook?.dispose(); cook = null; corner?.kill(); corner = null; },
    },
    end: { controls: 'none', enter(ctx) { dress(ctx); page = ending(ctx, () => ctx.goto('shelf')); }, update(_c, dt) { page?.update(dt); }, leave() { page?.kill(); page = null; } },
  },
});
