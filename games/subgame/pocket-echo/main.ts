// Pocket Echo: a small thing in the valley repeats what you shouted lately. Teach it songs that lead the lost home.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { PAL, PICTURES } from './art';
import { Echo, NightPlay } from './night';
import { Book, Ending, Own, map, naming, sky, tools, type Go } from './pages';
import { NIGHTS } from './rules';
import { VISITS } from './stories';
import { Visit } from './visits';
import { SOUNDS } from './sounds';
import { load, store } from './state';
import { Page, dress } from './ui';
import { T, langOf, say, type Line } from './words';

let page: Page | null = null, play: NightPlay | null = null, sheet: Page | null = null, corner: Page | null = null, book: Book | null = null, own: Own | null = null, ending: Ending | null = null, echo: Echo | null = null, visit: Visit | null = null;

function how(ctx: Ctx, back: () => void): Page {
  const p = new Page(ctx, 220), lang = langOf(ctx), d = ctx.input.device; p.shade(0.7); p.panel(0, 20, 680, 1000); p.text(0, 460, say(T.how, lang), 46, '#c0562c', { font: 'title' });
  let y = 390; const lines: Line[] = [T.how1, T.how2, T.how3, T.how4, d === 'touch' ? T.keysT : d === 'pad' ? T.keysP : T.keysK]; lines.forEach((l, i) => { const a = p.text(0, 0, say(l, lang), 29, i === 4 ? '#c0562c' : PAL.ink, { align: 'left', wrap: 590 }); a.y = y - a.height / 2; y -= a.height + 26; });
  p.button(0, -424, 300, 82, say(T.back, lang), back, 'main', 32); p.back = back; return p;
}
function pause(ctx: Ctx): void {
  if (sheet || !play) return; const lang = langOf(ctx), p = (sheet = new Page(ctx, 200)); ctx.platform.mayLeave(true); const go = (): void => { p.kill(); sheet = null; ctx.platform.mayLeave(false); };
  p.shade(); p.panel(0, 40, 540, 430); p.text(0, 190, say(T.paused, lang), 38, '#c0562c', { font: 'title', room: 490 }); p.button(0, 90, 390, 88, say(T.resume, lang), go, 'main', 36); p.button(0, -14, 390, 78, say(T.how, lang), () => { p.kill(); sheet = how(ctx, () => { sheet?.kill(); sheet = null; pause(ctx); }); }, 'side', 30); p.button(0, -112, 390, 78, say(T.quit, lang), () => ctx.goto('valley'), 'side', 30); p.back = go;
}
function clear(): void { page?.kill(); page = null; book?.kill(); book = null; own?.kill(); own = null; }

