// Seven Keys Till Dawn, the game scene: buttons and mouse in, rules one step on, pictures and sounds out, and the
// sheets of paper and questions in between. The night is kept at every bell.

import type { Actor, Ctx, SceneDef } from '../../../engine/api/core';
import { book, letter, question, thing, veil } from './book';
import { Hands } from './hands';
import { Hud, placesOf } from './hud';
import { L, Panel, prefsOf, Screen } from './kit';
import { BROWN, CREAM, GOLD, ENDS, HOUSE, INK, PALE } from './look';
import { settings } from './menu';
import { ROOMS } from './plan';
import { fresh, HOURS, LAST, LEVEL, LIMIT, LOST, settled, World, type Aim, type Event, type State } from './rules';
import { FIGURES, View } from './scene';
import { Ears } from './ears';
import type { Spot } from './spots';
import { ENDS as END_TEXT, GUESTS, NIGHT, openHour, openHouse, RULES, type Hour, type House } from './story';
import { PLACES } from './words';

export interface PlayData { saved?: State }
const STEP = 1 / 60;
/** The house comes while one reads the title. */
export const MODELS: Record<string, string> = Object.fromEntries(['house', 'doors', 'things', ...FIGURES, 'g-matthias'].map((n) => [n, n + '.glb']));
export const LATER = [...Object.keys(MODELS), ...HOUSE, ...ENDS];
const PICTURE: Record<string, string> = { dawn: 'end-out', stay: 'end-stay', eight: 'end-eight', down: 'end-down' };

