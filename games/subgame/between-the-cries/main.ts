// Between the Cries: the score belongs to the others, you press where it is empty.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { PAL, PICTURES, pic } from './art';
import { backdrop, ending, evening, how, look, more, morning, stall, week, weekly } from './pages';
import { Play, type Job } from './play';
import { CHOIR, DAYS, GIFT, GIFTDAY, pay } from './rules';
import { SOUNDS } from './sounds';
import { gearOf, load, store } from './state';
import { Page, dress } from './ui';
import { T, langOf, say } from './words';

let page: Page | null = null, play: Play | null = null, sheet: Page | null = null, corner: Page | null = null, wait = 0, told = false, bob = 0, shout: { a: { scaleY: number; y: number; setImage(n: string): void; alive: boolean }; on: boolean }[] = [];
/** Which street: a day of the story, the week's, or your own. */
type Data = { kind: 'day' | 'week' | 'own'; day?: number; need?: number; basket?: number[]; what?: 'more' };
const place = (ctx: Ctx, d: Data): { who: number[]; early: number[]; need: number; look: number; name: string } => { const lang = langOf(ctx); if (d.kind === 'week') return { ...weekly(), need: d.need ?? 100, look: 1, name: say(T.week, lang) }; if (d.kind === 'own') { const o = load(ctx).own; return { who: o.map((q) => q[0]), early: o.map((q) => q[1]), need: d.need ?? 100, look: 2, name: say(T.own, lang) }; } const i = d.day ?? 0; return { ...DAYS[i], early: [0, 3, 6], look: look(i), name: say(T.day, lang, i + 1) }; };