export default defineGame({
  screen: { width: 720, height: 1280, orientation: 'portrait' },
  assets: { images: PICTURES, sounds: SOUNDS, fonts: { title: { ja: 'fonts/title-ja.ttf', en: 'fonts/title.ttf', zh: 'fonts/title-zh.ttf' }, text: { ja: 'fonts/text.ttf', zh: 'fonts/text-zh.ttf', en: 'fonts/text-en.ttf' } } },
  // In this order a gamepad has them on A, X, B, Y, RB, LB.
  actions: {
    move: { kind: 'stick', label: 'Choose', keys: 'arrows' }, ok: { kind: 'button', label: 'OK', keys: ['KeyO'] }, shout: { kind: 'button', label: 'Shout', keys: ['Enter', 'NumpadEnter'] }, hear: { kind: 'button', label: 'Listen', keys: ['Space'] }, lamp: { kind: 'button', label: 'Lamp', keys: ['KeyL'] },
    undo: { kind: 'button', label: 'Undo', keys: ['KeyZ'] }, del: { kind: 'button', label: 'Back', keys: ['Backspace'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
    ...Object.fromEntries([1, 2, 3, 4, 5, 6].map((i) => ['k' + i, { kind: 'button' as const, label: String(i), keys: ['Digit' + i, 'Numpad' + i] }])),
  },
  start: 'title',
  scenes: {
    title: {
      controls: 'none',
      enter(ctx) {
        dress(ctx); sky(ctx); ctx.audio.loop('wind', { volume: 0.25 }); const lang = langOf(ctx), k = load(ctx), p = (page = new Page(ctx, 40).awake()); echo = new Echo(ctx, 6); const w = new Array<number>(36).fill(0); [[0, 1, 7], [1, 2, 4], [2, 0, 5], [0, 3, 3], [3, 4, 6], [4, 5, 2], [5, 0, 4], [2, 4, 1]].forEach(([a, b, v]) => { w[a * 6 + b] = v; }); echo.show(w);
        let i = 0; const song = [0, 1, 2, 0, 3, 4, 5]; ctx.time.every(0.9, () => { const a = song[i % 7], b = song[(i + 1) % 7]; echo?.light(b, a); i++; });
        p.text(0, 512, say(T.title, lang), lang === 'zh' ? 112 : lang === 'ja' ? 78 : 104, PAL.cream, { font: 'title', room: 660, outline: { color: '#2a2468', width: 12 }, shadow: { color: '#0a0e30', dy: -7, blur: 4 } }); p.text(0, 396, say(T.under, lang), 28, '#dbe4ff', { room: 650, outline: { color: '#1a2152', width: 6 } });
        p.button(0, -376, 420, 108, say(T.start, lang), () => { if (k.at === 0) ctx.goto('night', { no: 0 }); else ctx.goto('valley'); }, 'main', 42); p.button(0, -504, 300, 80, say(T.how, lang), () => { page?.kill(); page = how(ctx, () => ctx.goto('title')); }, 'side', 30); if (ctx.input.device !== 'touch') p.point();
      },
      update(_c, dt) { echo?.update(dt); page?.update(dt); }, leave() { clear(); echo = null; },
    },
    valley: {
      controls: 'none',
      enter(ctx, data) {
        dress(ctx); sky(ctx); ctx.audio.loop('wind', { volume: 0.22 }); const d = data as { at?: number; what?: Parameters<Go>[0]; n?: number } | undefined;
        const go: Go = (what, n) => { if (what === 'title') { ctx.goto('title'); return; } if (what === 'book' || what === 'own') { ctx.goto('valley', { what, n }); return; } clear(); page = what === 'tools' ? tools(ctx, go, n) : what === 'name' ? naming(ctx, go) : map(ctx, go, (no) => ctx.goto('night', { no }), d?.at ?? -1); if (what === 'map' && (book || own)) ctx.goto('valley'); };
        if (d?.what === 'book') { book = new Book(ctx, (w, n) => (w === 'map' ? ctx.goto('valley') : go(w, n)), d.n ?? Math.min(39, load(ctx).pages)); return; }
        if (d?.what === 'own') { own = new Own(ctx, () => ctx.goto('valley'), (songs) => ctx.goto('night', { no: -1, songs })); return; }
        go(d?.what ?? 'map');
      },
      update(_c, dt) { page?.update(dt); book?.update(dt); own?.update(dt); }, leave() { clear(); },
    },
    night: {
      controls: 'none',
      enter(ctx, data) {
        dress(ctx); ctx.audio.loop('wind', { volume: 0.2 }); const { no, songs } = data as { no: number; songs?: number[][] }; ctx.platform.event('level_start', { night: no + 1 });
        play = new NightPlay(ctx, no, songs ?? null, (stars, habit) => {
          ctx.platform.event('level_end', { night: no + 1, stars }); if (no < 0) { ctx.goto('valley', { what: 'own' }); return; }
          const k = load(ctx), first = !k.stars[no]; k.stars[no] = Math.max(k.stars[no] ?? 0, stars); if (k.at === no || !k.habit[no + 1]) k.habit[no + 1] = habit; k.at = Math.max(k.at, no + 1); const end = no === 29 && !k.ended; if (end) k.ended = true; store(ctx, k);
          const on = (): void => { if (first && VISITS[no]) ctx.goto('visit', { no }); else if (end) ctx.goto('end'); else if (first && no + 1 < NIGHTS.length && (no + 1) % 3) ctx.goto('night', { no: no + 1 }); else ctx.goto('valley'); }; if ((no + 1) % 5 === 0) void ctx.platform.ads.break().then(on); else on();
        });
        corner = new Page(ctx, 90).awake(); corner.button(314, 596, 72, 66, 'II', () => pause(ctx), 'side', 26);
      },
      update(ctx, dt) { if (sheet) { sheet.update(dt); return; } if (ctx.input.pressed('pause')) { pause(ctx); return; } play?.update(dt); },
      leave() { sheet?.kill(); sheet = null; play?.dispose(); play = null; corner?.kill(); corner = null; },
    },
    visit: {
      controls: 'none',
      enter(ctx, data) { dress(ctx); ctx.audio.loop('wind', { volume: 0.2 }); const { no } = data as { no: number }; visit = new Visit(ctx, no, () => { if ((no + 1) % 3) ctx.goto('night', { no: no + 1 }); else ctx.goto('valley'); }); },
      update(_c, dt) { visit?.update(dt); }, leave() { visit?.kill(); visit = null; },
    },
    end: { controls: 'none', enter(ctx) { dress(ctx); ctx.audio.loop('wind', { volume: 0.2 }); ending = new Ending(ctx, () => ctx.goto('valley')); }, update(_c, dt) { ending?.update(dt); }, leave() { ending = null; } },
  },
});

