// One evening: look, think (with or without beans), hang the board, see what three neighbours do, sleep, and see what came.
// The boards always come before the sky, and the beans sound the same whether it rains or not.
import type { Actor, Ctx } from '../../../engine/api/core';
import { CREAM, forget, INK, OLD, ROSE, STRAW } from './art';
import { dishSheet } from './dish';
import { clamp, easeOut, Sheet, Stage } from './kit';
import { askers, dice, LINE, OMENS, slip, village, type Eve, type Omen } from './rules';
import { hear } from './sounds';
import { awayOf, hangAway, hangUp, have, noted, purse, roofOn, tonight, weekSeason, type Hung, type Now } from './state';
import { bar, into, L, rainOn, Street } from './village';
import { CLOTH, FOLK, NEAR, OMEN, say, SEASONS, SLIP, TENTHS, VILLAGE, W, WEEK } from './words';

const POLE = -386;
export const notchX = (n: number): number => (n - 5) * 72;
/** What the cards and the beans show: in another village only what the notebook holds. */
export interface Shown { base: number; table: ({ rain: number; dry: number } | null)[] }

/** Ten small signs: those of the ten evenings that were like tonight are bright. */
export function tens(s: Stage, x: number, y: number, kind: 'drop' | 'sun', v: number, seen: boolean, pitch: number, layer: number): void {
  const size = pitch / 32, empty = kind === 'drop' ? 'noDrop' : 'noSun', full = Math.floor(v), half = v % 1 > 0;
  for (let i = 0; i < 10; i++) {
    const split = half && i === full, on = split || (seen ? i < full : i >= full + (half ? 1 : 0)), a = s.pic(split ? kind + 'Half' : on ? kind : empty, x + (i + 0.5) * pitch, y, layer, size);
    if (split && !seen) a.scaleX = -1;
  }
}
/** The ground omens are shown on away from the street: bright ones and dark ones are both seen on it. */
export const DUSK = '#8f78b0';
const num = (v: number): string => String(Math.round(v * 2) / 2);

/** The card of an omen: what its ten rainy and ten dry eves looked like. */
function card(s: Stage, x: number, y: number, w: number, h: number, o: number, seen: boolean, v: { rain: number; dry: number } | null, fresh: boolean, press: () => void): void {
  const t = (key: string): string => say(W[key], s.lang), ink = seen ? INK : CREAM, z = L.low + 1, face = s.plate(seen ? 'seen' : 'card', x, y, w, h, z), left = x - w / 2, big = h > 200;
  const a = v ? (seen ? v.rain : 10 - v.rain) : 0, b = v ? (seen ? v.dry : 10 - v.dry) : 0;
  if (big) {
    s.box(left + 62, y + h / 2 - 60, 100, 100, DUSK, z + 0.5); s.pic((seen ? 'om' : 'un') + o, left + 62, y + h / 2 - 60, z + 1);
    s.print(left + 116 + (w - 128) / 2, y + h / 2 - 40, say(OMEN[o], s.lang), 34, ink, z + 1, w - 140);
    s.text(left + 116 + (w - 128) / 2, y + h / 2 - 84, t(seen ? 'seen' : 'unseen') + (fresh ? ' · ' + t('fresh') : ''), 26, seen ? ROSE : STRAW, z + 1, { width: w - 140, max: 1 });
    const wide = w > 500, pitch = wide ? 44 : 27;
    ([['before', 'drop', a, v?.rain], ['beforeDry', 'sun', b, v?.dry]] as [string, 'drop' | 'sun', number, number | undefined][]).forEach(([key, kind, n, raw], i) => {
      const yy = y - (wide ? 10 : 0) - i * (wide ? 72 : 66);
      if (wide) { s.text(left + 24, yy, t(key), 28, ink, z + 1, { width: 150, align: 'left', max: 1 }); tens(s, left + 186, yy, kind, raw ?? 0, seen, pitch, z + 1); s.print(left + 660, yy, v ? num(n) : '?', 44, ink, z + 1, 60); }
      else { s.text(left + 16, yy + 6, t(key), 24, ink, z + 1, { width: 200, align: 'left', max: 1 }); tens(s, left + 14, yy - 24, kind, raw ?? 0, seen, pitch, z + 1); s.print(left + 314, yy - 22, v ? num(n) : '?', 34, ink, z + 1, 50); }
    });
  } else {
    s.box(left + 50, y + 17, 84, 84, DUSK, z + 0.5); s.pic((seen ? 'om' : 'un') + o, left + 50, y + 17, z + 1, 0.8);
    s.text(left + 52, y - 43, t(seen ? 'seen' : 'unseen'), 24, seen ? ROSE : STRAW, z + 1, { width: 100, max: 1 });
    s.print(left + 218, y + 46, say(OMEN[o], s.lang), 30, ink, z + 1, 236);
    tens(s, left + 104, y + 4, 'drop', v?.rain ?? 0, seen, 20, z + 1); s.print(left + 324, y + 4, v ? num(a) : '?', 30, ink, z + 1, 40);
    tens(s, left + 104, y - 37, 'sun', v?.dry ?? 0, seen, 20, z + 1); s.print(left + 324, y - 37, v ? num(b) : '?', 30, ink, z + 1, 40);
  }
  s.press([face], w, h, 'card-' + o, press, { quiet: true });
}

