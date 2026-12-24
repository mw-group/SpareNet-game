// Slower, Slower: a rhythm game in which you set the beat, and have to let it go slower than she notices.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { PAL, PICTURES, pic } from './art';
import { behind, choose, door, ending, how, quilt, result, type Go } from './pages';
import { Room } from './room';
import { SOUNDS } from './sounds';
import { load, store } from './state';
import { Page, dress } from './ui';
import { T, langOf, say } from './words';

let page: (Page & { tick?: (dt: number) => void }) | null = null, room: Room | null = null, sheet: Page | null = null, corner: Page | null = null, wait = 0, told = false, sway: { a: { scaleY: number; y: number }; t: number } | null = null;
type Data = { no?: number; free?: { place: number; beat: number } };

function pause(ctx: Ctx): void {
  if (sheet || !room) return; const lang = langOf(ctx), k = load(ctx), p = (sheet = new Page(ctx, 200)); ctx.platform.mayLeave(true); const shut = (): void => { p.kill(); sheet = null; ctx.platform.mayLeave(false); };
  p.shade(); p.panel(0, 20, 580, 600); p.text(0, 238, say(T.paused, lang), 52, PAL.lamp, { font: 'title', room: 510 }); p.button(0, 128, 440, 100, say(T.resume, lang), shut, 'main', 38); p.button(0, 14, 440, 84, say(k.ring ? T.ringOn : T.ringOff, lang), () => { const q = load(ctx); q.ring = !q.ring; store(ctx, q); room?.halo(q.ring); p.kill(); sheet = null; pause(ctx); }, 'side', 28); p.button(0, -84, 440, 84, say(T.how, lang), () => { p.kill(); sheet = how(ctx, () => { sheet?.kill(); sheet = null; pause(ctx); }); }, 'side', 30); p.button(0, -182, 440, 84, say(T.leave, lang), () => ctx.goto('quilt'), 'side', 30); p.back = shut; if (ctx.input.device !== 'touch') p.point();
}
function over(ctx: Ctx, no: number): void {
  if (!room?.done) return; const lang = langOf(ctx), { done } = room; corner?.kill(); corner = null; if (done === 'rest') { ctx.goto('quilt'); return; }
  const k = load(ctx), got = room.n.patches, first = no === k.done; ctx.platform.event(done === 'asleep' ? 'level_complete' : 'level_fail', { night: no + 1, seconds: Math.round(room.n.t), pats: room.n.pats, fright: Math.round(room.n.fright * 100), how: done });
  if (done === 'asleep') { if (first) { k.done++; k.patches += got; k.tries = 0; } else k.patches += Math.max(0, got - (k.best[no] ?? 0)); k.best[no] = Math.max(got, k.best[no] ?? 0); if (no === 19) k.last = room.last; } else if (first) { k.patches += got; k.tries++; } store(ctx, k); void lang;
  sheet = result(ctx, no, done, got, (what) => { if (what === 'again') ctx.goto('night', { no }); else if (what === 'leave') ctx.goto('quilt'); else ctx.goto('quilt', first ? { fly: no } : undefined); });
}

