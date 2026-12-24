// What Day Was It?: twelve days to remember, and any date from 1900 to 2099 has its weekday.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { PICTURES, PAL, pic } from './art';
import { after, book, ending, how, kid, list, square, type Go } from './pages';
import { Sitting, type Job } from './play';
import { dayNo, today } from './rules';
import { SONGS, SOUNDS } from './sounds';
import { load, store } from './state';
import { Page, dress, fill } from './ui';
import { T, langOf, say } from './words';

let page: Page | null = null, sit: Sitting | null = null, sheet: Page | null = null, corner: Page | null = null, over = false, todo: string[] = [], rest = 0;
const go = (ctx: Ctx): Go => ({ sit: (job) => ctx.goto('table', job), square: () => ctx.goto('square'), list: () => ctx.goto('list'), book: (tab, pick = -1) => ctx.goto('book', { tab, pick }), title: () => ctx.goto('title'), kid: () => ctx.goto('kid'), end: () => ctx.goto('end') });
const TABLE = ['room', 'li.0', 'li.1', 'card0', 'card1', 'slip', 'pin', 'goal', 'foot', 'leaf', 'back', 'finger', 'mark', 'right', 'dot0', 'dot1', 'dot2', 'pause', ...Array.from({ length: 7 }, (_, i) => 'key.' + i)];
/** Paints one picture ahead of time, so that nothing begins with an empty sheet. */
const ahead = (ctx: Ctx, dt: number): void => { if ((rest -= dt) < 0 && todo.length) { rest = 0.04; pic(ctx, todo.shift()!); } };
const drain = (ctx: Ctx): void => { while (todo.length) pic(ctx, todo.shift()!); };

function pause(ctx: Ctx): void {
  if (sheet || !sit) return; const lang = langOf(ctx), p = (sheet = new Page(ctx, 200)), shut = (): void => { ctx.platform.mayLeave(false); sheet?.kill(); sheet = null; }; ctx.platform.mayLeave(true); p.shade(0.55); p.panel(0, 0, 600, 620); p.text(0, 224, say(T.paused, lang), 54, PAL.red, { font: 'title', room: 540 });
  const help = (): void => { sheet?.kill(); sheet = how(ctx, () => { sheet?.kill(); sheet = null; pause(ctx); }, help); }; p.button(0, 96, 440, 120, say(T.on, lang), shut, 'main', 42); p.button(0, -36, 440, 96, say(T.how, lang), help, 'side', 32); p.button(0, -154, 440, 96, say(T.leave, lang), () => ctx.goto('square'), 'side', 32); p.back = shut; if (ctx.input.device !== 'touch') p.point();
}