/** A board on the pole. */
function board(s: Stage, name: string, n: number, y: number, layer: number): { parts: Actor[]; set: (n: number, x?: number) => void } {
  const a = s.pic(name, notchX(n), y - 56, layer), b = s.print(notchX(n), y - 66, String(n), 60, INK, layer + 0.5, 90);
  return { parts: [a, b], set: (v, x) => { a.x = b.x = x ?? notchX(v); b.setText(String(v)); } };
}

export function playScene(ctx: Ctx, data: unknown): void {
  const s = new Stage(ctx), t = (key: string, ...v: (string | number)[]): string => say(W[key], s.lang, ...v), away = !!(data as { away?: boolean } | undefined)?.away;
  for (const x of ['title', 'big', 'view-wet', 'view-dry']) forget(ctx, x);
  ctx.audio.music('evening', { volume: 0.3, fade: 1 });
  let now: Now | null = null, eve: Eve, truth: Omen[] = OMENS, shown: Shown, season: number, title: string, week = 0, day: number;
  if (away) {
    const a = awayOf(ctx), v = village(a.seed);
    if (!a.eve) { const r = (): number => ctx.random.next(), omens = v.omens.slice().sort(() => r() - 0.5).slice(0, 3), rain = r() * 10 < v.base; a.eve = { base: v.base, omens: omens, seen: omens.map((o) => r() * 10 < (rain ? v.table[o].rain : v.table[o].dry)), rain: rain }; ctx.save.set('away', a); }
    eve = a.eve; truth = v.table; season = a.seed % 5; day = a.day; week = 100 + a.seed;
    shown = { base: Math.round(a.rain / 2 * 2) / 2, table: OMENS.map((_o, i) => { const n = noted(a, i); return n.rain === null && n.dry === null ? null : { rain: n.rain ?? 5, dry: n.dry ?? 5 }; }) };
    title = say(W.dayAway, s.lang, say(VILLAGE[a.seed % VILLAGE.length], s.lang), a.day + 1);
  } else {
    const q = tonight(ctx);
    now = q.now; eve = q.eve; week = now.week; season = weekSeason(week); day = now.day; shown = { base: eve.base, table: OMENS };
    title = t('day', week + 1, day + 1);
  }
  ctx.platform.event('level_start', { level: (away ? 'village-' : 'week-') + (week + 1), day: day + 1 });
  const clothNo = week % 10, dryYet = (now?.cloth ?? 3) >= 3;
  const street = new Street(s, season, away || dryYet ? null : clothNo, !away && week >= 10);
  const top = bar(s, title, purse(ctx), () => pause());
  let low = new Sheet(), said = 5, plain = true, moved = false, thinking = false, weather: { stop: () => void } | null = null;
  const first = week === 0 && !away, guests = away ? [] : askers(week, day, dice(week * 97 + day * 13 + 5));

  const pause = (): void => {
    ctx.platform.mayLeave(true);
    const was = s.steer; s.steer = false;
    s.open((close) => {
      s.plate('veil', 0, 0, 720, 1280, L.over);
      s.pic('om11', 0, 380, L.over + 1, 2);
      s.print(0, 200, t('pause'), 60, CREAM, L.over + 1, 640);
      s.button(0, 60, 460, 104, t('resume'), L.over + 1, 'resume', () => { close(); s.steer = was; }, { look: 'primary', size: 40, first: true, back: true });
      s.button(0, -70, 460, 88, t('book'), L.over + 1, 'book', () => ctx.goto('book'), { size: 32 });
      s.button(0, -180, 460, 88, t('toTitle'), L.over + 1, 'title', () => ctx.goto('title'), { size: 32 });
    }, () => ctx.platform.mayLeave(false));
  };

  /** Somebody speaks: a face and a plate over the lower edge of the street. */
  let talk = new Sheet();
  const speak = (who: number, text: string, glad = false): void => {
    talk.kill();
    talk = into(s, new Sheet(), () => {
      s.plate('say', 54, 96, 584, 108, L.low + 4);
      s.pic((glad ? 'glad' : 'who') + who, -298, 104, L.low + 5, 0.95);
      s.text(54, 96, text, 28, INK, L.text + 4, { width: 548, max: 3 });
    });
  };

  // ───────── Thinking ─────────

  const think = (): void => {
    low.kill();
    street.show(eve.omens, eve.seen, () => openDish());
    const n = eve.omens.length;
    low = into(s, new Sheet(), () => {
      s.plate('base', 0, 4, 704, 62, L.low + 1);
      s.text(-336, 4, away ? t('awayBase', awayOf(ctx).rain) : t('base', say(SEASONS[season], s.lang), eve.base), 27, CREAM, L.low + 2, { width: 380, align: 'left', max: 1 });
      tens(s, 62, 4, 'drop', shown.base, true, 28, L.low + 2);
      eve.omens.forEach((o, i) => {
        const fresh = !away && now!.day < 2 && week < 10 && (week === 0 ? day === i : false);
        if (n === 1) card(s, 0, -168, 704, 262, o, eve.seen[i], shown.table[o], fresh, openDish);
        else if (n === 2) card(s, (i - 0.5) * 356, -168, 348, 262, o, eve.seen[i], shown.table[o], fresh, openDish);
        else card(s, n === 3 && i === 2 ? 0 : (i % 2 - 0.5) * 356, i < 2 ? -106 : -248, 348, 134, o, eve.seen[i], shown.table[o], false, openDish);
      });
      s.pic('pole', 0, POLE + 26, L.low + 1);
      for (let i = 1; i <= 9; i++) { s.box(notchX(i), POLE + 14, 6, 12, INK, L.low + 2); s.print(notchX(i), POLE - 16, String(i), 30, '#c9bfe0', L.low + 2, 60); }
      const mine = board(s, 'board', said, POLE + 22, L.low + 3), mark = [] as Actor[];
      const face = (): void => { for (const a of mark) a.kill(); mark.length = 0; const at = s.sheet.actors.length; tens(s, -200, -508, 'drop', said, true, 40, L.low + 2); for (let i = said; i < 10; i++) s.pic('sun', -200 + (i + 0.5) * 40, -508, L.low + 3, 1.25); mark.push(...s.sheet.actors.slice(at)); };
      s.text(-344, -508, t('rainIn'), 24, CREAM, L.low + 2, { width: 140, align: 'left', max: 2 });
      into(s, s.sheet, face);
      const setTo = (v: number): void => { v = clamp(v, 1, 9); if (v === said) return; said = v; moved = true; mine.set(v); into(s, low, face); hear(ctx, 'knock' + (1 + v % 3), { volume: 0.35, rate: 0.9 + v * 0.03 }); };
      s.button(-226, -590, 236, 84, t('dish'), L.low + 2, 'dish', () => openDish(), { look: 'dark', icon: 'bowl', size: 28 });
      s.button(124, -590, 440, 84, t('hang'), L.low + 2, 'hang', () => hang(), { look: 'primary', size: 36, first: true });
      // Dragging, keys, wheel.
      let drag = false, hold = 0, finger: Actor | null = null, f = 0;
      if (first && day === 0) finger = s.pic('finger', notchX(5) + 20, POLE - 110, L.low + 6, 1.1);
      s.sheet.add(ctx.world.spawn({ x: 0, y: 0, update: (_a, dt) => {
        if (s.depth > 0 || !thinking) { drag = false; return; }
        const p = ctx.input.pointer, { input } = ctx;
        if (p.pressed && p.y < POLE + 50 && p.y > -540) drag = true;
        if (drag) { setTo(Math.round(p.x / 72) + 5); if (!p.down) drag = false; }
        const st = input.stick('walk');
        hold -= dt;
        if (Math.abs(st.x) > 0.5 && hold <= 0) { setTo(said + Math.sign(st.x)); hold = 0.2; } else if (Math.abs(st.x) < 0.3) hold = 0;
        if (input.pressed('more')) setTo(said + 1);
        if (input.pressed('less')) setTo(said - 1);
        for (let i = 1; i <= 9; i++) if (input.pressed('n' + i)) { setTo(i); }
        if (input.pressed('beans')) openDish();
        else if (input.pressed('use') || input.pressed('try')) hang();
        if (finger) { if (moved) { finger.kill(); finger = null; } else { f = (f + dt / 2.6) % 1; finger.x = notchX(5) + 20 + easeOut(Math.min(1, f * 1.5)) * 144; finger.alpha = f > 0.85 ? (1 - f) / 0.15 : 1; } }
      } }));
    });
    thinking = true; s.steer = true;
    if (first && day === 0) speak(OLD, t('first1'));
    else if (first && day === 1) speak(OLD, t('first3'));
    else if (!away) speak(guests[0], say(FOLK[guests[0]].ask[(week + day) % 3], s.lang));
    else speak(OLD, day === 0 ? t('awayReady') : t('ask'));
    if (first && day === 0) void s.run(6, () => undefined).then(() => { if (thinking && !moved) speak(OLD, t('first2')); });
    if (!away && now && now.told < week) { now.told = week; ctx.save.set('now', now); weekSheet(); }
  };

  const openDish = (): void => {
    if (!thinking || s.depth > 0) return;
    plain = false; s.steer = false;
    dishSheet(s, eve, shown, () => { s.steer = thinking; });
  };

  /** What is new in these seven days. */
  const weekSheet = (): void => {
    s.steer = false;
    s.open((close) => {
      const z = L.over;
      s.plate('veil', 0, 0, 720, 1280, z);
      s.print(0, 470, t('day', week + 1, 1).split(/[,　]/)[0], 40, STRAW, z + 1, 600);
      s.print(0, 372, say(SEASONS[season], s.lang), 96, CREAM, z + 1, 620);
      s.pic('who' + OLD, 0, 190, z + 1, 1.6);
      s.plate('say', 0, -30, 640, 230, z + 1);
      s.text(0, -30, say(WEEK[Math.min(week, 10)], s.lang), 32, INK, z + 2, { width: 580, max: 6 });
      s.pic('cloth' + clothNo, -210, -250, z + 1);
      s.text(96, -250, say(CLOTH[clothNo], s.lang), 32, CREAM, z + 1, { width: 360, max: 2 });
      s.button(0, -440, 440, 104, t('ask'), z + 1, 'go', () => { close(); s.steer = true; }, { look: 'primary', size: 40, first: true, back: true });
    });
  };

  // ───────── The board hangs ─────────

  const hang = (): void => {
    if (!thinking || s.depth > 0) return;
    thinking = false; s.steer = false; talk.kill();
    const before = purse(ctx), hung = away ? hangAway(ctx, said, truth) : hangUp(ctx, said, plain);
    hear(ctx, 'knock1', { volume: 0.9, rate: 0.8 }); hear(ctx, 'knock2', { volume: 0.5, rate: 0.7 });
    low.kill();
    if (!away && !dryYet && said >= LINE[0]) street.hang(null);
    const off = Math.abs(said - hung.honest);
    low = into(s, new Sheet(), () => {
      const y = -10;
      s.pic('pole', 0, y, L.low + 1);
      for (let i = 1; i <= 9; i++) s.print(notchX(i), y - 46, String(i), 30, '#c9bfe0', L.low + 1, 60);
      const mine = board(s, 'board', said, y - 4, L.low + 3);
      void s.run(0.25, (k) => { mine.parts[0].y = y - 60 + 14 * (1 - easeOut(k)); mine.parts[1].y = y - 70 + 14 * (1 - easeOut(k)); });
      const lower = off === 0 ? 112 : 0;
      const his = board(s, 'boardOld', hung.honest, y - 4 - lower, L.low + 2);
      const label = (n: number, dy: number, key: string, z: number): Actor => s.text(clamp(notchX(n), -290, 290), y - dy, t(key), 24, z ? STRAW : '#b8c8f0', L.low + 4, { width: 200, max: 1 }).actor;
      if (off > 0) label(said, 134, 'mine', 1);
      const his2 = [...his.parts, ...(off > 1 ? [label(hung.honest, 134, 'old', 0)] : [])];
      for (const a of his2) a.alpha = 0;
      void s.run(0.5, (k) => his2.forEach((a) => { a.alpha = k; }), 0.7).then(() => { if (!low.gone) hear(ctx, 'knock3', { volume: 0.7, rate: 0.75 }); });
      // What he says about it, and the beans.
      const all = s.sheet.actors.length;
      s.pic((off < 2 ? 'glad' : 'who') + OLD, -296, -302, L.low + 4, 0.95);
      s.plate('say', 54, -304, 584, 172, L.low + 3);
      s.text(-222, -246, off === 0 ? t('same') : off === 1 ? t('off1') : t('off', off), 32, ROSE, L.low + 4, { width: 360, align: 'left', max: 1 });
      for (let i = 0; i < 3; i++) s.pic(i < hung.got ? 'bean' : 'noBean', 212 + i * 50, -250, L.low + 4);
      const why = slip(eve, said, truth), missing = away && why === 'base' ? 'sure' : why;
      const words = off < 2 ? say(NEAR[(week * 7 + day) % NEAR.length], s.lang) : say(SLIP[missing], s.lang, s.lang === 0 ? TENTHS[Math.round(eve.base)][0] : s.lang === 1 ? '一二三四五六七八九'[Math.round(eve.base) - 1] : '一两三四五六七八九'[Math.round(eve.base) - 1]);
      s.text(54, -324, words, 28, INK, L.low + 4, { width: 548, max: 3 });
      const told = s.sheet.actors.slice(all);
      void s.fade(told, 0.3, 1.3).then(() => { if (!low.gone) { for (let i = 0; i < hung.got; i++) void s.run(0.01, () => undefined, i * 0.12).then(() => hear(ctx, 'bean' + (i % 2), { volume: 0.8, rate: 1 + i * 0.12 })); top.set(before + hung.got); } });
      // Three neighbours make up their minds.
      guests.forEach((g, i) => {
        const at = s.sheet.actors.length, x = (i - 1) * 236;
        s.plate('card', x, -470, 228, 144, L.low + 1);
        s.pic('who' + g, x - 76, -470, L.low + 2, 0.9);
        s.text(x + 38, -470, say(said >= LINE[g] ? FOLK[g].yes : FOLK[g].no, s.lang).replace(/[“"「][^”"」]*[”"」]。?/g, '').trim(), 24, CREAM, L.low + 3, { width: 142, max: 5 });
        void s.fade(s.sheet.actors.slice(at), 0.3, 1.7 + i * 0.25);
      });
      s.button(0, -592, 440, 82, t('sleep'), L.low + 2, 'sleep', () => { if (!low.gone) void night(hung); }, { look: 'primary', size: 36, first: true, back: false });
    });
  };

  // ───────── Night ─────────

  const night = async (hung: Hung): Promise<void> => {
    low.kill();
    ctx.audio.music(null, { fade: 1.2 });
    street.show([], []);
    await street.night(0.9, 0.9);
    // Three seconds in which nobody knows. After the first week a tap shortens them.
    let skip = false;
    const wait = ctx.world.spawn({ x: 0, y: 0, update: () => { if (week > 0 && (ctx.input.pointer.pressed || ctx.input.pressed('use'))) skip = true; } });
    for (let i = 0; i < 30 && !(skip && i > 6); i++) await s.run(0.1, () => undefined);
    wait.kill();
    weather = hung.rain ? rainOn(s, roofOn(ctx)) : (() => { const c = ctx.audio.loop('crickets', { volume: 0.4 }); return { stop: () => c.stop(0.8) }; })();
    if (hung.rain) street.rain(true);
    const word = s.print(0, 340, t(hung.rain ? 'rained' : 'dry'), 84, hung.rain ? '#a8d8f8' : STRAW, L.night + 2, 640);
    word.alpha = 0;
    await s.run(0.8, (k) => { word.alpha = k; });
    await s.run(0.9, () => undefined);
    if (!away && now) street.hang(dryYet || hung.clothNow >= 3 || said >= LINE[0] ? null : clothNo);
    await street.night(0, 0.9);
    void s.run(0.4, (k) => { word.alpha = 1 - k; });
    if (!hung.rain) hear(ctx, 'bird', { volume: 0.4 });
    morning(hung);
  };

  // ───────── The next day ─────────

  const morning = (hung: Hung): void => {
    ctx.audio.music('evening', { volume: 0.22, fade: 2 });
    const likely = hung.rain === said >= 5, own = have(ctx);
    low = into(s, new Sheet(), () => {
      if (own.includes('window')) { s.box(0, 330, 672, 272, INK, L.front + 6); s.pic(hung.rain ? 'view-wet' : 'view-dry', 0, 330, L.front + 7); s.box(0, 330, 12, 248, '#7a5040', L.front + 8); s.box(0, 330, 648, 12, '#7a5040', L.front + 8); }
      if (own.includes('gauge')) { s.plate('say', 0, 104, 420, 60, L.low + 3); s.pic('gauge', -176, 104, L.low + 4, 0.8); s.text(24, 104, hung.mm ? t('gauge', hung.mm) : t('gauge0'), 26, INK, L.low + 4, { width: 340, max: 1 }); }
      s.plate('say', 0, 0, 704, 104, L.low + 1);
      s.text(0, 0, likely ? t('likely', say(TENTHS[said], s.lang)) : t(hung.rain ? 'roomRain' : 'roomDry', s.lang === 0 ? cap(TENTHS[said][0]) : say(TENTHS[said], s.lang)), 32, INK, L.low + 2, { width: 660, max: 2 });
      if (away) { s.pic(hung.rain ? 'drop' : 'sun', 0, -240, L.low + 2, 6); }
      guests.forEach((g, i) => {
        const y = -140 - i * 150, yes = said >= LINE[g], turn = (week + day + i) % 3, text = say((hung.rain ? FOLK[g].rain : FOLK[g].dry)[g === 7 ? turn : turn === 2 && !(g === 0 && yes) ? 2 : yes ? 0 : 1], s.lang), at = s.sheet.actors.length;
        s.plate('card', 54, y, 584, 134, L.low + 1);
        s.pic('glad' + g, -296, y, L.low + 2);
        if (g === 5 && hung.rain && yes) s.pic('umbrella', -296, y + 62, L.low + 3, 1.1);
        s.text(-226, y + 42, say(FOLK[g].name, s.lang), 25, STRAW, L.low + 3, { width: 540, align: 'left', max: 1 });
        s.text(-226, y - 16, text, 29, CREAM, L.low + 3, { width: 546, align: 'left', max: 2 });
        void s.fade(s.sheet.actors.slice(at), 0.3, 0.15 + i * 0.3);
      });
      s.button(0, -590, 440, 84, t(hung.last ? 'toBook' : 'next'), L.low + 2, 'next', () => { weather?.stop(); ctx.goto(hung.last ? (away ? 'away' : 'book') : 'play', away && !hung.last ? { away: true } : undefined); }, { look: 'primary', size: 36, first: true });
    });
    if (hung.last) ctx.platform.event('level_end', { level: (away ? 'village-' : 'week-') + (week + 1), clear: true });
  };
  think();
}
const cap = (x: string): string => x[0].toUpperCase() + x.slice(1);
