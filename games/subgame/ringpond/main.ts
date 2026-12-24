// Ringpond: the title, the sheets of paper, and the way between them and the ponds.
import { defineGame, type ActionDef, type Actor, type Ctx } from '../../../engine/api/core';
import { BACK, C, OPENING, PICTURES, Ripples, U, need, sx, sy, ux, uy } from './art';
import { FROGS, PAGES, PONDS, type FrogId, type Page as Picture } from './ponds';
import { Play, WHITE } from './play';
import { Water } from './rules';
import { LAYER, Sheet, decode, dress, keptOf, load, store, write, type Store } from './ui';
import { NAMES, PICTURES_OF, T, langOf, say } from './words';

let sheet: Sheet | null = null;
let play: Play | null = null;
let s: Store;
const POND_NAMES = [T.yard, T.mill, T.temple, T.mirror, T.moon, T.white];
const open = (ctx: Ctx): Sheet => { sheet?.kill(); return (sheet = new Sheet(ctx)); };
/** Closes the sheet over a pond. */
function shut(ctx: Ctx): void { sheet?.kill(); sheet = null; ctx.platform.mayLeave(false); }

// ───────── Sheets ─────────
function help(ctx: Ctx, back: () => void): void {
  const p = open(ctx), lang = langOf(ctx), d = ctx.input.device;
  p.shade(); p.panel(0, 0, 500, 800);
  p.text(0, 352, say(T.help, lang), 38, C.ink, { font: 'title' });
  p.image(-196, 252, 'lotus-7', 74); p.image(-196, 118, 'frog-bean-sit', 82); p.image(-196, -14, 'badge-neat', 66); p.image(-196, -146, 'bud-warm', 66);
  [T.help1, T.help2, T.help3, T.help4].forEach((l, i) => p.text(42, 252 - i * 133, say(l, lang), 21, C.ink, { width: 370, align: 'left' }));
  p.text(0, -262, say(d === 'touch' ? T.touch : d === 'pad' ? T.pad : T.keys, lang), 19, '#6d6750', { width: 450 });
  p.button(0, -346, 220, 56, say(T.back, lang), back, 'main'); p.back = back;
}

function album(ctx: Ctx, back: () => void): void {
  const p = open(ctx), lang = langOf(ctx), have = PAGES.filter((q) => s.pages[q]).length;
  p.shade(); p.panel(0, 0, 510, 880);
  p.text(0, 396, say(T.album, lang), 36, C.ink, { font: 'title' });
  p.text(0, 356, say(T.albumHow, lang, have), 20, '#6d6750', { room: 440 });
  p.button(0, -400, 200, 52, say(T.close, lang), back, 'main'); p.back = back;
  PAGES.forEach((q, i) => {
    const x = -180 + (i % 4) * 120, y = 290 - Math.floor(i / 4) * 130, has = !!s.pages[q], a = p.image(x, y, 'badge-' + q, 72);
    if (!has) a.alpha = 0.2;
    if (has) p.text(x, y - 58, say(PICTURES_OF[q], lang), 18, C.ink, { width: 118 });
    p.key(x, y - 10, 112, 118, () => { if (has) shot(ctx, q, () => album(ctx, back)); }, a);
  });
}
/** One page of the album: the player's own pond as it stood when the picture came about. */
function shot(ctx: Ctx, q: Picture, back: () => void): void {
  const p = open(ctx), lang = langOf(ctx), it = s.pages[q]!, k = 0.54;
  need(ctx, ['pond-' + it.pond]);
  p.shade(0.7); p.panel(0, 0, 470, 860);
  p.text(0, 384, say(PICTURES_OF[q], lang), 25, C.ink, { room: 420 });
  const at = (x: number, y: number): [number, number] => [sx(x) * k, sy(y) * k + 30];
  p.image(0, 30, 'pond-' + it.pond, BACK.width * k, BACK.height * k);
  const buds = it.pond === WHITE ? s.white.buds : PONDS[it.pond].buds;
  for (const b of buds) p.image(...at(b.x, b.y), b.lily ? 'lily-7' : 'lotus-7', 50, 50, 1);
  for (const f of it.frogs) p.image(...at(f.x, f.y), `frog-${f.id}-knock`, 50, 50, 2);
  p.text(0, -318, `${say(POND_NAMES[it.pond], lang)}  ·  ${say(T.frogs, lang, it.frogs.length)}`, 20, '#6d6750', { room: 420 });
  p.button(0, -374, 200, 54, say(T.back, lang), back, 'main'); p.back = back;
}