export default defineGame({
  screen: { width: 720, height: 1280, orientation: 'portrait' },
  assets: { images: PICTURES, sounds: SOUNDS, music: SONGS, fonts: { title: { ja: 'fonts/title.ttf', en: 'fonts/title.ttf', zh: 'fonts/title-zh.ttf' }, num: 'fonts/num.ttf', text: { ja: 'fonts/text.ttf', en: 'fonts/text.ttf', zh: 'fonts/text-zh.ttf' } } },
  // In this order a gamepad has them on A, X, B, Y.
  actions: {
    move: { kind: 'stick', label: 'Choose', keys: 'both' }, a: { kind: 'button', label: 'OK', keys: ['NumpadEnter'] }, x: { kind: 'button', label: 'Way', keys: ['KeyX'] }, b: { kind: 'button', label: 'Back', keys: ['Backspace'] },
    ok: { kind: 'button', label: 'OK', keys: ['Enter'] }, enter: { kind: 'button', label: 'Go', keys: ['KeyZ'] }, show: { kind: 'button', label: 'Way', keys: ['Space'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
    k1: { kind: 'button', label: '1', keys: ['Digit1', 'Numpad1'] }, k2: { kind: 'button', label: '2', keys: ['Digit2', 'Numpad2'] }, k3: { kind: 'button', label: '3', keys: ['Digit3', 'Numpad3'] }, k4: { kind: 'button', label: '4', keys: ['Digit4', 'Numpad4'] }, k5: { kind: 'button', label: '5', keys: ['Digit5', 'Numpad5'] }, k6: { kind: 'button', label: '6', keys: ['Digit6', 'Numpad6'] }, k7: { kind: 'button', label: '7', keys: ['Digit7', 'Numpad7'] },
  },
  start: 'title',
  scenes: {
    title: {
      controls: 'none',
      enter(ctx) {
        dress(ctx); const lang = langOf(ctx), k = load(ctx), p = (page = new Page(ctx, 40).awake()); ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, 'poster'), layer: -20 }); ctx.audio.music('square', { volume: 0.5 }); todo = [...TABLE]; rest = 0.5; const word = say(T.title, lang).split(lang === 0 ? /(?<=Day) / : lang === 1 ? /(?<=、)/ : /(?<=天)/);
        word.forEach((w, i) => { const a = p.text(0, 210 - i * (lang ? 116 : 96), w, lang ? 112 : 92, i ? PAL.red : PAL.ink, { font: 'title', room: 500 }); a.angle = 2.4; }); const f = fill(say(T.under, lang), 30, 620, 40); p.panel(0, -346, 660, 66, 'hint'); p.text(0, -346, f.text, f.size, PAL.ink, { room: 630 });
        const start = (): void => { drain(ctx); if (!k.done && !k.visits) { k.visits = 1; k.year = today().y; store(ctx, k); ctx.goto('table', { kind: 'lesson', l: 0 }); } else ctx.goto('square'); }; p.button(0, -464, 460, 128, say(T.start, lang), start, 'main', 50); const open = (): void => { p.kill(); page?.kill(); page = how(ctx, () => ctx.goto('title'), open); }; p.button(0, -584, 280, 76, say(T.how, lang), open, 'side', 28); if (ctx.input.device !== 'touch') p.point();
      },
      update(ctx, dt) { page?.update(dt); ahead(ctx, dt); }, leave() { page?.kill(); page = null; },
    },
    square: {
      controls: 'none',
      enter(ctx) { dress(ctx); const k = load(ctx); if (k.done && k.year !== today().y) { ctx.goto('table', { kind: 'year' }); return; } k.visits++; store(ctx, k); ctx.audio.music('square', { volume: 0.5 }); page = square(ctx, go(ctx)); todo = [...TABLE]; rest = 0.5; },
      update(ctx, dt) { page?.update(dt); ahead(ctx, dt); }, leave() { page?.kill(); page = null; },
    },
    list: { controls: 'none', enter(ctx) { dress(ctx); page = list(ctx, go(ctx)); }, update(_c, dt) { page?.update(dt); }, leave() { page?.kill(); page = null; } },
    book: { controls: 'none', enter(ctx, d) { dress(ctx); const q = d as { tab: number; pick: number }; page = book(ctx, go(ctx), q.tab, q.pick); }, update(_c, dt) { page?.update(dt); }, leave() { page?.kill(); page = null; } },
    table: {
      controls: 'none',
      enter(ctx, d) {
        dress(ctx); drain(ctx); over = false; const job = d as Job; ctx.audio.music('room', { volume: 0.4 }); if (job.kind === 'daily') { const k = load(ctx); k.day = dayNo(); store(ctx, k); } ctx.platform.event('level_start', { kind: job.kind, lesson: job.kind === 'lesson' ? job.l + 1 : 0 });
        corner = new Page(ctx, 90).awake(); corner.button(308, 592, 84, 76, '', () => pause(ctx), 'side'); corner.image(308, 592, pic(ctx, 'pause'), 1, 5);
        sit = new Sitting(ctx, job, (o) => { ctx.platform.event(o.passed ? 'level_complete' : 'level_fail', { kind: o.job.kind, lesson: o.job.kind === 'lesson' ? o.job.l + 1 : 0, right: o.right, of: o.of, secs: Math.round(o.secs * 10) / 10 }); if (o.job.kind === 'year' || o.job.kind === 'guest') { ctx.goto('square'); return; } over = true; corner?.kill(); corner = null; const leave = go(ctx); sheet = after(ctx, o, o.job.kind === 'lesson' && o.first && (o.job.l + 1) % 4 === 0 ? { ...leave, square: () => void ctx.platform.ads.break().then(() => ctx.goto('square')) } : leave); });
      },
      update(ctx, dt) { if (sheet) { sheet.update(dt); return; } if (over || !sit) return; if (ctx.input.pressed('pause')) { pause(ctx); return; } sit.update(dt); },
      leave() { sheet?.kill(); sheet = null; corner?.kill(); corner = null; sit?.kill(); sit = null; },
    },
    kid: { controls: 'none', enter(ctx) { dress(ctx); page = kid(ctx, go(ctx)); }, update(_c, dt) { page?.update(dt); }, leave() { page?.kill(); page = null; } },
    end: { controls: 'none', enter(ctx) { dress(ctx); const k = load(ctx); k.ended = true; store(ctx, k); ctx.audio.music('square', { volume: 0.4 }); ctx.audio.play('sign'); page = ending(ctx, go(ctx)); const end = page, up = end.update.bind(end); let t = 0.6; end.update = (dt) => { up(dt); if (t > 0 && (t -= dt) <= 0) ctx.audio.play('end', { volume: 0.7 }); }; }, update(_c, dt) { page?.update(dt); }, leave() { page?.kill(); page = null; } },
  },
});
