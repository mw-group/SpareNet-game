// They Heard About You: ten towns, and a reputation that walks ahead and changes on the way. Scenes besides the towns.
// Files: rules.ts (the name in three parts, six ways of telling it, towns, doors; proved by check-doors.mjs), play.ts (a town, the road), skits.ts (behind the doors), words.ts,
// state.ts (what is remembered, pillars, door cards), art.ts and clay.ts (everything pressed out of clay), kit.ts, sounds.ts.
import { defineGame, type Actor, type Ctx } from '../../../engine/api/core';
import { clear, CREAM, FILES, H, INK, STOPS, W as WIDE } from './art';
import { easeOut, Sheet, Stage } from './kit';
import { alive, pressOn, townScene, wayScene } from './play';
import { LAST, loudest, TOWNS } from './rules';
import { SKITS } from './skits';
import { hear, SOUNDS } from './sounds';
import { doorId, doorsSeen, hatOf, have, heroPic, into, keepWalk, namesOf, newWalk, part, rumour, sumOf, tickets, walkOf, wishText } from './state';
import { DEEDS, HATS, PLAY, say, TOWNNAMES, W } from './words';

type Go = { from?: string } | undefined;
const maker = (ctx: Ctx): { s: Stage; L: number; t: (line: string, ...v: (string | number)[]) => string } => { const s = new Stage(ctx), L = s.lang; return { s: s, L: L, t: (line, ...v) => say(line, L, ...v) }; };
const leave = (ctx: Ctx, data: unknown): (() => void) => () => { const w = walkOf(ctx); if ((data as Go)?.from === 'town' && w && !w.done) ctx.goto('town'); else ctx.goto('title'); };

function titleScene(ctx: Ctx): void {
  const { s, L, t } = maker(ctx), w = walkOf(ctx), going = !!w && !w.done && w.picks.length > 0, any = going || doorsSeen(ctx).length > 0;
  clear(ctx, 'title'); ctx.audio.music(null, { fade: 1 });
  s.pic('title', 0, 0, 0); alive(s, s.pic('granny', -262, -326, 3, 0.68), 1); alive(s, s.pic(hatOf(ctx) < 0 ? 'hero0' : heroPic(ctx), -30, -230, 3, 0.98)); alive(s, s.pic('kid', 232, -330, 3, 0.62), 2.4);
  const lines = t(W.title).split('\n'), size = [104, 104, 142][L];
  lines.forEach((x, i) => { const a = s.print(0, 366 + ((lines.length - 1) / 2 - i) * size * 1.14, x, size, i ? '#c2412a' : INK, 5, 540); a.alpha = 0; void s.run(0.35, (k) => { a.alpha = k; a.scaleX = a.scaleY = 0.9 + 0.1 * easeOut(k); }, 0.2 + i * 0.4); });
  s.text(0, 188, t(W.intro), 25, '#5e4456', 5, { width: 440, max: 3 });
  s.button(0, any ? -470 : -520, 460, 116, t(going ? W.goOn : any ? W.again : W.start), 6, 'start', () => { if (!going) keepWalk(ctx, newWalk()); ctx.goto('town'); }, { look: 'primary', size: 52, first: true });
  if (any) ([['book', 'book'], ['stall', 'ticket'], ['road', 'road']] as const).forEach(([k, icon], i) => s.button((i - 1) * 226, -584, 212, 88, t(W[k]), 6, k, () => ctx.goto(k), { icon: icon, stack: true, size: 25 }));
}