function pause(ctx: Ctx): void {
  const p = open(ctx), lang = langOf(ctx), again = (): void => pause(ctx), n = play!.n, best = Math.max(s.open, 0);
  play!.save(); ctx.platform.mayLeave(true);
  p.shade(); p.panel(0, 30, 440, 610);
  p.text(0, 280, say(T.paused, lang), 34, C.ink, { font: 'title', room: 380 });
  p.text(0, 236, say(POND_NAMES[n], lang), 19, '#6d6750', { room: 380 });
  p.button(0, 170, 320, 62, say(T.resume, lang), () => shut(ctx), 'main', 25); p.back = () => shut(ctx);
  p.button(-84, 98, 152, 54, say(T.help, lang), () => help(ctx, again), 'side', 20);
  p.button(84, 98, 152, 54, say(T.album, lang), () => album(ctx, again), 'side', 20);
  leaves(ctx, p, 0, -30, 0.94, n, (i) => { ctx.audio.play('steps', { volume: 0.5 }); play!.go(i); }, best);
  p.button(0, -212, 220, 52, say(T.home, lang), () => { play!.save(); ctx.goto('title'); }, 'quiet', 20);
}
/** The path of leaves with the ponds on it. */
function leaves(ctx: Ctx, p: Sheet, x: number, y: number, k: number, now: number, go: (n: number) => void, best: number): void {
  const lang = langOf(ctx), count = s.done ? 6 : 5, note = p.text(x, y - 104 * k, say(POND_NAMES[now], lang), 18, C.ink, { width: 380 });
  note.visible = false;
  for (let i = 0; i < count; i++) {
    const free = i <= best || i === WHITE, px = x + (i % 3 - 1) * 122 * k + (i > 2 && count === 5 ? 61 * k : 0), py = y + (i > 2 ? -46 : 46) * k, a = p.image(px, py, free ? 'stepleaf' : 'stepleaf-shut', 100 * k, 86 * k);
    if (i === now) p.image(px, py, 'pick', 104 * k, 104 * k, 2);
    const signs = i < WHITE ? keptOf(s, i).signs.filter(Boolean).length : 0;
    p.text(px, py + 4, i === WHITE ? '○' : String(i + 1), 26 * k, free ? '#fffdf0' : '#c9d6cf', { font: 'title', outline: { color: '#33573a', width: 4 } }).layer += 3;
    for (let q = 0; q < 3 && i < WHITE; q++) p.image(px - 16 + q * 16, py - 24 * k, q < signs ? 'dot-on' : 'dot', q < signs ? 15 : 11, undefined, 3).alpha = free ? 1 : 0.35;
    p.key(px, py, 104 * k, 84 * k, () => { if (free && i !== now) go(i); else if (free && !play) go(i); else { note.visible = true; note.setText(free ? say(POND_NAMES[i], lang) : say(T.shut, lang)); } }, a);
  }
}

