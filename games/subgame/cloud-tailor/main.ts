// The Tailor Above the Clouds: guests come up in a basket, tell where they long to go, and are dressed for it.
//
// cloth.ts     the loom: lays any stuff, pattern, dye and trimming on a garment (pixels only, no engine)
// figure.ts    lays the garments on people of every build and puts the layers together (pixels only)
// fits.ts      how everybody is built, written by people.py
// wardrobe.ts  garments, stuffs, patterns, dyes, trimmings
// guests.ts    what a guest is made of, and how a wish is read from an outfit
// content/     the twelve guests: words, wishes, parcels, kept by the platform
// doll.ts      the dressed person as a picture on the screen
// fit.ts       the fitting room
// main.ts      the shop door, the talk, the picture, the parcel, the album
// list.py cut.py people.py prepare.py   how the pictures were asked for and prepared
import { defineGame, type Actor, type Ctx } from '../../../engine/api/core';
import { Doll, Figure, type Pose } from './doll';
import { fitScene, helpPage, type FitData } from './fit';
import { complete, met, type Guest } from './guests';
import { CREAM, GREY, H, INK, L, RED, Sheet, Stage, W } from './kit';
import { FITTING, IMAGES, LATER } from './look';
import { hear, MUSIC, SOUNDS } from './sounds';
import { callers, FUN, progress, save, sent, startLook, type Picture } from './store';
import { garment, GARMENTS, nameOf, PATTERNS, STUFF_NAMES, type Look } from './wardrobe';

const music = (ctx: Ctx, name: 'shop' | 'out'): void => { if (MUSIC[name]) ctx.audio.music(name, { volume: 0.5, fade: 1 }); };

// ───────── The shop door ─────────

function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx), p = progress(ctx), next = sent(ctx);
  void ctx.load([...FITTING, 'bg-shop']).then(() => ctx.load(LATER));
  music(ctx, 'shop');
  s.pic('title', 0, 0, L.back);
  s.print(0, 556, s.say('title'), s.lang ? 82 : 58, INK, L.top, 660);
  s.text(0, 462, s.say('subtitle'), 28, INK, L.top, { width: 600 });
  const guest = callers(ctx)[next], all = !guest;
  const first = next === 0 && !p.now ? 'open' : p.now && p.now.guest === guest?.id ? 'goOn' : 'next';
  if (guest) {
    s.button(0, -372, 480, 104, s.say(first), L.paper, 'start', () => ctx.goto(first === 'goOn' ? 'fit' : 'talk', first === 'goOn' ? { guest: next } : next), { look: 'coral', size: 40, first: true });
    if (next || p.now) s.text(0, -302, s.say('guestNo', next + 1), 26, INK, L.text);
  }
  s.button(all ? 0 : -124, all ? -372 : -486, all ? 480 : 236, all ? 104 : 84, s.say('free'), L.paper, 'free', () => ctx.goto('fit', { free: true }), { look: all ? 'coral' : 'blue', size: all ? 40 : 30, first: all });
  s.button(all ? 0 : 124, -486, all ? 300 : 236, 84, s.say('album'), L.paper, 'album', () => ctx.goto('album'), { size: 30 });
  s.button(0, -590, 110, 64, '?', L.paper, 'help', () => helpPage(s), { size: 30, look: 'cream' });
}

// ───────── The talk ─────────

function talkScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx), index = data as number;
  music(ctx, 'shop');
  const wait = s.text(0, 0, s.say('wait'), 34, INK, L.top);
  void Promise.all([ctx.content.get<Guest>('guests', index), ctx.load(['bg-shop'])]).then(async ([g]) => {
    wait.actor.kill();
    void s.fade([s.pic('bg-shop', 0, 0, L.room)], 0.4);
    hear(ctx, 'lift', { volume: 0.8 });
    const doll = new Doll(ctx, 'me');
    await doll.show(g.id, g.own);
    const a = new Figure(s, doll, 0, 118, 960, L.person);
    a.alpha = 0;
    void s.run(0.6, (k) => { a.alpha = k; });
    // Made before the buttons: of two things under a finger the younger one gets it.
    const all = s.box(0, 0, W + 1400, H + 600, '#ffffff01', L.top - 1);
    s.press([all], 0, 0, 'next', () => next(), { quiet: true, first: true });
    s.button(-282, 640, 128, 58, s.say('back'), L.top, 'back', () => ctx.goto('title'), { size: 25, look: 'cream', back: true });
    s.plate('btn-cream', 0, 640, 410, 58, L.paper);
    s.print(0, 641, s.say('goingTo', s.t(g.place)), 24, INK, L.text, 380);
    s.button(282, 640, 128, 58, s.say('skip'), L.top, 'skip', () => fit(), { size: 25, look: 'cream' });
    const fit = (): void => { ctx.platform.event('level_start', { level: index + 1 }); ctx.goto('fit', { guest: index }); };
    let i = -1, inner = new Sheet();
    const next = (): void => {
      i++;
      if (i >= g.talk.length) { fit(); return; }
      hear(ctx, 'word', { volume: 0.4 });
      if (i) a.glance();
      inner.kill(); inner = new Sheet();
      const before = s.sheet; s.sheet = inner;
      const body = s.text(0, -300, s.t(g.talk[i]), 36, INK, L.top + 2, { width: 590, align: 'left', top: true, max: 7 });
      const h = Math.max(300, body.height + 150), paper = s.plate('paper', 0, -236 - h / 2, 700, h, L.top);
      const all: Actor[] = [body.actor, paper, s.plate('btn-coral', -196, -236, 260, 68, L.top + 3), s.print(-196, -235, s.t(g.name), 30, CREAM, L.top + 4, 220)];
      all.push(s.text(300, -236 - h + 38, `${i + 1}/${g.talk.length}`, 22, GREY, L.top + 2, { width: 90 }).actor);
      s.sheet = before;
      void s.fade(all, 0.16);
    };
    next();
  });
}

// ───────── The picture ─────────

const FEET = 1206 / 1240;
/** Somebody standing at a place, `high` tall, feet at `y`. */
function stand(s: Stage, doll: Doll, y: number, high: number, layer: number): { shade: Actor; figure: Figure } {
  const shade = s.sheet.add(s.ctx.world.spawn({ x: 8, y: y + 8, shape: { kind: 'circle', radius: 50, color: '#2a304838' }, layer }));
  shade.scaleX = (high * 0.36) / 100; shade.scaleY = (high * 0.035) / 100;
  return { shade, figure: new Figure(s, doll, 0, y + high * (FEET - 0.5), high, layer + 1) };
}
/** How everybody greets from a picture. */
const POSES: readonly Pose[] = ['both', 'right', 'left', 'right', 'both', 'left', 'right', 'left', 'right', 'both', 'left', 'both'];
const poseOf = (ctx: Ctx, who: string): Pose => POSES[Math.max(0, callers(ctx).findIndex((g) => g.id === who))];

function photoScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx), d = data as FitData;
  if (d.free) photo(ctx, s, d, null); else void ctx.content.get<Guest>('guests', d.guest ?? 0).then((g) => photo(ctx, s, d, g));
}
function photo(ctx: Ctx, s: Stage, d: FitData, g: Guest | null): void {
  const p = progress(ctx), index = d.guest ?? 0;
  const who = g ? g.id : p.freeWho, look = (g ? p.now?.look ?? p.done[g.id]?.look : p.freeLook) ?? startLook();
  const places = ['bg-shop', ...callers(ctx).map((v) => v.at).filter((a) => a !== 'bg-shop')];
  let at = g ? g.at : places.includes(p.freeAt) ? p.freeAt : places[1];
  const knobs = g ? met(g, look).filter(Boolean).length : 0;
  music(ctx, 'out');
  const doll = new Doll(ctx, 'me');
  let scenery: Actor | null = null, model: Figure | null = null;
  const place = async (): Promise<void> => {
    const want = at;
    await ctx.load([want]);
    if (want !== at) return;
    const old = scenery;
    scenery = s.pic(want, 0, 0, L.room);
    void s.fade([scenery], 0.35).then(() => old?.kill());
  };
  void Promise.all([ctx.load([at, 'i-camera', 'basket', 'knob']), doll.show(who, look, true)]).then(() => {
    void place();
    const { shade, figure } = stand(s, doll, -302, 890, L.person);
    model = figure;
    figure.alpha = 0;
    void s.fade([shade], 0.5, 0.15);
    void s.run(0.5, (k) => { figure.alpha = k; }, 0.15).then(() => figure.greet(poseOf(ctx, who)));
    let bar = new Sheet();
    const before = s.sheet; s.sheet = bar;
    s.button(-282, 640, 128, 58, s.say('back'), L.paper, 'back', () => ctx.goto('fit', d), { size: 25, look: 'cream', back: true });
    if (!g) s.button(268, 640, 156, 58, s.say('place'), L.paper, 'place', () => { at = places[(places.indexOf(at) + 1) % places.length]; save(ctx, (q) => { q.freeAt = at; }); void place(); }, { size: 25, look: 'cream' });
    else s.plate('btn-cream', 0, 640, 400, 58, L.paper), s.print(0, 641, s.t(g.place), 25, INK, L.text, 370);
    s.button(0, -590, 400, 104, s.say('shoot'), L.paper, 'shoot', () => { bar.kill(); void shot(); }, { look: 'coral', size: 34, first: true });
    s.pic('i-camera', -170, -590, L.text, 0.7);
    s.sheet = before;
  });

  const shot = async (): Promise<void> => {
    hear(ctx, 'photo');
    if (model) model.still = true;
    // The white rim of the print closes round the picture, slowly.
    const sides = [[0, 668, W + 1400, 60], [0, -668, W + 1400, 60], [-352, 0, 40, H + 600], [352, 0, 40, H + 600]].map(([x, y, w, h]) => s.box(x, y, w, h, '#fffdf6', L.shade));
    void s.fade(sides, 0.5);
    if (!g) {
      save(ctx, (q) => { q.fun.push({ who, at, look }); if (q.fun.length > FUN) q.fun.shift(); });
      s.plate('paper', 0, -560, 660, 190, L.paper);
      s.text(0, -508, s.say('kept'), 30, INK, L.text);
      s.button(-160, -586, 290, 84, s.say('stay'), L.paper + 1, 'again', () => ctx.goto('fit', d), { size: 27, look: 'cream', back: true });
      s.button(160, -586, 290, 84, s.say('album'), L.paper + 1, 'album', () => ctx.goto('album', 'last'), { size: 29, first: true });
      return;
    }
    const before = sent(ctx), verdict = await ctx.content.result('guests', index, { won: true, score: knobs });
    // The parcel comes when the platform has taken the picture.
    const firstTime = index === before && verdict.ok;
    save(ctx, (q) => { q.done[g.id] = { look }; q.now = null; });
    ctx.platform.event('level_end', { level: index + 1, won: true, knobs });
    const body = s.text(0, -412, s.t(g.there[Math.max(0, knobs - 1)]), 33, INK, L.top + 1, { width: 590, top: true, max: 4 });
    // A long letter moves up a little, so that the button stays on the screen.
    const h = body.height + 196, up = Math.max(0, h - 326);
    body.actor.y += up;
    const all = [s.plate('paper', 0, up - 340 - h / 2, 690, h, L.top), body.actor];
    void s.fade(all, 0.3, 1.1);
    for (let i = 0; i < 3; i++) {
      const on = i < knobs, a = s.pic(on ? 'knob' : 'knob-off', (i - 1) * 84, up - 362, L.top + 1, 0.78);
      void s.fade([a], 0.25, 1.3 + i * 0.3);
      if (on) void s.run(0.05, () => undefined, 1.3 + i * 0.3).then(() => hear(ctx, 'button', { volume: 0.8, rate: 1 + i * 0.12 }));
    }
    s.calm = 1.3;
    s.button(0, up - 340 - h + 58, 320, 84, s.say('onward'), L.top + 1, 'onward', () => ctx.goto('parcel', { index, firstTime }), { look: 'coral', size: 32, first: true });
  };
}

// ───────── The parcel ─────────

function parcelScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx), { index, firstTime } = data as { index: number; firstTime: boolean }, count = ctx.content.count('guests');
  music(ctx, 'shop');
  void Promise.all([ctx.content.get<Guest>('guests', index), ctx.load(['bg-shop', 'basket', ...FITTING])]).then(([g]) => {
    const last = index === count - 1, gifts = firstTime ? g.gift : [];
    s.pic('bg-shop', 0, 0, L.room);
    hear(ctx, gifts.length ? 'gift' : 'lift', { volume: 0.8 });
    const top = 640;
    s.plate('btn-cream', 62, top, 480, 62, L.paper);
    s.print(62, top + 1, s.say(gifts.length ? 'parcel' : 'letter'), 30, INK, L.text, 440);
    s.pic('basket', 0, 440, L.thing, 0.95);
    const body = s.text(0, 262, s.t(g.card), 33, INK, L.text, { width: 580, align: 'left', top: true, max: 9 });
    s.plate('paper', 0, 306 - (body.height + 96) / 2, 690, body.height + 96, L.paper);
    let y = 306 - body.height - 96 - 46;
    if (gifts.length) {
      const doll = new Doll(ctx, 'gift');
      s.plate('paper', 0, y - 118, 690, 300, L.paper);
      s.print(0, y - 2, s.say('onShelf'), 28, RED, L.text);
      gifts.forEach((id, i) => {
        const x = (i - (gifts.length - 1) / 2) * 200, piece = GARMENTS.some((v) => v.id === id), name = 'gift-' + id;
        const c = { id: '', stuff: 'cotton' as const, pattern: 'plain' as const, a: 'teal', b: 'cream', trim: 'none' as const };
        if (!piece) {
          if (PATTERNS.some((v) => v.id === id)) doll.swatch(name, { ...c, pattern: id as 'flower' });
          else if (STUFF_NAMES.some((v) => v.id === id)) doll.swatch(name, { ...c, stuff: id as 'silk', a: 'plum' });
          else doll.trimSwatch(name, { ...c, trim: id as 'lace' });
        }
        s.sheet.add(ctx.world.spawn({ x, y: y - 100, image: piece ? 'th-' + id : name, size: { width: 130, height: 130 }, layer: L.text }));
        s.print(x, y - 200, s.t(nameOf(id)), 24, INK, L.text, 190);
      });
      y -= 290;
    } else if (last) {
      const end = s.text(0, y - 6, s.say('finale'), 30, INK, L.text, { width: 580, top: true, max: 7 });
      s.plate('paper', 0, y + 30 - (end.height + 80) / 2, 690, end.height + 80, L.paper);
    }
    s.button(last || index + 1 < count ? -170 : 0, -594, 310, 92, s.say('album'), L.paper, 'album', () => ctx.goto('album', index), { size: 31 });
    const more = sent(ctx);
    if (more < count) s.button(170, -594, 310, 92, s.say('next'), L.paper, 'next', () => ctx.goto('talk', more), { look: 'coral', size: 31, first: true });
    else s.button(170, -594, 310, 92, s.say('free'), L.paper, 'free', () => ctx.goto('fit', { free: true }), { look: 'coral', size: 29, first: true });
    s.button(-282, 640, 128, 58, s.say('back'), L.paper, 'back', () => ctx.goto('title'), { size: 25, look: 'cream', back: true });
  });
}

// ───────── The album ─────────

function albumScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx), p = progress(ctx), everybody = callers(ctx), known = sent(ctx);
  music(ctx, 'out');
  s.box(0, 0, W + 1400, H + 600, '#dfe7ef', L.back);
  s.button(-282, 640, 128, 58, s.say('back'), L.paper, 'back', () => ctx.goto('title'), { size: 25, look: 'cream', back: true });
  s.print(0, 640, s.say('album'), 38, INK, L.paper, 320);
  type Page = Picture & { guest: number };
  const pages: Page[] = [
    ...everybody.flatMap((g, i) => (i < known && p.done[g.id] ? [{ who: g.id, at: g.at, look: p.done[g.id].look, guest: i }] : [])),
    ...p.fun.map((f) => ({ ...f, guest: -1 })),
  ].filter((f) => complete(f.look));
  if (!pages.length) {
    s.text(0, 60, s.say('empty'), 32, INK, L.text, { width: 560 });
    s.button(0, -140, 380, 92, s.say('free'), L.paper, 'free', () => ctx.goto('fit', { free: true }), { look: 'coral', size: 32, first: true });
    return;
  }
  let i = data === 'last' ? pages.length - 1 : typeof data === 'number' ? Math.max(0, pages.findIndex((f) => f.guest === data)) : 0;
  const doll = new Doll(ctx, 'me');
  let sheet = new Sheet();
  const show = async (): Promise<void> => {
    const f = pages[i];
    await ctx.load([f.at, 'knob', 'knob-off']);
    if (!(await doll.show(f.who, f.look, true))) return;
    const before = s.sheet;
    sheet.kill(); sheet = new Sheet(); s.sheet = sheet;
    // The scenery keeps its shape; the print is as wide as its picture.
    const w = 520, h = 958, y = 100;
    const all: Actor[] = [s.box(0, y - 4, w + 48, h + 48, '#33405c30', L.thing, 6), s.box(0, y, w + 40, h + 40, '#fffdf6', L.thing + 1, 5)];
    all.push(s.sheet.add(ctx.world.spawn({ x: 0, y, image: f.at, size: { width: w, height: h }, layer: L.person - 1 })));
    const { shade, figure } = stand(s, doll, y - h / 2 + 118, 700, L.person);
    figure.greet(poseOf(ctx, f.who), true);
    all.push(shade);
    void s.run(0.25, (k) => { figure.alpha = k; });
    void s.fade(all, 0.25);
    const g = everybody.find((v) => v.id === f.who)!, knobs = f.guest >= 0 ? ctx.content.best('guests', f.guest) : 0;
    s.print(0, -424, f.guest >= 0 ? s.t(g.name) : s.say('forFun'), 32, INK, L.text, 420);
    if (f.guest >= 0) {
      s.text(0, -468, s.t(g.place), 26, GREY, L.text, { width: 560, max: 1 });
      for (let k = 0; k < 3; k++) s.pic(k < knobs ? 'knob' : 'knob-off', 220 + k * 40, -424, L.text, 0.38);
      s.button(-93, -540, 178, 76, s.say('again'), L.paper, 'again', () => { save(ctx, (q) => { q.now = null; }); ctx.goto('talk', f.guest); }, { size: 27, look: 'cream' });
    } else s.button(-93, -540, 178, 76, s.say('again'), L.paper, 'again', () => { save(ctx, (q) => { q.freeWho = f.who; q.freeAt = f.at; q.freeLook = f.look; }); ctx.goto('fit', { free: true }); }, { size: 27, look: 'cream' });
    // The print with its white rim, as a file for the player.
    s.button(93, -540, 178, 76, s.say('toFile'), L.paper, 'keep', () => { hear(ctx, 'photo'); void ctx.platform.photo({ rect: { x: -w / 2 - 20, y: y - h / 2 - 20, width: w + 40, height: h + 40 }, name: `cloud-tailor-${f.who}` }); }, { size: 27, look: 'cream' });
    if (pages.length > 1) {
      s.button(-250, -540, 130, 76, '<', L.paper, 'before', () => turn(-1), { size: 34 });
      s.button(250, -540, 130, 76, '>', L.paper, 'after', () => turn(1), { size: 34, first: true });
    }
    s.text(0, -612, s.say('page', i + 1).replace('#', String(pages.length)), 24, GREY, L.text);
    s.sheet = before;
  };
  const turn = (by: number): void => { i = (i + by + pages.length) % pages.length; hear(ctx, 'cloth', { volume: 0.5 }); void show(); };
  void show();
}

const key = (label: string, ...keys: string[]) => ({ kind: 'button' as const, label, keys });

export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait' },
  musicFade: true,
  assets: {
    images: IMAGES, later: LATER, sounds: SOUNDS, music: MUSIC,
    fonts: { print: { ja: 'print-ja.ttf', en: 'print-ja.ttf', zh: 'print-zh.ttf' }, body: 'body.ttf' },
  },
  actions: {
    // The first two are A and X of a gamepad, the fourth is B.
    walk: { kind: 'stick', label: 'Choose', keys: 'both' },
    use: key('OK', 'Enter', 'Space'), undo: key('Undo', 'KeyZ'), back: key('Back', 'Escape', 'Backspace'),
  },
  start: 'title',
  scenes: {
    title: { enter: titleScene, controls: 'none' },
    talk: { enter: talkScene, controls: 'none' },
    fit: { enter: fitScene, controls: 'none' },
    photo: { enter: photoScene, controls: 'none' },
    parcel: { enter: parcelScene, controls: 'none' },
    album: { enter: albumScene, controls: 'none' },
  },
});
