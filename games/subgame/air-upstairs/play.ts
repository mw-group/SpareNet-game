// One dive: tap rooms and doors, take back, look ahead, the rope, and the way up into the boat.
import type { Actor, Ctx } from '../../../engine/api/core';
import { CREAM, forget, INK, ORANGE } from './art';
import { easeOut, Sheet, Stage } from './kit';
import { SHIPS } from './levels';
import { acts, apply, begin, BREATH, flow, isOpen, solve, won, type Act, type State } from './rules';
import { Cut, L } from './ship';
import { hear } from './sounds';
import { DECKS, MUTTER, NAMES, say, THINGS, W } from './words';

export interface Mark { steps: number; star: boolean }
export const marks = (ctx: Ctx): Record<string, Mark> => ctx.save.get<Record<string, Mark>>('marks', {});
export const done = (ctx: Ctx): number => Object.keys(marks(ctx)).length;
export const have = (ctx: Ctx): string[] => ctx.save.get<string[]>('have', []);
export const purse = (ctx: Ctx): number => Object.values(marks(ctx)).reduce((n, m) => n + 2 + (m.star ? 1 : 0), 0) - ctx.save.get('spent', 0);
/** The first dive not done yet; -1 when all are. */
export const nextShip = (ctx: Ctx): number => SHIPS.findIndex((_s, i) => !marks(ctx)[i]);
/** One may leave a dive for later and look at the one after it. */
export const isFree = (ctx: Ctx, i: number): boolean => !!marks(ctx)[i] || i <= done(ctx) + 1;

function into(s: Stage, sheet: Sheet, fn: () => void): Sheet { const below = s.sheet; s.sheet = sheet; fn(); s.sheet = below; return sheet; }