function signSheet(ctx: Ctx, q: Picture, done: boolean): void {
  const p = open(ctx), lang = langOf(ctx), close = (): void => shut(ctx);
  p.shade(0.4); p.panel(0, 40, 400, 470);
  const water = p.image(0, 96, 'badge-' + q, 10); water.kill();
  p.image(0, 100, done ? 'sign-done' : 'sign', 330, 314, -2);
  p.text(0, -86, say(PICTURES_OF[q], lang), 23, C.ink, { width: 350 });
  p.button(0, -150, 190, 52, say(T.close, lang), close, 'main'); p.back = close;
  // The picture plays itself, as a shadow, slowly and without saying how to sit.
  const plan = SHOW[q] ?? SHOW.hand!, fl = plan.at.map(([x, y]) => p.image(x, 104 + y, plan.lily ? 'lily-0' : 'lotus-0', 66, 66, 1)), frogs = (plan.frogs ?? []).map(([x, y]) => p.image(x, 104 + y, 'frog-ripple-sit', 46, 46, 1)), rings: Actor[] = [];
  need(ctx, ['lily', 'lotus'].flatMap((k) => Array.from({ length: OPENING + 1 }, (_, i) => `${k}-${i}`)));
  for (const f of frogs) f.alpha = 0.55;
  const circle = (x: number, y: number): Actor => { const a = p.image(x, 104 + y, 'pick', 100, 100, 0); a.alpha = 0; rings.push(a); return a; };
  const src = plan.rings ?? [], all = src.map(([x, y]) => circle(x, y));
  let t = 0;
  p.tick = (dt) => {
    t = (t + dt) % 5.5;
    fl.forEach((a, i) => { const from = 1.5 + (plan.step ?? 0) * i, o = Math.max(0, Math.min(1, (t - from) / 0.8, (5.2 - t) / 0.5)); a.setImage(`${plan.lily ? 'lily' : 'lotus'}-${Math.round(o * OPENING)}`); });
    all.forEach((a, i) => { const [x, y] = src[i], f = plan.at[0], far = Math.hypot(x - f[0], y - f[1]), r = Math.max(4, (t / 1.5) * far); a.scaleX = a.scaleY = r / 46; a.alpha = t < 2 ? Math.min(0.9, 1.4 - t * 0.6) : 0; });
  };
}
type Pt = [number, number];
const ringOf = (n: number, r: number): Pt[] => Array.from({ length: n }, (_, i) => [Math.round(Math.sin((i * 6.2832) / n) * r), Math.round(Math.cos((i * 6.2832) / n) * r)]);
const SHOW: Partial<Record<Picture, { at: Pt[]; rings?: Pt[]; frogs?: Pt[]; step?: number; lily?: boolean }>> = {
  hand: { at: [[0, 30]], rings: [[-60, -50], [60, -50]] }, two: { at: [[-56, 0], [56, 0]] }, nohand: { at: ringOf(3, 64), frogs: [[-70, 50], [70, 50], [0, -10]], step: 0.8 },
  three: { at: [[0, 0]], rings: ringOf(3, 90) }, wheel: { at: [[40, 0]], rings: [[-100, 0], [100, 70]] }, beat3: { at: ringOf(3, 62) }, trio: { at: ringOf(5, 88), frogs: ringOf(3, 34), step: 0.5 },
  round: { at: ringOf(7, 88), step: 0.4 }, neat: { at: [[0, 0]], rings: ringOf(4, 88), frogs: ringOf(4, 88) }, lilies: { at: ringOf(3, 62), lily: true }, mirror: { at: [[-60, 70], [60, 70], [-60, 0], [60, 0], [-60, -70], [60, -70]] },
  cloud: { at: [[0, 0]], rings: ringOf(3, 90) }, shore: { at: [[70, 76]], rings: [[-86, -80], [86, -60]], frogs: [[-86, -80]] }, beat10: { at: [...ringOf(7, 92), ...ringOf(3, 36)] },
};

function done(ctx: Ctx): void {
  const p = open(ctx), lang = langOf(ctx), n = play!.n, last = n === PONDS.length - 1;
  ctx.audio.play('steps', { volume: 0.7 });
  p.shade(0.45); p.panel(0, 20, 440, 480);
  p.text(0, 206, say(POND_NAMES[n], lang), 30, C.ink, { font: 'title', room: 380 });
  PONDS[n].signs.forEach((q, i) => { p.image(-124 + i * 124, 112, 'sign-done', 112, 106, -1); p.image(-124 + i * 124, 114, 'badge-' + q, 78); p.text(-124 + i * 124, 26, say(PICTURES_OF[q], lang), 18, C.ink, { width: 122 }); });
  p.button(0, -64, 330, 66, last ? say(T.white, lang) : say(T.follow, lang), () => { void ctx.platform.ads.break().then(() => play?.go(last ? WHITE : n + 1)); }, 'main', 25);
  p.button(0, -144, 220, 52, say(T.resume, lang), () => shut(ctx), 'quiet', 20); p.back = () => shut(ctx);
}

