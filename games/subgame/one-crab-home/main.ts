// Room for One Crab: he grows, his shell does not. Twelve homes, and whatever does not fit makes a home for somebody else.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { PICTURES, pic } from './art';
import { Home } from './home';
import { INK } from './look';
import { Pack, Run } from './moving';
import { SHELLS, total } from './rules';
import { SOUNDS } from './sounds';
import { keep, open } from './state';
import { Ending, album, noSheet, sheet as card, street } from './street';
import { Page, dress, langOf, say, type Line } from './ui';
import { T } from './words';

let page: Page | null = null, home: Home | null = null, pack: Pack | null = null, run: Run | null = null, ending: Ending | null = null, sheet: Page | null = null, corner: Page | null = null, age = 0, face: ReturnType<Ctx['world']['spawn']> | null = null;

function how(ctx: Ctx, back: () => void): Page {
  const p = new Page(ctx, 220), lang = langOf(ctx); p.shade(0.55); p.panel(0, 20, 670, 1010); p.text(0, 462, say(T.how, lang), 46, '#a63d28', { font: 'title' }); let y = 392;
  ([[T.h1, 'lamp'], [T.h2, 'bed'], [T.h3, 'mark0'], [T.h4, 'cork'], [T.keys, '']] as [Line, string][]).forEach(([l, im], i) => { if (i === 4 && ctx.input.device === 'touch') return; const a = p.text(im ? 60 : 0, 0, say(l, lang), 29, i === 4 ? '#7a5a44' : INK, { align: 'left', wrap: im ? 470 : 590 }), h = Math.max(a.height, im ? 96 : 0); a.y = y - h / 2; if (im) p.image(-252, a.y, pic(ctx, im), im === 'bed' ? 0.72 : im === 'mark0' ? 1.9 : 1.1); y -= h + 34; });
  p.button(0, -418, 300, 84, say(T.back, lang), back, 'main', 32); p.back = back; return p;
}
function pause(ctx: Ctx, back: () => void): void {
  if (sheet) return; const lang = langOf(ctx), p = (sheet = new Page(ctx, 200)), go = (): void => { p.kill(); sheet = null; ctx.platform.mayLeave(false); }; ctx.platform.mayLeave(true); p.shade(); p.panel(0, 40, 540, 430); p.text(0, 190, say(T.paused, lang), 40, '#a63d28', { font: 'title', room: 490 });
  p.button(0, 90, 390, 88, say(T.resume, lang), go, 'main', 36); p.button(0, -14, 390, 78, say(T.how, lang), () => { p.kill(); sheet = how(ctx, () => { sheet?.kill(); sheet = null; pause(ctx, back); }); }, 'side', 30); p.button(0, -112, 390, 78, say(T.quit, lang), back, 'side', 30); p.back = go; p.point();
}
const pauser = (ctx: Ctx): void => { corner = new Page(ctx, 90).awake(); corner.button(306, 572, 92, 68, 'II', () => pause(ctx, () => ctx.goto('street')), 'side', 28); };
const shutAll = (): void => { sheet?.kill(); sheet = null; page?.kill(); page = null; corner?.kill(); corner = null; noSheet(); };

