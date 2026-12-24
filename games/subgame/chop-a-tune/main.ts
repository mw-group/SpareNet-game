// Chop a Tune: hear how long the notes are, cut a root into pieces as long, and let the pan sing it back.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { PAL, PICTURES, pic } from './art';
import { Kitchen, seat, sing } from './play';
import { SOUNDS } from './sounds';
import { load, store } from './state';
import { Ending, Jars, Painter, guests, shop } from './street';
import { TUNES, inCarrot, type Tune } from './tunes';
import { Page, dress } from './ui';
import { T, langOf, say, type Line } from './words';

let page: Page | null = null, kitchen: Kitchen | null = null, jars: Jars | null = null, ending: Ending | null = null, sheet: Page | null = null;
const jobs = new Painter();
const place = { part: 0, pick: 1, carrot: false };
const FREE: Tune = { no: 0, who: 'ding', rows: [[{ len: 16, kind: 'r' }]], pitch: [[0, 1, 2, 4, 5, 7, 5, 4, 2, 1]], beat: 0.6 };

function how(ctx: Ctx, back: () => void): Page {
  const p = new Page(ctx, 220), lang = langOf(ctx), d = ctx.input.device;
  p.shade(0.7); p.panel(0, 6, 820, 470); p.text(0, 208, say(T.how, lang), 32, '#8a2e24', { font: 'title' });
  let y = 172; const lines: Line[] = [T.how1, T.how2, T.how3, T.how4, d === 'touch' ? T.keysT : d === 'pad' ? T.keysP : T.keysK];
  lines.forEach((l, i) => { const a = p.text(14, 0, say(l, lang), 20, i === 4 ? '#8a2e24' : PAL.ink, { align: 'left', wrap: 720 }); a.x = 10; a.y = y - a.height / 2; y -= a.height + 11; });
  p.button(0, -182, 220, 52, say(T.back, lang), back, 'main'); p.back = back;
  return p;
}
function street(ctx: Ctx, what: 'guests' | 'shop' | 'jars', first = -1): void {
  page?.kill(); page = null; jars?.kill(); jars = null; jobs.clear();
  const go = (s: string, d?: unknown): void => ctx.goto(s, d), home = (): void => street(ctx, 'guests');
  if (what === 'jars') { jars = new Jars(ctx, jobs, home); return; }
  page = what === 'shop' ? shop(ctx, home, (i) => street(ctx, 'shop', i)) : guests(ctx, jobs, place, go, (w, i) => street(ctx, w, i));
  if (what === 'guests' && first < 0) page.first(5 + Math.min(45, load(ctx).at, 9) + 0);
  if (first >= 0) { page.first(first); if (ctx.input.device !== 'touch') page.point(); }
}
function pause(ctx: Ctx): void {
  if (sheet || !kitchen) return;
  const lang = langOf(ctx), p = (sheet = new Page(ctx, 200)); kitchen.end(); ctx.platform.mayLeave(true); ctx.time.scale = 1;
  const go = (): void => { p.kill(); sheet = null; ctx.platform.mayLeave(false); };
  p.shade(); p.panel(0, 26, 420, 292); p.text(0, 130, say(T.paused, lang), 32, '#8a2e24', { font: 'title' });
  p.button(0, 66, 300, 58, say(T.resume, lang), go, 'main', 25); p.button(0, -4, 300, 50, say(T.how, lang), () => { p.kill(); sheet = how(ctx, () => { sheet?.kill(); sheet = null; pause(ctx); }); }); p.button(0, -68, 300, 50, say(T.street, lang), () => ctx.goto('street')); p.back = go;
}