function notebook(ctx: Ctx, g: Play): void {
  const p = open(ctx), lang = langOf(ctx), close = (): void => shut(ctx);
  p.shade(0.45); p.panel(0, 20, 480, 640);
  p.text(0, 288, say(T.note, lang), 34, C.ink, { font: 'title' }); p.text(0, 240, say(T.noteHow, lang), 17, '#6d6750', { width: 420 });
  for (let i = 0; i < 3; i++) {
    const y = 148 - i * 128, key = `${g.n}.${i}`, l = s.notes[key];
    p.panel(0, y, 440, 114, 'quiet');
    if (l) l.filter((f) => !f.off).slice(0, 14).forEach((f, k) => p.image(-196 + (k % 7) * 32, y + (l.length > 7 ? 24 : 6) - Math.floor(k / 7) * 40, `frog-${f.id}-sit`, 40, 40)); else p.text(-110, y, say(T.empty, lang), 18, '#a39a7e');
    p.button(126, y + (l ? 26 : 0), 160, 44, say(T.keep, lang), () => { s.notes[key] = g.water.frogs.map((f) => ({ ...f })); g.save(); notebook(ctx, g); }, 'side', 18);
    if (l) p.button(126, y - 26, 160, 44, say(T.take, lang), () => { g.seat(l); shut(ctx); }, 'main', 18);
  }
  p.button(0, -258, 190, 50, say(T.close, lang), close, 'quiet', 20); p.back = close;
}
function score(ctx: Ctx, g: Play): void {
  const p = open(ctx), lang = langOf(ctx), close = (): void => shut(ctx);
  p.shade(0.5); p.panel(0, 60, 480, 520);
  p.text(0, 274, say(T.code, lang), 36, C.ink, { font: 'title' }); p.text(0, 208, say(T.codeHow, lang), 18, '#6d6750', { width: 410 });
  const field = p.keep({ ...{ it: ctx.ui.input({ anchor: 'center', dx: 0, dy: 116, width: 430, height: 50, size: 16, max: 48, value: g.score, color: C.ink, background: '#fffdf4' }) }, kill() { this.it.remove(); } });
  const bad = p.text(0, 62, '', 20, '#b9483e', { width: 410 });
  p.button(0, 8, 300, 58, say(T.play, lang), () => { const d = decode(field.it.value); if (!d) { bad.setText(say(T.wrong, lang)); return; } s.white = d; store(ctx, s); play = null; ctx.goto('play', { pond: WHITE, seated: true }); }, 'main', 22);
  p.button(0, -128, 190, 50, say(T.close, lang), close, 'quiet', 20); p.back = close;
}

// ───────── The title: a pond that is already there ─────────
let water: Water | null = null, ripples: Ripples | null = null, going = -1, flowers: { a: Actor; at: number }[] = [], callers: Actor[] = [], age = 0;
function title(ctx: Ctx): void {
  s = load(ctx); dress(ctx); age = 0; going = -1; play = null;
  const lang = langOf(ctx), n = Math.min(4, s.at);
  need(ctx, ['pond-' + n, 'frog-bean-sit', 'frog-bean-knock', 'frog-ripple-sit', 'frog-ripple-knock', 'drop', 'pick', 'dot', 'dot-on', 'stepleaf', 'stepleaf-shut', 'b-album', ...Array.from({ length: OPENING + 1 }, (_, i) => `lotus-${i}`)]);
  ctx.world.spawn({ x: 0, y: 0, image: 'pond-' + n, size: BACK, layer: LAYER.back });
  ripples = new Ripples(ctx, n, LAYER.water);
  water = new Water({ id: 'title', most: 2, frogs: [], signs: [], dear: 0, buds: [{ x: 50, y: 62 }, { x: 27, y: 88 }, { x: 75, y: 86 }] });
  water.frogs = [{ id: 'bean', x: 22, y: 60, beat: 1 }, { id: 'ripple', x: 78, y: 58, beat: 1 }];
  flowers = water.buds.map((b) => ({ a: ctx.world.spawn({ x: sx(b.x), y: sy(b.y), image: 'lotus-0', size: { width: 110, height: 110 }, layer: LAYER.bud }), at: -9 }));
  callers = water.frogs.map((f) => ctx.world.spawn({ x: sx(f.x), y: sy(f.y), image: `frog-${f.id}-sit`, size: { width: 104, height: 104 }, layer: LAYER.frog }));
  const big = write(ctx, 0, 262, say(T.title, lang), lang === 'en' ? 88 : 84, '#fffaf0', LAYER.air, { font: 'title', room: 440, shadow: { color: '#0d2f36b0', dy: -5, blur: 10 } });
  big.alpha = 0; void big.tween({ alpha: 1 }, 0.9);
  write(ctx, 0, 180, say(T.under, lang), 22, '#eaf5ec', LAYER.air, { width: 420, shadow: { color: '#0d2f36c0', dy: -2, blur: 4 } });
  menu(ctx);
  ctx.audio.music('air', { volume: 0.35 });
}
function menu(ctx: Ctx): void {
  const p = open(ctx), lang = langOf(ctx), here = Math.min(s.at, s.done ? WHITE : 4);
  p.button(0, -150, 300, 66, say(T.start, lang), () => enter(ctx, here), 'main', 27);
  leaves(ctx, p, 0, -318, 0.98, here, (i) => enter(ctx, i), s.open);
  p.button(-190, 444, 130, 46, say(T.help, lang), () => help(ctx, () => menu(ctx)), 'quiet', 20);
  p.button(190, 444, 130, 46, say(T.album, lang), () => album(ctx, () => menu(ctx)), 'quiet', 20);
}
function enter(ctx: Ctx, n: number): void {
  if (going >= 0) return;
  going = n; s.at = n; store(ctx, s);
  ctx.audio.play('drop1', { volume: 0.6 });
  water?.hand(50, 45);
  ctx.time.after(0.7, () => ctx.goto('play', { pond: n }));
}