export function playScene(): SceneDef {
  let entered = 0, ready = false;
  let world: World, ears: Ears, view: View, hud: Hud, hands: Hands, s: Screen;
  /** wait: until the first click catches the mouse. panel: something lies over the picture. last: the guests at the desk. */
  let mode: 'wait' | 'run' | 'panel' | 'last' | 'over' = 'wait';
  let panel: Panel | null = null, plate: Panel | null = null, dark: Actor, wasCaught = false, pressedAt = -1, rest = 0, aim: Aim | null = null, busy = false, quiet = 0;

  const shut = (): void => { panel?.close(); panel = null; book.now?.close(); book.now = null; };
  const store = (ctx: Ctx): void => ctx.save.set('night', world.copy());
  const open = (make: () => Panel): void => { shut(); mode = 'panel'; s.ctx.input.capture(false); s.ctx.input.controls('none'); panel = make(); };
  /** On a computer the mouse has to be caught by a click before one can look around. */
  const run = (ctx: Ctx): void => {
    shut(); ctx.platform.mayLeave(false);
    if (world.s.hour === LAST) { mode = 'last'; ask(ctx); return; }
    hands.latch = true; wasCaught = false; ctx.input.controls(['move', 'use', 'run']); ctx.input.capture(true);
    mode = 'run';
    if (ctx.input.device === 'keys') { mode = 'wait'; pressedAt = -1; quiet = 0; }
  };

  const showBook = (ctx: Ctx, then: () => void, page: 'rules' | 'order' | 'guests' | 'plan' = 'order'): void => { ears.play('page', 0.4); book.at = world.s; hud.learn(4); open(() => book(s, world.s.hour, page, () => { book.now = null; ears.play('page', 0.3); then(); })); void ctx; };
  const pause = (ctx: Ctx): void => {
    if (mode === 'over' || mode === 'panel' || busy) return;
    plate?.close(); plate = null;
    open(() => {
      const p = new Panel(s, 520, 600, s.say('paused'));
      ctx.platform.mayLeave(true);
      p.button(0, 116, 360, 80, s.say('go'), 'rose', 'back', () => run(ctx));
      p.button(0, 26, 360, 74, s.say('book'), 'green', 'book', () => showBook(ctx, () => run(ctx)));
      p.button(0, -58, 360, 74, s.say('settings'), 'green', 'settings', () => { shut(); panel = settings(s, () => { hands.set = prefsOf(ctx); mode = 'run'; pause(ctx); }); });
      p.button(0, -142, 360, 74, s.say('again'), 'green', 'again', () => { const kept = ctx.save.get<State | null>('night', null); if (kept) ctx.goto('play', { saved: kept } satisfies PlayData); });
      p.button(0, -226, 360, 74, s.say('leave'), 'green', 'leave', () => ctx.goto('title'));
      return p;
    });
  };

  // ───────── Questions ─────────
  const wonder = (ctx: Ctx, sp: Spot): void => open(() => question(s, sp.kind, Math.floor(world.s.time * 7) + sp.id.length, () => showBook(ctx, () => wonder(ctx, sp), 'rules'), (good) => {
    world.answer(sp, good);
    run(ctx);
    hud.tell(good ? s.pick(RULES[sp.kind].after) : s.say('wrongNow'), good ? 5 : 3);
  }));
  const lift = (ctx: Ctx): void => open(() => {
    const p = new Panel(s, 640, 520, s.say('whichFloor'), 'panel', 0.3);
    [2, 1, 0].forEach((n, i) => { if (n !== world.storey) p.button(0, 88 - i * 88, 480, 76, s.say('floor' + n), 'green', 'floor' + n, () => { world.go(n); run(ctx); }); else p.text(0, 88 - i * 88, s.say('floor' + n), 24, PALE); });
    p.button(0, -188, 240, 66, s.say('back'), 'cream', 'back', () => run(ctx));
    return p;
  });
  const choose = (ctx: Ctx, room: string): void => open(() => {
    const list = world.s.carried, p = new Panel(s, Math.max(520, list.length * 170 + 90), 380, s.say('whichThing'), 'panel', 0.3);
    list.forEach((w, i) => { const x = (i - (list.length - 1) / 2) * 170; p.button(x, 10, 150, 130, ' ', 'green', 'thing' + w, () => { run(ctx); world.lay(w, room); }); p.pic('i-' + LOST[w], x, 12).layer = L.panel + 3; });
    p.button(0, -122, 240, 66, s.say('back'), 'cream', 'back', () => run(ctx));
    return p;
  });
  const bell = (ctx: Ctx, left: number): void => {
    ears.play('bell', 0.45, 0);
    open(() => {
      const st = world.s, p = new Panel(s, 860, 520, s.say('bellTitle'), 'panel', 0.45), may = world.may;
      const rooms = [...placesOf(Object.keys(st.wrong), world)], say = (names: string[]): string => names.map((n) => s.pick(PLACES[n])).join(s.lang === 'en' ? ', ' : '、');
      const lines = !may ? [s.say('bellFirst')] : !left ? [s.say('bellWell')] : [left === 1 ? s.say('bellOne') : s.say('bellLeft', left), s.say('bellWhere', say([...new Set(rooms.map((r) => 'storey' + ROOMS[r].storey))]))];
      p.text(0, 86, lines.join('\n'), 25, CREAM, 720);
      const more = [...(st.lying.length ? [s.say('bellLost')] : []), ...(st.carried.length ? [s.say('bellHand')] : []), ...(may && left ? [s.say('warn')] : [])];
      if (more.length) p.text(0, -26, more.join('\n'), 21, PALE, 720);
      const again = !may || left > 0 || st.lying.length > 0 || st.carried.length > 0;
      if (!may) p.button(0, -170, 340, 80, s.say('search'), 'rose', 'back', () => run(ctx));
      else if (!again) { p.button(-190, -170, 350, 80, s.say('pass'), 'rose', 'pass', () => pass(ctx)); p.button(190, -170, 350, 80, s.say('search'), 'green', 'back', () => run(ctx)); }
      else { p.button(-190, -170, 350, 80, s.say('search'), 'rose', 'back', () => run(ctx)); p.button(190, -170, 350, 80, s.say(left ? 'passAnyway' : 'pass'), 'green', 'pass', () => pass(ctx)); }
      return p;
    });
  };
  /** Dark, the clock strikes, and a new sheet lies on the desk. */
  const pass = (ctx: Ctx): void => {
    shut(); busy = true; mode = 'panel';
    const turn = entered;
    void s.run(0.9, (k) => { dark.alpha = k; }).then(async () => {
      const done = world.s.hour, next = done + 1;
      world.pass();
      flush(ctx);
      if (world.s.over) { busy = false; return; }
      // The platform hears that the hour is over and gives out the next one.
      await ctx.content.result('hours', done, { won: true });
      if (turn !== entered) return;
      if (ctx.content.reached('hours') < next) { ctx.goto('title'); return; }
      const hour = await ctx.content.get<Hour>('hours', next);
      if (turn !== entered) return;
      openHour(next, hour); world.bring();
      busy = false;
      store(ctx);
      if (world.s.hour === LAST) { Object.assign(world.s, { x: 10.2, z: 6.75, yaw: 180, pitch: -4 }); view.gather(); hud.hide(); ears.tune('lobby'); }
      open(() => letter(s, world.s.hour, () => { ears.play('page', 0.3); void s.run(1.2, (k) => { dark.alpha = 1 - k; }); run(ctx); if (world.s.hour < LAST) hud.tell(s.say(world.s.unrest / LIMIT[world.s.level] > 0.7 ? 'uneasy2' : world.s.unrest / LIMIT[world.s.level] > 0.4 ? 'uneasy1' : 'saved')); }));
    });
  };

  // ───────── The last hour ─────────
  const ask = (ctx: Ctx): void => {
    const st = world.s;
    plate?.close();
    const p = (plate = new Panel(s, 1200, 252, '', 'panel', 0));
    for (const a of p.parts) a.y -= 224;
    p.text(0, -146, s.pick(NIGHT[LAST].desk![st.order[st.stood]]), s.lang === 'en' ? 24 : 25, CREAM, 1060);
    p.text(-405, -206, s.say('whichKey'), 21, GOLD, 300);
    for (let i = 0; i < 7; i++) {
      // Every key is given once.
      const x = -510 + i * 118;
      if (given.includes(i)) p.text(x, -280, '–', 26, PALE);
      else p.button(x, -280, 112, 80, String(i + 1), 'green', 'key' + (i + 1), () => give(ctx, i));
    }
    p.button(430, -280, 260, 74, s.say('book'), 'cream', 'look', () => { p.close(); plate = null; showBook(ctx, () => run(ctx), 'guests'); });
  };
  let given: number[] = [];
  const give = (ctx: Ctx, room: number): void => {
    const at = world.s.stood, who = world.s.order[at];
    plate?.close(); plate = null;
    given.push(room);
    const good = world.sign(room), home = good && world.s.home.includes(who);
    ears.play(good ? 'right' : 'wrong', 0.4, 0);
    hud.tell(s.say(good ? 'looksUp' : 'looksDown'), 2.6);
    const figure = view.party[at].figure;
    if (good) figure.play('bow', { loop: false, fade: 0.3 });
    busy = true;
    ctx.time.after(good ? 2.6 : 2, () => {
      busy = false;
      ears.play('guest', 0.4);
      view.dismiss(at, home);
      if (world.s.over) { ctx.time.after(2.6, () => flush(ctx)); return; }
      view.next();
      ctx.time.after(1.4, () => { if (mode === 'last') ask(ctx); });
    });
  };

  // ───────── The end ─────────
  const finish = (ctx: Ctx): void => {
    const st = world.s, over = st.over || 'stay';
    mode = 'over'; shut(); plate?.close(); hud.hush();
    ctx.input.capture(false); ctx.input.controls('none');
    ctx.audio.music(over === 'dawn' ? 'dawn' : 'stay', { volume: 0.45, fade: 1.5 });
    ctx.platform.event('level_end', { won: over === 'dawn', end: over, level: st.level, time: Math.round(st.time) });
    if (st.hour === LAST) void ctx.content.result('hours', LAST, { won: true });
    const seen = [...new Set([...ctx.save.get<string[]>('ends', []), over])];
    ctx.save.set('ends', seen);
    if (over !== 'eight') ctx.save.set('night', null);
    const from = dark.alpha;
    void s.run(1.4, (k) => { dark.alpha = from + (1 - from) * k; }).then(() => {
      const pic = s.pic(PICTURE[over], 0, 0, L.panel - 2), text = s.pick(END_TEXT[over]);
      pic.alpha = 0;
      void s.run(1.6, (k) => { pic.alpha = k; });
      ctx.time.after(2.2, () => {
        const p = new Panel(s, 1140, 330, '', 'paper', 0);
        for (const a of p.parts) a.y -= 176;
        p.sign(-330, -58, s.say('e_' + over), 34, BROWN);
        p.text(-330, -112, s.say('tally', st.fixed).replace('$', String(st.missed + st.mistakes)).replace('%', String(st.home.length)), 17, INK, 330);
        p.text(-330, -172, s.say('endsSeen', seen.length), 18, INK, 380);
        p.text(190, -122, text, s.lang === 'en' ? 20 : 21, INK, 650);
        p.text(180, -282, s.say(over === 'dawn' ? 'hintMore' : over === 'eight' ? 'hintEight' : 'hintDawn'), 17, BROWN, 640);
        if (over === 'eight') { p.button(-438, -262, 214, 70, s.say('again'), 'rose', 'again', () => { const kept = ctx.save.get<State | null>('night', null); if (kept) ctx.goto('play', { saved: kept } satisfies PlayData); else ctx.goto('title'); }); p.button(-215, -262, 200, 70, s.say('leave'), 'green', 'leave', () => ctx.goto('title')); }
        else p.button(-330, -262, 260, 74, s.say('leave'), 'rose', 'leave', () => ctx.goto('title'));
        panel = p;
      });
    });
  };

  const handle = (ctx: Ctx, e: Event): void => {
    ears.hear(e);
    if (e.t === 'right') hud.tell(s.say('right'), 1.4);
    else if (e.t === 'ask') wonder(ctx, e.spot);
    else if (e.t === 'bell') bell(ctx, e.left);
    else if (e.t === 'lift') lift(ctx);
    else if (e.t === 'choose') choose(ctx, e.room);
    else if (e.t === 'found') { const g = GUESTS[e.what]; open(() => thing(s, 'i-' + LOST[e.what], s.pick(g.thing), s.pick(g.found), () => run(ctx))); }
    else if (e.t === 'home') { const g = GUESTS[e.what]; open(() => thing(s, 'i-' + LOST[e.what], s.pick(g.name), s.pick(g.home), () => run(ctx))); }
    else if (e.t === 'nothome') hud.tell(s.say('notHere'), 4);
    else if (e.t === 'leave') open(() => { const p = new Panel(s, 780, 400, '', 'panel', 0.5); p.text(0, 72, s.say('leaveSure'), 25, CREAM, 640); p.button(-170, -90, 300, 80, s.say('leaveNo'), 'rose', 'back', () => run(ctx)); p.button(170, -90, 300, 80, s.say('leaveYes'), 'green', 'yes', () => { world.end('down'); flush(ctx); }); return p; });
    else if (e.t === 'over') finish(ctx);
  };
  const flush = (ctx: Ctx): void => { const list = world.events; world.events = []; for (const e of list) handle(ctx, e); };

  return {
    async enter(ctx, data) {
      const turn = ++entered;
      ready = false;
      s = new Screen(ctx);
      // While the rooms are fetched: the house from outside and a line.
      const wait = [s.pic('bg-title', 0, 0, 0), s.box(0, 0, 1280, 720, '#05060ab0', 1), s.sign(0, -10, s.say('arrive'), 30, CREAM, 2, { width: 1000 })];
      const d = (data ?? {}) as PlayData, until = d.saved?.hour ?? 0;
      const [house, hours] = await Promise.all([ctx.content.get<House>('house', 0), Promise.all(Array.from({ length: until + 1 }, (_, i) => ctx.content.get<Hour>('hours', i))), ctx.load(LATER)]);
      if (turn !== entered) return;
      openHouse(house); hours.forEach((h, i) => openHour(i, h));
      for (const a of wait) a.kill();
      ready = true;
      world = new World(d.saved ? settled(d.saved) : fresh(LEVEL, () => ctx.random.next()), () => ctx.random.next());
      hands = new Hands(ctx, prefsOf(ctx)); ears = new Ears(ctx, world); view = new View(ctx, world);
      hud = new Hud(s, world, () => pause(ctx), () => { if (mode === 'run' || mode === 'wait') showBook(ctx, () => run(ctx)); });
      dark = veil(s); dark.alpha = 1; panel = plate = null; busy = false; rest = 0; aim = null; given = [];
      ears.tune('house');
      ctx.platform.event('level_start', { level: world.s.level, hour: HOURS[world.s.hour] });
      view.update(0, false, HOURS[0]);
      if (world.s.hour === LAST) { Object.assign(world.s, { x: 10.2, z: 6.75, yaw: 180, pitch: -4, stood: 0, signed: [] }); view.gather(); ears.tune('lobby'); }
      if (!d.saved) store(ctx);
      const begin = (): void => { void s.run(1.4, (k) => { dark.alpha = 1 - k; }); run(ctx); };
      if (d.saved && world.s.hour < LAST && world.s.hour > 0) begin(); else open(() => letter(s, world.s.hour, begin));
    },
    leave() { entered++; ready = false; },
    update(ctx, dt) {
      if (!ready) return;
      const { input } = ctx;
      if (input.captured && !wasCaught) hands.latch = true;
      if (mode === 'wait') {
        const st = input.stick('move');
        quiet += dt;
        if (input.pointer.pressed && pressedAt < 0) pressedAt = ctx.time.now;
        // A click that does not catch the mouse is a finger, and who walks at once needs no reminder.
        const finger = pressedAt >= 0 && ctx.time.now - pressedAt > 0.5 && !input.captured;
        if (input.captured || finger || Math.hypot(st.x, st.y) > 0.3) { mode = 'run'; hands.latch = true; } else if (quiet > 0.3 && !plate) { plate = new Panel(s, 640, 116, '', 'panel', 0); plate.sign(0, 0, s.say('click'), 30, CREAM); }
        if (mode !== 'wait') { plate?.close(); plate = null; }
      }
      if (wasCaught && !input.captured && mode === 'run') { wasCaught = false; pause(ctx); }
      wasCaught = input.captured;
      if (input.pressed('menu')) { if (mode !== 'panel') pause(ctx); }
      else if (input.pressed('book') && (mode === 'run' || mode === 'wait')) { plate?.close(); plate = null; showBook(ctx, () => run(ctx)); }

      if (mode === 'run') {
        hands.read();
        // The rules always run in steps of a sixtieth, whatever the screen does.
        rest = Math.min(rest + dt, 0.1);
        while (rest >= STEP && mode === 'run') { rest -= STEP; world.step(STEP, hands.wish); hands.done(); flush(ctx); }
        hud.moved(dt, hands.walks, hands.wish.run, input.look, input.pressed('use') && !!aim);
        aim = world.ride ? null : world.aim();
        ears.update(dt, hands.walks, hands.wish.run);
      }
      const st = world.s;
      // The tall clock goes on a little within the hour, and never reaches the next one.
      view.update(mode === 'over' ? 0 : dt, hands.set.bob, HOURS[st.hour] + 0.05 + 0.9 * (1 - Math.exp(-(st.time % 600) / 300)));
      hud.sync(dt, aim, mode === 'run', st.unrest / LIMIT[st.level]);
    },
  };
}