function pause(ctx: Ctx): void {
  if (sheet || !play) return; const lang = langOf(ctx), p = (sheet = new Page(ctx, 200)); ctx.platform.mayLeave(true); const shut = (): void => { p.kill(); sheet = null; ctx.platform.mayLeave(false); };
  p.shade(0.5); p.panel(0, 0, 600, 460); p.text(0, 170, say(T.paused, lang), 38, PAL.red, { font: 'title', room: 540 }); p.button(0, 76, 420, 92, say(T.resume, lang), shut, 'main', 36); p.button(0, -34, 420, 80, say(T.how, lang), () => { p.kill(); sheet = how(ctx, () => { sheet?.kill(); sheet = null; pause(ctx); }); }, 'side', 30); p.button(0, -134, 420, 80, say(T.quit, lang), () => ctx.goto('stall'), 'side', 30); p.back = shut; if (ctx.input.device !== 'touch') p.point();
}
function over(ctx: Ctx, d: Data): void {
  if (!play) return; corner?.kill(); corner = null; const k = load(ctx), won = play.got >= play.job.need, fresh = d.kind === 'day' && d.day === k.day, paid = fresh ? pay(play.got, play.job.need) : 0; ctx.audio.play(won ? 'won' : 'lost', { volume: 0.7 }); ctx.platform.event(won ? 'level_complete' : 'level_fail', { street: d.kind, day: (d.day ?? 0) + 1, got: play.got, need: play.job.need });
  if (fresh) { k.coins += paid; if (won) { k.day++; k.gifts = k.day; k.tries = 0; if (k.day === GIFTDAY && !k.known.includes(GIFT)) k.known.push(GIFT); } else k.tries++; } if (d.kind === 'week') { if (k.week[0] !== week()) k.week = [week(), 0]; k.week[1] = Math.max(k.week[1], play.got); } store(ctx, k);
  sheet = evening(ctx, play, { won, day: d.kind === 'day' ? d.day ?? 0 : -1, paid, gift: fresh && won }, (w) => { const q = load(ctx); if (d.kind !== 'day') { ctx.goto(w === 'again' ? 'street' : 'more', w === 'again' ? d : undefined); return; } if (won && fresh && q.day >= 25 && !q.ended) { q.ended = true; store(ctx, q); ctx.goto('end'); return; } if (w === 'again') ctx.goto('morning', d); else if (w === 'next' && fresh && (d.day ?? 0) % 3 === 2) void ctx.platform.ads.break().then(() => ctx.goto('stall')); else ctx.goto(fresh || !q.ended ? 'stall' : 'more'); });
}

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape' },
  assets: { images: PICTURES, sounds: SOUNDS, fonts: { title: { ja: 'fonts/title.ttf', en: 'fonts/title-en.ttf', zh: 'fonts/title-zh.ttf' }, text: { ja: 'fonts/text.ttf', en: 'fonts/text.ttf', zh: 'fonts/text-zh.ttf' } } },
  // In this order a gamepad has them on A, X, B, Y, RB, LB, RT, LT.
  actions: {
    move: { kind: 'stick', label: 'Choose', keys: 'arrows' }, a: { kind: 'button', label: '1', keys: ['Digit1', 'Numpad1'] }, x: { kind: 'button', label: '2', keys: ['Digit2', 'Numpad2'] }, b: { kind: 'button', label: '3', keys: ['Digit3', 'Numpad3'] }, y: { kind: 'button', label: '4', keys: ['Digit4', 'Numpad4'] }, five: { kind: 'button', label: '5', keys: ['Digit5', 'Numpad5'] }, swap: { kind: 'button', label: 'Swap', keys: ['KeyQ'] },
    ok: { kind: 'button', label: 'OK', keys: ['Enter', 'NumpadEnter', 'Space'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
  },
  start: 'title',
  scenes: {
    title: {
      controls: 'none',
      enter(ctx) {
        dress(ctx); backdrop(ctx, 0); const lang = langOf(ctx), k = load(ctx), p = (page = new Page(ctx, 40).awake()); bob = 0; shout = [0, 4, 5, CHOIR].map((w, i) => ({ a: p.image([-500, -210, 240, 510][i], 20, pic(ctx, `sell.${w}.0`), 0.86, 1 + (i % 2)), on: false }));
        p.panel(0, 262, lang === 0 ? 860 : 800, 130, 'red', 3); p.text(0, 264, say(T.title, lang), lang === 0 ? 84 : 78, PAL.white, { font: 'title', room: 760 }); p.panel(0, -150, 1000, 64, 'card', 3); p.text(0, -150, say(T.under, lang), 28, PAL.ink, { room: 960 });
        p.button(90, -262, 480, 112, say(T.start, lang), () => { if (!k.day && !k.tries) ctx.goto('morning', { kind: 'day', day: 0 }); else ctx.goto('stall'); }, 'main', 46); p.button(-320, -262, 260, 88, say(T.how, lang), () => { p.kill(); shout = []; page = how(ctx, () => ctx.goto('title')); }, 'side', 30); if (ctx.input.device !== 'touch') p.point();
      },
      update(ctx, dt) { page?.update(dt); bob += dt; [0, 4, 5, CHOIR].forEach((w, i) => { const s = shout[i]; if (!s?.a.alive) return; const on = Math.floor(bob / 0.9) % 4 === i; if (on !== s.on) { s.on = on; s.a.setImage(pic(ctx, `sell.${w}.${on ? 1 : 0}`)); } s.a.scaleY = 0.86 * (1 + (on ? 0.04 * Math.abs(Math.sin(bob * 7)) : 0)); }); }, leave() { page?.kill(); page = null; shout = []; },
    },
    stall: { controls: 'none', enter(ctx) { dress(ctx); page = stall(ctx, { day: () => ctx.goto('morning', { kind: 'day', day: Math.min(24, load(ctx).day) }), back: () => ctx.goto('title'), again: () => ctx.goto('stall'), more: () => ctx.goto('more') }); }, update(_c, dt) { page?.update(dt); }, leave() { page?.kill(); page = null; } },
    more: { controls: 'none', enter(ctx) { dress(ctx); page = more(ctx, { week: (need) => ctx.goto('morning', { kind: 'week', need }), own: (need) => ctx.goto('morning', { kind: 'own', need }), day: (day) => ctx.goto('morning', { kind: 'day', day }), back: () => ctx.goto('stall'), again: () => ctx.goto('more') }); }, update(_c, dt) { page?.update(dt); }, leave() { page?.kill(); page = null; } },
    morning: { controls: 'none', enter(ctx, data) { dress(ctx); const d = data as Data, s = place(ctx, d); page = morning(ctx, s.name, s.who, s.early, s.need, s.look, { go: (basket) => ctx.goto('street', { ...d, basket }), back: () => ctx.goto(d.kind === 'day' && d.day === load(ctx).day ? 'stall' : 'more'), again: () => ctx.goto('morning', d) }); }, update(_c, dt) { page?.update(dt); }, leave() { page?.kill(); page = null; } },
    street: {
      controls: 'none',
      enter(ctx, data) {
        dress(ctx); const d = data as Data, s = place(ctx, d), k = load(ctx), lang = langOf(ctx), job: Job = { ...s, basket: d.basket ?? k.known.slice(0, 10), teach: d.kind === 'day' && d.day === 0 }; play = new Play(ctx, job, gearOf(k)); wait = 0; told = false; page = null; ctx.platform.event('level_start', { street: d.kind, day: (d.day ?? 0) + 1 });
        corner = new Page(ctx, 90).awake(); corner.button(594, 316, 76, 66, '', () => pause(ctx), 'side'); corner.image(594, 316, pic(ctx, 'pause'), 1, 5); const [x, y, w, h] = play.swapSpot; corner.button(x, y, w, h, '', () => play?.toggle(), 'side'); corner.image(x, y + 26, pic(ctx, 'swap'), 1, 5); corner.text(x, y - 32, say(T.swap, lang), 24, PAL.ink, { room: w - 8 }); data_ = d;
      },
      update(ctx, dt) { if (sheet) { sheet.update(dt); if (told) play?.update(dt, false); return; } if (ctx.input.pressed('pause') && !play?.done) { pause(ctx); return; } play?.update(dt, true); if (play?.done && !told) { wait += dt; if (wait > 0.9) { told = true; over(ctx, data_); } } },
      leave() { sheet?.kill(); sheet = null; corner?.kill(); corner = null; play?.dispose(); play = null; },
    },
    end: { controls: 'none', enter(ctx) { dress(ctx); page = ending(ctx, () => ctx.goto('more')); }, update(_c, dt) { page?.update(dt); }, leave() { page?.kill(); page = null; } },
  },
});
let data_: Data = { kind: 'day', day: 0 };
