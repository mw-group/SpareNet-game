// The Rope Caller: eight people pull, you only say when. The moment is when the other eight breathe in.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { PICTURES, pic } from './art';
import { INK, PAL } from './look';
import { Match, type Result } from './match';
import { Crew, Rope, cover } from './puppets';
import { SOUNDS } from './sounds';
import { Two } from './two';
import { Page, dress, langOf, say, store, type Line } from './ui';
import { Ending, Village, after, open } from './village';
import { T } from './words';

let page: Page | null = null, sheet: Page | null = null, corner: Page | null = null, village: Village | null = null, match: Match | null = null, two: Two | null = null, ending: Ending | null = null, crew: Crew | null = null, rope: Rope | null = null, age = 0;

function how(ctx: Ctx, back: () => void): Page {
  const p = new Page(ctx, 220), lang = langOf(ctx), d = ctx.input.device; p.shade(0.55); p.panel(0, 10, 1120, 660); p.text(0, 292, say(T.how, lang), 44, PAL.red, { font: 'title' }); let y = 252;
  ([[T.h1, 'horn'], [T.h2, 'puff'], [T.h3, 'lung'], [T.h4, 'gleam'], [T.h5, 'cloth']] as [Line, string][]).forEach(([l, im]) => { const a = p.text(50, 0, say(l, lang), 28, INK, { align: 'left', wrap: 880 }), h = Math.max(a.height, 74); a.y = y - h / 2; p.image(-480, a.y, pic(ctx, im), im === 'cloth' ? 0.6 : im === 'horn' ? 0.72 : 0.95); y -= h + 12; });
  p.text(0, y - 18, say(d === 'touch' ? T.keysT : d === 'pad' ? T.keysP : T.keysK, lang), 26, '#7a5230', { room: 1040 }); p.button(0, -266, 280, 76, say(T.back, lang), back, 'main', 30); p.back = back; return p;
}
function pause(ctx: Ctx, back: () => void): void {
  if (sheet) return; const lang = langOf(ctx), p = (sheet = new Page(ctx, 200)), go = (): void => { p.kill(); sheet = null; ctx.platform.mayLeave(false); }; ctx.platform.mayLeave(true); p.shade(); p.panel(0, 0, 560, 450); p.text(0, 160, say(T.paused, lang), 44, PAL.red, { font: 'title', room: 500 });
  p.button(0, 64, 400, 88, say(T.resume, lang), go, 'main', 34); p.button(0, -40, 400, 78, say(T.how, lang), () => { p.kill(); sheet = how(ctx, () => { sheet?.kill(); sheet = null; pause(ctx, back); }); }, 'side', 30); p.button(0, -136, 400, 78, say(T.home, lang), back, 'side', 30); p.back = go; p.point();
}
const shut = (): void => { sheet?.kill(); page?.kill(); corner?.kill(); sheet = page = corner = null; };
const pauser = (ctx: Ctx, to: string): void => { corner = new Page(ctx, 90).awake(); corner.button(584, 312, 84, 68, 'II', () => { if (!page) pause(ctx, () => ctx.goto(to)); }, 'side', 28); };

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: { images: PICTURES, sounds: SOUNDS, fonts: { title: { ja: 'fonts/title-ja.ttf', en: 'fonts/title.ttf', zh: 'fonts/title-zh.ttf' }, text: { ja: 'fonts/text.ttf', zh: 'fonts/text-zh.ttf', en: 'fonts/text-en.ttf' } } },
  actions: {
    // In this order a gamepad has them on A, X, B, Y: the caller's A is also the A of the pages.
    move: { kind: 'stick', label: 'Choose', keys: 'arrows' }, ok: { kind: 'button', label: 'Call', keys: ['Space', 'Enter', 'NumpadEnter'] }, holdL: { kind: 'button', label: 'Hold', keys: ['KeyS'] }, back: { kind: 'button', label: 'Back', keys: ['Backspace'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] }, callL: { kind: 'button', label: 'Call', keys: ['KeyF'] },
    callR: { kind: 'button', label: 'Call', keys: ['KeyJ'], player: 2 }, holdR: { kind: 'button', label: 'Hold', keys: ['KeyK'], player: 2 },
  },
  start: 'title',
  scenes: {
    title: {
      controls: 'none',
      enter(ctx) {
        dress(ctx); ctx.audio.loop('band', { volume: 0.4 }); const lang = langOf(ctx), k = open(ctx), p = (page = new Page(ctx, 60).awake()); age = 0; cover(ctx, 'poster'); crew = new Crew(ctx, -1, 'us'); rope = new Rope(ctx);
        p.text(250, lang === 2 ? 214 : 196, say(T.title, lang).replace('Rope ', 'Rope\n').replace('の声', 'の声'), lang === 2 ? 138 : lang === 1 ? 92 : 100, PAL.cream, { font: 'title', room: 640, outline: { color: PAL.red, width: 14 } }); p.panel(250, lang === 0 ? 62 : 80, 600, 60, 'note', 1); p.text(250, lang === 0 ? 63 : 81, say(T.under, lang), 28, INK, { room: 560 });
        p.button(250, -46, 440, 112, say(k.begun ? T.resume : T.start, lang), () => { const first = !k.begun; k.begun = true; store(ctx, k); if (first) ctx.goto('match', { no: 0, row: -1 }); else ctx.goto('village'); }, 'main', 44); p.button(102, -252, 320, 84, say(T.two, lang), () => ctx.goto('two'), 'teal', 30); p.button(444, -252, 320, 84, say(T.how, lang), () => { sheet = how(ctx, () => { sheet?.kill(); sheet = null; }); }, 'side', 30); p.point();
      },
      update(_c, dt) { age += dt; const u = age % 3.4, h = u < 0.9 ? 1 - u / 0.9 : 0, s = h * h * (3 - 2 * h), up = u > 2.4 ? Math.sin(((u - 2.4) / 1) * Math.PI) : 0; for (let i = 0; i < 8; i++) crew?.pose(i, 60 - (1 - s) * 0, { lean: 12 + s * 26 + Math.sin(age * 2 + i) - up * 6, lift: up * 0.8, low: s * 0.25, face: s > 0.25 ? (i ? 2 : 6) : up > 0.15 ? 1 : 0, fall: 0, step: 0 }); rope?.update(60, 0.4 + s * 0.6, 'rope.4', 'rope.4', age); if (sheet) sheet.update(dt); else page?.update(dt); }, leave() { shut(); crew = null; rope = null; },
    },
    village: { controls: 'none', enter(ctx) { dress(ctx); ctx.audio.loop('band', { volume: 0.25 }); village = new Village(ctx, (w, no) => { if (w === 'match') ctx.goto('match', { no, row: -1 }); else if (w === 'row') ctx.goto('match', { no: 0, row: 0 }); else ctx.goto('title'); }); }, update(_c, dt) { village?.update(dt); }, leave() { shut(); village?.kill(); village = null; } },
    match: {
      controls: 'none',
      enter(ctx, data) {
        dress(ctx); const q = (data ?? { no: 0, row: -1 }) as { no: number; row: number }, k = open(ctx); ctx.platform.event('level_start', { team: q.no + 1 });
        match = new Match(ctx, q.no, k.levels, k.played === 0, (r: Result) => { corner?.kill(); corner = null; page = after(ctx, q.no, r, q.row, (w) => { const on = (): void => { if (w === 'match') ctx.goto('match', q); else if (w === 'on') ctx.goto('match', { no: q.no + 1, row: q.row + 1 }); else ctx.goto(w); }; if (k.played > 0 && k.played % 4 === 3 && w !== 'end') void ctx.platform.ads.break().then(on); else on(); }); }); pauser(ctx, 'village');
      },
      update(ctx, dt) { if (sheet) { sheet.update(dt); return; } if (match?.playing && ctx.input.pressed('pause')) { pause(ctx, () => ctx.goto('village')); return; } match?.update(dt); page?.update(dt); }, leave() { shut(); match?.kill(); match = null; },
    },
    two: { controls: 'none', enter(ctx, data) { dress(ctx); two = new Two(ctx, data, (w, q) => ctx.goto(w, q)); if (two.playing) pauser(ctx, 'title'); }, update(ctx, dt) { if (sheet) { sheet.update(dt); return; } if (two?.playing && ctx.input.pressed('pause')) { pause(ctx, () => ctx.goto('title')); return; } two?.update(dt); }, leave() { shut(); two?.kill(); two = null; } },
    end: { controls: 'none', enter(ctx) { dress(ctx); ctx.audio.loop('band', { volume: 0.3 }); ctx.platform.event('game_over', { ended: 1 }); ending = new Ending(ctx, () => ctx.goto('village')); }, update(_c, dt) { ending?.update(dt); }, leave() { ending?.kill(); ending = null; } },
  },
});