/** The great play. It is about you, as they tell it; where one sits decides what else one sees. */
function stageScene(ctx: Ctx): void {
  const { s, L, t } = maker(ctx), walk = walkOf(ctx) ?? newWalk(), names = namesOf(walk);
  clear(ctx, 'stage'); ctx.platform.mayLeave(true);
  const set = new Sheet(); let bg: Actor; into(s, set, () => { bg = s.pic('stage', 0, 0, 0); });
  s.plate('wood', 0, 590, 640, 74, 20); s.print(0, 592, t(W.playName), 38, CREAM, 21, 600);
  const seats = have(ctx).filter((x) => /^seat/.test(x)).map((x) => +x[4]).sort(), ask = new Sheet();
  into(s, ask, () => {
    alive(s, s.pic(heroPic(ctx), 0, -60, 5, 0.8)); s.pic('crowd', 0, -210, 7);
    const list = [0, ...seats], names4 = [W.stand, W.seat1, W.seat2, W.seat3], two = list.length > 2;
    list.forEach((k, i) => { const w = two ? 320 : 440, x = two ? (i % 2 ? 170 : -170) : 0, y = -440 - (two ? Math.floor(i / 2) : i) * 112; s.button(x, y, w, 98, t(names4[k]), 22, 'seat-' + k, () => { ask.kill(); void run(k); }, { look: k ? 'teal' : 'primary', size: 34, first: !i }); });
  });
  const run = async (seat: number): Promise<void> => {
    // Where one sits.
    if (seat === 0) { const h = s.pic('host7', 210, -330, 12, 1.5); h.alpha = 0; s.pic('crowd', 0, -230, 11); const hat = s.pic('hat1', 150, -40, 13, 2.6); alive(s, hat, 0, 4); }
    else if (seat === 1) { bg.x = 40; bg.scaleX = bg.scaleY = 1.14; s.pic('ropes', -250, 60, 11); s.pic('crowd', 40, -240, 11).alpha = 0.95; }
    else if (seat === 2) { bg.scaleX = bg.scaleY = 1.12; bg.y = -30; }
    else { alive(s, s.pic(heroPic(ctx), 246, -100, 9, 0.62), 1); s.pic('crowd', 0, -230, 11); }
    ctx.audio.play('crowd', { volume: 0.25 }); await s.run(0.6, () => undefined);
    const acts = names.map((n, i) => ({ n: n, i: i })).filter((q) => q.i > 0 && loudest(q.n) >= 0), some = acts.length <= 4 ? acts : [acts[0], acts[Math.floor(acts.length / 3)], acts[Math.floor((acts.length * 2) / 3)], acts[acts.length - 1]];
    let scene = new Sheet(); const floor = seat === 2 ? -190 : -160;
    const beat = async (text: string, fill: () => void, see?: string): Promise<void> => { scene.kill(); scene = into(s, new Sheet(), () => { fill(); s.plate('cloth', 0, -400, 690, 160, 20); s.text(0, -400, text, 31, INK, 21, { width: 630, max: 4 }); if (see) { s.plate('dark', 0, 462, 690, 104, 20); s.text(0, 462, see, 27, CREAM, 21, { width: 640, max: 3 }); } }); hear(ctx, 'page', { volume: 0.3 }); await pressOn(s, t(W.onward), -570, 30); };
    const actor = (hat: string, x: number, k = 0.62): Actor => { const a = s.pic(hat, x, floor + 214 * k, 6, k); alive(s, a, x); return a; };
    await beat(t(PLAY.first), () => { const a = actor(heroPic(ctx), -400); void s.run(1.4, (k) => { if (a.alive) a.x = -400 + 360 * easeOut(k); }); });
    let c = 0; for (const q of some) { const look = PLAY.see[seat][c]; await beat(t(PLAY.act[c], t(TOWNNAMES[q.i]), rumour(q.n, L)), () => { actor(heroPic(ctx), -60, 0.66); actor('host' + doorId(q.i, (q.i + c) % 3), 130, 0.6); s.pic('thing' + doorId(q.i, (q.i + c) % 3), 30, floor + 22, 7, 0.9); s.pic('fame' + loudest(q.n), -60, floor + 330, 7, 1.1); }, look ? say(look, L) : undefined); c++; }
    await beat(t(PLAY.last), () => { ['carter', 'granny', 'kid'].forEach((h, i) => actor(h, -170 + i * 170, 0.56)); });
    ctx.audio.play('clap', { volume: 0.5 }); ctx.audio.play('crowd', { volume: 0.3 });
    const sum = sumOf(walk), best = Math.max(sum, ctx.save.get<number>('best', 0)); ctx.save.set('best', best); ctx.save.set('walks', ctx.save.get<number>('walks', 0) + 1); walk.done = true; keepWalk(ctx, walk); ctx.save.set('last', walk);
    ctx.platform.event('level_end', { level: 10, clear: true, tickets: sum }); ctx.goto('book', { from: 'play' });
  };
}