const SFX = ['drop1', 'drop2', 'drop3', 'nod', 'open2', 'open3', 'open4', 'dew', 'sign', 'page', 'tap', 'take', 'place', 'wave', 'steps', ...(Object.keys(FROGS) as FrogId[]).map((f) => 'frog-' + f)];
const beats: Record<string, ActionDef> = {};
for (let i = 1; i <= 8; i++) beats['beat' + i] = { kind: 'button', label: String(i), keys: ['Digit' + i] };
void NAMES; void U;

export default defineGame({
  screen: { width: 540, height: 960, orientation: 'portrait' },
  assets: {
    images: PICTURES,
    sounds: Object.fromEntries(SFX.map((n) => [n, `sfx/${n}.wav`])),
    music: { air: 'sfx/air.wav' },
    fonts: { title: { ja: 'fonts/title.ttf', en: 'fonts/title.ttf', zh: 'fonts/title-zh.ttf' }, text: 'fonts/text.ttf' },
  },
  // In this order a gamepad has them on A, X, B, Y and the shoulders.
  actions: {
    move: { kind: 'stick', label: 'Move', keys: 'arrows' },
    ok: { kind: 'button', label: 'OK', keys: ['Space', 'Enter', 'NumpadEnter'] },
    next: { kind: 'button', label: 'Next', keys: ['Tab', 'KeyE'] },
    slow: { kind: 'button', label: 'Slow', keys: ['KeyS'] },
    fly: { kind: 'button', label: 'Fly', keys: ['KeyF'] },
    later: { kind: 'button', label: 'Later', keys: ['Period'] },
    sooner: { kind: 'button', label: 'Sooner', keys: ['Comma'] },
    pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
    ...beats,
  },
  start: 'title',
  scenes: {
    title: {
      controls: 'none',
      enter(ctx) { title(ctx); },
      update(ctx, dt) {
        dt = Math.min(dt, 0.1); age += dt;
        if (!water || !ripples) return;
        for (const f of ctx.input.pointers) if (f.pressed && going < 0 && age > 0.3 && sheet && f.y > -100 && f.y < 330) water.hand(ux(f.x), uy(f.y));
        water.update(dt);
        for (const n of water.news) { if (n.kind === 'open') { flowers[n.bud].at = age; ctx.audio.play('open2', { volume: 0.25 }); } else if (n.kind === 'knock') { const i = n.frog, id = water.frogs[i].id; callers[i].setImage(`frog-${id}-knock`); ctx.time.after(0.28, () => callers[i]?.alive && callers[i].setImage(`frog-${id}-sit`)); ctx.audio.play('frog-' + id, { volume: 0.35 }); } }
        water.news.length = 0;
        flowers.forEach((f) => { const t = age - f.at, o = Math.max(0, Math.min(1, t / 0.8, (3.2 - t) / 0.7)); f.a.setImage('lotus-' + Math.round(o * OPENING)); });
        ripples.draw(water.rings, water.t, null);
        sheet?.update(dt);
      },
      leave() { sheet?.kill(); sheet = null; water = null; ripples = null; },
    },
    play: {
      controls: 'none',
      enter(ctx, data) {
        s = load(ctx); dress(ctx);
        const n = (data as { pond?: number } | undefined)?.pond ?? s.at;
        play = new Play(ctx, s, n, { pause: () => pause(ctx), album: () => { ctx.platform.mayLeave(true); album(ctx, () => shut(ctx)); }, notebook: (g) => notebook(ctx, g), sign: (q, d) => signSheet(ctx, q, d), done: () => done(ctx), score: (g) => score(ctx, g) });
      },
      update(_ctx, dt) { const free = !sheet; sheet?.update(dt); play?.update(dt, free && !sheet); },
      leave() { play?.save(); sheet?.kill(); sheet = null; play = null; },
    },
  },
});
