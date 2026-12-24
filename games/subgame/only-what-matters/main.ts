// Turn Only What Matters: everybody at the door shows half; ask about the half that could go wrong.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { PAL, PICTURES, pic } from './art';
import { after, daily, ending, how, inn, more, phrase, today, words, type Go } from './pages';
import { Queue, type Job } from './play';
import { FAIL, NICE, NIGHTS, PASS, seeded, type Sign } from './rules';
import { SOUNDS } from './sounds';
import { load, store } from './state';
import { Page, dress } from './ui';
import { T, langOf, say, type Line } from './words';

type Data = { kind: 'night'; no: number } | { kind: 'daily' } | { kind: 'own'; sign: Sign };
let page: Page | null = null, room: Queue | null = null, sheet: Page | null = null, corner: Page | null = null, told = false, data: Data = { kind: 'night', no: 0 }, walk: { a: { x: number; y: number; alive: boolean }; x: number }[] = [], time = 0;
const NONE: Line = ['That was not in the rule.', '決まりとちがう。', '这可不合规矩。'];

function job(ctx: Ctx, d: Data): Job {
  const lang = langOf(ctx), k = load(ctx), faces = [...Array.from({ length: 14 }, (_, i) => i), ...k.rooms.map((r) => 14 + r)], rnd = (): number => ctx.random.next(); if (d.kind === 'daily') { const s = daily(); return { parts: [{ sign: s, n: 8, text: phrase(s, lang), oops: NONE }], faces: Array.from({ length: 14 }, (_, i) => i), like: null, teach: false, random: seeded(today() + 77) }; }
  if (d.kind === 'own') return { parts: [{ sign: d.sign, n: 7, text: phrase(d.sign, lang), oops: NONE }], faces, like: null, teach: false, random: rnd };
  const n = NIGHTS[d.no], parts = [{ sign: n.sign, n: n.n, text: say(words(d.no)[0], lang), oops: words(d.no)[1] }]; if (n.then) parts.push({ sign: n.then.sign, n: n.then.n, text: say(words(d.no, 1)[0], lang), oops: words(d.no, 1)[1] }); return { parts, faces, like: d.no === k.day && !n.then ? k.like : null, teach: d.no === 0 && k.day === 0 && k.tries < 2, random: rnd };
}
function pause(ctx: Ctx): void {
  if (sheet || !room) return; const lang = langOf(ctx), p = (sheet = new Page(ctx, 200)); ctx.platform.mayLeave(true); const shut = (): void => { p.kill(); sheet = null; ctx.platform.mayLeave(false); };
  p.shade(0.55); p.panel(0, 0, 600, 460, 'board'); p.text(0, 170, say(T.paused, lang), 38, PAL.red, { font: 'title', room: 540 }); p.button(0, 76, 420, 92, say(T.resume, lang), shut, 'main', 36); p.button(0, -34, 420, 80, say(T.how, lang), () => { p.kill(); sheet = how(ctx, () => { sheet?.kill(); sheet = null; pause(ctx); }); }, 'side', 30); p.button(0, -134, 420, 80, say(T.quit, lang), () => ctx.goto(data.kind === 'night' && !load(ctx).ended ? 'inn' : 'more'), 'side', 30); p.back = shut; if (ctx.input.device !== 'touch') p.point();
}
function over(ctx: Ctx, d: Data): void {
  if (!room) return; corner?.kill(); corner = null; const lang = langOf(ctx), k = load(ctx), won = room.ended === 'home', fresh = d.kind === 'night' && d.no === k.day, frownless = room.frowns === 0, sure = won && room.lucky === 0, coins = !fresh || k.rooms.length > 9 ? 0 : won ? PASS + (frownless ? NICE : 0) + (sure ? NICE : 0) : FAIL; ctx.platform.event(won ? 'level_complete' : 'level_fail', { mode: d.kind, night: d.kind === 'night' ? d.no + 1 : 0, frowns: room.frowns, lucky: room.lucky, end: room.ended ?? '' });
  if (fresh) { k.coins += coins; if (won) { k.day++; k.tries = 0; k.like = null; } else { k.tries++; k.like = room.failed && room.part === 0 ? room.failed.seen : k.like; } } if (d.kind === 'daily' && won) k.daily = [today(), k.daily[0] === today() ? Math.min(k.daily[1], room.frowns) : room.frowns]; store(ctx, k);
  const note = won ? (room.lucky ? say(T.lucky, lang) : '') : room.ended === 'left' ? say(T.leave, lang) : room.failed?.text ?? '';
  sheet = after(ctx, room, { won, coins, frownless, sure, text: say(won ? T.passed : room.ended === 'left' ? T.huh : BACK, lang), note }, (w) => { const q = load(ctx), late = q.ended; if (won && fresh && q.day >= 40 && !late) { q.ended = true; store(ctx, q); ctx.goto('end'); return; } const home = late ? 'more' : 'inn'; if (w === 'again') ctx.goto('night', d); else if (w === 'next' && d.kind === 'night' && fresh) { const n = { kind: 'night', no: Math.min(39, q.day) }; if (q.day % 5 === 0) void ctx.platform.ads.break().then(() => ctx.goto('inn')); else ctx.goto(q.coins >= 45 && q.rooms.length < 10 ? 'inn' : 'night', n); } else ctx.goto(home); });
}
const BACK: Line = ['The cat brings him back', '猫が、つれもどしてきた', '老猫把他拖回来了'];

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape' },
  assets: { images: PICTURES, sounds: SOUNDS, fonts: { title: { ja: 'fonts/title.ttf', en: 'fonts/title-en.ttf', zh: 'fonts/title-zh.ttf' }, text: { ja: 'fonts/text.ttf', en: 'fonts/text.ttf', zh: 'fonts/text-zh.ttf' } } },
  // In this order a gamepad has them on A, X, B, Y.
  actions: {
    move: { kind: 'stick', label: 'Choose', keys: 'both' }, a: { kind: 'button', label: 'Ask', keys: ['Space'] }, x: { kind: 'button', label: 'No need', keys: ['KeyX'] }, b: { kind: 'button', label: 'Back', keys: ['Backspace'] }, y: { kind: 'button', label: 'Open', keys: ['KeyO'] },
    ok: { kind: 'button', label: 'OK', keys: ['NumpadEnter'] }, enter: { kind: 'button', label: 'Enter', keys: ['Enter'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
  },
  start: 'title',
  scenes: {
    title: {
      controls: 'none',
      enter(ctx) {
        dress(ctx); const lang = langOf(ctx), k = load(ctx), p = (page = new Page(ctx, 40).awake()); ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, 'hall'), layer: -20 }); time = 0; walk = [0, 3, 2, 8, 11, 4, 7].map((g, i) => ({ a: p.image(-580 + i * 146, 70, pic(ctx, 'g.' + g), 1, 1), x: i })); ['fur', 'umbrella', 'horn', 'key', 'shell', 'fire', 'owl'].forEach((n, i) => { const x = -580 + i * 146, open = i % 3 === 0; p.image(x, -74, pic(ctx, open ? 'plate' : 'off'), 1, 2); p.image(x, -74, pic(ctx, (open ? 'i.' : 'j.') + n), 1, 3); if (!open) { p.image(x, -74, pic(ctx, 'cloth'), 1, 4).alpha = 0.55; p.image(x + 24, -96, pic(ctx, 'ask'), 0.8, 5); } });
        p.panel(-70, 258, 860, 150, 'red', 3); p.text(-70, 262, say(T.title, lang), lang === 0 ? 62 : 80, PAL.cream, { font: 'title', room: 800 }); p.panel(0, -164, 1100, 62, 'board', 3); p.text(0, -164, say(T.under, lang), 28, PAL.ink, { room: 1060 });
        p.button(90, -272, 480, 112, say(T.start, lang), () => { if (!k.day && !k.tries) ctx.goto('night', { kind: 'night', no: 0 }); else ctx.goto('inn'); }, 'main', 46); p.button(-320, -272, 260, 88, say(T.how, lang), () => { p.kill(); walk = []; page = how(ctx, () => ctx.goto('title')); }, 'side', 30); if (ctx.input.device !== 'touch') p.point();
      },
      update(_c, dt) { page?.update(dt); time += dt; for (const w of walk) if (w.a.alive) w.a.y = 70 + Math.max(0, Math.sin(time * 2.4 - w.x * 0.8)) ** 6 * 26; }, leave() { page?.kill(); page = null; walk = []; },
    },
    inn: { controls: 'none', enter(ctx) { dress(ctx); page = inn(ctx, go(ctx, 'inn')); }, update(_c, dt) { page?.update(dt); }, leave() { page?.kill(); page = null; } },
    more: { controls: 'none', enter(ctx) { dress(ctx); page = more(ctx, go(ctx, 'more')); }, update(_c, dt) { page?.update(dt); }, leave() { page?.kill(); page = null; } },
    night: {
      controls: 'none',
      enter(ctx, d) {
        dress(ctx); data = d as Data; const lang = langOf(ctx); room = new Queue(ctx, job(ctx, data)); told = false; ctx.platform.event('level_start', { mode: data.kind, night: data.kind === 'night' ? data.no + 1 : 0 }); corner = new Page(ctx, 90).awake(); corner.button(596, 316, 76, 66, '', () => pause(ctx), 'side'); corner.image(596, 316, pic(ctx, 'pause'), 1, 5); if (data.kind === 'night') { corner.panel(-524, 242, 210, 50, 'hint'); corner.text(-524, 243, say(T.night, lang, data.no + 1), 26, PAL.ink, { room: 190 }); }
      },
      update(ctx, dt) { if (sheet) { sheet.update(dt); if (told) room?.update(dt, false); return; } if (ctx.input.pressed('pause') && !room?.ended) { pause(ctx); return; } room?.update(dt, true); if (room?.ended && !told) { told = true; over(ctx, data); } },
      leave() { sheet?.kill(); sheet = null; corner?.kill(); corner = null; room?.dispose(); room = null; },
    },
    end: { controls: 'none', enter(ctx) { dress(ctx); page = ending(ctx, () => ctx.goto('more')); }, update(_c, dt) { page?.update(dt); }, leave() { page?.kill(); page = null; } },
  },
});
function go(ctx: Ctx, here: string): Go { return { night: (no) => ctx.goto('night', { kind: 'night', no }), own: (sign) => ctx.goto('night', { kind: 'own', sign }), daily: () => ctx.goto('night', { kind: 'daily' }), title: () => ctx.goto(here === 'more' ? 'inn' : 'title'), again: () => ctx.goto(here), more: () => ctx.goto('more') }; }