export function playScene(ctx: Ctx, data: unknown): void {
  const s = new Stage(ctx), given = data as { ship?: number; replay?: boolean } | undefined, no = given?.ship ?? Math.max(0, nextShip(ctx)), replay = !!given?.replay, ship = SHIPS[no], t = (key: string, ...v: (string | number)[]): string => say(W[key], s.lang, ...v), own = have(ctx), about = THINGS[no];
  for (const x of ['title', 'coast', 'shed']) forget(ctx, x);
  for (let i = 0; i < SHIPS.length; i++) if (i !== no) forget(ctx, 'ship' + i);
  ctx.audio.music('deep', { volume: 0.4, fade: 1 });
  ctx.platform.event('level_start', { level: no + 1 });

  let st = begin(ship), past: { state: State; act: Act }[] = [], rope = false, busy = false, over = false, ropeAt = 0, dead = 0, thinking: { open: number; n: number } | null = null, walking: number[] = [], then: (() => void) | null = null;
  // What was done before the player left is done again at once.
  const run = ctx.save.get<{ ship: number; acts: Act[]; rope: boolean } | null>('run', null);
  if (!replay && run && run.ship === no) { rope = run.rope; for (const a of run.acts) { const r = apply(ship, st, a); if (!r || won(ship, r.state)) break; past.push({ state: st, act: a }); st = r.state; } }
  const keep = (): void => { if (!replay) ctx.save.set('run', { ship: no, acts: past.map((p) => p.act), rope: rope }); };

  s.pic('sea', 0, 0, L.back);
  const cut = new Cut(s, ship, no, st, { cx: 0, cy: 30, w: 930, h: 640, gauge: own.includes('gauge'), lamp: own.includes('lamp') });
  // For the automatic playtest: where to tap.
  ship.air.forEach((_a, i) => { const p = cut.at(i, 14, 10); s.sheet.add(ctx.world.spawn({ x: p.x, y: p.y, tags: ['button', 'room-' + i] })); });
  for (let d = 0; d < ship.doors; d++) { const p = cut.doorAt(d); s.sheet.add(ctx.world.spawn({ x: p.x, y: p.y, tags: ['button', 'door-' + d] })); }

  // ───────── Beside the ship ─────────

  s.button(-570, 306, 112, 84, '', L.hud, 'menu', () => pause(), { icon: 'menu', back: true });
  s.plate('dark', -570, 176, 124, 140, L.hud);
  s.text(-570, 218, String(no + 1) + ' ' + say(DECKS[Math.floor(no / 3)], s.lang), 24, '#a6f0dc', L.text, { width: 118, max: 2 });
  const steps = s.print(-570, 160, String(past.length), 50, CREAM, L.text, 100);
  s.text(-570, 122, t('steps'), 24, CREAM, L.text, { width: 116, max: 1 });
  s.plate('dark', -570, -66, 124, 290, L.hud);
  const face = s.pic('who' + about.who, -570, -142, L.text, 1.1);
  s.pic('thing' + no, -570, 20, L.text, 1.15);
  void face;
  if (replay) s.plate('dark', 0, 326, 640, 58, L.hud), s.text(0, 326, t('watching', ship.least), 28, CREAM, L.text, { width: 620, max: 1 });
  let side = new Sheet(), talk = new Sheet(), hints: Actor[] = [];
  const buttons = (): void => {
    side.kill();
    if (replay || over) return;
    side = into(s, new Sheet(), () => {
      const x = 570, w = 124;
      if (thinking) { s.button(x, 40, w, 170, t('back'), L.hud, 'think-back', () => endThink(), { look: 'primary', icon: 'eye', stack: true, size: 26 }); return; }
      if (past.length) s.button(x, 290, w, 116, t('undoWord'), L.hud, 'undo', () => undo(1), { look: dead >= 3 ? 'light' : undefined, icon: 'undo', stack: true, size: 26 });
      s.button(x, 158, w, 116, t('ropeWord'), L.hud, 'rope', () => pull(), { icon: 'rope', stack: true, size: 26 });
      if (own.includes('think')) s.button(x, 26, w, 116, t('think'), L.hud, 'think', () => { if (busy) return; thinking = { open: st.open, n: 0 }; tell(t('thinkOn')); buttons(); }, { icon: 'eye', stack: true, size: 26 });
      if (ship.pail) s.button(x, -230, w, 170, t(st.pail ? 'pour' : 'scoop'), L.hud, 'pail', () => usePail(), { look: 'light', icon: st.pail ? 'pailFull' : 'pail', stack: true, size: 28 });
    });
  };
  /** Words under the ship; they go when something else is said. */
  const tell = (text: string, stay = 0): void => {
    talk.kill();
    const mine = talk = into(s, new Sheet(), () => { s.plate('say', 0, -316, 900, 74, L.hud); s.text(0, -316, text, 29, INK, L.text, { width: 860, max: 2 }); });
    if (stay) void s.run(stay, () => undefined).then(() => { if (talk === mine) mine.kill(); });
  };
  const clearHints = (): void => { for (const a of hints) if (a.alive) a.kill(); hints = []; };

  // ───────── Doing ─────────

  const act = async (a: Act): Promise<boolean> => {
    if (busy || over) return false;
    const r = apply(ship, st, a);
    if (!r) { hear(ctx, 'nope', { volume: 0.5 }); tell(t('last')); dead = Math.max(dead, 3); buttons(); return false; }
    busy = true; ropeAt = 0; clearHints();
    const before = st;
    past.push({ state: st, act: a }); st = r.state; keep();
    steps.setText(String(past.length));
    await cut.go(before, st, r.moves, a.kind === 'door' ? a.door : -1);
    if (cut.diver.alive === false) return false;
    busy = false;
    if (replay) return true;
    if (won(ship, st)) { void finish(); return true; }
    const way = solve(ship, st, 90000);
    dead = way ? 0 : dead + 1;
    if (!way && (dead >= 3 || !acts(ship, st).some((x) => apply(ship, st, x)))) { dead = Math.max(3, dead); tell(t('dead')); st.air.forEach((v, i) => { if (v >= BREATH) hints.push(...cut.mark({ room: i }, '#fff3d4')); }); }
    else if (st.got && !before.got) tell(t('got'), 5);
    else if (no > 5 && past.length % 11 === 7) tell(say(MUTTER[Math.floor(past.length / 11) % MUTTER.length], s.lang), 4);
    else teach();
    buttons();
    // A tap that came during the movement is done now.
    const q = then; then = null; if (q && !dead) { walking = []; q(); return false; }
    return true;
  };
  const undo = (n: number): void => {
    if (busy || over || !past.length) return;
    clearHints(); walking = []; then = null;
    for (; n > 0 && past.length; n--) st = past.pop()!.state;
    dead = 0; ropeAt = 0; keep(); steps.setText(String(past.length)); cut.put(st); hear(ctx, 'undo', { volume: 0.5 }); talk.kill(); buttons(); teach();
  };
  /** Next door: walk. Further away: only while every room on the way can be breathed in. */
  const walk = (to: number): void => {
    if (busy && !over) { then = () => walk(to); return; }
    if (over || to === st.at) return;
    const direct = ship.ways.find((w) => (w.a === st.at && w.b === to) || (w.b === st.at && w.a === to));
    if (direct) { if (isOpen(direct, st.open)) void act({ kind: 'walk', to: to }); else { hear(ctx, 'nope', { volume: 0.4 }); tell(t('shutNow'), 4); hints.push(...cut.mark({ door: direct.door }, ORANGE)); } return; }
    const prev = new Map<number, number>([[st.at, -1]]), line = [st.at];
    for (const r of line) for (const w of ship.ways) if (isOpen(w, st.open) && (w.a === r || w.b === r)) { const q = w.a === r ? w.b : w.a; if (!prev.has(q) && (st.air[q] >= BREATH)) { prev.set(q, r); line.push(q); } }
    if (!prev.has(to)) { hear(ctx, 'nope', { volume: 0.4 }); tell(t(Math.abs(to - st.at) === 1 || Math.abs(to - st.at) === ship.cols ? 'wall' : 'far'), 4); return; }
    walking = []; for (let r = to; r !== st.at; r = prev.get(r)!) walking.unshift(r);
    void (async () => { while (walking.length) { const q = walking.shift()!; if (!await act({ kind: 'walk', to: q })) break; } })();
  };
  const near = (d: number): boolean => { const w = ship.ways.find((v) => v.door === d)!; return w.a === st.at || w.b === st.at; };
  const useDoor = (d: number): void => {
    if (busy && !over && !thinking) { then = () => useDoor(d); return; }
    if (thinking) { if (busy) return; const on = thinking; if (on.n >= 2) { hear(ctx, 'nope', { volume: 0.4 }); return; } on.n++; on.open ^= 1 << d; const air = st.air.slice(); let o = st.open; for (const w of ship.ways) if (w.door >= 0 && (on.open >> w.door & 1) !== (o >> w.door & 1)) { o ^= 1 << w.door; flow(ship, air, o); } hear(ctx, 'open', { volume: 0.4 }); void cut.ghost(air, on.open); return; }
    if (!near(d)) { hear(ctx, 'nope', { volume: 0.4 }); tell(t('reach'), 4); return; }
    void act({ kind: 'door', door: d });
  };
  const endThink = (): void => { thinking = null; talk.kill(); void cut.ghost(st.air, st.open, 0.2); buttons(); };
  const usePail = (): void => {
    if (!ship.pail || over || thinking) return;
    if (busy) { then = usePail; return; }
    if (acts(ship, st).some((a) => a.kind === (st.pail ? 'pour' : 'scoop'))) void act({ kind: st.pail ? 'pour' : 'scoop' });
    else { hear(ctx, 'nope', { volume: 0.5 }); tell(t(st.pail ? 'noPour' : 'noScoop'), 4); }
  };
  /** The rope: first the room that will be needed for a breath, then the very next thing. */
  const pull = (): void => {
    if (busy || over || thinking) return;
    rope = true; keep(); clearHints(); hear(ctx, 'rope', { volume: 0.7 });
    const way = solve(ship, st, 90000);
    if (!way) { let n = 0; for (let i = past.length - 1; i >= 0; i--) { n++; if (solve(ship, past[i].state, 90000)) break; } dead = 3; tell(t('ropeBack', n)); buttons(); return; }
    ropeAt++;
    if (ropeAt === 1) {
      let q = st, wet = q.air[q.at] < BREATH;
      for (const a of way.path) { q = apply(ship, q, a)!.state; const dry = q.air[q.at] >= BREATH; if (dry && wet && q.at !== st.at) { hints.push(...cut.mark({ room: q.at }, '#58d68a')); tell(t('rope1')); return; } wet = !dry; }
      ropeAt++;
    }
    const a = way.path[0];
    tell(t('rope2')); hints.push(...cut.mark(a.kind === 'door' ? { door: a.door } : { room: a.kind === 'walk' ? a.to : st.at }, '#58d68a'));
  };

  // ───────── Looking ahead ─────────

  let peek = -1;
  const look = (d: number): void => { if (peek === d || busy || over || thinking) return; peek = d; const air = st.air.slice(), open = st.open ^ (1 << d); flow(ship, air, open); void cut.ghost(air, open); };
  const unlook = (): void => { if (peek < 0) return; peek = -1; if (!busy) void cut.ghost(st.air, st.open, 0.15); };

  // ───────── The first dives ─────────

  let finger: Actor | null = null;
  const teach = (): void => {
    finger?.kill(); finger = null;
    if (replay || over) return;
    if (no === 0) {
      const stage = !(st.open & 1) ? 0 : !st.got ? 1 : st.at !== ship.start && st.at !== ship.exit ? 2 : 3, p = stage === 0 ? cut.doorAt(0) : cut.at([0, ship.thing, ship.start, ship.exit][stage], 26, 22);
      tell(t('tip' + stage));
      const f = finger = s.pic('finger', p.x + 14, p.y - 40, L.top + 4, 1.2);
      let c = 0; const y = f.y;
      s.sheet.add(ctx.world.spawn({ x: 0, y: 0, update: (q, dt) => { if (!f.alive) { q.kill(); return; } c += dt; f.y = y + Math.max(0, Math.sin(c * 3)) * 14; } }));
    } else if (!past.length) {
      if (no === 1) tell(t('hold')); else if (no === 3) tell(t('shut')); else if (no === 12) tell(t('pail1')); else tell(say(NAMES[about.who], s.lang) + (s.lang === 0 ? ': “' : '：“') + say(about.ask, s.lang) + '”');
    }
  };

  // ───────── Up ─────────

  const finish = async (): Promise<void> => {
    over = true; side.kill(); talk.kill(); finger?.kill();
    ctx.save.set('run', null);
    const n = past.length, star = n <= ship.star && !rope, all = marks(ctx), old = all[no], first = !old, was = done(ctx);
    all[no] = { steps: old ? Math.min(old.steps, n) : n, star: star || !!old?.star };
    ctx.save.set('marks', all);
    ctx.platform.event('level_end', { level: no + 1, clear: true, steps: n, least: ship.least });
    hear(ctx, 'win', { volume: 0.8 });
    const d = cut.diver, y = d.y;
    void s.run(0.7, (k) => { d.y = y + 60 * easeOut(k); d.alpha = 1 - k; });
    await s.run(0.8, () => undefined);
    ctx.platform.mayLeave(true);
    s.open(() => {
      const z = L.over;
      s.pic('coast', 0, 0, z);
      const b = s.pic('boat', 0, 96, z + 1, 1.9), who = s.pic('glad' + about.who, 30, 172, z + 0.9, 1.35), me = s.pic('up', -120, 158, z + 0.9, 1.1), it = s.pic('thing' + no, -44, 218, z + 2, 1.2);
      let c = 0; const parts = [b, who, me, it], ys = parts.map((a) => a.y);
      s.sheet.add(ctx.world.spawn({ x: 0, y: 0, update: (_a, dt) => { c += dt; const k = Math.round(Math.sin(c * 1.2) * 2) * 3; parts.forEach((a, i) => { a.y = ys[i] + k; }); } }));
      s.plate('say', 0, -52, 900, 126, z + 2);
      s.text(0, -22, say(NAMES[about.who], s.lang) + ' · ' + say(about.name, s.lang), 25, ORANGE, z + 3, { width: 860, max: 1 });
      s.text(0, -66, say(about.thanks, s.lang), 34, INK, z + 3, { width: 860, max: 2 });
      for (let i = 0; i < 3; i++) { const got = i < 2 || star, a = s.pic(got ? 'bead' : 'noBead', -400 + i * 84, -178, z + 2, 1.3); if (got) { a.alpha = 0; void s.run(0.25, (k) => { a.alpha = k; a.scaleX = a.scaleY = 1.5 - 0.5 * k; }, 0.4 + i * 0.25).then(() => hear(ctx, 'shell', { volume: 0.6, rate: 1 + i * 0.15 })); } }
      s.plate('dark', 170, -178, 640, 100, z + 2);
      s.text(170, -160, t('took', n, ship.least), 28, CREAM, z + 3, { width: 610, max: 1 }); s.text(170, -198, t('starAt', ship.star), 24, '#a6f0dc', z + 3, { width: 610, max: 1 });
      const last = first && was === SHIPS.length - 1, nx = SHIPS.findIndex((_q, i) => i > no && !all[i]), to = nx >= 0 ? nx : nextShip(ctx);
      s.button(-310, -296, 270, 92, t('again'), z + 2, 'again', () => ctx.goto('play', { ship: no }), { size: 30 });
      if (star || was >= SHIPS.length - 1 || old?.star) s.button(0, -296, 310, 92, t('showLeast'), z + 2, 'least', () => ctx.goto('play', { ship: no, replay: true }), { size: 26 });
      s.button(last || to < 0 ? 320 : 320, -296, 290, 92, last ? t('shed') : to < 0 ? t('ships') : t('next'), z + 2, 'next', () => { if (last) ctx.goto('shed', { end: true }); else if (to < 0) ctx.goto('ships'); else ctx.goto('play', { ship: to }); }, { look: 'primary', size: 34, first: true });
    });
  };

  const pause = (): void => {
    ctx.platform.mayLeave(true);
    const was = s.steer; s.steer = false;
    s.open((close) => {
      const z = L.over;
      s.plate('veil', 0, 0, 1280, 720, z);
      s.pic('airBubble', -380, 60, z + 1, 5); s.pic('up', -380, 50, z + 2, 1.3);
      s.print(150, 230, t('pause'), 62, CREAM, z + 1, 760);
      s.button(150, 96, 480, 100, t('resume'), z + 1, 'resume', () => { close(); s.steer = was; }, { look: 'primary', size: 40, first: true, back: true });
      s.button(150, -24, 480, 88, t('reset'), z + 1, 'reset', () => { ctx.save.set('run', null); ctx.goto('play', { ship: no }); }, { size: 32 });
      s.button(150, -130, 480, 88, t('ships'), z + 1, 'ships', () => ctx.goto('ships'), { size: 32 });
      if (!replay) s.text(150, -232, t('starAt', ship.star), 27, '#a6f0dc', z + 1, { width: 800, max: 2 });
    }, () => ctx.platform.mayLeave(false));
  };

  // ───────── Finger, mouse, keys, gamepad ─────────

  let hold = -1, held = 0, hover = 0, over1 = -1, dir = '';
  const { input } = ctx;
  if (!replay) s.sheet.add(ctx.world.spawn({ x: 0, y: 0, update: (_a, dt) => {
    if (s.depth > 0 || over) { hold = -1; return; }
    const p = input.pointer;
    if (p.pressed && s.calm <= 0 && Math.abs(p.x) < 500) {
      const h = cut.hit(p.x, p.y);
      if (h.door !== undefined) { hold = h.door; held = 0; } else if (h.room !== undefined && !thinking) walk(h.room);
    } else if (hold >= 0) {
      held += dt;
      if (held > 0.38) look(hold);
      if (!p.down) { const d = hold; hold = -1; if (peek >= 0) unlook(); else useDoor(d); }
    } else if (input.device !== 'touch' && input.device !== 'pad' && !p.down) {
      // The mouse resting on a door looks ahead as well.
      const d = cut.hit(p.x, p.y).door ?? -1;
      if (d !== over1) { over1 = d; hover = 0; if (peek >= 0) unlook(); } else if (d >= 0) { hover += dt; if (hover > 0.45 && hover < 5) look(d); }
    }
    const st1 = input.stick('walk'), now = Math.hypot(st1.x, st1.y) < 0.5 ? '' : Math.abs(st1.x) > Math.abs(st1.y) ? (st1.x > 0 ? 'r' : 'l') : st1.y > 0 ? 'u' : 'd';
    if (now !== dir) {
      dir = now;
      if (peek >= 0) unlook();
      const c = st.at % ship.cols, to = now === 'r' && c < ship.cols - 1 ? st.at + 1 : now === 'l' && c > 0 ? st.at - 1 : now === 'u' ? st.at - ship.cols : now === 'd' ? st.at + ship.cols : -1;
      if (now && to >= 0 && to < ship.air.length) {
        const w = ship.ways.find((v) => v.a === Math.min(st.at, to) && v.b === Math.max(st.at, to));
        if (input.down('door') || (input.device === 'pad' && input.down('use'))) { if (w && w.door >= 0) useDoor(w.door); }
        else if (input.down('look')) { if (w && w.door >= 0) look(w.door); }
        else if (thinking) { if (w && w.door >= 0) useDoor(w.door); } else walk(to);
      }
    }
    if (input.pressed('undo') || (input.pressed('back') && input.device === 'pad')) { if (thinking) endThink(); else undo(1); }
    if (input.pressed('again') && past.length) undo(past.length);
    if (input.pressed('pail') || (input.pressed('use') && input.device !== 'pad')) usePail();
    if (input.pressed('rope')) pull();
  } }));
  s.steer = !replay;
  // In the water everything is quiet, only bubbles are heard.
  const low = ctx.audio.loop('under', { volume: 0 });
  s.sheet.add(ctx.world.spawn({ x: 0, y: 0, update: (_a, dt) => { const want = st.air[st.at] < BREATH ? 0.5 : 0.08; low.volume += (want - low.volume) * Math.min(1, dt * 4); } }));

  buttons();
  if (!replay) teach();
  else void (async () => { await s.run(0.8, () => undefined); for (const a of solve(ship, st)!.path) { await act(a); await s.run(0.3, () => undefined); } await s.run(0.8, () => undefined); if (cut.diver.alive) ctx.goto('ships', { at: no }); })();
}