/** The notebook: left what one did, right what they said. And the people behind the doors. */
function bookScene(ctx: Ctx, data: unknown): void {
  const { s, L, t } = maker(ctx), walk = walkOf(ctx) ?? ctx.save.get('last', null) ?? newWalk(), names = namesOf(walk), end = (data as Go)?.from === 'play', seen = doorsSeen(ctx);
  clear(ctx, 'pages'); ctx.platform.mayLeave(true); s.pic('pages', 0, 0, 0);
  const page = { now: new Sheet() }, turn = (fn: () => void): void => { page.now.kill(); page.now = into(s, new Sheet(), fn); hear(ctx, 'page', { volume: 0.35 }); };
  const walkPage = (): void => turn(() => {
    s.print(-169, 446, t(W.bookLeft), 36, '#c2412a', 3, 300); s.print(169, 446, t(W.bookRight), 36, '#14756a', 3, 300);
    if (!walk.picks.length) s.text(-169, 300, t(W.bookEmpty), 28, INK, 3, { width: 280 });
    walk.picks.forEach((p, i) => { const y = 372 - i * 101; s.text(-169, y, say(DEEDS[i][p.deed].name, L), 24, INK, 3, { width: 300, max: 3 }); s.text(169, y, rumour(names[i + 1], L), 25, INK, 3, { width: 296, max: 3 }); if (i) { s.box(-169, y + 51, 290, 2, '#d8bfa0', 2); s.box(169, y + 51, 290, 2, '#d8bfa0', 2); } });
  });
  const doorPage = (): void => turn(() => {
    let foot = new Sheet(); const tellIt = (text: string): void => { foot.kill(); foot = part(s, page.now, () => { s.plate('say', 0, -424, 660, 116, 10); s.text(0, -424, text, 27, INK, 11, { width: 610, max: 3 }); }); };
    for (let k = 1; k <= LAST; k++) { const side = k > 5 ? 1 : 0, q = side ? k - 6 : k - 1, y = 424 - q * 158; s.text(side ? 169 : -169, y + 26, t(TOWNNAMES[k]), 27, '#c2412a', 3, { width: 300, max: 1 });
      for (let d = 0; d < 3; d++) { const id = doorId(k, d), on = seen.includes(id), x = (side ? 169 : -169) + (d - 1) * 102, a = on ? s.pic('thing' + id, x, y - 42, 4, 0.68) : s.pic('shut' + d, x, y - 42, 4, 0.3); if (!on) a.alpha = 0.55; s.press([a], 98, 96, 'thing-' + id, () => tellIt(on ? say(SKITS[id].sign, L) + t(' ("|（|（') + t(W.needs, wishText(TOWNS[k].doors[d], L)) + t('")|）|）') : t(W.unseen) + t('. |。|。') + t(W.needs, wishText(TOWNS[k].doors[d], L)))); } }
    const lost = Array.from({ length: 27 }, (_x, i) => i).find((i) => !seen.includes(i)); tellIt(lost === undefined ? t(W.allDone) : t(W.doors, seen.length) + '\n' + t(W.nextWish, t(TOWNNAMES[Math.floor(lost / 3) + 1]), say(SKITS[lost].sign, L).replace(/^The /, 'the ')));
  });
  if (end) { s.plate('say', 0, 586, 690, 88, 10); s.text(0, 586, t(W.bookEnd), 27, INK, 11, { width: 640, max: 2 }); }
  else { s.button(-300, 588, 92, 80, '', 10, 'back', leave(ctx, data), { icon: 'back', back: true }); s.print(10, 588, t(W.book), 50, CREAM, 11, 420); }
  let which = 0; walkPage();
  s.button(-176, -590, 330, 84, t(W.bookDoors), 10, 'turn', () => { which = 1 - which; if (which) doorPage(); else walkPage(); }, { size: 32 });
  if (end) s.button(176, -590, 330, 92, t(W.onward), 10, 'next', () => { s.open(() => {
    s.plate('veil', 0, 0, 724, 1284, 100); s.pic(heroPic(ctx), 0, 210, 102, 0.9); s.print(0, 490, t(W.walkSum, sumOf(walk)), 40, CREAM, 102, 660); s.text(0, 424, t(W.walkBest, ctx.save.get<number>('best', 0)), 27, CREAM, 102, { width: 640, max: 2 });
    s.text(0, -76, t(W.doors, seen.length) + (seen.length === 27 ? '\n' + t(W.allDone) : ''), 30, CREAM, 102, { width: 620 });
    s.button(0, -230, 480, 112, t(W.again), 102, 'again', () => { keepWalk(ctx, newWalk()); ctx.goto('town'); }, { look: 'primary', size: 44, first: true });
    s.button(-150, -370, 280, 100, t(W.stall), 102, 'stall', () => ctx.goto('stall'), { icon: 'ticket', size: 30 }); s.button(150, -370, 280, 100, t(W.road), 102, 'road', () => ctx.goto('road'), { icon: 'road', size: 30 }); s.button(0, -490, 380, 84, t(W.quit), 102, 'quit', () => ctx.goto('title'), { size: 29, back: true });
  }); }, { look: 'primary', size: 36, first: true });
}