export default defineGame({
  screen: { width: 720, height: 1280, orientation: 'portrait' },
  assets: { images: PICTURES, sounds: SOUNDS, fonts: { title: { ja: 'fonts/title-ja.ttf', en: 'fonts/title.ttf', zh: 'fonts/title-zh.ttf' }, text: { ja: 'fonts/text.ttf', zh: 'fonts/text-zh.ttf', en: 'fonts/text-en.ttf' } } },
  // In this order a gamepad has them on A, X, B, Y.
  actions: { move: { kind: 'stick', label: 'Choose', keys: 'both' }, ok: { kind: 'button', label: 'OK', keys: ['Enter', 'Space', 'NumpadEnter'] }, turn: { kind: 'button', label: 'Turn', keys: ['KeyR', 'Mouse2'] }, undo: { kind: 'button', label: 'Undo', keys: ['Backspace', 'KeyZ'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] }, back: { kind: 'button', label: 'Back', keys: ['KeyB'] } },
  start: 'title',
  scenes: {
    title: {
      controls: 'none',
      enter(ctx) {
        dress(ctx); ctx.audio.loop('sea', { volume: 0.3 }); const lang = langOf(ctx), k = open(ctx), p = (page = new Page(ctx, 40).awake()); age = 0; ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, 'title'), layer: -50 }); const s = ctx.world.spawn({ x: 70, y: -80, image: pic(ctx, `out.${k.home}.${k.painted[k.home]}`), layer: 4 }); s.scaleX = s.scaleY = 2.7; face = ctx.world.spawn({ x: -86, y: -170, image: pic(ctx, 'peek'), layer: 6 });
        p.text(0, 440, say(T.title, lang).replace(' One', '\nOne'), lang === 2 ? 104 : lang === 1 ? 72 : 84, '#fff8ea', { font: 'title', room: 660, outline: { color: '#a63d28', width: 14 } }); p.text(0, lang === 0 ? 300 : 340, say(T.under, lang), 30, INK, { room: 640 });
        p.button(0, -400, 430, 112, say(k.begun ? T.go : T.start, lang), () => { k.begun = true; keep(ctx, k); ctx.goto('home'); }, 'main', 44); p.button(-150, -524, 270, 82, say(T.street, lang), () => ctx.goto('street'), 'side', 30); p.button(150, -524, 270, 82, say(T.how, lang), () => { sheet = how(ctx, () => { sheet?.kill(); sheet = null; }); }, 'side', 30); p.point();
      },
      update(_c, dt) { age += dt; if (face) { face.y = -170 + Math.max(-60, Math.sin(age * 1.1) * 40 - 20) * 0.5; face.angle = Math.sin(age * 0.8) * 3; } if (sheet) sheet.update(dt); else page?.update(dt); }, leave() { shutAll(); face = null; },
    },
    home: {
      controls: 'none',
      enter(ctx) { dress(ctx); ctx.audio.loop('sea', { volume: 0.22 }); const k = open(ctx); if (k.round === 0 && !k.offers) ctx.platform.event('level_start', { home: k.home + 1 }); home = new Home(ctx, (where) => { const q = open(ctx), s = SHELLS[q.home]; ctx.platform.event('level_end', { home: q.home + 1, points: total(s, q.all, s.need[0]), tides: q.round }); ctx.goto(where); }); pauser(ctx); },
      update(ctx, dt) { if (sheet) { sheet.update(dt); return; } if (!home?.busy && (ctx.input.pressed('pause'))) { pause(ctx, () => ctx.goto('street')); return; } home?.update(dt); }, leave() { shutAll(); home?.kill(); home = null; },
    },
    pack: { controls: 'none', enter(ctx) { dress(ctx); ctx.audio.loop('sea', { volume: 0.18 }); pack = new Pack(ctx, () => ctx.goto('run')); }, update(ctx, dt) { if (sheet) { sheet.update(dt); return; } if (ctx.input.pressed('pause')) { pause(ctx, () => ctx.goto('street')); return; } pack?.update(dt); }, leave() { shutAll(); pack = null; } },
    run: { controls: 'none', enter(ctx) { dress(ctx); run = new Run(ctx, () => { const on = (): void => ctx.goto('home'); if (open(ctx).home % 4 === 0) void ctx.platform.ads.break().then(on); else on(); }); }, update(_c, dt) { run?.update(dt); }, leave() { run?.kill(); run = null; } },
    street: {
      controls: 'none',
      enter(ctx, data) { dress(ctx); ctx.audio.loop('sea', { volume: 0.26 }); ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, 'beach'), layer: -50 }); page = data === 'album' ? album(ctx, () => ctx.goto('street')) : street(ctx, (w) => { if (w === 'album') ctx.goto('street', 'album'); else ctx.goto(w); }); page.point(); },
      update(_c, dt) { if (card) card.update(dt); else page?.update(dt); }, leave() { shutAll(); },
    },
    end: { controls: 'none', enter(ctx) { dress(ctx); ctx.audio.loop('sea', { volume: 0.2 }); ctx.platform.event('game_over', { ended: 1 }); ending = new Ending(ctx, () => ctx.goto('street')); }, update(_c, dt) { ending?.update(dt); }, leave() { ending?.kill(); ending = null; } },
  },
});