export default defineGame({
  screen: { width: 960, height: 540, orientation: 'landscape' },
  assets: { images: PICTURES, sounds: SOUNDS, fonts: { title: { ja: 'fonts/title.ttf', en: 'fonts/title.ttf', zh: 'fonts/title-zh.ttf' }, text: 'fonts/text.ttf' } },
  // In this order a gamepad has them on A, X, B, Y, RB, LB, RT, LT.
  actions: {
    move: { kind: 'stick', label: 'Move', keys: 'both' },
    cut: { kind: 'button', label: 'Cut', keys: ['Space'] }, shave: { kind: 'button', label: 'Shave', keys: ['KeyX'] }, stop: { kind: 'button', label: 'Back', keys: ['Backspace'] }, hum: { kind: 'button', label: 'Hear', keys: ['KeyH'] },
    hotter: { kind: 'button', label: 'Hot', keys: ['KeyE'] }, cooler: { kind: 'button', label: 'Low', keys: ['KeyQ'] }, pan: { kind: 'button', label: 'Pan', keys: ['Enter', 'NumpadEnter'] }, swap: { kind: 'button', label: 'Swap', keys: ['KeyC'] },
    more: { kind: 'button', label: 'Hot', keys: ['WheelUp'] }, less: { kind: 'button', label: 'Low', keys: ['WheelDown'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
  },
  start: 'title',
  scenes: {
    title: {
      controls: 'none',
      enter(ctx) {
        dress(ctx); const lang = langOf(ctx), k = load(ctx), p = (page = new Page(ctx, 40)), s = (n: string, x: number, y: number, l: number): ReturnType<typeof ctx.world.spawn> => ctx.world.spawn({ x, y, image: pic(ctx, n), layer: l });
        s('bg', 0, 0, -50); s('sign', 0, 176, 4);
        p.text(0, 170, say(T.title, lang), lang === 'en' ? 58 : 56, '#a83a2a', { font: 'title', room: 460 }); p.text(0, 76, say(T.under, lang), 20, PAL.cream, { room: 640, shadow: { color: '#1a0a18', dy: -2, blur: 3 } });
        // The first three guests sit there and hum to themselves, one after the other, without a sound.
        const g = [seat(ctx, 'pupil', -250, -22, 1, 1), seat(ctx, 'ding', 0, -16, 1.08, 1), seat(ctx, 'cat', 250, -22, 1, 1)]; let i = 0; void sing;
        ctx.time.every(0.62, () => { const a = g[i++ % 3], y = a.body.y; if (a.body.alive) { a.mouth.setImage(a.open); void a.hands[1].tween({ y: a.hands[1].y + 12 }, 0.1).then(() => a.hands[1].tween({ y: a.hands[1].y - 12 }, 0.14)); ctx.time.after(0.4, () => a.mouth.setImage(a.shut)); void y; } });
        const b = s('board', 0, -186, 0); b.scaleX = 1.02;
        p.button(0, -158, 330, 66, say(k.at > 1 && !k.ended ? T.goOn : T.start, lang), () => { if (k.at <= 45 && !k.ended) ctx.goto('play', { no: Math.min(45, k.at), mode: 'guest' }); else ctx.goto('street'); }, 'main', 28);
        p.button(-93, -226, 180, 50, say(T.guests, lang), () => ctx.goto('street')); p.button(93, -226, 180, 50, say(T.how, lang), () => { page?.kill(); page = how(ctx, () => ctx.goto('title')); });
      },
      update(_c, dt) { page?.update(dt); }, leave() { page?.kill(); page = null; },
    },
    street: {
      controls: 'none',
      enter(ctx, data) {
        dress(ctx); ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, 'bg'), layer: -50 }); const k = load(ctx), want = (data as { what?: 'shop' } | undefined)?.what;
        place.pick = Math.min(45, k.at); place.part = Math.floor((place.pick - 1) / 9); place.carrot = false; street(ctx, want ?? 'guests');
      },
      update(_c, dt) { jobs.update(); page?.update(dt); jars?.update(dt); }, leave() { page?.kill(); page = null; jars?.kill(); jars = null; jobs.clear(); },
    },
    play: {
      controls: 'none',
      enter(ctx, data) {
        dress(ctx); const { no, mode } = data as { no: number; mode: 'guest' | 'carrot' | 'free' }, base = no ? TUNES[no - 1] : FREE;
        kitchen = new Kitchen(ctx, mode === 'carrot' ? inCarrot(base) : base, mode, (next) => {
          const k = load(ctx);
          if (next && mode === 'guest' && no === 45 && !k.ended) { k.ended = true; store(ctx, k); ctx.goto('end'); return; }
          // Every ninth guest is a natural pause.
          const on = (): void => { if (next && no < 45 && mode !== 'free') ctx.goto('play', { no: mode === 'carrot' ? (no % 9) + 1 : no + 1, mode }); else ctx.goto('street'); };
          if (next && no % 9 === 0) void ctx.platform.ads.break().then(on); else on();
        });
        const b = new Page(ctx, 90).awake(); b.button(448, 240, 48, 44, 'II', () => pause(ctx), 'side', 19); corner = b;
      },
      update(ctx, dt) {
        if (sheet) { sheet.update(dt); return; }
        if (ctx.input.pressed('pause')) { pause(ctx); return; }
        kitchen?.update(dt);
      },
      leave() { sheet?.kill(); sheet = null; kitchen?.dispose(); kitchen = null; corner?.kill(); corner = null; },
    },
    end: { controls: 'none', enter(ctx) { dress(ctx); ending = new Ending(ctx, () => ctx.goto('street')); }, update(_c, dt) { ending?.update(dt); }, leave() { ending = null; } },
  },
});
let corner: Page | null = null;