const TOOLS = [['pencil', 2, W.pencil, W.pencilText], ['scope', 7, W.scope, W.scopeText], ['coach', 9, W.coach, W.coachText]] as const, SEATS = [['seat1', 1, W.seat1], ['seat2', 2, W.seat2], ['seat3', 4, W.seat3]] as const;
function stallScene(ctx: Ctx, data: unknown): void {
  const { s, t } = maker(ctx); clear(ctx, 'stall'); s.pic('stall', 0, 0, 0);
  s.button(-304, 420, 92, 80, '', 5, 'back', leave(ctx, data), { icon: 'back', back: true }); s.print(-10, 420, t(W.stall), 50, CREAM, 5, 400);
  let page = new Sheet(), note = t(W.hatsText);
  const draw = (): void => { const focus = s.where(); page.kill(); page = into(s, new Sheet(), () => {
    const got = have(ctx), purse = tickets(ctx), worn = hatOf(ctx);
    const buy = (id: string, price: number, text: string): void => { if (got.includes(id)) { note = text; } else if (purse < price) { hear(ctx, 'nope', { volume: 0.4 }); note = t(W.poor); } else { ctx.save.set('have', [...got, id]); ctx.save.set('spent', ctx.save.get<number>('spent', 0) + price); hear(ctx, 'coin', { volume: 0.6 }); note = text; if (id.startsWith('hat')) ctx.save.set('hat', +id.slice(3)); } draw(); };
    const price = (x: number, y: number, n: number, on: boolean): void => { if (on) { s.pic('tick', x, y, 7, 0.7); return; } s.text(x - 14, y, String(n), 32, purse >= n ? INK : '#a08478', 7, { width: 50, max: 1 }); s.pic(purse >= n ? 'ticket' : 'noTicket', x + 24, y, 7, 0.6); };
    s.plate('card', 284, 420, 128, 78, 5); s.pic('ticket', 248, 422, 6, 0.7); s.text(306, 422, String(purse), 34, INK, 6, { width: 70, max: 1 });
    TOOLS.forEach(([id, n, name, text], i) => { const y = 306 - i * 113, on = got.includes(id), face = s.plate(on ? 'fits' : 'card', 0, y, 692, 107, 5); s.pic(id, -292, y, 6, 1.1); s.text(-236, y + 32, t(name), 32, INK, 6, { align: 'left', width: 420, max: 1 }); s.text(-236, y - 15, t(text), 24, '#6a4a5c', 6, { align: 'left', width: 470, max: 2 }); price(284, y, n, on); s.press([face], 692, 102, id, () => buy(id, n, t(text)), { first: !i }); });
    HATS.forEach((h, i) => { const row = i > 4 ? 1 : 0, col = row ? i - 5 : i, x = row ? (col - 1.5) * 140 : (col - 2) * 140, y = -44 - row * 138, on = got.includes('hat' + i), face = s.plate(worn === i ? 'pick' : on ? 'fits' : 'card', x, y, 132, 128, 5); s.pic('hat' + i, x, y + 18, 6, i === 6 || i === 7 || i === 1 ? 0.56 : 0.66); if (on) s.text(x, y - 44, t(worn === i ? W.worn : W.wear), 24, INK, 7, { width: 126, max: 1 }); else price(x, y - 42, 3, false); s.press([face], 132, 128, 'hat' + i, () => { if (on) { ctx.save.set('hat', worn === i ? -1 : i); note = t(h.name) + t(': |：|：') + t(h.say); hear(ctx, 'pop', { volume: 0.4 }); draw(); } else buy('hat' + i, 3, t(h.name) + t(': |：|：') + t(h.say)); }); });
    SEATS.forEach(([id, n, name], i) => { const x = (i - 1) * 234, y = -326, on = got.includes(id), face = s.plate(on ? 'fits' : 'card', x, y, 224, 100, 5); s.pic('seat', x - 76, y, 6, 0.8); s.text(x + 34, y + 20, t(name), 26, INK, 6, { width: 150, max: 1 }); price(x + 30, y - 22, n, on); s.press([face], 224, 100, id, () => buy(id, n, t(W.seatsText))); });
    s.plate('say', 0, -458, 692, 124, 5); s.text(0, -458, note, 28, INK, 6, { width: 640, max: 3 });
  }); if (focus) s.focus(focus); };
  draw();
}