export default defineGame({
  screen: { width: 720, height: 1280, orientation: 'portrait' },
  assets: { images: PICTURES, sounds: SOUNDS, fonts: { title: { ja: 'fonts/title.ttf', en: 'fonts/title-en.ttf', zh: 'fonts/title-zh.ttf' }, text: { ja: 'fonts/text.ttf', en: 'fonts/text.ttf', zh: 'fonts/text-zh.ttf' } } },
  // In this order a gamepad has them on A, X, B, Y, RB, LB, RT, LT.
  actions: {
    move: { kind: 'stick', label: 'Choose', keys: 'arrows' }, pat: { kind: 'button', label: 'Pat', keys: ['Space'] }, ok: { kind: 'button', label: 'OK', keys: ['Enter', 'NumpadEnter'] }, b2: { kind: 'button', label: 'B', keys: ['F13'] }, b3: { kind: 'button', label: 'Y', keys: ['F14'] }, b4: { kind: 'button', label: 'RB', keys: ['F15'] }, b5: { kind: 'button', label: 'LB', keys: ['F16'] },
    right: { kind: 'button', label: 'Right hand', keys: ['ControlRight'] }, left: { kind: 'button', label: 'Left hand', keys: ['ControlLeft'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
  },
  start: 'title',
  scenes: {
    title: {
      controls: 'none',
      enter(ctx) {
        dress(ctx); behind(ctx, 0, 0); const lang = langOf(ctx), k = load(ctx), p = (page = new Page(ctx, 40).awake()); p.image(-192, -26, pic(ctx, 'head.0'), 1.06, 1); const b = p.image(96, -76, pic(ctx, 'body.0'), 1.1, 2); sway = { a: b, t: 0 }; p.image(-252, -262, pic(ctx, 'fist.4'), 0.86, 4);
        p.text(0, 566, say(T.title, lang), lang === 0 ? 74 : lang === 1 ? 74 : 116, PAL.lamp, { font: 'title', room: 580 }); p.panel(82, -276, 500, 92, 'hint', 3); p.text(82, -276, say(T.under, lang), 28, PAL.cream, { room: 460 }); p.panel(0, 562, 640, 128, 'hint', 3).alpha = 0.82;
        p.button(0, -424, 500, 116, say(T.start, lang), () => { if (!k.done && !k.tries) ctx.goto('night', { no: 0 }); else ctx.goto('quilt'); }, 'main', 40); p.button(0, -552, 320, 84, say(T.how, lang), () => { page?.kill(); sway = null; page = how(ctx, () => ctx.goto('title')); }, 'side', 30); if (ctx.input.device !== 'touch') p.point();
      },
      update(_c, dt) { page?.update(dt); if (sway) { sway.t += dt; const v = Math.sin((sway.t * Math.PI) / 1.25) ** 2; sway.a.scaleY = 1.1 * (1 + 0.1 * v); sway.a.y = -76 + 22 * v; } }, leave() { page?.kill(); page = null; sway = null; },
    },
    quilt: {
      controls: 'none',
      enter(ctx, data) {
        dress(ctx); const k = load(ctx), d = data as { fly?: number; free?: boolean } | undefined; if (d?.free) { page = choose(ctx, (place, beat) => ctx.goto('night', { free: { place, beat } }), () => ctx.goto('quilt'), () => ctx.goto('quilt', { free: true })); return; }
        const fly = d?.fly ?? -1, go: Go = { night: (no) => ctx.goto('night', { no }), free: () => ctx.goto('quilt', { free: true }), title: () => ctx.goto('title'), again: () => { if (fly === 19 && !k.ended) { k.ended = true; store(ctx, k); ctx.goto('end'); } else if (fly >= 0 && fly % 5 === 4) void ctx.platform.ads.break().then(() => ctx.goto('quilt')); else ctx.goto('quilt'); } }; page = quilt(ctx, go, fly);
      },
      update(_c, dt) { page?.update(dt); page?.tick?.(dt); }, leave() { page?.kill(); page = null; },
    },
    night: {
      controls: 'none',
      enter(ctx, data) {
        dress(ctx); const d = data as Data, no = d.no ?? 0, lang = langOf(ctx); room = new Room(ctx, d.free ? -1 : no, d.free ?? null); wait = 0; told = false;
        const begin = (): void => { sheet?.kill(); sheet = null; room?.begin(); corner = new Page(ctx, 90).awake(); corner.button(308, 588, 84, 76, '', () => pause(ctx), 'side'); corner.image(308, 588, pic(ctx, 'pause'), 1, 5); if (!d.free) { corner.panel(-250, 592, 190, 66, 'tag', 1); corner.text(-250, 592, say(T.night, lang, no + 1), 30, PAL.cream, { room: 170 }); ctx.platform.event('level_start', { night: no + 1 }); } };
        if (d.free) begin(); else sheet = door(ctx, no, begin, () => ctx.goto('quilt'));
      },
      update(ctx, dt) {
        const d = !!sheet, { waiting, done } = room ?? { waiting: false, done: null }; if (sheet) sheet.update(dt); else if (ctx.input.pressed('pause') && !done) { pause(ctx); return; }
        // The press that closes a card must not be a pat; a pause stops the night, the card at the door does not stop her breath.
        if (!d || waiting || done) room?.update(dt, !d); if (room?.done && !told) { wait += dt; if (wait > (done === 'asleep' ? 0.5 : 1.7)) { told = true; over(ctx, room.no); } }
      },
      leave() { sheet?.kill(); sheet = null; corner?.kill(); corner = null; room?.dispose(); room = null; },
    },
    end: { controls: 'none', enter(ctx) { dress(ctx); page = ending(ctx, () => ctx.goto('quilt')); }, update(_c, dt) { page?.update(dt); }, leave() { page?.kill(); page = null; } },
  },
});