function roadScene(ctx: Ctx, data: unknown): void {
  const { s, t } = maker(ctx), walk = walkOf(ctx), last = ctx.save.get('last', null) as ReturnType<typeof walkOf>, w = walk && walk.picks.length ? walk : last ?? walk ?? newWalk(), coach = have(ctx).includes('coach'), names = namesOf(w);
  clear(ctx, 'roads'); s.pic('roads', 0, 0, 0); s.button(-300, 584, 92, 80, '', 5, 'back', leave(ctx, data), { icon: 'back', back: true }); s.plate('wood', 30, 584, 500, 84, 5); s.print(30, 586, t(W.road), 48, CREAM, 6, 460);
  const reach = w.done ? LAST - 1 : w.picks.length;
  STOPS.forEach(([x, y], i) => {
    const was = i <= w.picks.length, face = s.plate(i === w.picks.length && !w.done ? 'pick' : was ? 'card' : 'dark', x, y - 42, 190, 50, 5); s.text(x, y - 42, t(TOWNNAMES[i]), 25, was ? INK : CREAM, 6, { width: 180, max: 1 });
    if (was && i && loudest(names[i]) >= 0) s.pic('fame' + loudest(names[i]), x + 92, y - 14, 7, 0.6);
    if (coach && i <= reach) s.press([face], 190, 110, 'stop-' + (i + 1), () => { keepWalk(ctx, { picks: w.picks.slice(0, i), done: false, back: false }); ctx.goto('town', { work: i > 0 }); }, { first: i === Math.min(reach, w.picks.length) });
  });
  if (!w.done || !coach) { const [x, y] = STOPS[Math.min(LAST, w.picks.length)]; alive(s, s.pic(heroPic(ctx), x + 66, y + 42, 6, 0.24)); }
  s.plate('say', 0, -580, 690, 92, 5); s.text(0, -580, t(coach ? W.roadText : W.roadLock), 27, INK, 6, { width: 640, max: 2 });
}

const key = (label: string, ...keys: string[]): { kind: 'button'; label: string; keys: string[] } => ({ kind: 'button', label: label, keys: keys });

export default defineGame({
  screen: { width: WIDE, height: H, orientation: 'portrait' },
  assets: {
    images: FILES, sounds: SOUNDS, music: {},
    fonts: { sign: { ja: 'sign-ja.ttf', en: 'sign-en.ttf', zh: 'sign-zh.ttf' }, body: { ja: 'body-ja.ttf', en: 'body-ja.ttf', zh: 'body-zh.ttf' } },
  },
  actions: {
    // The first four are A, X, B and Y of a gamepad.
    walk: { kind: 'stick', label: 'Choose', keys: 'both' },
    use: key('Press', 'Space'), undo: key('Town before', 'Backspace'), back: key('Menu', 'Escape'), look: key('Look at the next doors', 'Tab'),
    try: key('Press', 'Enter'),
  },
  start: 'title',
  scenes: {
    title: { enter: titleScene, controls: 'none' },
    town: { enter: townScene, controls: 'none' },
    way: { enter: wayScene, controls: 'none' },
    stage: { enter: stageScene, controls: 'none' },
    book: { enter: bookScene, controls: 'none' },
    stall: { enter: stallScene, controls: 'none' },
    road: { enter: roadScene, controls: 'none' },
  },
});
